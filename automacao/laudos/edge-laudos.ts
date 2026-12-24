// Central de laudos — Total Quality
// Edge Function 'laudos' no Supabase da VPS (verify_jwt desligado: a função se protege).
//
// Paciente (site, /resultados), sempre POST com JSON:
//   { acao: 'solicitar', cpf, nascimento, data_exame }          -> manda código pelo WhatsApp
//   { acao: 'verificar', cpf, nascimento, data_exame, codigo }  -> abre sessão de 15 min e lista
//   { acao: 'baixar', sessao, id }                              -> devolve o PDF (application/pdf)
//
// Recepção (/painel/laudos-recepcao.html), senha no cabeçalho x-senha:
//   multipart { acao: 'rec_enviar', cpf, nascimento, data_exame, exame, parceiro,
//               telefone, paciente?, arquivo (PDF) }            -> grava e libera o laudo
//   { acao: 'rec_listar' }                                      -> últimos 200 enviados
//   { acao: 'rec_remover', id }                                 -> apaga o PDF e tira da busca
//
// Regras de privacidade (LGPD, art. 11 — laudo é dado sensível de saúde):
// - 'solicitar' responde igual com ou sem laudo: não confirma que um CPF fez exame.
// - CPF nunca em claro no banco nem em log: HMAC-SHA256 com o pepper de ana_config.
// - Código de 6 dígitos vale 10 min e aceita 5 tentativas; 3 pedidos por CPF e 10 por IP
//   a cada hora. A sessão aberta pelo código vale 15 min e só vê os laudos daquela data.
// - O PDF passa por aqui (nunca uma URL pública do Storage) e cada download é registrado.
// - Nada sensível vai para query string: tudo no corpo do POST.

const URL_SB = Deno.env.get('SUPABASE_URL')!;
const CHAVE  = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
const H = { apikey: CHAVE, Authorization: `Bearer ${CHAVE}` };
const BUCKET = 'laudos';
const MAX_PDF = 15 * 1024 * 1024;

const ORIGEM_OK = new Set([
  'https://totalquality.med.br',
  'https://www.totalquality.med.br',
]);
const cors = (origem: string | null) => ({
  'access-control-allow-origin': origem && ORIGEM_OK.has(origem) ? origem : 'null',
  'access-control-allow-headers': 'x-senha, content-type',
  'access-control-allow-methods': 'POST, OPTIONS',
  'access-control-expose-headers': 'content-disposition',
  'access-control-max-age': '86400',
  'vary': 'origin',
});

const PARCEIROS = ['alvaro', 'evacenter', 'quore', 'neomed', 'sodre', 'total_quality', 'outro'];
const LIMITE_CPF_HORA = 3, LIMITE_IP_HORA = 10, TENTATIVAS = 5;
const CODIGO_MIN = 10, SESSAO_MIN = 15;

// ---------- utilidades ----------
const rest = async (caminho: string, init: RequestInit = {}) => {
  const r = await fetch(`${URL_SB}/rest/v1/${caminho}`,
    { ...init, headers: { ...H, 'content-type': 'application/json', ...(init.headers ?? {}) } });
  if (!r.ok) throw new Error(`${caminho.split('?')[0]} -> ${r.status} ${await r.text()}`);
  const t = await r.text();
  return t ? JSON.parse(t) : null;
};
const inserir = (tabela: string, linha: unknown) =>
  rest(tabela, { method: 'POST', headers: { prefer: 'return=representation' }, body: JSON.stringify(linha) });
const atualizar = (tabela: string, filtro: string, campos: unknown) =>
  rest(`${tabela}?${filtro}`, { method: 'PATCH', headers: { prefer: 'return=minimal' }, body: JSON.stringify(campos) });

let pepperCache = '';
const config = async (chave: string) => {
  const rows = await rest(`ana_config?chave=eq.${chave}&select=valor&limit=1`);
  return rows?.length ? String(rows[0].valor ?? '').trim() : '';
};
const pepper = async () => (pepperCache ||= await config('laudos_pepper'));

