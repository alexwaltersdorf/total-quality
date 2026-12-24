/*
 * Central de laudos (automacao/laudos/README.md) — travas de privacidade.
 * Laudo é dado sensível de saúde (LGPD, art. 11): se um destes testes falhar,
 * corrigir o código, nunca afrouxar o teste.
 */
import { describe, expect, it } from "vitest";
import fs from "node:fs";
import path from "node:path";
import { cpfValido, formatarCpf } from "../client/src/lib/laudos";

const raiz = path.resolve(import.meta.dirname, "..");
const ler = (rel: string) => fs.readFileSync(path.resolve(raiz, rel), "utf-8");
// Só o código: comentário que explica a regra não pode disparar a regra.
const semComentarios = (src: string) =>
  src.replace(/\/\*[\s\S]*?\*\//g, "").replace(/(^|[^:'"])\/\/.*$/gm, "$1");

describe("central de laudos — CPF", () => {
  it("aceita CPF válido e recusa inválido", () => {
    expect(cpfValido("529.982.247-25")).toBe(true);
    expect(cpfValido("52998224725")).toBe(true);
    expect(cpfValido("529.982.247-24")).toBe(false);
    expect(cpfValido("111.111.111-11")).toBe(false);
    expect(cpfValido("123")).toBe(false);
  });
  it("formata enquanto digita", () => {
    expect(formatarCpf("52998224725")).toBe("529.982.247-25");
    expect(formatarCpf("5299")).toBe("529.9");
  });
});

describe("central de laudos — página do paciente", () => {
  const pagina = semComentarios(ler("client/src/pages/Resultados.tsx"));
  const api = semComentarios(ler("client/src/lib/laudos.ts"));

  it("dado do formulário nunca vai para URL, dataLayer ou armazenamento do navegador", () => {
    for (const [nome, src] of [["Resultados.tsx", pagina], ["laudos.ts", api]] as const) {
      expect(src, `${nome}: storage`).not.toMatch(/localStorage|sessionStorage|indexedDB|document\.cookie/);
      expect(src, `${nome}: dataLayer`).not.toMatch(/dataLayer|pushToDataLayer|gtag\(/);
      expect(src, `${nome}: query string`).not.toMatch(/[?&](cpf|nascimento|senha|sessao)=/);
      expect(src, `${nome}: URLSearchParams`).not.toMatch(/URLSearchParams/);
    }
  });

  it("toda chamada à função é POST com o dado no corpo", () => {
    const fetches = api.split("fetch(LAUDOS_API").slice(1).map((s) => s.slice(0, 300));
    expect(fetches.length).toBeGreaterThan(0);
    for (const f of fetches) {
      expect(f).toMatch(/method:\s*"POST"/);
      expect(f).toMatch(/credentials:\s*"omit"/);
    }
  });

  it("piloto fora do Google até a função estar no ar", () => {
    const meta = ler("server/_core/routes-metadata.ts");
    const bloco = meta.slice(meta.indexOf('"/resultados": {'), meta.indexOf('"/exames": {'));
    expect(bloco).toMatch(/noindex:\s*true/);
  });
});

describe("central de laudos — Edge Function", () => {
  const edge = semComentarios(ler("automacao/laudos/edge-laudos.ts"));

  it("CORS só para o site da clínica", () => {
    const origens = edge.match(/ORIGEM_OK = new Set\(\[([^\]]*)\]/)?.[1] ?? "";
    expect(origens.match(/'https:\/\/[^']+'/g)).toEqual([
      "'https://totalquality.med.br'",
      "'https://www.totalquality.med.br'",
    ]);
  });

  it("CPF só entra no banco como HMAC, e o log não leva dado de paciente", () => {
    expect(edge).toMatch(/hmac\('cpf:' \+ cpf\)/);
    expect(edge).not.toMatch(/cpf:\s*cpf[,\s}]/);              // nunca a coluna com o CPF em claro
    expect(edge).not.toMatch(/senha(_net)?:\s*senha[,\s}]/);    // nem a Senha NET
    for (const linha of edge.split("\n").filter((l) => /console\.(log|error|warn)/.test(l)))
      expect(linha, linha).not.toMatch(/cpf|telefone|codigo\b|nascimento|paciente\b/i);
  });

  it("entrar: CPF sem laudo, senha errada e laudo não liberado dão a mesma resposta", () => {
    const entrar = edge.slice(edge.indexOf("async function entrar"), edge.indexOf("async function baixar"));
    expect(entrar.match(/status: 401[^\n]*/g) ?? []).toEqual([
      "status: 401, corpo: { erro: 'dados_nao_conferem' } };",
    ]);
    expect(entrar).toMatch(/hmac\('senha:' \+ senha\)/);   // Senha NET só em HMAC
  });
});

describe("central de laudos — tela da recepção", () => {
  it("mora em /painel/ (fora do robots) com noindex, e a senha não é guardada", () => {
    const html = ler("client/public/painel/laudos-recepcao.html");
    expect(html).toMatch(/<meta name="robots" content="noindex, nofollow, noarchive">/);
    expect(html).not.toMatch(/localStorage|sessionStorage|document\.cookie/);
    expect(ler("client/public/robots.txt")).toMatch(/Disallow: \/painel\//);
  });
});

describe("central de laudos — política de privacidade", () => {
  it("não diz mais que o site não guarda resultado", () => {
    for (const rel of ["client/src/pages/Privacidade.tsx", "server/_core/seo-content.ts"]) {
      expect(ler(rel), rel).not.toMatch(/não coleta nem armazena\s+resultados/);
      expect(ler(rel), rel).toMatch(/180 dias/);
    }
  });
});
