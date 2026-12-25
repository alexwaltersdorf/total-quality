# ANA-12 — Ana atendendo pelo Chatwoot (v2) · MODO SOMBRA

**25/12/2026** · Workflow n8n `9Ul63ZGd5IYsQ0I0` (publicado em modo sombra) · Plano: `ANA-01-analise-e-plano-chatwoot.md`.

## O que é

A versão simplificada do ANA-01, pensada para o Chatwoot e para a API oficial da Meta (0800).
**Em modo sombra a Ana lê a mensagem, decide e registra o que responderia — e não envia nada
ao paciente.** Nenhuma tabela existente é alterada: só `ana_v2_decisoes` e `ana_v2_midia_texto`
(migração `ANA-12-v2-sombra.sql`, com RLS ligado).

De 55 para **31 nós** (30 + o webhook), sem perder regra de negócio:

```
Webhook Chatwoot v2 (?k=token)
 └ Normalizar evento           só mensagem do paciente, WhatsApp, não privada; ignora vazia (bug 4.19.1)
    └ Verificar se pode responder    opt-out · equipe respondeu < 2 h · escalada/pausada
       ├ não → Registrar bloqueio (sombra)
       └ sim → Tem anexo?
            ├ não ─────────────────────────────┐
            └ sim → Baixar anexo               │
                 ├ imagem/PDF → Preparar leitura → Ler pedido → Texto da leitura ┐
                 └ áudio → Preparar áudio → Transcrever (Whisper) → Texto do áudio ┤
                                         Registrar texto da mídia ◄──────────────┘
                                                  │                                │
                              Aguardar 15 s ◄─────┴────────────────────────────────┘
                                 └ Última mensagem? → É a última? → Mídia pendente? (volta a aguardar)
                                       └ Carregar contexto (1 consulta: prompt + base + lead + 24 msgs)
                                          └ Montar Payload → Chamar Ana → [ferramenta de preço/agenda/base → 2ª rodada]
                                             └ Extrair Resposta (orçamento por código, opt-out, pedido de humano, anti-repetição)
                                                └ Registrar decisão (sombra)
```

Ficaram de fora, por serem do Evolution: webhook/filtro Evolution, detecção de humano por
`fromMe`, `Salvar Mensagem`/dedupe/`Upsert Lead` (o espelho ANA-10 já faz), 3 downloads em base64,
envio e notificação pelo Evolution, trava de envio (volta quando o envio for ligado).

## Regras de negócio preservadas (código copiado do ANA-01)

Prompt V2/V3, ferramentas `consultar_precos` / `consultar_agendas` / `consultar_base`, **orçamento
montado por código a partir de `ana_precos`** (a IA nunca escreve preço), link de agenda só se estiver
na base aprovada, opt-out, pedido de atendente humano, filtro contra repetição, `###DADOS###` validado.

## Diferenças de comportamento (decididas na simplificação)

| Antes (ANA-01) | Agora (ANA-12) |
|---|---|
| Religava o bot sozinho em 2 situações (falha da IA; orçamento pendente que passou a ter preço) com um SQL de 4,6 KB repetido 3× | Religa só no caso "falha da IA, equipe não respondeu depois". O caso "orçamento pendente" fica para a equipe (mais conservador). |
| "Aguardar 15s" gravado sem unidade no export (`{"amount":15}`; o padrão do n8n é **horas**) | `15 segundos`, unidade explícita. **Conferir no ANA-01 vivo.** |
| Qualquer mensagem "minha" no Evolution pausava a Ana | Equipe respondeu há < 2 h pausa; depois disso a Ana volta (ajustável no SQL do gate) |
| Atualizava `ana_leads` ao responder | **Não atualiza** em sombra: o que ela atualizaria fica em `ana_v2_decisoes.dados` |

## Como ligar a sombra (você, no Chatwoot)

1. Chatwoot → Configurações → Integrações → Webhooks → **Adicionar** (mantenha o do ANA-10).
2. URL: `https://n8n-edqm.srv1554023.hstgr.cloud/webhook/chatwoot-ana-v2?k=<token>`; evento só **Message created**.
   O token está no nó `Normalizar evento` (não vai para o repositório).
3. Converse pelo 0800 com um número seu; confira em `ana_v2_decisoes` o que a Ana responderia.

## Revisão (consulta)

```sql
SELECT criado_em, phone, conv_status, pode_responder, motivo, escalar, orcamento, left(resposta, 200) AS resposta
FROM ana_v2_decisoes ORDER BY id DESC LIMIT 50;
```

## O que falta para responder de verdade

1. Credencial Header Auth do Chatwoot (`api_access_token`) criada por você no n8n + ID da conta e da caixa.
2. Nós de envio: `POST /api/v1/accounts/{conta}/conversations/{conversa}/messages` (`message_type: outgoing`),
   precedidos de uma reserva idempotente por `input_id` e de checagem de janela de 24 h.
3. Escalada: conversa → `open`, etiqueta `ana-escalou`, nota privada com o resumo (substitui o aviso por WhatsApp).
4. `Atualizar Lead` (o mesmo SQL do ANA-01) depois do envio confirmado.
5. Teste com seu número em modo sombra por alguns dias; só então ligar o envio.
6. Verificar se o Chatwoot repassa `ctwa_clid`/`referral` (o nó grava em `origem_anuncio`); sem isso a
   API de Conversões perde a origem dos anúncios do 0800.

## Pontos de atenção

- O texto "já vai aparecer pra você nesta conversa" que a IA escreve antes do orçamento é
  herdado do prompt; vale instruir "uma frase de próximo passo, sem mencionar o orçamento".
- `$env.OPENAI_API_KEY` (como no ANA-01) funcionou no teste; se o n8n passar a bloquear variáveis,
  trocar pela credencial OpenAI do n8n.
- O fluxo ainda aceita só `message_created`; mensagens vazias do bug 4.19.1 são descartadas e a
  completa chega como `message_created` seguinte (confirmar no teste real).