const hex = (b: ArrayBuffer) => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const hmac = async (texto: string) => {
  const p = await pepper();
  if (!p) throw new Error('laudos_pepper ausente');
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(p),
    { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', k, new TextEncoder().encode(texto)));
};
const aleatorio = (n: number) => hex(crypto.getRandomValues(new Uint8Array(n)).buffer);
const codigo6 = () => String(crypto.getRandomValues(new Uint32Array(1))[0] % 1_000_000).padStart(6, '0');

const iguais = (a: string, b: string) => {
  const x = new TextEncoder().encode(a), y = new TextEncoder().encode(b);
  let d = x.length ^ y.length;
  for (let i = 0; i < Math.max(x.length, y.length); i++) d |= (x[i] ?? 0) ^ (y[i] ?? 0);
  return d === 0;
};

const deB64 = (s: string) => Uint8Array.from(atob(s), c => c.charCodeAt(0));
// Mesmo formato de ana_config.historico_senha: pbkdf2$<iteracoes>$<sal b64>$<hash b64>
const confereSenha = async (senha: string, registro: string) => {
  const [algo, it, sal, esperado] = registro.split('$');
  if (algo !== 'pbkdf2' || !senha) return false;
  const material = await crypto.subtle.importKey(
    'raw', new TextEncoder().encode(senha), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits(
    { name: 'PBKDF2', hash: 'SHA-256', salt: deB64(sal), iterations: Number(it) }, material, 256);
  const obtido = new Uint8Array(bits), alvo = deB64(esperado);
  if (obtido.length !== alvo.length) return false;
  let d = 0;
  for (let i = 0; i < obtido.length; i++) d |= obtido[i] ^ alvo[i];
  return d === 0;
};

// CPF: só dígitos, com os dois verificadores conferidos
const soDigitos = (s: unknown) => String(s ?? '').replace(/\D/g, '');
export function cpfValido(cpf: string): boolean {
  if (!/^\d{11}$/.test(cpf) || /^(\d)\1{10}$/.test(cpf)) return false;
  const dv = (n: number) => {
    let s = 0;
    for (let i = 0; i < n; i++) s += Number(cpf[i]) * (n + 1 - i);
    const r = (s * 10) % 11;
    return r === 10 ? 0 : r;
  };
  return dv(9) === Number(cpf[9]) && dv(10) === Number(cpf[10]);
}
const mascaraCpf = (cpf: string) => `***.${cpf.slice(3, 6)}.${cpf.slice(6, 9)}-**`;
const dataIso = (s: unknown) => {
  const v = String(s ?? '');
  if (!/^\d{4}-\d{2}-\d{2}$/.test(v)) return '';
  const d = new Date(v + 'T12:00:00Z');
  return isNaN(+d) || d.toISOString().slice(0, 10) !== v ? '' : v;
};
const telefoneBr = (s: unknown) => {
  let t = soDigitos(s);
  if (t.length === 10 || t.length === 11) t = '55' + t;
  return /^55\d{10,11}$/.test(t) ? t : '';
};
const ipDe = (req: Request) =>
  (req.headers.get('x-forwarded-for') ?? '').split(',')[0].trim() || req.headers.get('x-real-ip') || '';

const desde = (min: number) => new Date(Date.now() - min * 60_000).toISOString();
const daqui = (min: number) => new Date(Date.now() + min * 60_000).toISOString();

const evento = (e: Record<string, unknown>) => inserir('laudos_eventos', e).catch(() => null);

// Manda o código pelo n8n (WhatsApp 0800, modelo de autenticação aprovado na Meta).
async function enviarCodigo(telefone: string, codigo: string) {
  const [url, chave] = await Promise.all([config('laudos_otp_webhook'), config('laudos_otp_chave')]);
  if (!url || !chave) { console.error('laudos: webhook do código não configurado'); return false; }
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'content-type': 'application/json', 'x-chave': chave },
    body: JSON.stringify({ telefone, codigo, validade_min: CODIGO_MIN }),
  }).catch(() => null);
  if (!r?.ok) console.error('laudos: n8n recusou o envio do código', r?.status);
  return !!r?.ok;
}

// ---------- paciente ----------
const MSG_SOLICITAR =
  'Se encontrarmos laudo liberado com esses dados, enviaremos um código para o WhatsApp ' +
  'cadastrado na clínica. O código vale 10 minutos.';

