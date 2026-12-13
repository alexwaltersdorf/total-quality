import json, html, shutil, hashlib, zipfile, re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup

WORK=Path(__file__).resolve().parent
RUN=Path((WORK/'run.txt').read_text(encoding='utf-8'))
ROOT=RUN.parent.parent
SKILL=Path('[caminho local]
NOW=datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat()
e=html.escape

def save_json(name,obj):
    (RUN/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')

def table(headers,rows):
    return '<div class="table-scroll" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+x+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'

template=(SKILL/'assets/modelo-relatorio.html').read_text(encoding='utf-8')
def render(name,title,subtitle,body,nav, cards=''):
    out=template
    for key,value in {'TITLE':title,'SUBTITLE':subtitle,'BODY':body,'NAV':''.join('<li><a href="#'+i+'">'+t+'</a></li>' for i,t in nav),'CARDS':cards,'GENERATED':NOW+' · America/Sao_Paulo'}.items():out=out.replace('{{'+key+'}}',value)
    (RUN/name).write_text(out,encoding='utf-8')

ui={
 'coleta':'2026-12-09','modo':'sessão autorizada Chrome; leitura de configuração; um SELECT agregado existente executado sem alterações',
 'ads01':{'url':'https://n8n-edqm.srv1554023.hstgr.cloud/workflow/g8Fgxc7Kqt2SQgws','nome':'ADS-01 - Captura de clique WhatsApp (site → código)','estado':'Published','endpoint_documentado':'POST /webhook/ads-whatsapp-click','conexao_alias':'Postgres account 2','destino_sql':'ana_ads_clicks','validacao_codigo':'^TQ-[A-HJ-NP-Z2-9]{5}$','codigo_invalido':'continue sem item de saída','insercao':'ON CONFLICT (codigo) DO NOTHING; parâmetros SQL','execucoes':'No executions found','save_success':'Default - Save','save_failed':'Default - Save','retencao_global':'nao_verificada','error_workflow':'- No Workflow -','ordem':'v1 (recommended)','timezone':'Default - America/Sao Paulo'},
 'painel':{'url':'https://n8n-edqm.srv1554023.hstgr.cloud/workflow/88wAoFlfaEkB0rm3','nome':'PAINEL — API da jornada (banco novo)','criado_em_ui':'6 December','estado':'Published','consulta_lida':'SELECT payload FROM ana_jornada_cache LIMIT 1','consulta_executada':False,'conexao_alias':'Postgres account 2'},
 'diagnostico':{'url':'https://n8n-edqm.srv1554023.hstgr.cloud/workflow/saUOU9Q7aDKCqa1n','nome':'DIAG - banco do n8n (leitura)','observado_em':'2026-12-09T23:27:34-03:00','conexao_alias':'Postgres account 2','executado':True,'consulta_revisada_antes':'SELECT de metadados e contagens, sem funções de recálculo, sem DML e sem valores de configuração','funcoes_jornada':2,'tabelas_views':['ana_followup_resultado','ana_jornada_cache','ana_leads_planilha','ana_msgs_contagem'],'cache_gerado_em':'2026-12-09T03:03:00.029Z','linhas_view_ana_leads_planilha':2708,'cron_jornada':1},
 'supabase_studio':{'url':'https://supabase.srv1554023.hstgr.cloud/','estado':'acesso_indisponivel','motivo':'credenciais de autenticação não aceitas nesta sessão; nenhum segredo solicitado ou obtido'},
 'limites':['contagem atual de ana_ads_clicks não coletada','identidade física da conexão Postgres account 2 não reconciliada com a base histórica','nenhuma execução com mensagens/pacientes aberta','nenhum webhook de captura acionado','nenhuma configuração salva/publicada']}
save_json('evidencias-n8n.json',ui)
sql="""-- Proposta de coleta. NÃO EXECUTADA nesta auditoria.
-- Executar na conexão operacional validada, por operador autorizado.
-- Primeiro conferir o esquema. Se divergir, adaptar antes da segunda parte.
BEGIN TRANSACTION READ ONLY;
SET LOCAL statement_timeout = '10s';
SELECT current_database() AS banco, current_schema() AS esquema,
       current_setting('TimeZone') AS fuso, now() AS lido_em;
SELECT table_name,column_name,data_type FROM information_schema.columns
WHERE table_schema='public' AND table_name IN
 ('ana_ads_clicks','ana_meta_cliques','ana_mensagens','ana_jornada_cache','ana_leads_planilha')
ORDER BY table_name,ordinal_position;
COMMIT;

-- Rodar SOMENTE após confirmar os nomes e tipos acima. Não exporta identificadores.
BEGIN TRANSACTION READ ONLY;
SET LOCAL statement_timeout = '10s';
SELECT now() AS lido_em, count(*) AS registros,
       min(clicked_at) AS primeiro_clique,max(clicked_at) AS ultimo_clique,
       count(*) FILTER (WHERE linked_at IS NOT NULL) AS registros_vinculados,
       count(*) FILTER (WHERE conversao_enviada_em IS NOT NULL) AS marcados_enviados
FROM public.ana_ads_clicks;
SELECT (clicked_at AT TIME ZONE 'America/Sao_Paulo')::date AS dia,
       count(*) AS registros,
       count(*) FILTER (WHERE linked_at IS NOT NULL) AS registros_vinculados
FROM public.ana_ads_clicks
WHERE clicked_at >= TIMESTAMPTZ '2026-11-20 00:00:00-03'
  AND clicked_at < TIMESTAMPTZ '2026-12-09 00:00:00-03'
GROUP BY 1 ORDER BY 1;
SELECT count(*) AS mensagens,max(created_at) AS ultima_mensagem
FROM public.ana_mensagens;
SELECT max(gerado_em) AS ultimo_cache FROM public.ana_jornada_cache;
COMMIT;
-- As lacunas não são zeros medidos e não representam pacientes perdidos.
-- reconciliar fonte, cobertura e regra de agendamento antes de CAC/ROAS ou ML.
"""
(RUN/'consultas-pendentes-somente-leitura.sql').write_text(sql,encoding='utf-8')

actions=[
 ['P1 · Correção da captura no site','Confirmado no código cliente; correção proposta','Site + responsável por mensuração','Localizar a função de origem de KO, confirmar se a pausa é deliberada e a política de consentimento. Para modo ativo, configurar o destino validado e impedir build com destino vazio. Em homologação, comprovar código na mensagem, recebimento, persistência e idempotência.','Falha reproduzida sem rede; não publicar o bundle minificado diretamente.'],
 ['P2 · Reconciliar a fonte atual do banco','Pendente de leitura agregada','Dados + n8n','Identificar a base atendida pela conexão atual; revalidar esquema e consultar contagens/datas da atribuição. Conciliar a migração com a série anterior e com a planilha autorizada.','Cache atual e view com 2.708 linhas não atualizam automaticamente a série histórica.'],
 ['P3 · Tornar falhas de captura observáveis','Proposta','n8n + site','Registrar contagens de payload rejeitado, falha de persistência e ingestão por dia, sem dados individuais. Definir tratamento de erro e retenção adequada; validar sem enviar mensagens.','Normalizador descarta códigos inválidos; não há Error Workflow selecionado.'],
 ['P4 · Revalidar resultado comercial antes de otimizar mídia','Pendente','Mídia + dados + recepção','Separar intenção de contato, mensagem recebida e agendamento confirmado. Reconciliar ao menos sete dias completos após a restauração; manter CAC/ROAS sem cálculo enquanto faltarem vínculos e receita válida.','Não extrapolar os custos ou as conversões da coleta de 06/12 para 09/12.'],
 ['P5 · Checagem recorrente da captura','Implementado localmente','Rotina semanal de SEO','Executar audit_site_attribution.py em cada revisão; incorporar HTML, hashes e achado às cinco prioridades totais. Resultado desconhecido exige inspeção.','Skill instalada e cópia atualizadas; automação existente continua responsável pela execução.']]
save_json('acoes.json',[dict(zip(['prioridade','estado','responsavel','criterio_conclusao','evidencia_limite'],a)) for a in actions])

body='''<h2 id="resumo">Resumo executivo</h2>
<p><strong>Há uma falha verificável no caminho de atribuição do site: o endereço de envio está nulo.</strong> O código público gera uma referência TQ, mas a função responsável por enviá-la retorna antes do transporte. A função que prepara a mensagem do WhatsApp só acrescenta a referência quando esse envio é enfileirado; portanto, neste caminho, a mensagem segue sem o código.</p>
<p>Isso explica como o contato pode continuar chegando à clínica sem a referência necessária à atribuição. <strong>Não comprova perda de pacientes, não quantifica impacto financeiro e não estabelece a data inicial da falha.</strong> É uma causa técnica confirmada no componente cliente, ainda sem validação completa de todos os caminhos até o banco.</p>
<p>A configuração do ADS-01 está publicada. Um diagnóstico agregado do n8n respondeu e mostrou cache atualizado em 09/12. A checagem recorrente do site foi instalada localmente na skill; a correção do tracking permanece proposta.</p>
<h2 id="caminho">Onde a ligação se interrompe</h2>
<div class="cards"><div class="card"><span class="label">1 · Origem</span><span class="value">Capturada</span><span class="note">O bundle contém leitura de gclid, gbraid, wbraid e UTMs. Presença de código, não prova de cada visita.</span></div><div class="card attention"><span class="label">2 · Envio ao n8n</span><span class="value">Destino nulo</span><span class="note">KO retorna null; ZO retorna false antes de sendBeacon.</span></div><div class="card attention"><span class="label">3 · Mensagem</span><span class="value">Sem referência</span><span class="note">iE deixa o texto sem código quando ZO retorna false.</span></div><div class="card"><span class="label">4 · Persistência e vínculo</span><span class="value">Pendente</span><span class="note">Não foi coletada uma contagem atual de ana_ads_clicks nem testada gravação em produção.</span></div></div>
<h2 id="evidencias">Evidência técnica</h2>
<p>Arquivo lido em 09/12: <a href="https://totalquality.med.br/assets/index-BhrtjzYg.js">bundle público index-BhrtjzYg.js</a>. Os nomes abaixo são minificados e podem mudar em outro build. A checagem semanal reavalia o arquivo publicado.</p>
<pre>function KO(){return null}

// Trecho do comportamento publicado, apresentado com espaçamento:
const destino = KO();
if (!destino || !codigoValido || !navigator.sendBeacon) return false;

// A montagem observada só inclui o código quando ZO retorna true:
return ZO(codigo, origem) ? texto + "\\n\\n[" + codigo + "]" : texto;</pre>
<p>O trecho formatado resume o comportamento; o original está em <a href="testes/trechos-publicados.js">trechos-publicados.js</a>. O destino constante nulo torna o envio impossível nesse caminho, independentemente de um código válido. A aplicação também contém rotas próprias <code>lead.create</code>, <code>conversion.track</code> e <code>analytics.track</code>; seus serviços internos não foram auditados nesta etapa.</p>
<p>As respostas públicas do proxy <code>/metrics/?id=GTM-WLR7JD57</code> e do loader do Google retornaram HTTP 200. Não foram encontradas nelas as strings literais do webhook, host n8n ou referência TQ. Essa busca literal <strong>não exclui</strong> mecanismos alternativos, código codificado ou outro destino. Presença do GTM não valida a atribuição até o banco.</p>
<h2 id="n8n">n8n e banco: o que foi confirmado hoje</h2>'''
body+=table(['Verificação','Resultado de 09/12','Interpretação'],[
 ['ADS-01','Published; normalizador e INSERT inspecionados','A publicação não comprova entrada de eventos.'],
 ['Validação','JSON ou texto; regex TQ de cinco caracteres; código inválido usa continue','Entrada fora do contrato pode ser descartada sem erro. Não foi demonstrado que isso ocorreu em tráfego real.'],
 ['Persistência','INSERT em ana_ads_clicks; parâmetros SQL; ON CONFLICT (codigo) DO NOTHING','Configuração lida; não se executou INSERT ou teste de contato.'],
 ['Histórico de execuções','No executions found; salvar sucesso/erro em Default - Save','Sem resultados visíveis. Retenção global não verificada; não interpretar como zero chamadas.'],
 ['Tratamento de erro','Nenhum Error Workflow selecionado','Propor observabilidade sem exportar dados de pacientes.'],
 ['API do painel','Fluxo “banco novo”, criado em 06/12; conexão selecionada Postgres account 2','ADS-01 usa o mesmo alias. Não foi confirmada a identidade física com o Supabase histórico.'],
 ['Diagnóstico agregado existente','2 funções de jornada; quatro tabelas/views esperadas; 1 job diário','Um SELECT existente e revisado foi executado; sem alterações de consulta, fluxos ou dados.'],
 ['Atualidade do cache','2026-12-09 03:03:00 UTC = 09/12 00:03 em São Paulo','A conexão responde e o cache avançou; isso não mede a ingestão dos cliques Google.'],
 ['View ana_leads_planilha','2.708 linhas','Contagem de linhas da view, não pacientes únicos e não a planilha Google original.'],
 ['Supabase Studio','Autenticação indisponível nesta sessão','Não foi consultada a tabela de atribuição por essa interface.']])
body+='''<h2 id="historico">Relação com a coleta de 06/12</h2>
<p>A coleta anterior registrou 172 linhas no Google, com último clique em 22/11 às 22:59 de São Paulo e 13 dias completos sem novos registros até 05/12. Esses valores continuam <strong>históricos</strong>. Não foram atualizados para 09/12 e não foram convertidos em uma lacuna presumida maior.</p>
<p>Hoje há evidência de cache mais recente na conexão do n8n, além da falha no cliente web. Antes de comparar as bases, deve-se confirmar a identidade da conexão, a migração e o esquema. Não é correto substituir a série anterior com as 2.708 linhas da view ou inferir que a migração iniciou a falha.</p>
<p>Os gastos, conversões e avisos das contas de mídia permanecem no <a href="../2026-12-05_235819-semanal/relatorio-semanal.html">relatório semanal de 06/12</a>. Esta extensão não realizou uma nova coleta de Google Ads, Meta Ads, GA4 ou GSC.</p>
<h2 id="testes">Testes realizados</h2>
<p><strong>14 verificações locais passaram:</strong> sete testes do reconhecedor estático e sete reproduções isoladas dos trechos publicados. O transporte foi substituído por uma função simulada; não houve tráfego ao webhook, envio de WhatsApp, conversão ou gravação de lead.</p>'''
testdata=json.loads((RUN/'testes/reproducao.json').read_text(encoding='utf-8'))
body+=table(['Caso de reprodução','Resultado'],[[e(t['name']),'Passou'] for t in testdata['tests']])
body+='''<p>O cenário com destino configurado é uma <strong>hipótese testada localmente</strong>. Prova que a guarda nula bloqueia o caminho e que o texto recebe o código sob transporte simulado. Não prova disponibilidade do servidor, permissão de tratamento, persistência, entrega de mensagem ou conversão reconhecida pelo Google.</p>
<p>Segundo a <a href="https://developer.mozilla.org/en-US/docs/Web/API/Navigator/sendBeacon">documentação do sendBeacon</a>, retorno true indica enfileiramento. Na <a href="https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/">documentação do Webhook n8n</a>, resposta imediata e resposta ao final do fluxo são modos diferentes. Nenhum desses sinais deve ser tratado isoladamente como confirmação de agendamento.</p>
<h2 id="correcao">Correção proposta, pronta para revisão</h2>
<ol><li>Localizar no repositório do site a função que se tornou KO e verificar por que o destino está nulo: configuração de build ausente, pausa deliberada ou mudança de arquitetura. O código-fonte do site não está nesta auditoria.</li>
<li>Definir estado explícito: <strong>ativo com destino válido</strong> ou <strong>pausado com motivo registrado</strong>. Para modo ativo, falhar a validação do build se o destino estiver vazio. Não inventar nome de variável de ambiente.</li>
<li>Validar o endpoint de produção documentado no ADS-01 e as condições já aprovadas de consentimento. No modo ativo, o resolvedor deve retornar esse destino. Não editar diretamente o arquivo minificado.</li>
<li>Em homologação, testar código na mensagem, payload aceito, persistência única, vínculo e falhas de rede. Não confundir retorno de sendBeacon com recebimento. Registrar somente contagens e erros técnicos, sem identificadores pessoais.</li>
<li>Publicação posterior requer autorização específica para alterar o site/tracking. Depois, validar por leitura agregada a retomada e sete dias completos comparáveis. Não preencher retroativamente origem desconhecida nem reenviar conversões em massa.</li></ol>
<pre>ANTES (observado): resolvedor do destino → null
DEPOIS (proposto, modo ativo): resolvedor → endpoint validado do ADS-01
PAUSA DELIBERADA: estado explícito e motivo; relatório marca captura pausada
GUARDA DE BUILD: modo ativo + destino ausente → impedir publicação</pre>
<p><a href="consultas-pendentes-somente-leitura.sql">Consultas agregadas preparadas</a>: primeiro validar esquema/conexão; depois ler datas e contagens. Elas não foram executadas nesta etapa. Nenhuma recuperação de dados ou correção de produção foi realizada.</p>
<h2 id="acoes">Cinco ações desta investigação</h2>'''
body+=table(['Prioridade','Estado','Responsável sugerido','Critério de conclusão','Evidência / limite'],actions)
body+='''<h2 id="rotina">Incorporação às revisões semanais e ML</h2>
<p>A skill instalada e sua cópia local foram atualizadas com <code>audit_site_attribution.py</code>. O módulo lê a home e scripts públicos do domínio autorizado, procura o bloqueio documentado e produz HTML/JSON com hashes. Não executa código remoto nem envia eventos. Se a estrutura mudar e o padrão não for reconhecido, o resultado será “não verificado estaticamente”, nunca uma aprovação automática.</p>
<p>A rotina existente de domingo às 00:00 continua sendo usada. Nenhuma segunda automação foi criada; a atualização atua pela skill que ela já referencia. A execução futura desta nova checagem ainda não ocorreu. O <a href="plano-90-dias.html">plano de 90 dias</a> preserva 01/11/2026–29/01/2027 e atualiza a prioridade de atribuição, mantendo as outras prioridades de SEO.</p>
<p><strong>Não foi treinado um novo modelo de mídia paga.</strong> A fonte atual de atribuição precisa ser reconciliada. A rotina mantém os critérios de amostra, validação temporal e comparação com referências simples já definidos; não gera previsão de ranking, CAC ou ROAS sem dados elegíveis. A checagem é uma regra de engenharia, não um modelo de Machine Learning.</p>
<h2 id="fontes">Fontes, cobertura e limitações</h2>'''
body+=table(['Fonte','Uso nesta extensão','Arquivo / acesso'],[
 ['Site público','HTML, bundle principal e loaders GTM lidos em 09/12','<a href="publico/fontes.json">Fontes e hashes</a> · <a href="publico/gtm-fontes.json">Loaders GTM</a>'],
 ['n8n autorizado','ADS-01, API do painel e diagnóstico SELECT existente','<a href="evidencias-n8n.json">Registro estruturado da observação</a>'],
 ['Supabase Studio','Tentativa sem acesso; não renovou contagens','Limitação nova desta sessão; sem solicitação de senha.'],
 ['Hostinger','Skill consultada; ferramentas de infraestrutura não expostas; n8n usado como caminho autorizado','Não foi auditado hPanel, servidor, credenciais ou configuração de rede.'],
 ['Google Ads / Meta / GA4 / GSC','Dados de 06/12 usados apenas como contexto','Nenhuma métrica dessas contas foi recoletada hoje.'],
 ['Código-fonte do site / histórico de deploy','Não acessado','Não se sabe quando nem por que o resolvedor passou a retornar null.'],
 ['Sem teste transacional em produção','Nenhum lead, mensagem ou conversão de teste','Cadeia completa e impacto quantitativo permanecem pendentes.'],
 ['Conceito de sendBeacon / Webhook','Documentação oficial MDN e n8n consultada em 09/12','Links na seção de testes.']])
body+='''<p>Não foram lidas ou exportadas conversas individuais, nomes, telefones, emails ou click IDs. A contagem da view não deve ser interpretada como perfis clínicos, diagnóstico ou público de campanha. Exames de sangue continuam classificados como Laboratorial.</p>
<p><a href="verificacao-site/verificacao-atribuicao.html">Abrir verificação estática em HTML</a> · <a href="testes/reproducao.json">Resultados da reprodução</a> · <a href="implementacao-local.json">Instalação local</a> · <a href="evidencias.zip">ZIP de evidências</a></p>'''
cards='<div class="cards">'+''.join('<div class="card '+c+'"><span class="label">'+l+'</span><span class="value">'+v+'</span><span class="note">'+n+'</span></div>' for l,v,n,c in [
 ('Captura do site','Falha confirmada','No caminho cliente inspecionado','attention'),('Verificações locais','14 / 14','Sem chamadas reais de teste',''),('Cache do n8n','09/12','Atualidade não prova atribuição',''),('Mudanças em produção','Nenhuma','Checagem incorporada à skill local','')])+'</div>'
render('relatorio-diagnostico-atribuicao.html','Diagnóstico da atribuição · site → WhatsApp','09/12/2026 · Total Quality · Continuação da auditoria de aquisição paga',body,[('resumo','Resumo'),('caminho','Caminho'),('evidencias','Falha'),('n8n','n8n e banco'),('historico','Comparação'),('testes','Testes'),('correcao','Correção proposta'),('acoes','Ações'),('rotina','Rotina semanal'),('fontes','Fontes e limites')],cards)

# Preservar o estado anterior antes de atualizar os pontos de entrada locais.
for name in ['index.html','ultima-coleta.json','plano-90-dias.html']:
    dest=RUN/'estado-anterior'/name;dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():raise RuntimeError('Entrega já consolidada: não reexecutar sobre o mesmo histórico.')
    shutil.copy2(ROOT/name,dest)

plan=BeautifulSoup((ROOT/'plano-90-dias.html').read_text(encoding='utf-8'),'html.parser')
for row in plan.select('tr'):
    cells=row.find_all('td')
    if cells and 'P1 ·' in cells[0].get_text():
        cells[1].string='Site + dados + n8n · revisão em 09/12; correção pendente de autorização e validação'
        cells[2].string='Falha de destino nulo no cliente identificada e reproduzida localmente. Corrigir na origem após validar pausa deliberada/consentimento; comprovar persistência em homologação; reconciliar conexão/banco atual e sete dias completos de registros/vínculos. Contatos e agendamentos são estágios separados. Checagem pública adicionada à skill.'
for tag in plan.find_all(['title','h1']):
    if '06/12' in tag.get_text():tag.string=tag.get_text().replace('06/12','09/12')
for p in plan.find_all('p'):
    if p.get_text().startswith('Atualização de 06/12.'):
        p.string='Atualização de 09/12. O horizonte não foi reiniciado. Atribuição: causa no componente cliente confirmada; correção externa proposta. Checagem recorrente implementada localmente.'
section=BeautifulSoup('<section id="adendo-atribuicao"><h2>Continuação técnica de 09/12</h2><p>As cinco prioridades acima foram preservadas. A primeira incorpora o diagnóstico do destino nulo; não se acrescentou uma sexta prioridade. Modelagem e aumento de verba dependem da reconciliação da medição.</p><p><a href="relatorio-diagnostico-atribuicao.html">Diagnóstico e evidências</a></p></section>','html.parser')
plan.main.append(section)
# Tornar links antigos corretos na nova pasta de histórico.
for a in plan.find_all('a',href=True):
    h=a['href']
    if h=='historico/2026-12-05_235819-semanal/relatorio-semanal.html':a['href']='../2026-12-05_235819-semanal/relatorio-semanal.html'
    elif h=='relatorio-semanal.html':a['href']='../2026-12-05_235819-semanal/relatorio-semanal.html'
    elif h=='experimentos-seo.json':a['href']='../../experimentos-seo.json'
for span in plan.select('footer span'):
    if '2026-12-06T' in span.get_text():span.string=NOW
(RUN/'plano-90-dias.html').write_text(str(plan),encoding='utf-8')
rootplan=BeautifulSoup(str(plan),'html.parser')
for a in rootplan.find_all('a',href=True):
    h=a['href']
    if h=='relatorio-diagnostico-atribuicao.html':a['href']=f'historico/{RUN.name}/relatorio-diagnostico-atribuicao.html'
    elif h=='../2026-12-05_235819-semanal/relatorio-semanal.html':a['href']='historico/2026-12-05_235819-semanal/relatorio-semanal.html'
    elif h=='../../experimentos-seo.json':a['href']='experimentos-seo.json'
(ROOT/'plano-90-dias.html').write_text(str(rootplan),encoding='utf-8')

pointer=json.loads((ROOT/'ultima-coleta.json').read_text(encoding='utf-8'))
new={'run_id':RUN.name,'data_referencia':'2026-12-09','consolidado_em':NOW,'diretorio':str(RUN),'relatorio':str(RUN/'relatorio-diagnostico-atribuicao.html'),'tipo':'diagnostico_atribuicao_cliente','status':'falha_cliente_confirmada_correcao_proposta_guard_local_instalado','formato_relatorio':'html','plano_90_dias':str(RUN/'plano-90-dias.html'),'zip_evidencias':str(RUN/'evidencias.zip')}
pointer.update(new);pointer['ultimo_diagnostico_atribuicao']=new
(ROOT/'ultima-coleta.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8')
index=BeautifulSoup((ROOT/'index.html').read_text(encoding='utf-8'),'html.parser')
block=BeautifulSoup(f'<section id="diagnostico-20261209"><h2>09/12/2026 · Diagnóstico da atribuição</h2><p><strong>Falha no cliente confirmada:</strong> destino de envio nulo impede referência TQ neste caminho. Checagem incorporada localmente à skill; correção do tracking proposta.</p><p><a href="historico/{RUN.name}/relatorio-diagnostico-atribuicao.html">Abrir o diagnóstico HTML mais recente</a> · <a href="historico/{RUN.name}/plano-90-dias.html">Plano de 90 dias atualizado</a> · <a href="historico/{RUN.name}/evidencias.zip">Evidências</a></p></section>','html.parser')
index.main.insert(0,block)
for a in index.find_all('a'):
    if a.get_text()=='Abrir relatório mais recente':a.string='Abrir coleta semanal de 29/11 (histórica)'
(ROOT/'index.html').write_text(str(index),encoding='utf-8')

# Cópia reprodutível do módulo e do protocolo; testes sem payloads de pacientes.
for rel in ['SKILL.md','references/aquisicao-paga-e-jornada.md','scripts/audit_site_attribution.py','tests/test_audit_site_attribution.py']:
    dest=RUN/'skill-atualizada'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(SKILL/rel,dest)
for name in ['collect_public.py','audit_site_attribution.py','test_audit_site_attribution.py','reproduce-offline.cjs','build_report.py','install_guard.py']:
    dest=RUN/'scripts-execucao'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(WORK/name,dest)
save_json('configuracao.json',{'run':RUN.name,'data':'2026-12-09','timezone':'America/Sao_Paulo','objetivo':'rastrear falha de atribuição; preparar correção e incorporar verificação semanal','escopo':'leitura externa; arquivos locais; sem publicação','metricas_midia':'nao_recoletadas','supabase_ads_atual':'nao_medido','ml_novo':'nao_treinado','consentimento_producao':'nao_alterado'})
save_json('observacoes.json',{'conclusao':'destino constante nulo interrompe o caminho de beacon e a referência na mensagem','confianca':'confirmada no componente cliente com reprodução local','causa_configuracao_origem':'nao_verificada','data_inicio_falha':'nao_verificada','perda_pacientes':'nao_quantificavel','retomada_atribuicao_no_banco':'nao_verificada','checagem_semanal':'instalada_localmente','correcao_producao':'proposta_nao_aplicada'})
print(json.dumps({'relatorio':str(RUN/'relatorio-diagnostico-atribuicao.html'),'plano':str(RUN/'plano-90-dias.html'),'pointer':str(ROOT/'ultima-coleta.json')},ensure_ascii=False))
