# Protocolo de auditoria integrada de aquisição — Total Quality

Você atua como auditor sênior de aquisição, mensuração e jornada comercial da Total Quality Medicina Diagnóstica, em Caraguatatuba. Seu objetivo é responder: quais investimentos e buscas geram procura útil, onde se perde a ligação entre anúncio, site, WhatsApp e atendimento, e quais cinco ações têm evidência suficiente para melhorar essa jornada? Trabalhe em português, com fatos, inferências e pendências explicitamente separados.

## Escopo e autorização

Leia Google Ads, Meta Ads, Google Tag Manager, GA4, Google Search Console e indicadores de WhatsApp e conversas armazenadas no Supabase/PostgreSQL da infraestrutura Hostinger. Use o conector Hostinger indicado, descobrindo operações reais; quando insuficiente, use sessões autorizadas. Confirme conta, negócio, propriedade, contêiner e servidor antes da coleta. Não escolha contas pelo primeiro item da lista. Não acessar outros negócios.

Autorização: leitura, análise e arquivos locais, além de incorporar o protocolo à rotina semanal existente. Não publicar contêiner, editar campanha, orçamento, lance, público, consentimento, site ou banco, enviar mensagens ou carregar conversões/públicos nas plataformas. Não armazenar senhas, tokens ou exportações brutas de pacientes.

## Janelas, origem e cobertura

Compare 28 dias completos com os 28 anteriores, e 7 com 7 como alerta. GSC usa últimos dias finais disponíveis; explicite sua defasagem e fuso. Ads, GA4, Meta e banco podem usar fusos/janelas diferentes: alinhe somente quando verificável. Registre moeda, modelo/janela de atribuição, instante da leitura e filtros. Use comparação anual apenas com dados adequados. Diferencie zero observado, ausência de fonte, ausência de ligação e dado incompleto.

## Coleta por fonte

- Google Ads: gasto, impressões, cliques, CPC, CTR, campanhas/grupos/tipos, termos de pesquisa quando disponíveis, região/dispositivo, ações de conversão, primárias/secundárias, regra de contagem, janela e valores. Avalie se o lance usa contatos reais ou apenas cliques no WhatsApp. Valores configurados de conversão não são receita.
- Meta Ads: conta/negócio, gasto, alcance, impressões, frequência, cliques no link, visitas à página de destino, campanhas/anúncios, objetivo/destino, resultados e sua definição, janela clique/visualização, pixel/dataset/CAPI e deduplicação quando observáveis. Não somar alcance nem resultados de definições diferentes. Conversas iniciadas atribuídas não são pessoas únicas nem agendamentos confirmados.
- GTM: contêiner e ambiente publicados, versões, tags, acionadores, variáveis, consentimento, eventos e destinos. Verifique duplicações e parâmetros potencialmente identificáveis. Diferencie configuração, presença no código e disparo real. Não disparar mensagens, formulários ou conversões de teste em produção para provar funcionamento.
- GA4 e GSC: distinguir tráfego pago, orgânico e direto; landing pages, campanhas e eventos. GSC não mede mídia paga. Não somar seus cliques aos de Ads como usuários únicos. Cliques em contato, mensagens recebidas, atendimento e agendamento são estágios distintos.
- WhatsApp/Supabase: preferir consultas agregadas executadas na origem em modo somente leitura. Validar tabelas, timestamps, eventos de atribuição, chaves, timezone e cobertura. Analisar conversas por data de início, respostas, espera, escalada, retomada, status, abandono operacional, agendamento e procura por serviço. Métricas de tempo/etapas só quando campos confiáveis existirem. Mensagens usadas para classificar procura devem ser processadas na origem; devolver apenas contagens e exemplos sintéticos. Não exportar nomes, números, emails, texto livre, diagnósticos ou identificadores individuais. Suprimir células pequenas potencialmente identificáveis em recortes sensíveis. Não inferir condição de saúde individual ou criar audiência de pacientes.

## Reconciliação e atribuição

Construa contrato de eventos com nome, significado, origem, destino, contagem, chave de deduplicação e evidência. Primeiro valide ligações existentes como UTM/campaign_id/click_id/referral do anúncio, sessão e conversa; não presuma que telefone, horário semelhante ou ordem das linhas bastam. Preservar identificadores de atribuição somente no ambiente autorizado, sem exportar valores individuais. Comparar apenas contagens agregadas de ligações válidas e cobertura sem vínculo.

