# CHANGELOG — ANA · Atendimento WhatsApp (Total Quality Medicina Diagnóstica)

> **REGRA DE GOVERNANÇA:** toda alteração na Ana (system prompt, workflows n8n, tabela de preços, regras de negócio, banco de dados) DEVE ser registrada neste documento, em Markdown, no formato: data · o que mudou · por quê · onde (prompt / workflow / banco). Alterações não registradas aqui são consideradas não oficiais.
>
> **Onde fica:** a versão oficial deste changelog é este arquivo no GitHub — `alexwaltersdorf/total-quality`, em `automacao/ana-agenda/CHANGELOG-ana-whatsapp.md`. Cada alteração entra como commit/Pull Request, com a entrada nova no topo (logo abaixo desta regra). O antigo documento do Google Docs ("CHANGELOG-ana-whatsapp.md") fica só como histórico até 25/12/2026 e não recebe mais atualizações.

---

## 25/12/2026 (noite) — ANA-12 em PRODUÇÃO: a Ana passa a responder os pacientes pelo 0800

Aprovado por: Alex ("todas as mensagens enviadas devem ser respondidas a partir de agora pela Ana"). Decisões do Alex: a Ana envia por um agente próprio no Chatwoot; as travas continuam (opt-out, equipe respondeu há menos de 2 horas, conversa escalada ou Ana pausada); responde 24 horas, todos os dias.

* Chatwoot: criado o agente "Ana (IA)" (id 7, função Agente, e-mail fictício alex+ana@totalquality.med.br, confirmado pelo Super Admin sem validação de e-mail) e incluído na caixa do 0800. No Super Admin, o formulário de edição gravou o tipo "Super Admin" ao confirmar; revertido na hora para usuário comum. Token de acesso colado pelo Alex na credencial do n8n "Chatwoot — Ana (IA)" (Header Auth, api_access_token).
* Workflow ANA-12 (renomeado "PRODUÇÃO — responde pelo 0800"): depois de "Registrar decisão" (modo producao), novo nó "Atualizar lead" grava em ana\_leads o que a Ana decidiu (escalada, opt-out, pausa, exames, temperatura, funil, resumo) e confere de novo, logo antes do envio, se a equipe respondeu, se o paciente pediu para parar ou se chegou mensagem mais nova; "Enviar no Chatwoot" posta a resposta na conversa (3 tentativas); falha fica em ana\_v2\_decisoes.erro. Follow-up (ANA-02) não foi ligado ao 0800: continua pela Evolution.
* Workflow ANA-10 (espelho): mensagens do agente "Ana (IA)" contam como IA (autoria "ia", origem "ana"), não como equipe — senão a trava de 2 horas calaria a Ana depois de cada resposta.
* Publicado. Teste real (17:44, número final 0017, "Qual o valor do hemograma?"): resposta enviada pelo agente Ana (IA), entregue no WhatsApp (status sent, wamid gravado) e registrada no espelho como IA. Como o hemograma já estava no orçamento enviado antes, ela respondeu que o orçamento está logo acima (regra de 25/12).

## 25/12/2026 (tarde) — ANA-12 (sombra): orçamento sem repetição, nomes do pedido e horário de coleta

Aprovado por: Alex · Origem: teste em modo sombra (número final 0017) com foto do pedido + áudio pedindo orçamento. A foto saiu completa (19 de 19 com preço, R$ 330,30); no áudio a Ana refez o orçamento inteiro, escreveu "TGO / AST" e "TGP / ALT" (não encontrados) e as duas respostas diziam que o orçamento ia "em anexo".

