#!/usr/bin/env node
// Coleta semanal do Search Console para a rotina de conteúdo orgânico.
//
// Lê a API do Search Console com uma conta de serviço (somente leitura) e grava:
//   <saida>/gsc-AAAA-MM-DD.json  — dados brutos: páginas, consultas e página×consulta
//   <saida>/ultimo.md            — resumo legível que a rotina semanal lê primeiro
//
// Variáveis de ambiente:
//   GSC_SERVICE_ACCOUNT_JSON  conteúdo do JSON da conta de serviço (obrigatória)
//   GSC_SITE_URL              propriedade, ex. "sc-domain:totalquality.med.br"
//                             (padrão) ou "https://totalquality.med.br/"
//
// Uso: node scripts/gsc-semanal.mjs --saida docs/seo-dados
//
// Sem dependências: assina o JWT com node:crypto e usa fetch nativo (Node 22),
// para o workflow não precisar instalar o projeto inteiro.

import { createSign } from "node:crypto";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const args = process.argv.slice(2);
const saida = args.includes("--saida") ? args[args.indexOf("--saida") + 1] : "docs/seo-dados";
const site = process.env.GSC_SITE_URL || "sc-domain:totalquality.med.br";
const bruto = process.env.GSC_SERVICE_ACCOUNT_JSON;

if (!bruto) {
  console.error("GSC_SERVICE_ACCOUNT_JSON não definido. Configure o segredo no GitHub.");
  process.exit(2);
}

const conta = JSON.parse(bruto);

function b64url(buf) {
  return Buffer.from(buf).toString("base64").replace(/=+$/, "").replace(/\+/g, "-").replace(/\//g, "_");
}

async function token() {
  const agora = Math.floor(Date.now() / 1000);
  const cabecalho = b64url(JSON.stringify({ alg: "RS256", typ: "JWT" }));
  const corpo = b64url(
    JSON.stringify({
      iss: conta.client_email,
      scope: "https://www.googleapis.com/auth/webmasters.readonly",
      aud: "https://oauth2.googleapis.com/token",
      iat: agora,
      exp: agora + 3600,
    }),
  );
  const assinador = createSign("RSA-SHA256");
  assinador.update(`${cabecalho}.${corpo}`);
  const assinatura = b64url(assinador.sign(conta.private_key));
  const resp = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer",
      assertion: `${cabecalho}.${corpo}.${assinatura}`,
    }),
  });
  if (!resp.ok) throw new Error(`token: ${resp.status} ${await resp.text()}`);
  return (await resp.json()).access_token;
}

const iso = (d) => d.toISOString().slice(0, 10);
function janela(diasAtras, dias) {
  // O Search Console tem ~3 dias de atraso; a janela termina em hoje-3.
  const fim = new Date();
  fim.setUTCDate(fim.getUTCDate() - 3 - diasAtras);
  const ini = new Date(fim);
  ini.setUTCDate(ini.getUTCDate() - (dias - 1));
  return { startDate: iso(ini), endDate: iso(fim) };
}

async function consulta(acesso, periodo, dimensions, rowLimit = 1000) {
  const url = `https://searchconsole.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/searchAnalytics/query`;
  const resp = await fetch(url, {
    method: "POST",
    headers: { authorization: `Bearer ${acesso}`, "content-type": "application/json" },
    body: JSON.stringify({ ...periodo, dimensions, type: "web", rowLimit, dataState: "final" }),
  });
  if (!resp.ok) throw new Error(`${dimensions.join("+")}: ${resp.status} ${await resp.text()}`);
  const json = await resp.json();
  return (json.rows || []).map((r) => ({
    keys: r.keys,
    clicks: r.clicks,
    impressions: r.impressions,
    ctr: r.ctr,
    position: r.position,
  }));
}