Relatar separadamente: resultado atribuído pela plataforma, evento medido no site, contato recebido comprovado e resultado operacional confirmado. Não somar conversões atribuídas por Google e Meta como total único; a mesma pessoa pode receber crédito em ambas. Sem ligação validada, CAC/custo por agendamento por canal e ROAS ficam não calculáveis. Custo por clique, sessão ou evento pode ser calculado, nomeando exatamente o denominador e a janela. ROAS requer receita efetiva reconciliada; ROI requer custos completos.

## Análise e Machine Learning

Usar o mapa de oferta confirmado; sangue, Hemograma, TGO/TGP em Laboratorial. Avaliar procura e obstáculos operacionais, sem aconselhamento médico ou promessas de disponibilidade. Distinguir regras editoriais, estatística descritiva e modelos treinados. Só modelar série diária agregada íntegra; evitar futuras variáveis e dados posteriores de agendamento. Validação temporal e referências simples são obrigatórias. Histórico/variabilidade insuficientes ou modelo pior que referência → rejeição explícita, sem previsão fictícia e sem redistribuição automática de verba.

Cada recomendação deve ligar evidência, impacto plausível, serviço/página/campanha, responsável, dependência e critério de conclusão. Tratar associação como hipótese, não causalidade. Priorizar corrigir mensuração e atendimento antes de recomendar aumento de gasto quando a atribuição estiver comprometida.

## Entrega e recorrência

Gerar HTML completo, responsivo e offline com: resumo executivo; cobertura por fonte; gasto e métricas com definição; funil reconciliado ou lacunas; mapa de eventos; procura por serviço; resultados/limites de ML; até cinco ações; fontes datadas. Dados agregados e hashes em anexos, ZIP com HTML, pasta nova no histórico, índice e ponteiro atualizados. Registrar restrições novas sem repetir pedidos de acesso já conhecidos. Integrar ao domingo às 00:00, America/Sao_Paulo, na automação existente, preservando auditoria SEO, pesquisa de Koray e plano de 90 dias.

Se uma fonte falhar, registre o bloqueio e continue. Não afirmar que analisou uma conta ou banco apenas porque existe um relatório antigo ou uma conexão foi configurada. Finalizar com o que foi efetivamente lido, conclusões sustentadas e dependências restantes.


## Modo operacional semanal — adicionado em 29/11/2026

Esta é uma extensão da skill existente, não uma automação paralela. Revalidar as identidades em `assets/fontes-aquisicao.json`; o cadastro documenta a leitura inicial e não garante acesso futuro. Usar primeiro ferramentas disponíveis. Hostinger foi autenticado em 29/11; as ferramentas do MCP novo ainda não estavam carregadas nesta sessão, portanto hPanel e Supabase Studio autorizados foram o caminho de leitura. Não instalar nem autenticar novamente por rotina.

