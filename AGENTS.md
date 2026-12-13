# AGENTS.md: regras para agentes de código (Codex, Claude e outros)

Este repositório é o site da Total Quality Medicina Diagnóstica (Caraguatatuba/SP). Dois agentes trabalham
nele: o **Claude** (Claude Code) e o **GPT Codex**. Os dois seguem as mesmas regras e o mesmo hub de SEO.

## Leia antes de agir

1. `CLAUDE.md`: as regras permanentes deste repositório (rastreamento, GTM, CFM, blog). **Valem para qualquer
   agente, não só para o Claude.**
2. `SEO_STANDARDS.md`: as regras técnicas de SEO. Os testes em `server/*.test.ts` são o contrato.
3. `docs/seo/README.md`: o **hub de SEO compartilhado**, com as fontes da verdade, quem faz o quê, o protocolo
   de passagem de bastão entre Claude e Codex e o registro de entregas.
4. `docs/seo/time-de-dados.md`: o time de dados e IA que estrutura a análise de Google Ads, Meta Ads e SEO.

A base de decisões do Alex (o que a clínica oferece e o que não oferece, convênios, identificação, telefone)
vive no repositório `alexwaltersdorf/SEO---Total-Quality`, no arquivo `CLAUDE.md`, seção "Decisões do Alex —
não reabrir". Em caso de conflito, a decisão do Alex vale sobre qualquer documento.

## Regras que nenhum agente quebra

- **Nunca mesclar na `main` sem a autorização explícita do Alex.** Todo trabalho vai em branch própria e PR em
  rascunho (`codex/...` para o Codex, `claude/...`, `seo/...`, `fix/...` ou `docs/...` para o Claude).
- **Nunca afrouxar um teste para passar.** Se um guard-rail falha, corrige-se o código.
- **Publicidade médica (CFM 2.336/2023):**
  - sem superlativo, promessa de resultado, "garantia", preço com apelo ou depoimento;
  - identificação "Registro 970616 · Responsável Técnico: Alex Waltersdorf - 267.339", **sem a sigla CRM**.
- **Não anunciar serviço não prestado:** ressonância, ecocardiograma, teste ergométrico, endoscopia,
  colonoscopia e mamografia. Pediatria está sem médico desde 06/12/2026.
- **Convênios:** só Cartão de Todos, Solumedi e Leader.
- **Contato:**
  - WhatsApp (12) 99774-3535, sempre pelo link `api.whatsapp.com/send?phone=5512997743535`, nunca `wa.me`;
  - telefone fixo (12) 3887-3535 só para ligações;
  - endereço: Rua Padre Anchieta, 1010 – Centro.
- **Coleta laboratorial sem agendamento**, por ordem de chegada, ou com hora marcada pelo WhatsApp. Resultado:
  "em curto prazo". A única exceção é o toxicológico, com resultado em 5 dias úteis.
- **LGPD:**
  - nunca dado de paciente, telefone ou tipo de exame em URL, log, commit ou parâmetro de evento;
  - dado de lead se lê só agregado.
- **Rastreamento:**
  - o GTM-WLR7JD57 é o único distribuidor de tags;
  - evento novo entra em `client/src/lib/tracking.ts` e também no regex do GTM.

## Como Claude e Codex dividem o trabalho

O registro vivo fica em `docs/seo/README.md`, na seção "Protocolo". Em resumo:
- cada agente abre a sua branch e o seu PR;
- antes de mexer num arquivo, olha os PRs abertos do outro, para não haver dois PRs no mesmo arquivo;
- ao terminar, anota a entrega no registro do hub, com data, PR, o que mudou e como medir;
- documentos de análise gerados pelo Codex ficam em `docs/seo/codex/`, e os do Claude em `docs/seo/claude/`.

## Comandos

- `pnpm install --frozen-lockfile`
- `pnpm vitest run` (rodar antes de todo PR)
- `pnpm build`