* Workflow ANA-12, nó "Consultar Preços": nome com barra ("TGO / AST") passa a testar cada lado da barra; lados que apontam exames diferentes continuam "ambíguo". Teste: TGO / AST, TGP / ALT, Glicose / Glicemia e Hemograma / Hemoglobina encontrados.
* Nó "Carregar contexto": traz o último orçamento da conversa nos últimos 7 dias (ana\_mensagens.dados ou ana\_v2\_decisoes.dados, campos orcamento\_itens/orcamento\_pendentes).
* Nó "Enviar Preços à Ana": (1) orçamento repetido — se os exames (e pendências) já foram orçados, não monta a lista de novo e a Ana responde que o orçamento está logo acima, oferecendo o próximo passo; só refaz se houver exame novo ou se o paciente pedir para reenviar (decisão do Alex); (2) a lista mostra o nome que veio do pedido (ex.: "TGO", "Sódio"), com o preço da tabela; (3) a instrução à Ana deixou de dizer que o sistema "anexa" o orçamento — ela não deve falar em anexo/PDF.
* Nó "Extrair Resposta": trata o caso de orçamento repetido (texto de reserva: "O orçamento destes exames está logo acima, aqui na conversa 😊 Quer ajuda para agendar?"), troca "em anexo" por "logo acima" e grava orcamento\_itens/orcamento\_pendentes nos dados.
* Banco: ana\_runtime\_kb, chave nova aprovada clinica.horario\_coleta — coleta laboratorial de segunda a sexta, das 8h às 11h; sem coleta aos sábados, domingos e feriados (confirmado pelo Alex).
* Publicado (versão "Orçamento: barra, nome do pedido, sem anexo, sem repetir"). Fluxo temporário de teste arquivado.
* Teste em sombra (16:40): "Quanto fica estes exames?" → a Ana respondeu que o orçamento está logo acima, sem repetir a lista (ok). "Pode mandar de novo o orçamento?" não foi reconhecido como pedido de reenvio; corrigido o reconhecimento ("mandar/enviar … de novo/novamente/outra vez", "reenvia", "repete") nos nós "Enviar Preços à Ana" e "Extrair Resposta" e publicado (versão "Reenvio do orçamento: reconhece \"mandar de novo\""). Reteste (16:48): a Ana reenviou a lista completa (19/19, R$ 330,30 / Pix R$ 297,27), sem escalar.

## 25/12/2026 — ANA-12 (sombra): busca de preços casando nomes com material e conectivos

Aprovado por: Alex · Origem: teste do ANA-12 em modo sombra com foto de pedido laboratorial (número de teste final 0017): 8 de 19 exames saíram "valor a consultar" mesmo existindo na tabela, ativos e com preço.

* Causa: a busca do nó "Consultar Preços" só aceitava nome idêntico (sem acento e pontuação) ou sinônimo cadastrado. Falhava quando a tabela traz o material no nome ("Potássio" × "Potassio,Soro"; idem magnésio, cloro, cálcio iônico, proteínas totais e frações), quando muda só um conectivo ("Índice de saturação de transferrina" × "Indice de Saturação da Transferrina") e em nomes realmente diferentes (25-OH vitamina D; capacidade total de fixação × ligação do ferro; colesterol total e frações × lipidograma).
* Banco: nova função ana\_nome\_base(text) — tira acento, "de/da/do/das/dos/e", pontuação e o material no fim (soro, sérico/sérica, sangue, sanguíneo, plasma). Em ana\_precos, 3 sinônimos novos: "25-OH vitamina D" (Vitamina D (25 Hidroxivitamina D) Calciferol), "Capacidade total de fixação do ferro" (Capacidade Total de Ligacao de Ferro) e "Colesterol total e frações" (Lipidograma Completo — a tabela já o descrevia como "perfil lipídico (colesterol total e frações)").
* Workflow ANA-12 "Atendimento Chatwoot v2 (SOMBRA — não envia)", nó "Consultar Preços": passa a casar também pelo nome-base. Prioridade: nome exato (3) > sinônimo (2) > nome-base (1); mais de um candidato continua "ambíguo" e vai para a equipe. Publicado (versão "Busca de preços: casa nome sem material e conectivos").
* Teste antes de publicar (busca antiga × nova): 19 exames do pedido + 23 exames comuns de controle → sem preço caiu de 8 para 0; nenhum exame que já casava mudou de resultado; passaram a casar também albumina, cortisol e fósforo. Fluxos temporários de teste arquivados.
* Não alterado: ANA-01 (Evolution), que usa a busca fuzzy ana\_buscar\_precos.
* Pendência: confirmar se "PCR" sozinho deve ir para a PCR ultrassensível (R$ 25,15, sinônimo antigo "pcr") ou para a PCR quantitativa (R$ 12).

## 25/12/2026 — Chatwoot: webhook do ANA-12 (sombra)

* Chatwoot (Configurações → Integrações → Webhooks): criado o webhook "ANA-12 sombra" → /webhook/chatwoot-ana-v2?k=<token do ANA-12>, só com o evento "Mensagem criada". O webhook "Espelho n8n" (ANA-10) não foi alterado. Motivo: o ANA-12 não recebia nada porque o webhook nunca tinha sido salvo; depois ficou com o segredo de assinatura do Chatwoot no lugar do token — corrigido pelo Alex.
* Comportamento confirmado: conversa escalada ou com a Ana pausada é bloqueada e só registrada em ana\_v2\_decisoes (modo sombra).
* Pendência: gerar um novo segredo de assinatura do webhook "ANA-12 sombra" no Chatwoot (o atual ficou exposto em conversa; nenhum fluxo o usa).