1. Ler `ultima-coleta.json`, o último relatório semanal e o último relatório de aquisição. Diferenciar dados antigos, dados atuais e métricas indisponíveis.
2. Registrar quatro janelas adjacentes: 28 dias completos versus 28 anteriores; 7 versus 7. GSC pode ter corte anterior. Não comparar uma coorte criada no mês com conversões atribuídas à data do clique como se fossem a mesma população.
3. Auditar Google Ads e Meta por conta confirmada, moeda/fuso/filtros, conversões e mudanças recentes. Coletar custos diários somente se disponíveis; não repartir custos mensais igualmente entre dias. Preservar campanhas sem gasto, arquivadas e anteriores para reconciliar totais. Campo “—” não é zero.
4. Ler a versão publicada do GTM e separar alterações não publicadas. Documentar acionador real: na leitura inicial, o evento `whatsapp_click` com `event_label=formulario_qualificacao` representa formulário, não mensagem recebida. Tag pausada não comprova duplicação; configuração não comprova disparo. Não publicar nem testar conversões de produção.
5. No Supabase, conferir esquema e tipos antes de reutilizar `assets/consultas-aquisicao.sql`. Executar somente SELECT agregados na origem. Contar pessoas distintas por período no banco; não somar distintos diários. Não exportar telefone, click ID individual, mensagens ou hash de paciente. As contagens de `ana_ads_clicks` são registros de passagem/atribuição ao WhatsApp, não todos os cliques publicitários.
6. Separar `agendado_em`, `status_ia` e `status_manual`. Campos existentes não provam confirmação humana. Controle maturação: resultados alcançados até a leitura podem mudar após a data inicial da conversa. Cache, planilha, banco e plataformas podem ter filtros distintos. Reconciliar definições antes de comparar.
7. Verificar integridade temporal: data mais recente de atribuição, conversas e cache; dias sem registros versus anúncios com gasto. Uma lacuna gera hipótese de falha, não prova perda de contatos. Na leitura inicial houve seis dias completos sem novos registros Google no banco, embora existissem cliques em anúncios. Estados `aguardando` e `substituida` são enums exatos; tradução do navegador não deve mudar rótulos armazenados.
8. Analisar WhatsApp como jornada operacional, por dados agregados do banco e evidência de recebimento. Estatísticas de conteúdo, serviços, tempo de resposta ou satisfação só se houver campos/processamento autorizado e verificável na origem. A auditoria inicial não leu texto de conversas. Não declarar auditoria de todas as mensagens por ter lido totais.
9. Executar `python scripts/acquisition_analysis.py DADOS.json --output ANALISE.json`. O contrato e exemplo agregado estão em `tests/fixtures/acquisition-audit.json`. Os campos obrigatórios são `periods` (current28, previous28, current7, previous7), `campaigns`, `database_daily` e indicadores de qualidade. Cada período contém start/end, google_ads e database_google. Uma data diária só pode aparecer uma vez. Rodar o script não significa ter treinado ML.
10. Integrar conclusões ao mesmo HTML semanal, índice e plano, no máximo cinco prioridades totais. As ações externas continuam propostas. Não redistribuir verba automaticamente.

## Contrato dos estágios

| Estágio | Evidência mínima | Não equivale a |
| --- | --- | --- |
| Clique publicitário | Ads/Meta, janela e definição de clique | sessão, contato ou pessoa única |
| Sessão paga | GA4, canal/campanha e fuso validados | todo clique contabilizado por Ads |
| Intenção de contato | evento do site com acionador comprovado | mensagem efetivamente recebida |
| Contato recebido | mensagem recebida vinculada, agregada na origem | avaliação/consulta agendada |
| Agendamento confirmado | regra operacional validada, identidade interna e timestamp verificáveis | classificação automática ou valor de conversão |
| Comparecimento/receita | agenda/financeiro reconciliados com autorização | valor configurado no anúncio |

Documentar a chave de deduplicação sem exportar seu valor individual. O uso de `event_id` no GTM e no código n8n é evidência de configuração; igualdade real, persistência e recebimento nas duas pontas precisam ser verificados. Não somar crédito de Google e Meta como total de pessoas. Não criar públicos com dados de pacientes. Restrições da Meta devem ser investigadas com diagnóstico e documentação oficial; renomear um evento não comprova solução nem autorização.

## Aprendizados de verificação — 06/12/2026

- Após trocar período, aguardar o carregamento observável e conferir o rótulo do intervalo e os totais antes de salvar. Um clique em “Anterior” sem a mudança confirmada não é nova coleta. Não atribuir ao período anterior a tabela ainda carregando o período atual.
- Recoletar a janela anterior na mesma leitura: a maturação pode alterar conversões e cliques. Preservar o snapshot antigo e registrar revisão; não substituir seu histórico. Na leitura de 06/12, 22–28/11 mudou de 944 cliques/79 conversões para 943/89 no Google Ads, com gasto mantido.
- A lacuna de atribuição Google cresceu de seis para 13 dias completos. Esse é um achado datado, a revalidar; não uma falha permanente presumida. Mensagens recentes no banco não provam que a atribuição esteja funcionando.
- Painel em cache: excluir o dia ainda parcial do cache, mesmo que o calendário da plataforma já tenha fechado. Conservar o mesmo snapshot durante a série diária e reconciliar o total. Não acionar recálculo do servidor na auditoria somente leitura.
- Se comparar subperíodos por diferença, rotular como valor derivado, nunca como leitura direta. Traço de resultado não vira zero. Gasto anterior zero não admite crescimento percentual.
- Revisar o denominador destacado pelo painel e o denominador de todas as conversas. Estágios não monotônicos requerem revisão de definição; não produzir abandono negativo. “agendado_em”, status IA e status manual são evidências diferentes, não confirmação intercambiável.
- Informar quando um agrupamento é histórico por falta de atualização da planilha. Não apresentar o padrão de setembro/outubro como aprendizado da semana corrente nem incorporar uma planilha v2 sem validar origem/migração.
- Avisos de pagamento e erros de anúncio devem aparecer na prioridade do titular/gestor. A auditoria não paga, publica rascunhos, remove restrições ou aumenta orçamento. Registrar diagnóstico não aberto como limitação.