async function solicitar(b: any, ipHash: string) {
  const cpf = soDigitos(b.cpf), nasc = dataIso(b.nascimento), dexa = dataIso(b.data_exame);
  if (!cpfValido(cpf) || !nasc || !dexa) return { status: 400, corpo: { erro: 'dados' } };
  const cpfHash = await hmac('cpf:' + cpf);

  const [porCpf, porIp] = await Promise.all([
    rest(`laudos_codigos?cpf_hash=eq.${cpfHash}&criado_em=gte.${desde(60)}&select=id`),
    ipHash ? rest(`laudos_codigos?ip_hash=eq.${ipHash}&criado_em=gte.${desde(60)}&select=id`) : [],
  ]);
  if (porCpf.length >= LIMITE_CPF_HORA || porIp.length >= LIMITE_IP_HORA) {
    await evento({ evento: 'limite', ip_hash: ipHash });
    return { status: 429, corpo: { erro: 'limite' } };
  }

  const laudos = await rest(
    `laudos?cpf_hash=eq.${cpfHash}&nascimento=eq.${nasc}&data_exame=eq.${dexa}` +
    `&status=eq.disponivel&select=id,telefone&order=enviado_em.desc&limit=1`);

  // Registra o pedido mesmo sem laudo, para o limite por hora valer igual.
  const codigo = codigo6();
  const id = crypto.randomUUID();
  await inserir('laudos_codigos', {
    id, cpf_hash: cpfHash, nascimento: nasc, data_exame: dexa,
    codigo_hash: await hmac(`codigo:${id}:${codigo}`), ip_hash: ipHash,
    expira_em: daqui(CODIGO_MIN), ...(laudos.length ? {} : { usado_em: new Date().toISOString() }),
  });
  if (laudos.length) {
    // Envio em segundo plano: esperar o n8n deixaria a resposta com laudo mais lenta que
    // a sem laudo, e o tempo de resposta contaria se o CPF fez exame naquela data.
    const envio = enviarCodigo(laudos[0].telefone, codigo);
    const rt = (globalThis as any).EdgeRuntime;
    if (rt?.waitUntil) rt.waitUntil(envio); else await envio;
    await evento({ codigo_id: id, evento: 'codigo_pedido', ip_hash: ipHash });
  } else {
    await evento({ codigo_id: id, evento: 'codigo_sem_laudo', ip_hash: ipHash });
  }
  return { status: 200, corpo: { ok: true, mensagem: MSG_SOLICITAR } };
}

async function verificar(b: any, ipHash: string) {
  const cpf = soDigitos(b.cpf), nasc = dataIso(b.nascimento), dexa = dataIso(b.data_exame);
  const cod = soDigitos(b.codigo);
  if (!cpfValido(cpf) || !nasc || !dexa || cod.length !== 6) return { status: 400, corpo: { erro: 'dados' } };
  const cpfHash = await hmac('cpf:' + cpf);
  const agora = new Date().toISOString();
  const pend = await rest(
    `laudos_codigos?cpf_hash=eq.${cpfHash}&nascimento=eq.${nasc}&data_exame=eq.${dexa}` +
    `&usado_em=is.null&expira_em=gt.${agora}&select=id,codigo_hash,tentativas&order=criado_em.desc&limit=1`);
  if (!pend.length) return { status: 401, corpo: { erro: 'codigo' } };
  const c = pend[0];
  if (c.tentativas >= TENTATIVAS) {
    await evento({ codigo_id: c.id, evento: 'codigo_bloqueado', ip_hash: ipHash });
    return { status: 401, corpo: { erro: 'codigo' } };
  }
  if (!iguais(await hmac(`codigo:${c.id}:${cod}`), c.codigo_hash)) {
    await atualizar('laudos_codigos', `id=eq.${c.id}`, { tentativas: c.tentativas + 1 });
    await evento({ codigo_id: c.id, evento: 'codigo_errado', ip_hash: ipHash });
    return { status: 401, corpo: { erro: 'codigo', restam: Math.max(TENTATIVAS - c.tentativas - 1, 0) } };
  }
  const sessao = aleatorio(32);
  await atualizar('laudos_codigos', `id=eq.${c.id}`, {
    usado_em: agora, sessao_hash: await hmac('sessao:' + sessao), sessao_expira_em: daqui(SESSAO_MIN),
  });
  await evento({ codigo_id: c.id, evento: 'codigo_ok', ip_hash: ipHash });
  const laudos = await rest(
    `laudos?cpf_hash=eq.${cpfHash}&nascimento=eq.${nasc}&data_exame=eq.${dexa}` +
    `&status=eq.disponivel&select=id,exame,parceiro,data_exame,liberado_em&order=liberado_em.desc`);
  return { status: 200, corpo: { ok: true, sessao, validade_min: SESSAO_MIN, laudos } };
}

