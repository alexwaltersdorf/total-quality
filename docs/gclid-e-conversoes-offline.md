# gclid, conversões offline e o `utm_term` que grudava

> Revisao de engenharia: 10/12/2026. Mudanca preparada localmente, ainda nao publicada.
> Metricas de setembro abaixo sao historicas. Nao usar como leitura atual da conta.

## O problema medido em setembro (historico)

Em 22/09/2026 a conta `920-715-3288` reportou **509 conversões em 30 dias sobre
R$ 4.457,59** — CPA de R$ 8,76. A clínica não teve 509 agendamentos. A campanha
`Visite o Nosso Laboratório` (Smart) sozinha reportou 207,87 conversões em 776
cliques: **26,8% de taxa de conversão**.

As ações de conversão estão contando **cliques em WhatsApp**, não exames
agendados. O lance automático vem otimizando para isso.

O caminho para corrigir já existia no N8N e estava morto:

- **ADS-01** (`ads-whatsapp-click` → `ana_ads_clicks`): ativo desde 14/09 e com
  **zero execuções**, num N8N com 10.009 execuções acumuladas. O webhook estava
  de pé; nada nunca chamou.
- **ADS-02** (conversões → Data Manager API): desativado.

O que faltava era o lado do site. É isso que este documento descreve.

## O código TQ-XXXXX

Quando alguém sai do site para o WhatsApp, o `gclid` fica para trás. A conversa
chega sem nenhuma ligação com a campanha que pagou pelo clique.

O site passa a gerar um código curto, colocá-lo na mensagem pré-preenchida e
mandá-lo junto com o `gclid` para o ADS-01:

```
site → gera TQ-XXXXX
     → sendBeacon(codigo + gclid + ValueTrack) → ADS-01 → ana_ads_clicks
     → wa.me/...?text=<mensagem>%0A%0A[TQ-XXXXX]
paciente → manda a mensagem → Ana → trigger liga o codigo ao telefone
lead vira agendamento → ADS-02 → Data Manager API → Google Ads
```

### Alfabeto

`A-H`, `J-N`, `P-Z`, `2-9` — 32 símbolos. Ficam de fora **I, O, 0 e 1**, os
quatro que as pessoas trocam ao reescrever à mão, e o código viaja numa mensagem
que alguém pode reescrever. 256 é múltiplo de 32, então cada byte de
`crypto.getRandomValues` vira um símbolo sem viés de módulo.

O formato tem de continuar casando com a validação do ADS-01,
`/^TQ-[A-HJ-NP-Z2-9]{5}$/`. Há um teste que gera 2.000 códigos e confere contra
esse mesmo regex.

### Configuracao explicita de build

O build exige `VITE_ADS_CLICK_TRACKING_MODE=enabled|paused`:

- `enabled`: exige `VITE_ADS_CLICK_WEBHOOK_URL` HTTPS valido, caminho
  `/webhook/ads-whatsapp-click`, sem credenciais, query ou fragmento.
- `paused`: exige `ADS_CLICK_TRACKING_PAUSE_REASON` nao vazio; nao envia beacon.
- Ausencia ou erro de configuracao interrompe o build, em vez de publicar uma
  captura silenciosamente desativada. A CI usa pausa explicita somente para testes.

O workflow de deploy compila no **runner do GitHub**. As tres variaveis devem ser
configuradas em Repository variables e mapeadas no passo Build. Se a Hostinger
tambem recompilar o fonte, repetir a configuracao naquele ambiente. Mudar apenas
o ambiente do processo servidor depois do build nao altera o JavaScript servido.

`VITE_*` fica publico no bundle: URL de webhook nao e credencial. Nunca inserir
tokens ou segredos nesse endereco. Autenticacao/validacao/limites no receptor
continuam uma responsabilidade propria; esta mudanca nao os implementa.

Em runtime, a captura exige tambem consentimento de marketing, lido pela mesma
funcao usada pelo banner existente. Sem consentimento, sem configuracao valida
ou com falha no beacon, a mensagem e a abertura do WhatsApp sao preservadas.
`sendBeacon=true` significa **aceite na fila do navegador**, nao entrega ou
persistencia. Reconciliar pelo banco, sem chamar um clique de agendamento.

