# Hub de SEO e dados: Total Quality (Claude + Codex)

Ponto de encontro do trabalho de SEO, Google Ads, Meta Ads e dados da Total Quality. O Claude e o GPT Codex leem
e escrevem aqui. O objetivo, definido pelo Alex em 13/12/2026, é tornar a Total Quality **referência em medicina
diagnóstica no Litoral Norte de SP**, com decisões medidas e um time de dados e IA estruturado
(`time-de-dados.md`).

## Fontes da verdade (uma por assunto)

| Assunto | Onde vive | Dono |
|---|---|---|
| Decisões do Alex: serviços, convênios, identificação, telefone, preços | Repo `SEO---Total-Quality`, `CLAUDE.md` | Alex |
| Regras técnicas de SEO do site | `SEO_STANDARDS.md` + `server/*.test.ts` | Claude e Codex |
| Rastreamento, eventos e IDs | `CLAUDE.md` (deste repo) e `docs/analytics.md` | Claude e Codex |
| Histórico de otimização do Google Ads | Repo de SEO, `ads-otimizacao/historico.csv` | Agente do Ads (sextas) |
| Histórico de SEO local (Maps), com veredito | Repo de SEO, `seo-otimizacao/historico.csv` | Claude |
| Busca orgânica diária (Search Console) | Repo de SEO, `monitoramento/dados/` | Rotina semanal |
| Leads, atendimento e agendamentos | Planilha `Total_Quality_Leads_v2` (só agregado) | Recepção e Alex |
| Análises do Codex | `docs/seo/codex/` | Codex |
| Análises do Claude | `docs/seo/claude/` e o repo de SEO | Claude |

**Painéis:**
- Evolução do SEO local: <https://claude.ai/artifact/6UjwANDJVrTccdJfX51ZAC>
- Monitor de palavras-chave (Search Console): <https://claude.ai/artifact/TtEo7f3USWrbCcM4RGFTPi>

## Protocolo Claude ↔ Codex

1. **Uma tarefa, um dono, uma branch.** Antes de começar, o agente confere os PRs abertos do outro (`codex/*`,
   `claude/*`, `seo/*`, `fix/*`, `docs/*`). Se já houver PR mexendo no mesmo arquivo, comenta no PR e não abre
   outro.
2. **Registrar antes de mudar.** Toda mudança que mexe em ranking, conversão ou anúncio vira uma linha de
   registro antes de ser aplicada, com hipótese, métrica, critério de sucesso e janela. Ela entra no
   `historico.csv` da frente certa: `seo-otimizacao/` para site, perfil e conteúdo, `ads-otimizacao/` para
   anúncios.
3. **Medir igual com igual.** Para comparar duas medições do Maps, usam-se a mesma grade, o mesmo raio e as mesmas
   palavras. Para o Search Console, usam-se janelas de 4 semanas contra 4 semanas, ou de 28 dias contra 28.
4. **Revisão cruzada.** O PR de um agente pode ser revisado pelo outro antes de ir ao Alex. O revisor comenta e
   não faz push na branch alheia.
5. **Nada vai para produção sem o Alex.** O agente prepara, testa e documenta; o Alex mescla.
6. **Entrega registrada.** Ao terminar, o agente acrescenta uma linha na tabela abaixo.

## Pendências de integração

- [ ] **Codex:** copiar para `docs/seo/codex/` os documentos de `C:\Users\iMac\Documents\Codex\2026-10-11\cr\outputs\seo-total-quality`
  (pasta local do Alex, que o Claude não alcança) e abrir PR em rascunho. Depois disso, o Claude os
  incorpora à base de conhecimento.

## Registro de entregas

| Data | Agente | PR / local | O que mudou | Como medir |
|---|---|---|---|---|
| 2026-12-12 | Claude | Repo de SEO `seo-otimizacao/`; perfil do Google | Análise das 50 palavras do Local Falcon; descrição e 9 serviços do perfil reescritos (S001–S006) | Nova rodada da campanha `e4b50c09cfd0715` por volta de 09/01/2027 |
| 2026-12-12 | Claude | PR #124 | FAQ e palavras-chave: ultrassom transvaginal e de abdome total, espirometria com prova broncodilatadora, "raio x" | S005 em `seo-otimizacao/historico.csv` |
| 2026-12-12 | Codex | PR #123 | Captura de atribuição explícita no build | `server/ads-click-config.test.ts` |
| 2026-12-13 | Claude | Este PR | `AGENTS.md`, hub de SEO, time de dados e IA e o system prompt do Codex (`PROMPT-CODEX.md`) | — |
| 2026-12-13 | Codex | PR #126 | Histórico do Codex em `docs/seo/codex/` | — |
| 2026-12-22 | Claude | PR #134 | Formulário: e-mail opcional, autopreenchimento, telefone normalizado | `whatsapp_redirect_requested` ÷ `whatsapp_modal_open` ≥ 75% |
| 2026-12-22 | Claude | PR #136 | Atalho para a página do exame no topo dos 5 artigos mais lidos (TQ-SEM-001/005) | `cta_artigo_atalho_topo` e visitas às páginas de exame vindas do blog |
| 2026-12-22 | Claude | Google Ads | YouTube de exames de sangue pausado (H025) | Gasto 0 sem queda nas conversões de laboratório |
| 2026-12-22 | Alex | GA4 (painel) | Eventos principais: `whatsapp_redirect_requested` e `phone_click` | Ver `claude/2026-12-22-decisoes-conversao.md` |