async function baixar(b: any, ipHash: string): Promise<Response | { status: number; corpo: unknown }> {
  const sessao = String(b.sessao ?? ''), id = String(b.id ?? '');
  if (!/^[0-9a-f]{64}$/.test(sessao) || !/^[0-9a-f-]{36}$/.test(id)) return { status: 400, corpo: { erro: 'dados' } };
  const s = await rest(
    `laudos_codigos?sessao_hash=eq.${await hmac('sessao:' + sessao)}` +
    `&sessao_expira_em=gt.${new Date().toISOString()}&select=id,cpf_hash,nascimento,data_exame&limit=1`);
  if (!s.length) return { status: 401, corpo: { erro: 'sessao' } };
  const l = await rest(
    `laudos?id=eq.${id}&cpf_hash=eq.${s[0].cpf_hash}&nascimento=eq.${s[0].nascimento}` +
    `&data_exame=eq.${s[0].data_exame}&status=eq.disponivel&select=id,arquivo,exame&limit=1`);
  if (!l.length || !l[0].arquivo) return { status: 404, corpo: { erro: 'laudo' } };
  const r = await fetch(`${URL_SB}/storage/v1/object/${BUCKET}/${l[0].arquivo}`, { headers: H });
  if (!r.ok) return { status: 404, corpo: { erro: 'arquivo' } };
  await evento({ laudo_id: id, codigo_id: s[0].id, evento: 'baixou', ip_hash: ipHash });
  return new Response(r.body, {
    status: 200,
    headers: {
      'content-type': 'application/pdf',
      'content-disposition': `attachment; filename="laudo-total-quality-${s[0].data_exame}.pdf"`,
      'cache-control': 'no-store',
    },
  });
}

// ---------- recepção ----------
async function recEnviar(form: FormData) {
  const cpf = soDigitos(form.get('cpf')), nasc = dataIso(form.get('nascimento'));
  const dexa = dataIso(form.get('data_exame')), tel = telefoneBr(form.get('telefone'));
  const exame = String(form.get('exame') ?? '').trim().slice(0, 120);
  const parceiro = String(form.get('parceiro') ?? '');
  const paciente = String(form.get('paciente') ?? '').trim().slice(0, 120) || null;
  const arq = form.get('arquivo');
  const erros: string[] = [];
  if (!cpfValido(cpf)) erros.push('cpf');
  if (!nasc) erros.push('nascimento');
  if (!dexa) erros.push('data_exame');
  if (!tel) erros.push('telefone');
  if (!exame) erros.push('exame');
  if (!PARCEIROS.includes(parceiro)) erros.push('parceiro');
  if (!(arq instanceof File)) erros.push('arquivo');
  if (erros.length) return { status: 400, corpo: { erro: 'dados', campos: erros } };
  const file = arq as File;
  if (file.size > MAX_PDF) return { status: 413, corpo: { erro: 'tamanho' } };
  const bytes = new Uint8Array(await file.arrayBuffer());
  // %PDF no começo: não aceita outro tipo de arquivo renomeado
  if (!(bytes[0] === 0x25 && bytes[1] === 0x50 && bytes[2] === 0x44 && bytes[3] === 0x46))
    return { status: 415, corpo: { erro: 'pdf' } };

  const id = crypto.randomUUID();
  const caminho = `${dexa.slice(0, 7)}/${id}.pdf`;   // sem CPF nem nome no caminho
  const up = await fetch(`${URL_SB}/storage/v1/object/${BUCKET}/${caminho}`, {
    method: 'POST', headers: { ...H, 'content-type': 'application/pdf', 'x-upsert': 'false' }, body: bytes,
  });
  if (!up.ok) return { status: 502, corpo: { erro: 'storage', detalhe: up.status } };
  const agora = new Date().toISOString();
  await inserir('laudos', {
    id, cpf_hash: await hmac('cpf:' + cpf), cpf_mascara: mascaraCpf(cpf), paciente,
    nascimento: nasc, data_exame: dexa, exame, parceiro, telefone: tel,
    arquivo: caminho, tamanho: bytes.length, status: 'disponivel', liberado_em: agora,
  });
  await evento({ laudo_id: id, evento: 'enviado' });
  return { status: 200, corpo: { ok: true, id } };
}