Em 10/12/2026, leitura estatica do Supabase confirmou o trigger ativo
`trg_ana_ads_vincula_codigo` em `ana_mensagens`, que usa
`substring(upper(new.conteudo) from 'TQ-([A-HJ-NP-Z2-9]{5})')` em mensagens `user`.
Portanto `[TQ-XXXXX]` e compativel. A funcao liga somente registros cujo `phone`
ainda e nulo. Isto valida o formato, mas nao prova entrega ponta a ponta nem
resolve a eventual chegada da mensagem antes do registro do clique.

## O `utm_term` que grudava

Separado do acima, e o motivo pelo qual `pesquisa-pediatra-cardiologista`
aparecia em lead de ultrassom, mamografia, raio-x, check-up e toxicológico na
planilha.

`captureUTMParams()` devolvia o que estava no `sessionStorage` **antes de olhar a
URL**:

```ts
const stored = sessionStorage.getItem(UTM_STORAGE_KEY);
if (stored) return JSON.parse(stored);   // ← nunca chegava a ler a URL
```

Efeito: o `utm_term` da primeira página da sessão grudava em tudo o que viesse
depois. E pior que a contaminação do termo — quem chegava pelo orgânico e depois
clicava num anúncio tinha o **clique pago atribuído ao orgânico**.

A correção: vale a **última chegada com parâmetro de campanha** neste coletor.
Esta regra interna não substitui os modelos de atribuição do Google Ads ou GA4.
Navegação dentro do site não traz esses parâmetros e
portanto não sobrescreve nada — o dado da campanha sobrevive até o fim da sessão,
que era a única coisa que o comportamento antigo acertava.

Contam como chegada nova: `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`,
`utm_content`, `gclid`, `gbraid`, `wbraid`. Os identificadores de clique estão na
lista porque um anúncio pode mandar `gclid` sem mandar UTM nenhum.

## Separacao dos identificadores

`getAdClickIds()` continua separado de `getUTMForAPI()`. Desde 29/10/2026,
`lead.create` aceita os identificadores pelo caminho proprio
`getLeadClickIdsForAPI`. Nao generalizar a antiga restricao HTTP 400 a todos os
payloads atuais. Esta mudanca nao altera o contrato do lead nem a planilha.

## Procedimento de ativacao e aceite

1. Revisar o patch e confirmar o ambiente/receptor de destino. Nenhuma variavel
   de producao foi alterada por esta preparacao. O push na main dispara deploy:
   configurar as variaveis antes do merge autorizado. Para manter a pausa, usar
   `paused` com justificativa; para ativar, `enabled` e URL validada.
2. Executar testes e build com a mesma configuracao no runner e em qualquer
   build independente da Hostinger. Segredos nao pertencem a `VITE_*`.
3. Em ambiente de homologacao, usar somente dados sinteticos: aceite de
   consentimento, clique, uma linha gravada e uma mensagem com codigo vinculado;
   repeticao do mesmo codigo nao deve duplicar. Testar tambem consentimento
   negado, recusa da fila e indisponibilidade do receptor. Sem disparar conversao
   real nem mensagem a paciente. Este teste integrado ainda esta pendente.
4. Apos publicacao autorizada, inspecionar o artefato servido e reconciliar
   registros agregados por 7 dias. So uma verificacao HTTP 200 nao comprova a
   captura. Manter fallback do WhatsApp e possibilidade de pausa justificada.
5. Tratar ADS-02 e conversoes offline como outra etapa: revalidar acao, credencial,
   consentimento, deduplicacao, evidencia de agendamento e limites aplicaveis.
   Nao criar/ativar automaticamente nem transformar clique em conversao primaria.
6. Modelos de Machine Learning pagos permanecem inelegiveis enquanto o historico
   tiver lacuna e atribuicao sem reconciliacao. Nao preencher dias perdidos com
   previsoes nem atribuir automaticamente a origem paga ou organica.

## Evidencias e limites da revisao de 10/12/2026

Os totais agregados e datas da leitura ficam no relatorio local da auditoria,
fora deste manual de codigo. Registros nao sao pessoas unicas; um marcador
interno de envio nao substitui o recibo de conversao da plataforma.

O fonte atual e o workflow explicam a dependencia da variavel de build. Nao foi
inspecionado o conjunto de variaveis privadas do runner/Hostinger nem provada a
identidade fisica entre a conexao Postgres account 2 do n8n e o banco do Studio.
A compatibilidade do regex foi verificada; o teste integrado e a publicacao
permanecem pendentes. Dados historicos nao permitem quantificar vendas perdidas.

Referencias: [Vite: env e modo](https://vite.dev/guide/env-and-mode),
[MDN: sendBeacon](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/sendBeacon).

