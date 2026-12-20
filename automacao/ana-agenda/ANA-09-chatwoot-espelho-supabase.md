# ANA-09 — Espelho Chatwoot → Supabase (0800 na Cloud API da Meta)

**Por quê.** O WhatsApp antigo foi bloqueado de novo. O atendimento passou para o **0800 155 0000**
na API oficial da Meta (coexistência com o WhatsApp Business), ligado ao **Chatwoot**. O
Evolution foi desconectado. Antes, o ANA-01 gravava toda mensagem em `ana_mensagens` a partir
do webhook da Evolution. Sem o Evolution, **nada chega ao Supabase**, e as auditorias, o painel
de jornada, o placar das 08:15 e o relatório de leads ficam cegos.

**O que faz.** O Chatwoot passa a avisar o n8n a cada mensagem. O fluxo ANA-09 normaliza o evento
e grava em `ana_mensagens` (e mantém `ana_leads` em dia) com o **mesmo formato** que o ANA-01 usava.
Nenhuma tabela nem coluna nova.

```
Paciente ⇄ 0800 (WhatsApp) ⇄ Meta Cloud API ⇄ Chatwoot ──webhook──▶ n8n ANA-09 ──▶ Supabase (VPS)
                                   equipe pelo celular (coexistência) ─┘ (eco entra como "humano")
```

## O que foi gerado

| Arquivo | Para quê |
|---|---|
| `ANA-09-chatwoot-espelho-supabase.json` | Workflow n8n (3 nós: webhook → normalizar → gravar). Importa **desativado**. |
| `ANA-09-auditoria-canal-0800.sql` | 6 consultas de saúde e auditoria do canal novo. Só leitura. |
| `Total-Quality-Direct-Send-Piloto-com-auditoria.json` | O piloto de Direct Send com 2 nós a mais: registra no Supabase o que sai direto pela Graph API (o Chatwoot não vê esse envio). |

## Como a mensagem vira linha

| Evento do Chatwoot | `role` | `tipo` | `dados.origem` |
|---|---|---|---|
| paciente escreve | `user` | `texto` / `imagem` / `audio` | `paciente` |
| bot (agent_bot) responde | `assistant` | `texto` | `ana` |
| atendente responde pelo painel do Chatwoot | `assistant` | `humano` | `equipe_chatwoot` |
| equipe responde pelo celular (eco da coexistência, sem remetente) | `assistant` | `humano` | `equipe_app_whatsapp_business` |
| modelo aprovado pela Meta | `assistant` | `texto` | `modelo_aprovado` |

- `message_id` = `cw-<conta>-<id da mensagem no Chatwoot>`. É estável: o `wamid` da Meta só nasce
  depois do envio e ficaria duplicando a linha. O `wamid` vai em `dados.wamid`.
- `message_created` + `message_updated` da mesma mensagem **viram uma linha só**. O `updated`
  completa o conteúdo vazio e acrescenta `dados.status` (`sent/delivered/read/failed`) e
  `dados.erro` quando a Meta recusa.
- Descartados: nota privada, atividade do sistema, canal que não seja WhatsApp, evento sem telefone.
- O telefone é o do **contato da conversa**, nunca o do atendente. Celular brasileiro que chega
  sem o 9 (12 dígitos) ganha o 9, para casar com `ana_leads` e `ana_origem_site`.
- `ana_leads`: mensagem do paciente atualiza `last_patient_msg_at` e zera `followup_step`;
  mensagem da equipe atualiza `human_msg_at`. **Não** mexe em `bot_ativo`, `escalado` nem na
  flag que mantém o follow-up suspenso.
- **LGPD:** anexos viram só um marcador (`[Paciente enviou uma imagem]`); nenhuma URL nem arquivo é copiado.
  Telefone e texto ficam só no banco da Ana, como antes.

## Passo a passo (cerca de 10 minutos)