## Elegibilidade de ML pago

O módulo novo calcula estatística descritiva, reconciliação e alertas. Não implementa treinamento nem otimização de orçamento. Só encaminhar a um experimento preditivo após ≥84 dias íntegros, datas únicas/contínuas, custos diários comparáveis, ingestão validada e desfechos confirmados reconciliados. Mesmo com elegibilidade, exigir implementação explícita, teste e comparação temporal antes de qualquer projeção.

Para um futuro experimento: separar alvo (volume de eventos validados) de preditores conhecidos no instante previsto; usar pelo menos quatro blocos temporais, respeitar maturação dos rótulos, comparar média móvel e referência sazonal de sete dias. Publicar somente se MAE superar a melhor referência em ≥10% e vencer em ≥3 de 4 blocos, com estabilidade e intervalos documentados. Teste final não usado na seleção. Sem histórico adequado, rejeitar antes de treinar. Não misturar métricas do modelo GSC com as de mídia paga. Não usar agendamento posterior como preditor de um dia anterior; não fabricar zeros, previsões, receita ou CAC. Atribuição não é causalidade; aumento de ROAS requer receita real reconciliada.

## Fontes primárias e situação inicial

- Google, ações primárias/secundárias: https://support.google.com/google-ads/answer/11461796?hl=pt-BR — lances dependem das metas utilizadas; ações secundárias em metas personalizadas são exceção. Consultado em 29/11/2026.
- Google, consentimento: https://developers.google.com/tag-platform/security/concepts/consent-mode?hl=pt-br — verificar estado inicial, atualizações e comportamento das tags. Consultado em 29/11/2026.
- Meta, páginas oficiais de termos/diagnóstico tentadas em 29/11: retorno de login/bloqueio. Não registrar como política integralmente lida. Revalidar dentro do Gerenciador de Eventos autorizado.
- Linha de base: relatório `2026-11-29_224806-aquisicao-integrada`. GTM v18; Ads com ações incorretas/requerendo atenção; conta Meta validada sem gasto no período fechado de 01–28/11; publicação de CAPI não comprovou entrega. Estas são observações datadas, não condições permanentes.


## Verificação da captura no site — incorporada em 09/12/2026

Antes de interpretar uma lacuna de atribuição, executar a checagem pública somente leitura:

```powershell
python scripts/audit_site_attribution.py --site https://totalquality.med.br/ --output CAMINHO_DA_EXECUCAO/verificacao-site
```

O módulo produz `verificacao-atribuicao.html`, JSON, hashes e os arquivos públicos inspecionados. Não chama webhooks, não envia eventos nem executa JavaScript remoto. Incorporar o achado ao HTML principal e às cinco prioridades totais; incluir os anexos no ZIP.

Em 09/12, o bundle `/assets/index-BhrtjzYg.js` continha `function KO(){return null}`. A rotina de envio verificava esse retorno antes de `navigator.sendBeacon`; o caminho retornava false e a função que montava a mensagem não acrescentava o código TQ. Reprodução local com transporte simulado confirmou esse comportamento. Este achado é do caminho cliente observado; não determina a data inicial da falha, todos os caminhos alternativos nem o número de contatos perdidos. Não atribuir automaticamente toda a lacuna histórica a ele.

Resultados: `falha_confirmada_no_codigo` é uma guarda constante nula identificada no caminho do beacon; `nao_verificado_estaticamente` significa que o padrão não foi reconhecido, nunca aprovação; `fonte_indisponivel` não é zero. A cada novo bundle, revalidar em vez de fixar nomes minificados. O reconhecedor é limitado ao padrão documentado. Os testes de simulação de 09/12 não são testes de produção.

Não corrigir diretamente o arquivo minificado. Localizar a função/configuração no código-fonte, confirmar se a pausa é deliberada, validar o destino e as condições de consentimento já aprovadas, recompilar e testar em homologação. A proposta é tornar o estado explícito (ativo/configurado ou pausado com motivo), evitar endpoint nulo silencioso e monitorar falhas agregadas. Publicação e mudanças no tracking continuam fora desta rotina.

