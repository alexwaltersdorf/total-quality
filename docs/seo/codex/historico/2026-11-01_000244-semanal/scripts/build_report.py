from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin, urlsplit, unquote
from html import escape as esc
from html.parser import HTMLParser
from zipfile import ZipFile, ZIP_DEFLATED
import json, csv, io, re, hashlib, shutil, runpy, xml.etree.ElementTree as ET

ROOT = Path('outputs/seo-total-quality').resolve()
R = Path(Path('work/seo-weekly-20261101/run.txt').read_text()).resolve()
S = Path('[caminho local]
NOW = datetime.now(timezone(timedelta(hours=-3))).isoformat()
RUN = R.name
CONFIG = 'tq-semanal-20261101-gsc-ga4-publico-ml-v1'

def read(p):
    b=Path(p).read_bytes()
    try: return b.decode('utf-8-sig')
    except UnicodeDecodeError: return b.decode('cp1252')
def obj(p): return json.loads(read(p))
def save(p, value): Path(p).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf8')
def csvread(p): return list(csv.DictReader(io.StringIO(read(p))))
def csvwrite(p, rows, fields=None):
    with Path(p).open('w', encoding='utf-8-sig', newline='') as h:
        w=csv.DictWriter(h, fieldnames=fields or list(rows[0])); w.writeheader(); w.writerows(rows)
def h(x): return esc(str(x))
def n(x, decimals=0):
    if x is None or x=='': return '—'
    return f'{float(x):,.{decimals}f}'.replace(',', '@').replace('.', ',').replace('@', '.')
def pct(a,b): return f'{n((a/b-1)*100,1)}%' if b else 'sem base'
def a(url, label): return f'<a href="{h(url)}">{h(label)}</a>'
def table(headers, rows):
    return '<div class="table-scroll" tabindex="0"><table><thead><tr>'+''.join(f'<th scope="col">{h(x)}</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def section(id, title, content): return f'<section id="{id}"><h2>{h(title)}</h2>{content}</section>'
def par(s): return '<p>'+s+'</p>'
def sources(*files): return '<p class="source">Evidência: '+ ' · '.join(a(f,Path(f).name) for f in files)+'.</p>'

public=obj(R/'auditoria-http.json'); core=public[:12]
follow=obj(R/'auditoria-seguimento.json'); detail=obj(R/'auditoria-concorrentes-detalhe.json')
gsc=obj(R/'gsc-resumo.json'); periods=obj(R/'painel-periodos.json'); ml=obj(R/'modelos/resultados-modelos.json')
queries=csvread(R/'dados-agregados/gsc-queries.csv'); pages=csvread(R/'dados-agregados/gsc-pages.csv')
queries7=csvread(R/'evidencias/gsc7/Consultas.csv')
daily=csvread(R/'dados-agregados/panel-daily.csv')
for row in daily:
    for k in row:
        if k!='date': row[k]=int(row[k])
keywords=csvread(S/'assets/palavras-chave.csv')
assert len(keywords)==25 and len(core)==12
pmap={p['Páginas principais']:p for p in pages}
qmap={p['Top consultas'].casefold():p for p in queries}
qmap7={p['Top consultas'].casefold():p for p in queries7}
prefix='Últimos 28 dias '; prev='28 dias anteriores '

# Preserve query spelling; only letter case is ignored for matching to the export.
qrows=[]
for k in keywords:
    qr=qmap.get(k['keyword_original'].casefold()); qw=qmap7.get(k['keyword_original'].casefold())
    row={**k, 'consulta_gsc':qr['Top consultas'] if qr else '', 'estado_gsc':'observada_na_exportacao' if qr else 'nao_observada_na_exportacao', 'metodo_correspondencia':'casefold; acentos, espaços e pontuação preservados', 'ranking_local_status':'nao_medido', 'ranking_local_posicao':''}
    for label, raw, curr, old in [('28',qr,prefix,prev),('7',qw,'Últimos 7 dias ','7 dias anteriores ')]:
        for source,key in [('Cliques','cliques'),('Impressões','impressoes'),('CTR','ctr'),('Posição','posicao_media')]:
            row[f'{key}_{label}_atual']=raw[curr+source] if raw else ''
            row[f'{key}_{label}_anterior']=raw[old+source] if raw else ''
    qrows.append(row)
csvwrite(R/'consultas-25.csv', qrows)

headers=next(csv.reader(io.StringIO(read(S/'assets/modelo-observacoes.csv'))))
obs=[]
for k in keywords:
    for channel in ['organico','pacote_local','maps']:
        row={x:'' for x in headers}
        row.update(run_id=RUN,observacao_id=k['keyword_id']+'-'+channel,config_id=CONFIG,coletado_em=NOW,fuso_coleta='America/Sao_Paulo',data_referencia='2026-11-01',motor='Google',ferramenta='auditoria_fontes',fonte_tipo='auditoria_sem_ranking_local',keyword_original=k['keyword_original'],keyword_normalizada=k['keyword_normalizada'],cluster_servico=k['cluster_servico'],pais='BR',metodo_localizacao='nao_medido',idioma='pt-BR',canal=channel,alvo_id='total-quality',empresa_id='TQ',url=k['url_alvo'],status='nao_medido',presenca_serp='nao_medida',evidencia_arquivo='evidencias/ubersuggest-rastreio.json',evidencia_resumo='Nenhuma posição local válida para esta consulta e canal nesta execução.',notas='GSC é média agregada; Ubersuggest mistura Brasil e Caraguatatuba, com 40 pendências. Não há observação local equivalente documentada.')
        obs.append(row)
csvwrite(R/'observacoes.csv',obs,headers)

# Official GA4 UI transcriptions; never equate click events with unique contacts.
ga={'property_id':'294418772','property':'totalqualitymedicina','sampling':'interface informa 100% dos dados disponíveis','definition_status':'nome e contagem do evento verificados; acionamento e atribuição ponta a ponta não auditados',
    '28':{'dates':['2026-10-02','2026-10-29'],'previous':['2026-09-04','2026-10-01'],'sessions':[449,593],'organic_sessions':[106,134],'organic_engaged':[89,104],'whatsapp_click':[425,402],'organic_whatsapp_click':[116,97],'source':'evidencias/ga4-whatsapp28.json'},
    '7':{'dates':['2026-10-23','2026-10-29'],'previous':['2026-10-16','2026-10-22'],'sessions':[91,65],'organic_sessions':[16,40],'organic_engaged':[12,36],'whatsapp_click':[73,74],'organic_whatsapp_click':[17,50],'source':'evidencias/ga4-whatsapp7.json'},
    'received_contacts_attributed_to_seo':None,'scheduled_attributed_to_seo':None,'verified_revenue':None,'timezone':'não revalidado nas configurações da propriedade; datas civis da interface'}
save(R/'ga4-resumo.json',ga)

national=[{'consulta':'laboratorio caraguatatuba','posicao_fornecedor':3,'url':'https://totalquality.med.br/'}, {'consulta':'laboratórios em caraguatatuba','posicao_fornecedor':4,'url':'https://totalquality.med.br/'}, {'consulta':'ultrassom caraguatatuba','posicao_fornecedor':4,'url':'https://totalquality.med.br/checkup'}]
for x in national: x.update(local='Brasil',idioma='Português',dispositivo='Desktop',atualizacao_interface='26/10/2026 04:23; fuso não confirmado',profundidade=None,status='observacao_fornecedor_com_ressalvas',ranking_caraguatatuba=False)
save(R/'ubersuggest-observacoes-nacionais.json',national)

old_path=ROOT/'historico/2026-10-18_000439-semanal/auditoria-http.json'
old=obj(old_path) if old_path.exists() else []
if isinstance(old,dict): old=old.get('paginas',old.get('resultados',[]))
oldmap={p.get('url_solicitada',p.get('url','')):p for p in old}
home_links={urljoin(core[0]['url_final'],x).split('#')[0] for x in core[0]['links']}
pageaudit=[]
for p in core:
    u=p['url_solicitada']; g=pmap.get(u); prior=oldmap.get(u,{})
    pageaudit.append({'url':u,'status_http':p.get('status_http'),'titulo':p.get('titulo'),'h1':' | '.join(p.get('h1',[])),'canonical':' | '.join(p.get('canonical',[])),'robots':' | '.join(p.get('meta_robots',[])),'link_home':u in home_links if u!=core[0]['url_solicitada'] else None,'titulo_18out':prior.get('titulo',''),'cliques28':int(g[prefix+'Cliques']) if g else None,'cliques28_anterior':int(g[prev+'Cliques']) if g else None,'impressoes28':int(g[prefix+'Impressões']) if g else None,'evidencia':p['evidencia_arquivo']})
csvwrite(R/'paginas-12.csv',pageaudit)

comp=obj(ROOT/'historico/2026-10-12_020305-inicial/concorrentes-cadastro-herdado.json')
comp_notes={
 'C01':('Laboratorial: oferta local publicada revalidada','Sumaré e Porto Novo, Caraguatatuba; modalidades além de análises clínicas não confirmadas nesta leitura.'),
 'C02':('Oferta de rede; unidade local não revalidada hoje','Loja acessível; cadastro anterior aponta unidade em Caraguatatuba, mas esta leitura da loja não a confirma.'),
 'C03':('Laboratorial: oferta local publicada revalidada','Av. Pernambuco, 449, Jardim Primavera, Caraguatatuba.'),
 'C04':('Oferta de rede; confirmação local pendente','Home identifica rede e Taubaté. EEG, espirometria e ECG ocupacionais não confirmados para a unidade local.'),
 'C05':('Laboratorial e toxicológico: oferta local revalidada','Rua Taubaté, 48, Sumaré. Falha inicial de charset recuperada; não era indisponibilidade do site.'),
 'C06':('Laboratorial: oferta local publicada revalidada','Unidades de Caraguatatuba publicadas no site; outros exames dependem de confirmação por unidade.'),
 'C07':('Tomografia, raio-X e ultrassonografia: oferta local revalidada','Página específica de Caraguatatuba lista modalidades e endereço Av. Presidente Castelo Branco, 248. Também declara mamografia.'),
 'C08':('Oferta publicada; unidade local a validar','Home menciona ultrassom, Doppler e raio-X; vínculo com unidade de Caraguatatuba não confirmado nesta leitura.'),
 'C09':('Unidade local publicada; modalidades parcialmente verificadas','Home local e ultrassom observados. Página de exames retornou 406; MAPA, Holter e ECG permanecem dependentes de confirmação específica.'),
 'C10':('Erro de coleta; evidência anterior preservada','Falha DNS no ambiente de coleta. Não significa fechamento nem ausência de serviço; OCT não comprova tomografia computadorizada.')}
revalidated={'C01':['laboratorio'],'C03':['laboratorio'],'C05':['laboratorio','toxicologico'],'C06':['laboratorio'],'C07':['tomografia','raio_x','ultrassonografia'],'C09':['ultrassonografia']}
for c in comp['empresas']:
    source=next((f for f in follow if f['url_solicitada']==c['dominio']),{})
    if c['empresa_id']=='C05':source=detail[0]
    if c['empresa_id']=='C07':source=detail[1]
    c['revisao_2026_11_01']={'estado':comp_notes[c['empresa_id']][0],'nota':comp_notes[c['empresa_id']][1],'url':source.get('url_solicitada',c['dominio']),'evidencia':source.get('evidencia_arquivo','auditoria-seguimento.json'),'status_http':source.get('status_http'),'erro':source.get('erro_coleta'),'ranking':'nao_medido'}
    for sv in c['servicos']:
        sv['estado_herdado_2026_10_11']=sv['estado_evidencia']
        if sv['cluster_servico'] in revalidated.get(c['empresa_id'],[]):
            sv.update(estado_evidencia='oferta_local_publicada',data_consulta_efetiva='2026-11-01',origem='leitura_publica_atual',fonte_url=source.get('url_solicitada',c['dominio']))
        else: sv['revalidacao_atual']='pendente; estado anterior não equivale a verificação atual'
comp['revisado_em']=NOW
save(R/'concorrentes-cadastro.json',comp)

actions=[
 {'id':'A1','prioridade':'P1','acao':'Reconciliar origem, eventos e etapas do atendimento','evidencia':'GSC semanal +15,9% cliques; GA4 orgânico −60% sessões e −66% whatsapp_click. Painel: 9 dias com etapas não monotônicas; 165 escaladas abertas na fotografia de 31/10.','pagina_exame':'Todas as páginas de entrada e jornada da Ana','responsavel':'Analytics + responsável n8n + recepção','prazo':'1–7 dias','criterio':'Dicionário de eventos/etapas versionado; origem e consentimento testados com dados sintéticos; casos não monotônicos explicados; escaladas com responsável e desfecho agregado. Medir contato recebido e agendamento separadamente.','fonte':'ga4-resumo.json; modelos/resultados-modelos.json; evidencias/painel-inicial.json'},
 {'id':'A2','prioridade':'P1','acao':'Confirmar e alinhar a disponibilidade de mamografia','evidencia':'Site e página de mamografia anunciam oferta; painel classifica 4 pedidos como exame indisponível em 02–31/10. A página teve 3 cliques no GSC em 02–29/10.','pagina_exame':'Home, /exames/mamografia, base da Ana e classificador do painel','responsavel':'Gestão clínica + responsável pela base da Ana + conteúdo','prazo':'1–3 dias','criterio':'Gestão documenta se realiza, encaminha ou não oferece; páginas, respostas e classificação passam a refletir a mesma regra, com teste de atendimento.','fonte':'auditoria-http.json; auditoria-seguimento.json; evidencias/painel-inicial.json'},
 {'id':'A3','prioridade':'P1','acao':'Corrigir cadastro de sitemap e revisar URLs antigas','evidencia':'Artigo enviado como sitemap: erro HTML, 0 páginas. GSC lista 14 soft 404 antigos; /medicos já devolve 410, mas /login termina na home.','pagina_exame':'Sitemaps GSC; /login, /medicos e demais exemplos antigos','responsavel':'Desenvolvimento web + SEO','prazo':'1–7 dias','criterio':'Cadastro utiliza sitemap XML válido; URLs antigas têm destino equivalente ou resposta de remoção justificada; nova inspeção/rastreio confirma processamento. Não remover exclusões normais indiscriminadamente.','fonte':'evidencias/gsc-sitemap-erro.json; auditoria-seguimento.json'},
 {'id':'A4','prioridade':'P2','acao':'Transformar interesse laboratorial em um próximo passo claro','evidencia':'Siglas: 41 cliques novos; EAS: 23.483 impressões e 6 cliques. Cluster exploratório EAS: 10.874 impressões e 1 clique; ligação com vendas ainda não validada.','pagina_exame':'/blog/siglas-exames-laboratoriais, /blog/exame-de-urina-eas-como-coletar e páginas de Laboratorial','responsavel':'Conteúdo + responsável técnico + SEO','prazo':'8–30 dias','criterio':'Revisar títulos/snippets e orientação existente sobre pedido, preparo e próximo passo; manter links já presentes; comparar consultas e cliques de contato por página em janelas equivalentes, com revisão profissional do conteúdo médico.','fonte':'dados-agregados/gsc-pages.csv; modelos/clusters-consultas.csv; evidencias/seguimento-16.html'},
 {'id':'A5','prioridade':'P2','acao':'Concluir e qualificar a medição local dentro do plano atual','evidencia':'Ubersuggest: 47/125 palavras, 40 pendentes, 5/5 concorrentes nacionais. Nenhuma posição local válida para as 25 consultas nesta execução.','pagina_exame':'25 consultas originais/extensões e cadastro de 10 concorrentes','responsavel':'SEO local','prazo':'8–30 dias','criterio':'Confirmar localização, dispositivo, profundidade e atualização; manter grafias; revisar os 5 slots com foco local. Documentar pacote local e Maps separadamente e manter nao_medido enquanto houver pendência.','fonte':'evidencias/ubersuggest-plano.json; evidencias/ubersuggest-rastreio.json; concorrentes-cadastro.json'}]
csvwrite(R/'acoes-priorizadas.csv',actions)
save(R/'acoes-priorizadas.json',actions)
plan=[
 {'fase':'Dias 1–7 · 01 a 07/11','foco':'Confiabilidade e coerência','entregas':'A1: definições e reconciliação; A2: disponibilidade de mamografia; A3: sitemap e revisão das respostas HTTP. Designar responsáveis pelas pendências de atendimento.','aceite':'Regras documentadas e testes concluídos; sem equiparar clique a agendamento.'},
 {'fase':'Dias 8–30 · 08 a 30/11','foco':'Próximo passo e dados locais','entregas':'A4: conteúdo Laboratorial e clareza do CTA; A5: consultas/localização e concorrentes. Disponibilizar exportação diária agregada da planilha mantendo o filtro compartilhado.','aceite':'28 dias equivalentes por página; origem definida; séries agregadas conciliadas e sem pacientes.'},
 {'fase':'Dias 31–60 · 01 a 30/12','foco':'Avaliar resultados com coortes maduras','entregas':'Reavaliar ações sem misturar janelas sobrepostas. Comparar contatos recebidos e agendamentos com maturação constante. Reexecutar agrupamentos e teste temporal apenas com dados elegíveis.','aceite':'Pelo menos 84 dias completos e ingestão verificada para considerar previsão; 4 blocos temporais, ganho ≥10% e vitória em ≥3/4.'},
 {'fase':'Dias 61–90 · 31/12 a 29/01/2027','foco':'Priorizar investimento por resultado comprovado','entregas':'Revisar páginas/exames com origem reconciliada; avaliar CTR e conversões validadas. Atualizar cadastro local e manter apenas modelos úteis frente às referências simples.','aceite':'Decisões por evidência de demanda e capacidade; projeção rejeitada continua sem publicação até cumprir os critérios.'}]
save(R/'plano-90-dias.json',{'revisao':NOW,'horizonte':['2026-11-01','2027-01-29'],'fases':plan})

sources_data=[
 {'fonte':'Search Console','estado':'coletado','cobertura':'28 e 7 dias comparados; 1.502 consultas; '+str(len(pages))+' páginas; indexação e sitemaps','limite':'Consultas visíveis cobrem apenas 83/344 cliques e 40.854/101.982 impressões. Sem atribuição municipal.','arquivo':'gsc-resumo.json'},
 {'fonte':'GA4','estado':'coletado','cobertura':'Organic Search e whatsapp_click; 28 e 7 dias; 100% dos dados disponíveis segundo a interface','limite':'Acionamento de eventos, fuso administrativo e ligação a contato/agendamento ainda não validados; 10/11 linhas mensais de canais visíveis.','arquivo':'ga4-resumo.json'},
 {'fonte':'Site público','estado':'coletado','cobertura':'12 rotas principais, robots, sitemap, versões de domínio; 14 exemplos soft 404; mamografia e siglas','limite':'HTML recebido; não é auditoria completa de JavaScript, Core Web Vitals nem inspeção individual de todas as URLs.','arquivo':'auditoria-http.json'},
 {'fonte':'Ubersuggest','estado':'coletado_com_pendencias','cobertura':'Plano, 47 palavras, 5 concorrentes, exportação de 5 páginas','limite':'Atualização 26/10; 40 pendências; alerta do fornecedor; resultados numéricos observados são nacionais.','arquivo':'evidencias/ubersuggest-rastreio.json'},
 {'fonte':'Jornada do Paciente','estado':'coletado_agregado','cobertura':'76 dias: 16/08–30/10; 2.092 conversas; total diário conciliado','limite':'Fonte lida em 31/10 00:03; ingestão não verificada; etapas não encadeadas e maturação desigual; sem atribuição SEO.','arquivo':'dados-agregados/metadata.json'},
 {'fonte':'Total_Quality_Leads / Leads','estado':'estrutura_verificada_serie_indisponivel','cobertura':'Cabeçalhos A:H e filtro confirmados; 481/551 linhas exibidas','limite':'Conector indisponível e cópia de cabeçalhos vazia; não exportados registros pessoais. Linhas não equivalem a leads válidos.','arquivo':'evidencias/planilha-cobertura.json'},
 {'fonte':'Concorrentes','estado':'cadastro_revisado','cobertura':'10 empresas preservadas; 10 homes tentadas e 3 detalhes adicionais','limite':'HOC: DNS; Uroproct exames: 406; oferta de rede/unidade pendente explicitada. Nenhum ranking inferido.','arquivo':'concorrentes-cadastro.json'},
 {'fonte':'Maps / pacote local / Perfil da Empresa','estado':'nao_medido','cobertura':'Nenhuma medição localizada válida','limite':'Não há posição nem comparação de avaliações/Perfil da Empresa nesta coleta.','arquivo':'observacoes.csv'}]
save(R/'fontes.json',sources_data)
config={'config_id':CONFIG,'run_id':RUN,'coletado_em':NOW,'fuso_coleta':'America/Sao_Paulo','mercado_alvo':'Caraguatatuba, SP, Brasil','dominio':'https://totalquality.med.br/','skill':str(S),'escopo':'leitura e arquivos locais','gsc_property':'sc-domain:totalquality.med.br','ga4_property':'294418772','gsc_periods':{k:v for k,v in periods.items()},'comparacao':'28 dias completos disponíveis versus 28 anteriores; 7 versus 7; sem comparação anual validada','gsc_scope':'Web; todos os países e dispositivos; sem filtro de consulta/página','gsc_timezone':'datas civis da interface Search Console; fuso da coleta não transforma o fuso da fonte','ga4_timezone':'não revalidado; não unir dados individuais por data entre sistemas','local_ranks':'nao_medido nos três canais','ubersuggest':obj(R/'evidencias/ubersuggest-plano.json'),'panel_read_at':'2026-10-31T00:03:00-03:00','panel_days':76,'sheet_filter_preserved':True,'pii_exported':False,'model_script_sha256':hashlib.sha256((S/'scripts/ml_analysis.py').read_bytes()).hexdigest(),'libraries':ml['libraries'],'model_results':'modelos/resultados-modelos.json','history_comparison':'18/10 parcial: apenas HTTP equivalente; nenhuma variação inferida de coleta incompleta','annual_comparison':'não realizada; cobertura adequada não validada'}
config['gsc_periods']={k:{'start':p['start'],'end':p['end']} for k,p in periods.items()}
save(R/'configuracao.json',config)

# Self-contained dashboard; all daily inputs are anonymous aggregates from the panel.
chart_rows=json.dumps(daily,ensure_ascii=False).replace('</','<\\/')
chart_html='''<div class="callout"><strong>Filtro de datas · volume de conversas de todos os canais</strong><p>As etapas são as atingidas até a leitura da fonte. O filtro não transforma conversas em vendas do SEO.</p><label>De <input type="date" id="date-from" min="2026-08-16" max="2026-10-30" value="2026-10-02"></label> <label>Até <input type="date" id="date-to" min="2026-08-16" max="2026-10-30" value="2026-10-29"></label> <button type="button" id="apply-dates">Aplicar</button><p id="date-summary" aria-live="polite"></p><div id="daily-chart"></div><details><summary>Consultar tabela diária filtrada</summary><div class="table-scroll"><table><thead><tr><th>Data</th><th>Conversas</th><th>Responderam</th><th>Exame identificado</th><th>Falaram de data</th><th>Agendaram</th></tr></thead><tbody id="daily-body"></tbody></table></div></details><noscript>JavaScript desativado. Os totais e comparações continuam disponíveis nas tabelas do relatório e no CSV diário.</noscript></div>'''
chart_js='''<script>
const dailyRows=DATA;
function drawDays(){const from=document.getElementById('date-from').value,to=document.getElementById('date-to').value;const rows=dailyRows.filter(r=>r.date>=from&&r.date<=to);const sum=k=>rows.reduce((s,r)=>s+r[k],0);document.getElementById('date-summary').textContent=rows.length?`${rows.length} dias · ${sum('conversations')} conversas · ${sum('scheduled')} agendamentos registrados até a leitura · sem atribuição ao SEO`:'Selecione um intervalo válido entre 16/08 e 30/10/2026.';const max=Math.max(1,...rows.map(r=>r.conversations)), w=900,base=185,bw=rows.length?820/rows.length:1;let bars=rows.map((r,i)=>`<rect x="${50+i*bw}" y="${base-r.conversations/max*145}" width="${Math.max(1,bw-2)}" height="${r.conversations/max*145}" fill="#09666b"><title>${r.date}: ${r.conversations} conversas</title></rect>`).join('');document.getElementById('daily-chart').innerHTML=`<svg role="img" aria-label="Conversas por dia no período filtrado" viewBox="0 0 900 230" width="100%"><text x="8" y="42" font-size="13">${max}</text><text x="20" y="190" font-size="13">0</text><line x1="48" x2="875" y1="185" y2="185" stroke="#66868b"/>${bars}<text x="50" y="214" font-size="13">${rows[0]?.date||''}</text><text x="780" y="214" font-size="13">${rows.at(-1)?.date||''}</text></svg>`;document.getElementById('daily-body').innerHTML=rows.map(r=>`<tr><td>${r.date}</td><td>${r.conversations}</td><td>${r.replied}</td><td>${r.exam}</td><td>${r.date_discussed}</td><td>${r.scheduled}</td></tr>`).join('');}
document.getElementById('apply-dates').addEventListener('click',drawDays);drawDays();
</script>'''.replace('DATA',chart_rows)

body=[]
body.append(section('resumo','O que mudou e o que decidir',
 par('<strong>A visibilidade orgânica cresceu; a medição comercial ainda precisa de reconciliação.</strong> Em 28 dias, o Google registrou 344 cliques (+16,2%) e 101.982 impressões (+82,7%). O GA4 registrou 106 sessões de Organic Search (−20,9%), enquanto os eventos de clique no WhatsApp desse canal subiram para 116 (+19,6%). São métricas diferentes; a divergência semanal mais forte pede investigação, sem presumir erro de tracking nem aumento de vendas.')+
 par('As oportunidades mais claras estão em <strong>Laboratorial</strong>, especialmente siglas e EAS. O artigo de siglas já tem links e chamada para contato. A prioridade editorial é tornar o próximo passo claro e medir o contato recebido, evitando acrescentar estruturas que já existem.')+
 '<ul><li><strong>Novo problema técnico:</strong> um artigo foi enviado como sitemap; o Search Console registra erro por conteúdo HTML.</li><li><strong>Inconsistência comercial:</strong> mamografia é anunciada no site, mas aparece entre exames indisponíveis no painel. A gestão precisa confirmar a regra.</li><li><strong>Acesso recuperado:</strong> Search Console, GA4 e Ubersuggest foram lidos nesta execução. O Ubersuggest agora informa plano Individual Mensal, com 5 concorrentes; o limite antigo de 2 está desatualizado.</li><li><strong>ML com limites explícitos:</strong> agrupamento de consultas executado. Previsão rejeitada; agrupamento conjunto da planilha e do painel omitido por falta da série agregada da planilha.</li></ul>'+
 par('Princípio aplicado às recomendações: <strong>“O cliente quer clareza para dar o próximo passo.”</strong> Esta execução produz análise e arquivos locais; as cinco ações abaixo ainda são propostas de implementação.')+
 sources('gsc-resumo.json','ga4-resumo.json','modelos/resultados-modelos.json')))

def metric_rows(window):
    g=gsc[window]; z=ga[window]; x=g['atual']; y=g['anterior']
    return [
      ['GSC · cliques',n(x['clicks']),n(y['clicks']),pct(x['clicks'],y['clicks'])],
      ['GSC · impressões',n(x['impressions']),n(y['impressions']),pct(x['impressions'],y['impressions'])],
      ['GSC · CTR',n(x['ctr_pct'],3)+'%',n(y['ctr_pct'],3)+'%',n(x['ctr_pct']-y['ctr_pct'],3)+' p.p.'],
      ['GSC · posição média',('7,8' if window=='28' else '7,6'),('7,8' if window=='28' else '8,0'),'Média agregada; não é ranking local fixo'],
      ['GA4 · sessões orgânicas',n(z['organic_sessions'][0]),n(z['organic_sessions'][1]),pct(*z['organic_sessions'])],
      ['GA4 · sessões orgânicas engajadas',n(z['organic_engaged'][0]),n(z['organic_engaged'][1]),pct(*z['organic_engaged'])],
      ['GA4 · whatsapp_click orgânico',n(z['organic_whatsapp_click'][0]),n(z['organic_whatsapp_click'][1]),pct(*z['organic_whatsapp_click'])],
      ['GA4 · sessões de todos os canais',n(z['sessions'][0]),n(z['sessions'][1]),pct(*z['sessions'])],
      ['GA4 · whatsapp_click, todos os canais',n(z['whatsapp_click'][0]),n(z['whatsapp_click'][1]),pct(*z['whatsapp_click'])]]
body.append(section('indicadores','Indicadores: mensal e sinal semanal',
 par('<strong>28 dias completos disponíveis:</strong> 02–29/10/2026 versus 04/09–01/10/2026. <strong>7 dias:</strong> 23–29/10 versus 16–22/10. Datas civis dos relatórios; o fuso administrativo do GA4 não foi revalidado. A coleta ocorreu em 01/11, America/Sao_Paulo. Não foi feita comparação anual sem cobertura adequada.')+
 '<h3>Janela de 28 dias</h3>'+table(['Indicador','Atual','Anterior','Variação'],metric_rows('28'))+
 '<h3>Sinal de 7 dias</h3>'+table(['Indicador','Atual','Anterior','Variação'],metric_rows('7'))+
 par('<strong>Não somar esses períodos:</strong> os 7 dias fazem parte dos 28. O Search Console mede interações nos resultados de pesquisa; o GA4 registra sessões/eventos que chegam à propriedade. Consentimento, páginas sem medição, atribuição e diferenças de definição são hipóteses a testar. A queda semanal do GA4 não prova, sozinha, queda da demanda.')+
 table(['Etapa comercial','O que foi observado','Conclusão permitida'],[
 ['Visita orgânica','106 sessões em 28 dias; 16 na semana','Tráfego registrado pelo GA4 em Organic Search.'],
 ['Clique para contato','116 eventos whatsapp_click orgânicos em 28 dias; 17 na semana','Contagens de eventos; uma pessoa pode clicar mais de uma vez.'],
 ['Contato recebido','Sem vínculo validado com a origem SEO','Não estimar contatos recebidos a partir de cliques.'],
 ['Agendamento confirmado','Painel declara confirmação na Agenda do Google; sem vínculo SEO','Não atribuir os agendamentos ao SEO.'],
 ['Receita ou exame realizado','Sem medição comercial validada','R$ 0,00 exibido no GA4 não comprova receita real zero.']])+
 sources('evidencias/gsc-28dias.zip','evidencias/gsc-7dias.zip','evidencias/ga4-whatsapp28.json','evidencias/ga4-whatsapp7.json')))

page_top=[]
for p in sorted(pages,key=lambda x:int(x[prefix+'Cliques']),reverse=True)[:20]:
    u=p['Páginas principais'];page_top.append([a(u,urlsplit(u).path or '/'),n(p[prefix+'Cliques'])+' / '+n(p[prev+'Cliques']),n(p[prefix+'Impressões'])+' / '+n(p[prev+'Impressões']),h(p[prefix+'CTR']),n(p[prefix+'Posição'],2)])
body.append(section('paginas','Páginas e oportunidades por exame',
 par('A home caiu de 158 para 144 cliques. O artigo de siglas ganhou 41 cliques, enquanto o de EAS somou 23.483 impressões e 6 cliques. Essa expansão informacional ajuda a explicar a redução do CTR geral, mas não comprova intenção local nem conversão. Hemograma, TGO, TGP e demais exames de sangue permanecem na categoria <strong>Laboratorial</strong>.')+
 table(['Página (20 maiores por cliques atuais)','Cliques atual / anterior','Impressões atual / anterior','CTR atual','Posição média atual'],page_top)+
 par('Ultrassonografia: 12 versus 15 cliques; toxicológico: 9 versus 15; espirometria: 3 versus 10. Holter: 7 versus 3; tomografia: 5 versus 1; raio-X: 5 versus 2. Os volumes pequenos pedem acompanhamento, sem concluir tendência comercial por uma única janela. Priorizar clareza de disponibilidade, preparo validado, forma de atendimento e próximo passo nas páginas existentes.')+
 sources('dados-agregados/gsc-pages.csv','auditoria-seguimento.json')))

qrhtml=[]
for x in qrows:
    exists=bool(x['consulta_gsc']);cp=x['cliques_28_atual'];ip=x['impressoes_28_atual'];oldc=x['cliques_28_anterior'];oldi=x['impressoes_28_anterior']
    qrhtml.append([h(x['keyword_id']+' · '+x['keyword_original']), 'Original' if x['origem']=='original_alex' else 'Extensão',h(x['consulta_gsc']) if exists else 'Não observada na exportação',n(cp)+' / '+n(oldc),n(ip)+' / '+n(oldi),n(x['posicao_media_28_atual'],2) if exists and int(ip)>0 else '—','nao_medido'])
body.append(section('consultas','As 25 consultas preservadas',
 par('As 15 originais e as 10 extensões têm linhas próprias. A correspondência ignora apenas maiúsculas/minúsculas; <strong>acentos, espaços e hífens são preservados</strong>. Métricas de variantes não são transferidas. A posição do GSC é média de todos os locais/dispositivos do relatório, não posição fixa em Caraguatatuba.')+
 par(f'A exportação contém {n(len(queries))} linhas de consultas, com 83 cliques ({n(83/344*100,1)}% do total) e 40.854 impressões ({n(40854/101982*100,1)}%). Uma consulta não observada nesta exportação não comprova ausência no Google. “—” significa dado não disponível, não zero.')+
 table(['Consulta','Origem','Consulta no GSC','Cliques 28d atual / anterior','Impressões 28d atual / anterior','Posição média GSC atual','Ranking em Caraguatatuba'],qrhtml)+
 par('Orgânico localizado, pacote local e Maps permanecem <code>nao_medido</code> para todas as 25 consultas. As 75 observações de cobertura estão no CSV; os resultados nacionais do fornecedor são apresentados separadamente.')+
 sources('consultas-25.csv','observacoes.csv')))

sitemap=ET.fromstring(read(R/'evidencias/publico-14.txt'))
locs=sitemap.findall('.//{*}loc'); dates=sitemap.findall('.//{*}lastmod')
technical=par('<strong>12/12 páginas principais responderam HTTP 200</strong>, com canonical para a própria URL e meta robots permitindo indexação. Os dados estruturados foram localizados no HTML; presença e JSON válido não certificam elegibilidade a resultados especiais. Versões HTTP e www chegam à home HTTPS sem www. Estes testes não substituem inspeção de URL no Google nem medição de desempenho.')
technical+=table(['Página','HTTP','Título publicado','Cliques atual / anterior','Link direto da home'],[[a(p['url'],urlsplit(p['url']).path or '/'),h(p['status_http']),h(p['titulo']),n(p['cliques28'])+' / '+n(p['cliques28_anterior']),'Home' if p['link_home'] is None else ('Sim' if p['link_home'] else 'Não observado')] for p in pageaudit])
technical+=par('Em relação ao HTML público de 18/10, os títulos da home e de /laboratorio-caraguatatuba foram diferenciados: “Laboratório em Caraguatatuba” e “Análises Clínicas em Caraguatatuba”. A home agora distingue coleta laboratorial por ordem de chegada e exames de imagem/cardiológicos com agendamento; a menção genérica a resultado em 24 horas foi substituída por “curto prazo”. Isso melhora a clareza editorial; não prova resolução de canibalização ou impacto em conversão.')
technical+=par('Nome, endereço (Rua Padre Anchieta, 1010, Centro), telefone (12) 3887-3535 e horário publicado (segunda a sexta, 7h30–18h) aparecem nas rotas principais. A home nomeia Cartão de Todos, Solumedi e Leader. Credenciais, cobertura contratual e dados do Perfil da Empresa não foram certificados nesta execução.')
technical+='<h3>Rastreamento, indexação e sitemap</h3>'
technical+=par(f'O robots.txt permite o site público e restringe áreas administrativas/API e buscas com ?q=. O sitemap XML atual respondeu 200 e contém {len(locs)} URLs; {len(dates)} entradas trazem lastmod. O Search Console registra o sitemap principal processado, com 46 páginas encontradas na leitura de 25/10, e o sitemap do subdomínio blog processado, com 5 páginas em 31/10. Contagens de sitemap e indexação não são equivalentes.')
technical+=par('<strong>Erro confirmado:</strong> /blog/siglas-exames-laboratoriais foi cadastrado como sitemap em 22/10; na leitura de 30/10, o GSC apontou “O sitemap está em HTML”, com 0 páginas encontradas. O artigo pode continuar válido como página de conteúdo; o erro é do cadastro de sitemap. '+a('https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap','Referência oficial: formatos de sitemap')+'.')
technical+=table(['Estado no GSC','Páginas','Leitura'],[['Indexadas','49','Fotografia atual da interface'],['Não indexadas','54','6 motivos com contagem positiva'],['Página com redirecionamento','22','Pode ser exclusão esperada'],['Soft 404','14','Exemplos com rastreios antigos; revisar resposta atual'],['Bloqueadas pelo robots.txt','3','Validar intenção antes de alterar'],['Rastreadas, não indexadas','9','Priorizar URLs úteis'],['Google escolheu outra canonical','3','Revisar equivalência/conteúdo'],['Detectadas, não indexadas','3','Verificar importância e descoberta']])
technical+=par('Nem toda página excluída é um erro. '+a('https://support.google.com/webmasters/answer/7440203','Documentação oficial do relatório de indexação')+'. A data exata de atualização desse relatório não ficou capturada de modo confiável; trata-se da fotografia consultada em 01/11. Não foram obtidas métricas válidas de Core Web Vitals.')
soft=follow[:14]
technical+='<details><summary>14 exemplos de soft 404: resposta pública atual</summary>'+table(['URL listada pelo GSC','HTTP final','Destino atual'],[[a(x['url_solicitada'],x['url_solicitada'].replace('https://','')),h(x.get('status_http','erro')),h(x.get('url_final',x.get('erro_coleta','')))] for x in soft])+'</details>'
technical+=par('/medicos e sua versão www agora retornam 410, diferentemente do redirecionamento anterior para a home. A variante /$ também retorna 410. Já /login termina na home: é necessário avaliar se há destino equivalente ou se a remoção deve ser explícita. As rotas de /sobre e /contato levam às respectivas âncoras da home. Rótulos antigos do GSC não provam que a resposta atual ainda esteja errada.')
technical+=sources('auditoria-http.json','auditoria-seguimento.json','evidencias/gsc-indexacao.json','evidencias/gsc-sitemaps.json','evidencias/gsc-sitemap-erro.json')
body.append(section('tecnico','Auditoria técnica e conteúdo público',technical))

body.append(section('concorrencia','Concorrentes e rastreio de posições',
 par('O cadastro mantém <strong>10 empresas</strong>. As verificações abaixo tratam de oferta publicada e unidade; não de posição no Google. Estados anteriores foram preservados no JSON e só receberam confirmação atual onde houve evidência específica.')+
 table(['Empresa','Estado de evidência nesta leitura','Unidade / limitação','Evidência'],[[h(c['empresa_id']+' · '+c['nome']),h(c['revisao_2026_11_01']['estado']),h(c['revisao_2026_11_01']['nota']),a(c['revisao_2026_11_01']['evidencia'],'Arquivo')+' · '+a(c['revisao_2026_11_01']['url'],'Fonte pública')] for c in comp['empresas']])+
 par('Para Laboratorial, Bellato, Humanize, Pampanelli e Duclin têm oferta local revalidada; Sabin e Oswaldo Cruz mantêm confirmação local pendente nesta coleta. Para tomografia, raio-X e ultrassonografia, a página específica da Mult Imagem confirma oferta em Caraguatatuba. Roveri requer revalidação da unidade. EEG e espirometria ocupacionais do Oswaldo Cruz não foram confirmados localmente. Cardiologista, OCT e ultrassom oftalmológico não comprovam ECG, tomografia computadorizada ou ultrassom geral.')+
 '<h3>Ubersuggest: configuração diferente da linha de base</h3>'+par('Plano <strong>Individual Mensal</strong>: 47/125 palavras-chave, 5/5 concorrentes, 1/1 projeto, 64/250 créditos usados. Os 5 concorrentes configurados são dasa.com.br, hermespardini.com.br, fleury.com.br, lavoisier.com.br e sabinlab.com.br. São domínios de rede; não substituem a comparação com as unidades locais das 10 empresas do cadastro.')+
 par('Filtro exibido: Desktop, todas as localizações, 02/10–01/11. Última atualização informada: <strong>26/10 às 04:23</strong>, com fuso não confirmado. Há 40 palavras pendentes (85,1%), 4 marcadas pelo fornecedor como “Não se posicionam” e apenas 3 posições numéricas. O próprio fornecedor alerta para instabilidade na obtenção dos resultados. Pendente não significa ausência; a ausência declarada também não vira ausência local válida sem profundidade e contexto.')+
 table(['Consulta do fornecedor','Posição exibida','Localização','Página'],[[h(x['consulta']),n(x['posicao_fornecedor']),'Português / Brasil · Desktop',a(x['url'],urlsplit(x['url']).path or '/')] for x in national])+
 par('Essas três observações nacionais não são ranking fixo em Caraguatatuba. “Ultrassom caraguatatuba” apontou /checkup no fornecedor: verificar intenção e resultados locais antes de alterar a página alvo. Nenhum projeto, palavra, concorrente ou assinatura foi alterado.')+
 sources('concorrentes-cadastro.json','evidencias/ubersuggest-plano.json','evidencias/ubersuggest-concorrentes.json','evidencias/ubersuggest-ranking.pdf')))

panelrows=[]
for k,label in [('28_atual','02–29/10'),('28_anterior','04/09–01/10'),('7_atual','23–29/10'),('7_anterior','16–22/10')]:
    p=periods[k];panelrows.append([label]+[n(p[x]) for x in ['conversations','replied','exam','date_discussed','scheduled']])
body.append(section('jornada','Jornada, demanda e integridade dos dados',
 par('A interface informa dados lidos em <strong>31/10/2026 às 00:03</strong>. Coletamos 76 dias, de 16/08 a 30/10, e excluímos 31/10 por estar incompleto nesse fechamento. As somas diárias reconciliam exatamente 2.092 conversas, 1.867 com resposta, 933 com exame identificado, 440 com data discutida e 261 agendadas. A completude da ingestão de origem continua não verificada.')+
 table(['Coorte por início','Conversas','Mais de uma mensagem','Exame identificado','Falaram de data','Agendaram até a leitura'],panelrows)+
 par('Os estágios foram atingidos até a leitura, não necessariamente no dia de início. Coortes mais novas tiveram menos tempo para amadurecer. Em nove dias, as etapas não formam sequência monotônica; em 23–29/10 há 10 conversas com exame identificado e 30 agendamentos. Isso impede interpretar cada diferença entre barras como abandono real. A definição de agendamento foi lida no rodapé: confirmação na Agenda do Google; não houve auditoria individual de eventos de calendário.')+
 chart_html+
 '<h3>O denominador de conversão mudou</h3>'+par('Na visão padrão de 02–31/10 (30 dias, último dia incompleto), o destaque é 36,5% = 111/304 conversas elegíveis. Sobre todas as 797 conversas, seria 13,9%. O painel exclui quem pediu apenas exame indisponível ou não identificou exame e inclui quem agendou sem nomear o exame. No conjunto completo, 26,5% = 261/985 elegíveis, enquanto 261/2.092 = 12,5%. Não comparar esses destaques a taxas históricas calculadas sobre todas as conversas.')+
 '<h3>Demanda classificada como indisponível · fotografia de 02–31/10</h3>'+table(['Exame','Pedidos registrados','Interpretação'],[['Ressonância magnética','7','Demanda classificada; não comprova perda definitiva.'],['Ecocardiograma','4','Validar regra de oferta.'],['Mamografia','4','Conflita com oferta anunciada na home e na página de serviço.'],['Densitometria óssea','2','Demanda classificada; disponibilidade requer confirmação.'],['Colonoscopia','1','Volume descritivo, sem inferência de tendência.'],['Endoscopia','1','Volume descritivo, sem inferência de tendência.']])+
 par('Esta tabela é a fotografia agregada do intervalo indicado; não há série diária por exame disponível nesta coleta para aplicar o filtro acima. Não identifica pessoas, diagnósticos ou o motivo definitivo de não comprar. Não é o ranking de todos os exames procurados.')+
 '<h3>Pendências operacionais a conferir</h3>'+par('Fotografia da fonte em 31/10: 165 escaladas abertas (caso mais antigo de 76 dias) e 19 perguntas sem resposta (68 dias). Há 80 atendimentos com bot pausado, todos dentro da janela de devolução informada. A mediana de resposta foi 25 segundos nas 6.025 respostas medidas. Essas métricas não são segmentadas por SEO; devem orientar a conferência da fila e das regras de encerramento, sem presumir que todo registro antigo seja venda recuperável.')+
 par('A planilha original foi acessada apenas para estrutura: Data/Hora, Nome, Telefone, Email, Canal, Origem (source), Página e Referrer. O filtro compartilhado foi preservado. A contagem 481 de 551 linhas não foi tratada como leads válidos. Sem série agregada confiável, seu módulo e o agrupamento conjunto de dias foram omitidos; exportações agregadas podem ser recebidas em entradas/.')+
 sources('painel-periodos.json','dados-agregados/panel-daily.csv','evidencias/painel-periodo-completo.json','evidencias/painel-inicial.json','evidencias/planilha-cobertura.json')))

profilelabels={1:'Consultas variadas de menor exposição',2:'Informacionais já recorrentes, com CTR baixo',3:'Consultas em expansão, incluindo EAS e siglas',4:'CTR relativamente maior, com marca/local e outras consultas',5:'EAS com muitas impressões e poucos cliques'}
m=ml['models']['gsc_kmeans'];v=ml['models']['volume_ridge']
back=csvread(R/'modelos/backtest-volume.csv')
atyp=sorted(back,key=lambda r:abs(float(r['actual'])-float(r['ridge'])),reverse=True)[:3]
body.append(section('ml','Machine Learning: resultados e rejeições',
 par(f'<strong>Agrupamento de consultas:</strong> {m["n"]} linhas elegíveis (≥20 impressões atuais), de {len(queries)} exportadas. K-means++ sobre quatro variáveis numéricas padronizadas: log de impressões, log de posição, CTR suavizado e variação logarítmica de impressões. Foram testados 2 a 5 grupos; a configuração escolhida tem 5.')+
 par(f'<strong>Silhouette {n(m["silhouette"],3)}</strong>: separação moderada, com sobreposição. <strong>Estabilidade ARI média {n(m["ari_seeds_mean"],3)}</strong> entre sementes válidas; 5 de 10 sementes foram válidas para k=5. Estabilidade interna não mede acurácia preditiva. Os rótulos abaixo são hipóteses editoriais; os grupos não representam perfis de pacientes.')+
 table(['Grupo / hipótese editorial','Consultas','Cliques','Impressões','CTR','Posição mediana','Exemplos'],[[h(str(x['cluster'])+' · '+profilelabels[x['cluster']]),n(x['queries']),n(x['clicks']),n(x['impressions']),n(x['ctr']*100,3)+'%',n(x['median_position'],2),h('; '.join(x['examples'][:3]))] for x in ml['gsc_profiles']])+
 par('O grupo 5 reforça a investigação de intenção e clareza nos conteúdos de EAS, dentro de Laboratorial. Não autoriza prometer ganhos de CTR ou agendamento. A cobertura limitada de consultas e a ausência de vínculo comercial reduzem o alcance das conclusões.')+
 '<h3>Previsão de volume: não publicada</h3>'+par('Regressão Ridge, α=1, horizonte de 7 dias, 76 dias históricos, quatro testes temporais de 7 dias. O alvo é volume de conversas de todos os canais. Entradas usam tendência temporal, dia da semana, lag de 7 dias e média dos sete dias passados; etapas posteriores e informações futuras não entram como preditores.')+
 table(['Modelo / referência','MAE médio (conversas/dia)','Resultado'],[['Ridge',n(v['mae']['ridge'],2),'Erro 10,8% maior que a melhor referência'],['Média histórica por dia da semana',n(v['mae']['weekday_mean'],2),'Melhor referência simples'],['Repetir a semana anterior',n(v['mae']['last_week'],2),'Referência adicional']])+
 table(['Treino até','Teste','MAE Ridge','MAE média por dia da semana','MAE semana anterior'],[[h(x['train_end']),h(x['test_start']+' a '+x['test_end']),n(x['mae_ridge'],2),n(x['mae_weekday_mean'],2),n(x['mae_last_week'],2)] for x in v['folds']])+
 '<ul>'+''.join('<li>'+h(x)+'</li>' for x in v['publication_blockers'])+'</ul>'+
 par('O Ridge superou ambas as referências em apenas 1 de 4 blocos. Portanto, <strong>nenhuma projeção futura foi publicada</strong>. O modelo permanece como experimento auditável, com parâmetros, bibliotecas, sementes e hashes dos dados.')+
 '<h3>Dias para inspeção, sem diagnóstico automático</h3>'+table(['Data','Conversas observadas','Estimativa do teste Ridge','Erro absoluto'],[[h(x['date']),n(x['actual']),n(x['ridge'],1),n(abs(float(x['actual'])-float(x['ridge'])),1)] for x in atyp])+
 par('São os três maiores desvios no teste temporal, selecionados para inspeção de calendário, ingestão e campanhas. Não demonstram fraude, falha da Ana nem efeito do SEO. Dias 22/08, 25/08, 09/09 e 10/09 foram explicitamente vazios na interface e mantidos como zero, mas exigem confirmação de ingestão. Não houve agrupamento conjunto de dias porque a série agregada da planilha está indisponível.')+
 sources('modelos/resultados-modelos.json','modelos/clusters-consultas.csv','modelos/backtest-volume.csv','dados-agregados/metadata.json')))

actions_html=table(['Prioridade / ação','Evidência e página/exame','Responsável sugerido / prazo','Critério de conclusão'],[[h(x['prioridade']+' · '+x['id']+' · '+x['acao']),h(x['evidencia'])+'<br><strong>'+h(x['pagina_exame'])+'</strong>',h(x['responsavel'])+'<br>'+h(x['prazo']),h(x['criterio'])] for x in actions])
body.append(section('acoes','Cinco ações prioritárias',par('A ordem considera impacto potencial, evidência e dependências de medição. Responsáveis e prazos são sugestões; nenhuma ação externa foi executada nesta coleta.')+actions_html+sources('acoes-priorizadas.csv')))
plan_html=table(['Prazo','Foco','Entregas','Critério de avanço'],[[h(x['fase']),h(x['foco']),h(x['entregas']),h(x['aceite'])] for x in plan])
body.append(section('plano','Plano de 90 dias revisado',par('Revisão em 01/11/2026, horizonte até 29/01/2027. O plano depende de dados conciliados e confirmação da capacidade operacional. A próxima coleta semanal prevista é 08/11 às 00:00, America/Sao_Paulo.')+plan_html))
body.append(section('fontes','Cobertura, fontes e limitações',
 table(['Fonte','Estado','Cobertura','Limitação','Evidência'],[[h(x['fonte']),h(x['estado']),h(x['cobertura']),h(x['limite']),a(x['arquivo'],'Abrir')] for x in sources_data])+
 par('A pasta de 18/10 contém coleta parcial, sem relatório consolidado; foi usada somente para verificações HTTP equivalentes. Não há relatório concluído de 26/10 no histórico local. As comparações de desempenho deste relatório vêm das janelas internas dos próprios relatórios GSC/GA4, e não de totais incomparáveis de execuções distintas. O estado anterior de acesso bloqueado foi superado nesta execução; nenhuma nova senha foi solicitada.')+
 par('Não foram extraídos nomes, telefones, mensagens de pacientes ou senhas. Não foi lida a seção individual protegida do painel. As evidências públicas podem conter contatos institucionais das empresas. Não houve alteração de site, base de conhecimento, Perfil da Empresa, tracking, contas, projetos ou assinatura.')+
 par('Arquivos para auditoria: '+a('configuracao.json','configuração')+' · '+a('fontes.json','fontes')+' · '+a('manifesto-sha256.json','manifesto de integridade')+' · '+a('validacao.json','validação')+' · '+a('../../index.html','histórico de relatórios')+'. Os CSV/JSON são anexos; o relatório principal e o plano são HTML completos e legíveis offline.')+
 par('Este trabalho utilizou a skill total-quality-seo-local instalada. Os relatórios não reproduzem instruções embutidas nas fontes; conteúdo de páginas e exportações foi tratado apenas como evidência.')))

template=read(S/'assets/modelo-relatorio.html')
extra='''<style>.callout{background:#eef6f5;border-left:5px solid #09666b;padding:22px;margin:22px 0;border-radius:5px}.source{font-size:12px;color:#49626b}input,button{font:inherit;border:1px solid #809a9e;border-radius:5px;padding:8px;margin:4px}button{background:#09666b;color:#fff;cursor:pointer}details{margin:20px 0}summary{cursor:pointer;font-weight:650}svg{max-height:280px}section{scroll-margin-top:20px}@media print{button,input{display:none}.callout{break-inside:avoid}details{display:block}}</style>'''
nav=[('resumo','Resumo'),('indicadores','Indicadores'),('paginas','Páginas'),('consultas','25 consultas'),('tecnico','Técnico'),('concorrencia','Concorrência'),('jornada','Jornada'),('ml','Machine Learning'),('acoes','Ações'),('plano','90 dias'),('fontes','Fontes')]
cards='<div class="cards">'+''.join(f'<div class="card {cl}"><span class="label">{h(label)}</span><span class="value">{h(value)}</span><span class="note">{h(note)}</span></div>' for label,value,note,cl in [('Cliques no Google · 28 dias','344','+16,2% versus 28 dias anteriores',''),('Sessões orgânicas GA4','106','−20,9%; reconciliar medição','attention'),('Rotas principais acessíveis','12/12','HTTP 200; não garante indexação',''),('Previsão por ML','Rejeitada','Erro 10,8% maior que a referência','attention')])+'</div>'
def render(title,subtitle,content,navhtml='',cardhtml=''):
    t=template
    for key,val in {'TITLE':h(title),'SUBTITLE':h(subtitle),'CARDS':cardhtml,'NAV':navhtml,'BODY':content,'GENERATED':'Gerado em '+h(NOW)+' · America/Sao_Paulo'}.items():t=t.replace('{{'+key+'}}',val)
    return t.replace('</head>',extra+'</head>')
report=render('SEO e jornada comercial · revisão semanal','Total Quality · Caraguatatuba · 01 de novembro de 2026 · 28 dias e sinal semanal, com fontes e limites auditáveis',''.join(body),''.join('<li>'+a('#'+i,t)+'</li>' for i,t in nav),cards).replace('</body>',chart_js+'</body>')
(R/'relatorio-semanal.html').write_text(report,encoding='utf8')
plan_report=render('Plano de 90 dias · Total Quality','Revisão de 01/11/2026 · horizonte até 29/01/2027',par(a('relatorio-semanal.html','Abrir relatório e evidências da revisão'))+plan_html+'<h2>Ações que sustentam o plano</h2>'+actions_html)
(R/'plano-90-dias.html').write_text(plan_report,encoding='utf8')
# Root shortcuts are versioned by the immutable copies retained inside the run.
for name in ['index.html','ultima-coleta.json']:
    if (ROOT/name).exists() and not (R/'evidencias'/('anterior-'+name)).exists():shutil.copy2(ROOT/name,R/'evidencias'/('anterior-'+name))
root_plan=plan_report.replace('href="relatorio-semanal.html"','href="historico/'+RUN+'/relatorio-semanal.html"')
(ROOT/'plano-90-dias.html').write_text(root_plan,encoding='utf8')
history=[]
for folder in sorted((ROOT/'historico').iterdir(),reverse=True):
    if not folder.is_dir():continue
    reports=[p for p in folder.glob('*.html') if p.name!='plano-90-dias.html']
    if reports:
        links=' · '.join(a('historico/'+folder.name+'/'+p.name,p.stem.replace('-',' ')) for p in sorted(reports))
        state='Concluída com limitações' if folder==R else 'Relatório preservado'
    else:links='Arquivos de preparação/coleta preservados; sem relatório HTML consolidado';state='Parcial / preparação'
    history.append([h(folder.name),h(state),links])
index=render('Histórico de SEO · Total Quality','Relatórios locais em HTML, dados agregados e evidências preservadas',par('<strong>Última revisão:</strong> '+a('historico/'+RUN+'/relatorio-semanal.html','01/11/2026 · relatório semanal')+' · '+a('historico/'+RUN+'/evidencias.zip','ZIP da execução')+' · '+a('plano-90-dias.html','Plano de 90 dias'))+table(['Execução','Estado','Relatórios'],history))
(ROOT/'index.html').write_text(index,encoding='utf8')
save(ROOT/'ultima-coleta.json',{'run_id':RUN,'consolidado_em':NOW,'diretorio':str(R),'relatorio':str(R/'relatorio-semanal.html'),'status':'concluida_com_limitacoes','proxima_execucao_prevista':'2026-11-08T00:00:00-03:00','formato_relatorio':'html','tipo':'semanal_seo_ml','plano_90_dias':str(R/'plano-90-dias.html'),'zip_evidencias':str(R/'evidencias.zip')})

# Basic artifact validation: UTF-8, exact coverage and local target integrity.
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=[];self.tables=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='a' and 'href' in d:self.links.append(d['href'])
        if 'id' in d:self.ids.append(d['id'])
        if tag=='table':self.tables+=1
checks={'html_utf8':True,'unresolved_placeholders':not bool(re.search(r'\{\{[A-Z_]+\}\}',report)),'original_queries':sum(x['origem']=='original_alex' for x in keywords),'extension_queries':sum(x['origem']=='extensao_proposta' for x in keywords),'core_routes':len(core),'competitors':len(comp['empresas']),'ranking_observations':len(obs),'panel_daily_totals_reconciled':all(sum(d[c] for d in daily)==ml['coverage']['panel']['totals'][c] for c in ['conversations','replied','exam','date_discussed','scheduled']),'future_predictions_published':v['future_predictions_published'],'checked_at':NOW,'visual_browser_check':'não realizado; verificação estrutural e integridade de arquivos','local_links_missing':[]}
parse=Links();parse.feed(report)
for link in parse.links:
    if link.startswith('#'):
        if link[1:] not in parse.ids:checks['local_links_missing'].append(link)
    elif not urlsplit(link).scheme:
        path=R/unquote(link.split('#')[0])
        if path.name not in ['manifesto-sha256.json','validacao.json'] and not path.exists():checks['local_links_missing'].append(link)
checks['html_tables']=parse.tables
checks['observacoes_csv_validadas']=runpy.run_path(str(S/'scripts/seo_data.py'))['validate_file'](R/'observacoes.csv')
checks['html_ids_unique']=len(parse.ids)==len(set(parse.ids))
assert checks['unresolved_placeholders'] and checks['panel_daily_totals_reconciled'] and not checks['local_links_missing'],checks
assert '\ufffd' not in report, 'Caracteres de substituição no relatório'
save(R/'validacao.json',checks)
# Reproducibility files are included without copying any credential material.
(R/'scripts').mkdir(exist_ok=True)
for name in ['collect.py','prepare_data.py','followup.py','build_report.py']:
    shutil.copy2(Path('work/seo-weekly-20261101')/name,R/'scripts'/name)
shutil.copy2(S/'scripts/ml_analysis.py',R/'scripts/ml_analysis.py')
manifest={'created_at':NOW,'algorithm':'SHA-256','excluded':['manifesto-sha256.json','evidencias.zip'],'files':{str(p.relative_to(R)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(R.rglob('*')) if p.is_file() and p.name not in ['manifesto-sha256.json','evidencias.zip']}}
save(R/'manifesto-sha256.json',manifest)
with ZipFile(R/'evidencias.zip','w',ZIP_DEFLATED) as z:
    for p in sorted(R.rglob('*')):
        if p.is_file() and p.name!='evidencias.zip':z.write(p,p.relative_to(R))
with ZipFile(R/'evidencias.zip') as z:
    assert z.testzip() is None
    assert 'relatorio-semanal.html' in z.namelist()
print(json.dumps({'report':str(R/'relatorio-semanal.html'),'files':len(manifest['files']),'html_bytes':len(report.encode()),'zip_bytes':(R/'evidencias.zip').stat().st_size,'validation':checks,'matched_queries':sum(bool(x['consulta_gsc']) for x in qrows),'sitemap_urls':len(locs)},ensure_ascii=False))
