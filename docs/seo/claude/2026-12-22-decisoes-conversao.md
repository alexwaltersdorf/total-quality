# Decisões de 22/12/2026: conversões, formulário, YouTube e blog

Origem: revisão do "Diagnóstico GA4 Total Quality" de 21/12. O parecer completo está no repo de SEO, em
`time-de-dados/REVISAO-DIAGNOSTICO-GA4-DEZ2026.md`. O Alex aprovou os quatro itens abaixo em 22/12.

**Para o Codex e qualquer agente:** estas definições valem a partir de agora, nos relatórios, nos experimentos e nos painéis.

## Definições únicas de métrica

| Nome | Evento | Uso |
|---|---|---|
| **Contato** | `whatsapp_redirect_requested` + `phone_click` | Conversão principal no GA4. |
| **Interesse** | `whatsapp_click` (sai no clique, antes do formulário) | Sinal de topo de funil. Não é conversão. |
| **Agendamento** | "Exame agendado (WhatsApp)", ação 7882282784, vinda da planilha TQ_Ads_Upload | Resultado. |

Regras para os números:
- Em Google Ads, a conversão do site já é o envio do formulário com `event_id` (GTM v17, desde 29/10).
- Volume de visitas se mede pelo Search Console e pelo Google Ads. O GA4 só vê quem aceita os cookies (cerca de 14% dos cliques orgânicos em nov. e dez.) e serve para comparar taxas.
- Filtrar `utm_campaign=pericia-rastreamento`, que é teste interno.
- O "Exame agendado" está subcontado desde 22/11, porque o vínculo anúncio → WhatsApp (`[TQ-XXXXX]`) parou. A correção é o PR #123.

## O que foi feito

1. **Formulário (PR #134):**
   - e-mail opcional;
   - telefone obrigatório, porque a planilha de agendamentos casa GCLID e telefone;
   - preenchimento automático do navegador;
   - normalização do telefone em +55 ou com zero na frente.
   - **Métrica:** taxa `whatsapp_redirect_requested` ÷ `whatsapp_modal_open`, com meta de pelo menos 75%.
2. **YouTube "YT-LAB-Caragua-40km | Exames de Sangue" pausado em 22/12** (H025 no `ads-otimizacao/historico.csv` do repo de SEO). Desde outubro foram R$ 626 e 2.040 cliques para 1 conversão.
3. **Blog (PR #136):** atalho para a página do exame no topo de siglas, hemograma, EAS, guia de sangue e ECG.
   - Evento: `select_content` / `cta_artigo_atalho_topo`.
   - É a execução dos experimentos **TQ-SEM-001 e TQ-SEM-005** do Codex. Registrar a linha de base e o veredito lá.
4. **Eventos principais do GA4:** marcar `whatsapp_redirect_requested` e `phone_click`, e desmarcar `whatsapp_click`.
   - **É feito no painel do GA4.** O Claude não tem acesso de escrita ao GA4: ele não está no Windsor, e conectar uma 4ª fonte pausa as leituras.
   - O passo a passo está abaixo.

## Passo a passo do GA4 (Administrador → Exibição de dados → Eventos)

1. Na lista de eventos, ativar a estrela "Marcar como evento principal" em `whatsapp_redirect_requested` e em `phone_click`.
   - Se algum ainda não aparecer, criar em "Eventos principais" → "Novo evento principal" com o nome exato.
2. Desativar a estrela em `whatsapp_click`. O evento continua sendo coletado.
3. Em "Exibição de dados" → "Filtros de dados", conferir que o tráfego interno está filtrado. A campanha de teste `pericia-rastreamento` deve ser excluída nos relatórios (comparação ou exploração).
4. Contagem: "Uma vez por sessão" para `whatsapp_redirect_requested`. Assim, quem volta ao formulário não conta duas vezes.

O efeito só aparece nos dados a partir do dia da mudança. Não comparar a série de eventos principais de antes e depois sem esse corte.