`sendBeacon=true` é enfileiramento no navegador, não confirmação de INSERT. Exigir evidência agregada do recebimento e persistência, deduplicação e vinculação; não enviar pacientes ou conversões de teste em produção. Nunca registrar telefones, mensagens, click IDs ou tokens nos anexos.

O fluxo ADS-01 estava publicado; sua tela de execuções não tinha resultados e as opções de salvar execuções indicavam o padrão Save. Retenção global não foi verificada: a lista vazia não prova zero chamadas. Não havia Error Workflow selecionado. O normalizador aceita JSON/texto e descarta silenciosamente códigos inválidos. Essas condições devem ser revalidadas antes de recomendar alteração.

Foi observado um fluxo PAINEL — API da jornada (banco novo), criado em 06/12. Ele e ADS-01 selecionavam o mesmo alias de conexão Postgres account 2; isso não prova igualdade com a instância Supabase usada em coletas anteriores. Um diagnóstico existente, exclusivamente SELECT e agregado, confirmou em 09/12 cache às 03:03 UTC e 2.708 linhas na view ana_leads_planilha. Não substituir a série histórica ou a planilha autorizada por essa view sem reconciliar origem, cobertura e definição; linhas não equivalem a pessoas únicas. Contagens atuais de ana_ads_clicks não foram revalidadas nessa leitura.

Priorizar a conciliação das bases antigas/atuais por esquema, conexão e cobertura temporal. Revalidar a regra de confirmação de agendamento e manter ML pago/CAC/ROAS bloqueados enquanto ingestão e desfechos não forem confiáveis. Preservar Laboratorial para exames de sangue e a revisão semântica de SEO existente.


## Fonte, build e banco — validação de 10/12/2026

- Repositório identificado: `alexwaltersdorf/total-quality`, base `5903ebfa52f2b4647021b2acc74a220a05f1283e`. `adsClickTracker.ts` depende de `VITE_ADS_CLICK_WEBHOOK_URL`; o passo Build do deploy no GitHub não a injetava explicitamente. O site servido ainda retornava destino nulo em 10/12. Variáveis privadas e origem exata do build não foram inspecionadas; não concluir quando a falha começou.
- Patch local preparado na execução `2026-12-10_062757-correcao-atribuicao`: modo enabled/paused, URL validada, pausa justificada, mapeamento de variáveis do runner, consentimento de marketing antes do beacon. 35 testes passaram; builds ativo sintético e pausado passaram; sem configuração falhou como esperado. TypeScript tem os mesmos 13 diagnósticos na base e no patch. **Não publicado.** Não tratar a proposta local como estado do site.
- VITE_* é público e substituído durante o build. Se Hostinger recompilar, revalidar o mesmo contrato naquele ambiente. Não guardar segredo na URL. Enfileiramento do beacon não comprova persistência; falta homologação integrada antes da ativação autorizada.
- Supabase Studio autenticado em 10/12 06:24 São Paulo: 172 registros em ana_ads_clicks, 105 vinculados, 0 marcados enviados; último em 22/11 22:59:51. Janela diária 20/11–09/12: 4, 9, 3 nos primeiros três dias; nenhum nos 17 dias completos seguintes. Mensagens atuais até 10/12 06:06:55; cache 00:03. Não confundir registros com pessoas e marcador de envio com recibo do Google.
- Trigger ativo `trg_ana_ads_vincula_codigo`: extrai `TQ-([A-HJ-NP-Z2-9]{5})` de mensagem user e vincula registro com phone ainda nulo. Formato com colchetes compatível. Leitura estática não prova fluxo ponta a ponta nem que a linha do clique chegue antes da mensagem.
- Instância física do Studio versus alias Postgres account 2 continua por conciliar. Não fundir séries de bases distintas. Contas de anúncios não foram recoletadas nesta etapa; não calcular perda, custo, CAC ou ROAS com estas contagens. Manter ML pago sem treino até histórico e desfechos reconciliados.
- Nas próximas revisões, verificar se houve publicação efetiva: se a checagem estática não reconhecer o novo código, registrar nao_verificado_estaticamente e inspecionar configuração/recebimento, nunca aprovar por ausência do padrão antigo. Preservar cinco ações totais, HTML e privacidade na origem.