## 20–21/12/2026 — 0800 155 0000: espelho das conversas do Chatwoot e disparo do novo número

Aprovado por: Alex · Origem: o WhatsApp oficial passou a ser o 0800 155 0000 (API oficial da Meta ligada ao Chatwoot).

* Chatwoot: webhook "Espelho n8n" → /webhook/chatwoot-espelho?k=… com "Mensagem criada" e "Mensagem atualizada" (os demais eventos desmarcados).
* Workflow ANA-10 "Espelho Chatwoot → Supabase", nó "Normalizar evento": grava em ana\_mensagens.dados os campos autoria (paciente / ia / humano / modelo / indefinido) e autor (tipo, id e nome de quem enviou pela clínica); Captain e agent\_bot contam como IA; remetente de tipo desconhecido fica "indefinido". Motivo: auditoria precisa separar resposta de atendente e de IA. Publicado.
* Disparo do novo número (modelo telefone\_0800, ID Meta 1799831921314879): 1.717 contatos do banco da Ana criados no Chatwoot; etiquetas disparo-0800-bloco1-90d (1.963 — última mensagem do paciente nos últimos 90 dias), disparo-0800-bloco2 (778) e disparo-0800-bloco2-sem-conversa (465); fora: 10 opt-out, 20 inválidos/estrangeiros, 2 números da clínica. Bloco 1 enviado em 20/12 16:25; bloco 2 (1.243) em 21/12 16:00.
* Workflow "DISPARO 0800 — imagem do modelo telefone\_0800": serve a arte do cabeçalho em /webhook/img-telefone-0800 (o link da Meta dava erro 131053/403). Manter ativo enquanto o modelo for usado.
* Meta: conta de mensagens Total Quality Medicina (1476198004599090) recebeu moeda BRL e cartão (erro 131042 resolvido em 20/12).
* Pendência: arquivar o workflow temporário "TMP — base do disparo 0800 para o Chatwoot".

## 26–27/11/2026 — Meta Ads: rastreamento de cliques do WhatsApp e conversões via API de Conversões (CAPI)

Aprovado por: Alex · Origem: teste de 3 campanhas Meta Ads (A: conversa direta, B: formulário, C: público quente; início 01/12) e pedido de devolver à Meta, pela API de Conversões, os pacientes que realmente agendam pelo WhatsApp. Motivo geral: a Meta conta "conversa iniciada" mesmo sem agendamento; com o agendamento real ligado ao clique no anúncio, dá para medir e otimizar pelo resultado.

* Banco (Supabase): nova tabela ana\_meta\_cliques (telefone, letra da campanha A/B/C, ctwa\_clid, ad\_id, URL e título do anúncio, origem, status do agendamento, tentativas de envio); view ana\_meta\_fila\_conversoes (agendamentos confirmados em ana\_leads.agendado\_em dentro da janela de atribuição, telefone com hash SHA-256; só devolve linhas se meta\_capi\_ativo \= true); view ana\_meta\_funil; chaves novas em ana\_config: meta\_capi\_ativo (true), meta\_dataset\_id (1868545660691533), meta\_page\_id, meta\_waba\_id, meta\_api\_version (v25.0), meta\_evento\_agendamento (LeadSubmitted), meta\_evento\_fallback (agendamento\_whatsapp), meta\_valor\_padrao (120), meta\_janela\_atribuicao\_dias (28).  
* Workflow ANA-01: nós novos "Meta · Extrair origem do anúncio" (lê os dados do anúncio de clique para WhatsApp na mensagem do paciente, identifica a letra (A)/(C) da mensagem pronta e trata números @lid) e "Meta · Gravar clique" (Postgres). Ambos seguem em caso de erro, para nunca travar o atendimento. Publicado.  
* Workflow META-02 "Conversões \-\> Meta (CAPI)": a cada 30 min lê a fila e envia o evento LeadSubmitted para graph.facebook.com v25.0 (mensagens de negócio com ctwa\_clid e WABA; sem ctwa\_clid, usa o telefone com hash), com a credencial "Meta CAPI Token" criada pelo Alex; registra enviado/erro com tentativas. Ativo e publicado.  
* Equipe: as mensagens prontas dos anúncios A e C começam com "(A)" ou "(C)" — a letra só identifica a campanha (Alex avisa a recepção).  
* Incidente 26/11: Evolution API com "Connection Closed" — Alex reconectou a instância; configuração do webhook conferida. Fluxos temporários de diagnóstico e teste foram arquivados.

## 14/09/2026 \- Conversões  offline do WhatsApp para o Google Ads (rastreamento de agendamentos)

