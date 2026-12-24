# ANA-01 — análise do fluxo e plano para atender pelo Chatwoot (0800, API oficial da Meta)

**24/12/2026** · Base: export `ANA — 01 Atendimento WhatsApp (Total Quality)` (55 nós, hoje em modo
"só escuta": `Há resposta ao paciente?` fixo em `false`) e o espelho ANA-10 já publicado.

## 1. Diagnóstico: o que o fluxo faz e por que ficou grande

O ANA-01 hoje tem **55 nós**, mas só 4 etapas são regra de negócio da Ana. O resto é
**encanamento para contornar o Evolution** (API não oficial):

| Bloco | Nós | Por que existe | Com o Chatwoot |
|---|---|---|---|
| Entrada Evolution (webhook, `Filtrar Eventos`, extração do clique de anúncio) | 3 | ler o payload do Evolution | **sai**: o ANA-10 já recebe e normaliza o evento do Chatwoot |
| Detecção de humano (`Humano na Conversa?` → `Bloquear enquanto classifica origem` → `Aguardar registro do ID` → `Pausar Ana`) | 4 | no Evolution, mensagem "minha" não diz se foi o bot ou a equipe; era preciso esperar o ID da API e comparar | **sai**: o Chatwoot diz quem enviou (`sender.type`: `agent_bot`, `user`, ou sem remetente = app WhatsApp Business) e o ANA-10 já classifica |
| Salvar mensagem + dedupe (`Salvar Mensagem`, `Inseriu?`, `Duplicada`) | 3 | gravar e barrar webhook repetido | **sai**: o ANA-10 grava de forma idempotente (`cw-<conta>-<id>`) |
| Mídia: 3 downloads (imagem, áudio, PDF) + 2 "Preparar" + 2 "Ler Pedido" + 3 "Normalizar" + `Tipo de Mensagem` + `Áudio disponível?` | 13 | baixar base64 pelo Evolution e tratar cada tipo separado | **vira 4–5**: o Chatwoot entrega a URL do anexo; imagem e PDF usam a mesma chamada de visão (só muda `input_image`/`input_file`) |
| Trava de envio (`Reservar envio com trava` → `Envio autorizado?` → `Enviar Mensagem` → `Registrar resultado` → `API aceitou?`) | 5 | evitar resposta dupla no Evolution | **fica reduzida a 2**: reserva idempotente por `input_id` + envio. `API aceitou?` já é código morto (as duas saídas vão para o mesmo nó) |
| `Notificar Supervisor` (desligado) | 1 | avisar escalada por WhatsApp pelo Evolution | **sai**: escalada vira conversa aberta + etiqueta + nota privada no Chatwoot |

Outros achados no export:
- `Bot Ativo?` é `={{ true }}` e `Há resposta ao paciente?` é `={{ false }}`: sobras do modo "só escuta".
- O SQL de religar o bot em `Upsert Lead` está **repetido três vezes** (~4,6 KB). Deve virar uma função no banco.
- `Montar Payload` (10 KB) carrega o prompt "V2/V3" **dentro do código**, e há outro prompt em `ana_config.system_prompt`. Mover tudo para o banco: um lugar só para editar.
- Modelo (`gpt-5.6-luna`) escrito em 3 nós; chave via `$env.OPENAI_API_KEY` apesar de haver credencial no n8n.
- `Extrair Resposta` calcula `followup_due`, mas `Atualizar Lead` o ignora (follow-up é do ANA-02/ANA-11). Remover o cálculo.
- O que está **bom e deve ser mantido**: orçamento montado por código a partir de `ana_precos` (a IA não escreve preço), agrupamento de mensagens (15 s), trava de opt-out/escalada, histórico de 24 mensagens, filtro contra repetição, ferramentas `consultar_precos`/`consultar_agendas`/`consultar_base`.

**Resultado esperado: de 55 para cerca de 24 nós**, sem perder nenhuma regra de negócio.

