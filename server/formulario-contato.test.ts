import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";

/*
 * Formulario que antecede o WhatsApp e a ligacao (ContatoLeadContext.tsx).
 * Decisao do Alex em 22/12/2026: e-mail opcional, telefone obrigatorio, e o
 * preenchimento automatico do navegador (Chrome, Edge, Firefox) funcionando.
 */
const contexto = fs.readFileSync(
  path.resolve(import.meta.dirname, "..", "client/src/contexts/ContatoLeadContext.tsx"),
  "utf-8",
);

describe("GUARD-RAIL: formulario de contato (22/12/2026)", () => {
  it("telefone obrigatorio e e-mail opcional", () => {
    const campos = contexto.match(/CAMPOS_OBRIGATORIOS\s*=\s*\[([^\]]*)\]/)?.[1];
    expect(campos, "CAMPOS_OBRIGATORIOS nao encontrado").toBeDefined();
    // A planilha de agendamentos casa GCLID + telefone: sem telefone, o
    // agendamento nao volta ao Google Ads.
    expect(campos).toContain('"telefone"');
    expect(campos).not.toContain('"email"');
  });

  it("campos com autocomplete padrao do navegador", () => {
    expect(contexto).toContain('autoComplete="name"');
    expect(contexto).toContain('autoComplete="tel"');
    expect(contexto).toContain('autoComplete="email"');
    expect(contexto).toMatch(/<form[^>]*autoComplete="on"/);
  });

  it("telefone vindo do autopreenchimento em +55 ou com zero e normalizado", () => {
    expect(contexto).toMatch(/function digitosNacionais/);
    expect(contexto).toMatch(/mascaraTelefone[\s\S]{0,120}digitosNacionais/);
    expect(contexto).toMatch(/telefoneValido[\s\S]{0,120}digitosNacionais/);
  });
});
