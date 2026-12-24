/*
 * Central de laudos — chamadas da página /resultados à Edge Function 'laudos'
 * (Supabase da VPS). Arquitetura e implantação: automacao/laudos/README.md.
 *
 * LGPD (dado sensível de saúde): CPF, datas e código vão SEMPRE no corpo do
 * POST — nunca em URL, query string, hash, dataLayer ou armazenamento do
 * navegador. A sessão devolvida fica só na memória da página.
 */
export const LAUDOS_API = "https://supabase.srv1554023.hstgr.cloud/functions/v1/laudos";

export function soDigitos(s: string): string {
  return s.replace(/\D/g, "");
}

/** CPF com os dois dígitos verificadores conferidos. */
export function cpfValido(valor: string): boolean {
  const cpf = soDigitos(valor);
  if (!/^\d{11}$/.test(cpf) || /^(\d)\1{10}$/.test(cpf)) return false;
  const dv = (n: number) => {
    let s = 0;
    for (let i = 0; i < n; i++) s += Number(cpf[i]) * (n + 1 - i);
    const r = (s * 10) % 11;
    return r === 10 ? 0 : r;
  };
  return dv(9) === Number(cpf[9]) && dv(10) === Number(cpf[10]);
}

/** Máscara 000.000.000-00 enquanto a pessoa digita. */
export function formatarCpf(valor: string): string {
  const d = soDigitos(valor).slice(0, 11);
  return d
    .replace(/^(\d{3})(\d)/, "$1.$2")
    .replace(/^(\d{3})\.(\d{3})(\d)/, "$1.$2.$3")
    .replace(/\.(\d{3})(\d{1,2})$/, ".$1-$2");
}

export type LaudoResumo = {
  id: string;
  exame: string;
  parceiro: string;
  data_exame: string;
  liberado_em: string | null;
};

export const NOME_PARCEIRO: Record<string, string> = {
  alvaro: "Laboratório",
  evacenter: "Radiologia",
  quore: "Holter",
  neomed: "Exames cardiológicos e respiratórios",
  sodre: "Toxicológico",
  total_quality: "Total Quality",
  outro: "Exame",
};

type Resposta<T> = { ok: true; dados: T } | { ok: false; status: number; erro: string; restam?: number };

async function postar<T>(corpo: Record<string, string>): Promise<Resposta<T>> {
  try {
    const r = await fetch(LAUDOS_API, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(corpo),
      credentials: "omit",
      cache: "no-store",
    });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) return { ok: false, status: r.status, erro: String(j.erro ?? "erro"), restam: j.restam };
    return { ok: true, dados: j as T };
  } catch {
    return { ok: false, status: 0, erro: "rede" };
  }
}

export type DadosPaciente = { cpf: string; nascimento: string; data_exame: string };

export const solicitarCodigo = (d: DadosPaciente) =>
  postar<{ mensagem: string }>({ acao: "solicitar", cpf: soDigitos(d.cpf), nascimento: d.nascimento, data_exame: d.data_exame });

export const verificarCodigo = (d: DadosPaciente, codigo: string) =>
  postar<{ sessao: string; validade_min: number; laudos: LaudoResumo[] }>({
    acao: "verificar",
    cpf: soDigitos(d.cpf),
    nascimento: d.nascimento,
    data_exame: d.data_exame,
    codigo: soDigitos(codigo),
  });

/** Baixa o PDF e entrega ao navegador como arquivo, sem URL pública. */
export async function baixarLaudo(sessao: string, id: string): Promise<"ok" | "sessao" | "erro"> {
  try {
    const r = await fetch(LAUDOS_API, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ acao: "baixar", sessao, id }),
      credentials: "omit",
      cache: "no-store",
    });
    if (r.status === 401) return "sessao";
    if (!r.ok) return "erro";
    const blob = await r.blob();
    const nome = /filename="([^"]+)"/.exec(r.headers.get("content-disposition") ?? "")?.[1] ?? "laudo.pdf";
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = nome;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
    return "ok";
  } catch {
    return "erro";
  }
}