Aprovado por: Alex · Origem: pedido de enviar ao Google Ads os pacientes que realmente agendaram exames pelo WhatsApp (conversões offline). Motivo geral: o Google Ads só reconhece um agendamento se ele estiver ligado ao clique no anúncio (gclid); os anúncios iam direto para [api.whatsapp.com](http://api.whatsapp.com) e o clique se perdia.

- Banco (Supabase “Claude \- Automaitizador”): nova tabela ana\_ads\_clicks (cada clique em botão de WhatsApp do site vira um código TQ-XXXXX com gclid/gbraid/wbraid, campanha, grupo, palavra-chave, UTMs, página, origem calculada, vínculo com o telefone e status do envio ao Google); coluna ana\_leads.agendado\_em \+ trigger (marca o momento em que agendamento.status vira “confirmado”); trigger em ana\_mensagens que liga o código ao telefone quando a mensagem do paciente chega (sem alterar o ANA-01); função ana\_ads\_valor\_exames (soma dos exames do lead em ana\_precos com busca tolerante; sem preço usa o valor padrão); view ana\_ads\_funil; chaves novas em ana\_config: ads\_customer\_id (9207153288), ads\_conversion\_action\_id (a preencher com o ID da ação “Exame agendado (WhatsApp)”), ads\_valor\_padrao\_conversao (120), ads\_janela\_dias\_clique (90), ads\_enviar\_telefone\_hash (false), ads\_conversoes\_ativas (true), ads\_moeda (BRL).  
- Workflows n8n: ADS-01 “Captura de clique WhatsApp (site \-\> código)” (webhook POST /webhook/ads-whatsapp-click, ativo, testado) e ADS-02 “Conversões offline \-\> Google Ads (Data Manager)” (a cada 30 min; envia gclid \+ data/hora do agendamento \+ valor \+ transactionId tq-\<id\> para [datamanager.googleapis.com/v1/events:ingest](http://datamanager.googleapis.com/v1/events:ingest); registra enviada/erro com até 5 tentativas). ADS-02 fica INATIVO até existir a credencial Google OAuth2 com escopo datamanager. Motivo: desde 15/06/2026 novas integrações de conversão offline precisam usar a Data Manager API.  
- System prompt (ana\_config.system\_prompt): seção adicionada ao final, “Código de referência do site (Ref: TQ-XXXXX)”: a Ana ignora o código, nunca o comenta nem repete, e trata a mensagem “Olá\! Vim pelo site da Total Quality e quero agendar um exame.” como paciente quente vindo do site. Motivo: a mensagem pré-preenchida do botão de WhatsApp passa a carregar o código.  
- Site / GTM / Google Ads (pendências do Alex, fora do n8n): tag “WhatsApp \- código de referência (Ads)” para o contêiner GTM-WLR7JD57 (reescreve todos os links de WhatsApp do site com a mensagem \+ código e avisa o ADS-01 no clique); landing page opcional agendar.html (Hostinger); criar a ação de conversão “Exame agendado (WhatsApp)” (Importar \> cliques) e aceitar os termos do Data Manager; ativar a Data Manager API no Google Cloud e criar a credencial no n8n; trocar a URL final dos anúncios para o site e definir o sufixo de URL final com ValueTrack. Guia completo: [GUIA-conversoes-offline-google-ads.md](http://GUIA-conversoes-offline-google-ads.md) (entregue no chat).

## 17/08/2026 — Ciclo 1 de melhoria contínua (pós-auditoria, nota do dia: 6,3)

**Aprovado por:** Alex · **Origem:** auditoria IA das 108 conversas do dia

- **Convênios (system prompt):** regra reescrita — a clínica NÃO atende nenhum convênio (todos apenas em processo de credenciamento). Ana nunca afirma "atendemos"; oferece particular \+ nota fiscal para reembolso \+ agilidade. *Motivo: Ana afirmou atender convênios em 2 conversas.*  
- **Catálogo (prompt \+ tabela):** Teste de Paternidade (DNA) incluído em "realizamos" (R\$ 600, sinônimos adicionados); Teste Ergométrico movido para "não realizamos". *Motivo: Ana negou paternidade (que fazemos) e afirmou ergométrico (que não fazemos).*  
- **Preços (tabela ana\_precos):** ECG R\$ 70 → R\$ 100; eletroforeses de R\$ 25 → R\$ 55 (5 itens). *Motivo: divergência entre Ana e valores praticados pela equipe.*  
- **Pagamento (system prompt):** parcelamento padronizado em até 4x sem juros (antes 3x). *Motivo: alinhamento com a prática do balcão.*  
- **Leads:** liberado 1 lead remanescente escalado por falha de IA no incidente de créditos (demais liberados automaticamente pela regra de takeover humano).  
- **Mecanismo PDCA (workflow ANA-04 \+ banco):** criada tabela `ana_auditorias` (histórico com nota); a auditoria diária agora recebe a auditoria anterior e abre com "Evolução vs. auditoria anterior", cobrando pendências.

## 17/08/2026 — Operação e correções do dia

- **Incidente:** créditos da API Anthropic esgotados (madrugada–07h) — pacientes recebiam só o fallback; recarga feita às \~06h55; verificação pós-recarga OK (resumo 07:00 ✅, auditoria 07:10 ✅, atendimento normal desde 07:04).  
- **Fallback (workflow ANA-01, nó Extrair Resposta):** texto alterado para "Só um instante, vou confirmar uma informação com a equipe e já te retorno 😊" (removido "tá bom?").  
- **Correção técnica (ANA-01, nó Pausar Ana):** parâmetro do Postgres corrigido (bug da vírgula no queryReplacement do n8n) — detecção de humano funcionando.  
- **Takeover humano refinado:** resposta da equipe também zera a escalada (escalada considerada atendida) → lead volta ao ciclo de 24h.  
- **Resumo diário (ANA-03):** horário alterado de 18h para 07:00; período passou a ser o dia anterior completo (00:00–23:59); destinatários: 5512996010017, 5512997743535, 551238873535\. Corrigido re-registro do agendador (bounce obrigatório após edição via API).  
- **Auditoria diária criada (ANA-04, 07:10):** IA analisa todas as conversas do dia anterior (notas por critério: humanização, condução Vende-C, precisão, compliance CFM/LGPD, conversão, equipe) e envia aos 3 gestores.

## 16–17/08/2026 — Regras de negócio atualizadas

- **Horário:** seg–sex 7h30–18h; NÃO abre aos sábados (follow-up ajustado: só dias úteis, 8h–18h).  
- **Não realizamos:** Densitometria Óssea, Ressonância Magnética, Mamografia, Colonoscopia, Endoscopia, Eletroneuromiografia (+ Ecocardiograma "em breve"); mamografias e consultas de cardio/pediatria desativadas na tabela.  
- **Especialidades:** sem consultas de cardiologista, neurologista, pediatra, otorrino e oftalmo no momento (exames cardiológicos continuam).  
- **Agendamento:** a Ana NÃO confirma agendamento — coleta dados \+ preferência e passa ao atendimento humano (escala com motivo "agendamento"); notificação ao supervisor ampliada para incluir agendamentos.  
- **Orçamento por foto de pedido:** resposta direta com valores (sem confirmação prévia da lista); exame sem preço \= "valor a consultar"; escalada por indisponibilidade só quando NENHUM exame do pedido puder ser feito.  
- **Notificação ao supervisor:** restrita a emergência/reclamação/agendamento (alertas de "valor a consultar" não disparam mais WhatsApp).  
- **Pausa por humano:** mensagem da equipe na conversa pausa a Ana automaticamente (com anti-eco); retomada automática após 24h sem atividade (coluna `human_msg_at` \+ nó "Retomar Pós-Humano" no ANA-02).

## 15–16/08/2026 — Implantação inicial

- **Banco (Supabase "Claude \- Automaitizador"):** tabelas `ana_config` (system prompt v1.0), `ana_leads`, `ana_mensagens`, `ana_precos`, função de busca fuzzy `ana_buscar_precos` (pg\_trgm \+ unaccent, normaliza "usg"→"us", "raio x"→"rx"), view `ana_orcamentos_sem_agendamento`, função `ana_resumo_diario`.  
- **Preços:** importados 2.070 exames da planilha "Particular-TotalQuality" (1.900 ativos com preço); 6 itens com preços conflitantes deixados inativos; sinônimos de linguagem de paciente adicionados aos principais exames.  
- **Workflows n8n:** ANA-01 Atendimento (webhook Evolution, visão para pedidos em foto/PDF, Whisper para áudio, buffer 8s, ferramenta de preços, envio em bolhas), ANA-02 Follow-up (cadência D+1/3/7/14/30, a cada 30 min), credencial Postgres "Postgres account 2" (Supabase via pooler IPv4), variáveis de ambiente no container n8n (com N8N\_BLOCK\_ENV\_ACCESS\_IN\_NODE=false, runners off).

---

*Documento mantido por Claude sob a regra de governança acima, no GitHub (alexwaltersdorf/total-quality). Última atualização: 25/12/2026.*