1. **n8n:** importar `ANA-09-chatwoot-espelho-supabase.json`. Conferir que o nó *Gravar no Supabase*
   usa a credencial **Postgres account 2** (o banco novo da VPS).
2. **Token:** abrir o nó *Normalizar evento* e trocar `TROQUE_PELO_TOKEN` por um segredo seu
   (`openssl rand -hex 24`). Com o valor de fábrica o fluxo descarta tudo, de propósito.
3. **Ativar** o workflow e copiar a *URL de produção* do nó *Webhook Chatwoot*.
4. **Chatwoot:** Configurações → Integrações → Webhooks → Adicionar. URL de produção + `?k=<token>`.
   Marcar só **Message created** e **Message updated**.
5. **Teste:** do seu celular, mande "teste espelho" para o 0800 e responda uma vez pelo Chatwoot.
   No Studio do Supabase, rode a consulta 1 de `ANA-09-auditoria-canal-0800.sql`: devem aparecer
   `paciente` e `equipe_chatwoot`. Depois responda pelo app do WhatsApp Business e confira
   `equipe_app_whatsapp_business` (testa a coexistência).
6. Se não aparecer nada: n8n → Executions. Execução com "sucesso" e nenhuma linha no banco quase
   sempre é o token. Nenhuma execução = o Chatwoot não está chamando a URL.

**Voltar atrás:** desativar o workflow e apagar o webhook no Chatwoot. As linhas gravadas ficam
(`dados->>'canal' = 'meta_cloud_chatwoot'`) e podem ser apagadas por esse filtro.

## O que NÃO foi resolvido (ler antes de confiar)

1. **Não testei com payload real do seu Chatwoot.** A lógica foi testada com 18 payloads de exemplo
   (Node) e o SQL em um Postgres 16 descartável, incluindo evento repetido e conteúdo vazio
   completado depois. Os nomes dos campos seguem a documentação do Chatwoot; o passo 5 é o teste de verdade.
2. **Bug conhecido do Chatwoot 4.19.1** (visto na conversa do Codex): na coexistência, a Meta às
   vezes manda a mensagem vazia e depois a completa, e o Chatwoot descarta a completa como duplicada.
   Nesse caso o texto se perde **no Chatwoot**, e o espelho não tem como recuperar. A consulta 4
   do arquivo SQL lista esses casos. Se aparecerem, o caminho é atualizar o Chatwoot ou reconciliar
   pela API dele.
3. **Áudio, imagem e PDF não são lidos** (o ANA-01 transcrevia e lia pelo Evolution). O espelho grava só o
   marcador. Só importa se a Ana voltar a responder pelo 0800.
4. **A Ana não responde pelo 0800.** O ANA-01 continua ouvindo a Evolution, que saiu. Responder
   pelo 0800 é outra obra (Chatwoot agent bot ou Cloud API), e a Ana segue em modo escuta.
5. **Histórico da Evolution/Cloud antigo** continua em `ana_mensagens` sem `dados.canal`. A
   consulta 2 mostra os dois lado a lado. O histórico da conversa no 0800 **antes** do webhook não é
   importado (o Codex recomendou não importar histórico).
6. **Fluxos que ainda mandam pela Evolution e vão falhar:** ANA-07 (08:15) e ANA-08 (08:20)
   para a gestão, ANA-06 (confirmação da véspera) e as respostas do ANA-01. Eles precisam ser
   religados ao 0800 (Chatwoot ou Graph API; fora da janela de 24 h a Meta exige modelo aprovado).
   Não mexi: o n8n está sem acesso nesta sessão.
7. **Direct Send (piloto):** o `category: "utility"` dentro de um texto livre não é campo da Cloud
   API (a categoria pertence ao *modelo*), e texto livre só vai dentro da janela de 24 h. Para
   avisar o novo número a quem não escreveu nas últimas 24 h é preciso um modelo aprovado.
   Conferir na documentação da Meta antes do teste.