## 2. Desenho novo

```
Chatwoot (webhook) → ANA-10 (grava, já publicado)
                       └─ mensagem NOVA do paciente → ANA-01 v2 (sub-fluxo)
ANA-01 v2:
  1  Pode responder?        SQL único: bot_ativo, opt_out, escalado, janela de 24h, conversa não é grupo
  2  Anexo?                 imagem/PDF → visão (1 chamada) · áudio → Whisper · texto → segue
  3  Salvar texto extraído  UPDATE ana_mensagens.conteudo
  4  Aguardar 15 s / É a última? (agrupa rajada; só uma execução responde)
  5  Contexto               SQL único: prompt + base aprovada + histórico + lead
  6  Montar → Chamar Ana → (ferramenta de preço/agenda/base → 2ª rodada)
  7  Extrair Resposta       orçamento por código, opt-out, pedido de humano, anti-repetição
  8  Atualizar lead
  9  Reservar envio (idempotente) → Enviar pelo Chatwoot (POST /conversations/{id}/messages)
 10  Se escalou: conversa → "aberta", etiqueta "ana-escalou", nota privada com o resumo
```

Quem assume a conversa passa a ser decidido pelo **status da conversa no Chatwoot**
(bot responde quando `pending`; humano assumiu quando `open` ou quando há mensagem do app
WhatsApp Business). Não é preciso mais adivinhar autoria de mensagem.

## 3. Regras da Meta que o fluxo passa a cumprir

1. **Resposta só dentro da janela de 24 h.** A Ana só responde a mensagem recebida; o passo 1
   confere `última mensagem do paciente < 24 h`. Fora da janela não envia: abre para a equipe.
2. **A Ana não inicia conversa.** Follow-up, lembrete e qualquer contato proativo é só por
   **template aprovado**, com opt-in (ANA-11).
3. **Opt-out respeitado em qualquer forma** ("parar", "não quero mensagens", botão "Parar
   mensagens"): marca `opt_out`, revoga o aceite em `ana_optin` e para de responder.
4. **Ritmo humano:** uma resposta por rajada de mensagens, sem repetir texto, sem rajada de envio.
5. **Identificação CFM 2.336/2023** (`Total Quality Medicina Diagnóstica — Registro 970616 ·
   Responsável Técnico: Alex Waltersdorf - 267.339`, sem a sigla "CRM") na mensagem de boas-vindas
   e no perfil comercial do 0800. Conferir no perfil: é onde a norma pede.

## 4. Riscos conhecidos (verificar antes de publicar)

- **Origem de anúncio (`ctwa_clid`).** O ANA-01 antigo lia o clique de anúncio do payload do
  Evolution. Na API oficial o dado vem no webhook da Meta (`referral`), que chega só ao Chatwoot.
  É preciso testar com uma mensagem real de anúncio para ver se o Chatwoot preserva o campo; se
  não preservar, a API de Conversões (META-02) perde o `ctwa_clid` dos leads do 0800 (a letra A/B/C
  no texto continua funcionando).
- **Chatwoot 4.19.1** tem um bug conhecido: a Meta manda primeiro uma mensagem vazia e a completa
  é descartada como duplicada. Mensagem vazia do paciente não pode disparar resposta.
- **Mídia:** URL de anexo do Chatwoot é assinada e expira; baixar na hora, nunca guardar a URL
  (nem no banco, por LGPD).

## 5. O que preciso para ligar

1. URL do Chatwoot, número da conta e um **token de agente bot** (ou de usuário "Ana") criado
   por você no n8n como credencial Header Auth `api_access_token`. Não cole o token no chat.
2. Confirmar que o bot responde a conversas `pending` (Chatwoot → Configurações → Bots).
3. Um número de teste seu para o **modo sombra**: a v2 roda, grava o que responderia em
   `ana_mensagens.dados`, mas não envia. Só depois de revisar liga o envio.