async function recListar() {
  const rows = await rest(
    'laudos?select=id,cpf_mascara,paciente,data_exame,exame,parceiro,status,enviado_em,telefone' +
    '&order=enviado_em.desc&limit=200');
  const ids = rows.map((r: any) => r.id);
  const baixados = ids.length
    ? await rest(`laudos_eventos?evento=eq.baixou&laudo_id=in.(${ids.join(',')})&select=laudo_id`)
    : [];
  const conta: Record<string, number> = {};
  for (const e of baixados) conta[e.laudo_id] = (conta[e.laudo_id] ?? 0) + 1;
  return {
    status: 200,
    corpo: {
      laudos: rows.map((r: any) => ({
        ...r, telefone: r.telefone ? `(${r.telefone.slice(2, 4)}) ****-${r.telefone.slice(-4)}` : '',
        downloads: conta[r.id] ?? 0,
      })),
    },
  };
}

async function recRemover(b: any) {
  const id = String(b.id ?? '');
  if (!/^[0-9a-f-]{36}$/.test(id)) return { status: 400, corpo: { erro: 'dados' } };
  const l = await rest(`laudos?id=eq.${id}&select=arquivo,status&limit=1`);
  if (!l.length) return { status: 404, corpo: { erro: 'laudo' } };
  if (l[0].arquivo)
    await fetch(`${URL_SB}/storage/v1/object/${BUCKET}/${l[0].arquivo}`, { method: 'DELETE', headers: H });
  await atualizar('laudos', `id=eq.${id}`, { status: 'removido', removido_em: new Date().toISOString() });
  await evento({ laudo_id: id, evento: 'removido' });
  return { status: 200, corpo: { ok: true } };
}

// ---------- roteamento ----------
Deno.serve(async (req) => {
  const origem = req.headers.get('origin');
  const C = cors(origem);
  const json = (corpo: unknown, status = 200) =>
    new Response(JSON.stringify(corpo), {
      status, headers: { ...C, 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
    });
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: C });
  if (req.method !== 'POST') return json({ erro: 'metodo' }, 405);
  if (!origem || !ORIGEM_OK.has(origem)) return json({ erro: 'origem' }, 403);

  try {
    const ip = ipDe(req);
    const ipHash = ip ? await hmac('ip:' + ip) : '';
    const tipo = req.headers.get('content-type') ?? '';
    const multipart = tipo.startsWith('multipart/form-data');
    const form = multipart ? await req.formData() : null;
    const b = multipart ? {} : await req.json().catch(() => ({}));
    const acao = String(multipart ? form!.get('acao') ?? '' : (b as any).acao ?? '');

    if (acao.startsWith('rec_')) {
      const registro = await config('laudos_recepcao_senha');
      if (!registro || !(await confereSenha(req.headers.get('x-senha') ?? '', registro)))
        return json({ erro: 'senha' }, 401);
      const r = acao === 'rec_enviar' && form ? await recEnviar(form)
              : acao === 'rec_listar' ? await recListar()
              : acao === 'rec_remover' ? await recRemover(b)
              : { status: 400, corpo: { erro: 'acao' } };
      return json(r.corpo, r.status);
    }

    if (acao === 'baixar') {
      const r = await baixar(b, ipHash);
      if (r instanceof Response) {
        for (const [k, v] of Object.entries(C)) r.headers.set(k, v);
        return r;
      }
      return json(r.corpo, r.status);
    }
    const r = acao === 'solicitar' ? await solicitar(b, ipHash)
            : acao === 'verificar' ? await verificar(b, ipHash)
            : { status: 400, corpo: { erro: 'acao' } };
    return json(r.corpo, r.status);
  } catch (e) {
    console.error('laudos:', (e as Error).message);   // sem dado de paciente na mensagem
    return json({ erro: 'interno' }, 500);
  }
});