// Os links de seção (#ancora) que o Google mostra como "pular para" contam
// impressão separada; para decidir conteúdo, somamos tudo na URL-base.
function agregaPorUrlBase(linhas) {
  const mapa = new Map();
  for (const l of linhas) {
    const base = l.keys[0].split("#")[0].replace("://www.", "://");
    const a = mapa.get(base) || { url: base, clicks: 0, impressions: 0, posPeso: 0, secoes: 0 };
    a.clicks += l.clicks;
    a.impressions += l.impressions;
    a.posPeso += l.position * l.impressions;
    if (l.keys[0].includes("#")) a.secoes += 1;
    mapa.set(base, a);
  }
  return [...mapa.values()].map((a) => ({
    url: a.url,
    clicks: a.clicks,
    impressions: a.impressions,
    ctr: a.impressions ? a.clicks / a.impressions : 0,
    position: a.impressions ? a.posPeso / a.impressions : 0,
    secoes: a.secoes,
  }));
}

const pct = (x) => `${(x * 100).toFixed(1).replace(".", ",")}%`;
const pos = (x) => x.toFixed(1).replace(".", ",");
const num = (x) => Math.round(x).toLocaleString("pt-BR");
const curta = (u) => u.replace(/^https?:\/\/(www\.)?totalquality\.med\.br/, "").replace("https://blog.totalquality.med.br", "blog.") || "/";

function tabela(linhas, colunas) {
  const cab = `| ${colunas.map((c) => c[0]).join(" | ")} |\n|${colunas.map(() => "---").join("|")}|`;
  return [cab, ...linhas.map((l) => `| ${colunas.map((c) => c[1](l)).join(" | ")} |`)].join("\n");
}

async function main() {
  const acesso = await token();
  const atual = janela(0, 28);
  const anterior = janela(28, 28);

  const [paginas, paginasAnt, consultas, consultasAnt, paginaConsulta] = await Promise.all([
    consulta(acesso, atual, ["page"]),
    consulta(acesso, anterior, ["page"]),
    consulta(acesso, atual, ["query"], 2000),
    consulta(acesso, anterior, ["query"], 2000),
    consulta(acesso, atual, ["page", "query"], 5000),
  ]);

  const pag = agregaPorUrlBase(paginas);
  const pagAnt = new Map(agregaPorUrlBase(paginasAnt).map((p) => [p.url, p]));
  for (const p of pag) {
    const a = pagAnt.get(p.url);
    p.clicksAnt = a ? a.clicks : 0;
    p.impressionsAnt = a ? a.impressions : 0;
  }
  const qAnt = new Map(consultasAnt.map((q) => [q.keys[0], q]));

  // Duas URLs do site recebendo impressão para a mesma consulta = canibalização.
  const porConsulta = new Map();
  for (const l of paginaConsulta) {
    const url = l.keys[0].split("#")[0].replace("://www.", "://");
    const q = l.keys[1];
    const lista = porConsulta.get(q) || new Map();
    const a = lista.get(url) || { url, impressions: 0, clicks: 0 };
    a.impressions += l.impressions;
    a.clicks += l.clicks;
    lista.set(url, a);
    porConsulta.set(q, lista);
  }
  const canibal = [...porConsulta.entries()]
    .map(([q, m]) => ({ q, urls: [...m.values()].sort((a, b) => b.impressions - a.impressions) }))
    .filter((c) => c.urls.length > 1 && c.urls[1].impressions >= 50)
    .sort((a, b) => b.urls[0].impressions + b.urls[1].impressions - (a.urls[0].impressions + a.urls[1].impressions))
    .slice(0, 15);

  const topCliques = [...pag].sort((a, b) => b.clicks - a.clicks).slice(0, 20);
  const oportCtr = pag
    .filter((p) => p.impressions >= 500 && p.ctr < 0.005 && p.position <= 12)
    .sort((a, b) => b.impressions - a.impressions)
    .slice(0, 15);
  const distancia = consultas
    .filter((q) => q.position > 7 && q.position <= 20 && q.impressions >= 100)
    .sort((a, b) => b.impressions - a.impressions)
    .slice(0, 25);
  const locais = consultas
    .filter((q) => /caragu|ubatuba|s[ãa]o sebasti|ilhabela|perto de mim|litoral/i.test(q.keys[0]))
    .sort((a, b) => b.impressions - a.impressions)
    .slice(0, 25);
  const subiram = consultas
    .map((q) => ({ ...q, ant: qAnt.get(q.keys[0])?.impressions || 0 }))
    .filter((q) => q.impressions - q.ant >= 200)
    .sort((a, b) => b.impressions - b.ant - (a.impressions - a.ant))
    .slice(0, 15);

  const total = pag.reduce((s, p) => ({ c: s.c + p.clicks, i: s.i + p.impressions }), { c: 0, i: 0 });
  const totalAnt = [...pagAnt.values()].reduce((s, p) => ({ c: s.c + p.clicks, i: s.i + p.impressions }), { c: 0, i: 0 });

  const hoje = iso(new Date());
  mkdirSync(saida, { recursive: true });
  writeFileSync(
    join(saida, `gsc-${hoje}.json`),
    JSON.stringify({ site, atual, anterior, paginas, paginasAnt, consultas, consultasAnt, paginaConsulta }, null, 1),
  );

  const md = `# Search Console — coleta de ${hoje}

Propriedade \`${site}\`, pesquisa na Web. Período atual ${atual.startDate} a ${atual.endDate}
(28 dias), comparado com ${anterior.startDate} a ${anterior.endDate}. Links de seção (#) somados
na URL-base. Dados brutos: \`gsc-${hoje}.json\`.

**Total:** ${num(total.c)} cliques (antes ${num(totalAnt.c)}) · ${num(total.i)} impressões (antes ${num(totalAnt.i)}).

## Páginas com mais cliques

${tabela(topCliques, [
  ["Página", (p) => curta(p.url)],
  ["Cliques", (p) => `${num(p.clicks)} (antes ${num(p.clicksAnt)})`],
  ["Impressões", (p) => num(p.impressions)],
  ["CTR", (p) => pct(p.ctr)],
  ["Posição", (p) => pos(p.position)],
])}

## Oportunidade de CTR (≥ 500 impressões, CTR < 0,5%, posição ≤ 12)

Título e descrição primeiro; conteúdo só se a posição também for ruim.

${tabela(oportCtr, [
  ["Página", (p) => curta(p.url)],
  ["Impressões", (p) => num(p.impressions)],
  ["Cliques", (p) => num(p.clicks)],
  ["CTR", (p) => pct(p.ctr)],
  ["Posição", (p) => pos(p.position)],
])}

## Consultas na "distância de ataque" (posição 7–20, ≥ 100 impressões)

${tabela(distancia, [
  ["Consulta", (q) => q.keys[0]],
  ["Impressões", (q) => num(q.impressions)],
  ["Cliques", (q) => num(q.clicks)],
  ["Posição", (q) => pos(q.position)],
])}

## Consultas locais (Caraguatatuba e região)

${tabela(locais, [
  ["Consulta", (q) => q.keys[0]],
  ["Impressões", (q) => num(q.impressions)],
  ["Cliques", (q) => num(q.clicks)],
  ["CTR", (q) => pct(q.ctr)],
  ["Posição", (q) => pos(q.position)],
])}

## Consultas que mais cresceram em impressões

${tabela(subiram, [
  ["Consulta", (q) => q.keys[0]],
  ["Impressões", (q) => `${num(q.impressions)} (antes ${num(q.ant)})`],
  ["Posição", (q) => pos(q.position)],
])}

## Possível canibalização (mesma consulta, duas URLs do site)

${canibal.length ? canibal.map((c) => `- **${c.q}**: ${c.urls.slice(0, 3).map((u) => `${curta(u.url)} (${num(u.impressions)} imp., ${num(u.clicks)} cl.)`).join(" × ")}`).join("\n") : "Nenhuma relevante."}
`;
  writeFileSync(join(saida, "ultimo.md"), md);
  console.log(`ok: ${pag.length} páginas, ${consultas.length} consultas → ${saida}`);
}

main().catch((e) => {
  console.error(e.message);
  process.exit(1);
});
