from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin, urlsplit, unquote
from html import escape as esc
from html.parser import HTMLParser
from zipfile import ZipFile, ZIP_DEFLATED
import json, csv, io, re, hashlib, shutil, runpy, xml.etree.ElementTree as ET

ROOT=Path('outputs/seo-total-quality').resolve()
R=Path(Path('work/seo-weekly-20261115/run.txt').read_text().strip()).resolve()
S=Path('[caminho local]
PREV=ROOT/'historico/2026-11-01_000244-semanal'
NOW=datetime.now(timezone(timedelta(hours=-3))).isoformat()
RUN=R.name
CONFIG='tq-semanal-20261115-gsc-ga4-publico-ml-v1'
def read(p):
    b=Path(p).read_bytes()
    try:return b.decode('utf-8-sig')
    except UnicodeDecodeError:return b.decode('cp1252')
def obj(p):return json.loads(read(p))
def save(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def csvread(p):return list(csv.DictReader(io.StringIO(read(p))))
def csvwrite(p,rows,fields=None):
    with Path(p).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
def h(s):return esc(str(s))
def n(v,d=0):
    if v is None or v=='':return '—'
    return f'{float(v):,.{d}f}'.replace(',','@').replace('.',',').replace('@','.')
def pct(a,b):return n((a/b-1)*100,1)+'%' if b else 'sem base'
def a(u,t):return '<a href="'+h(u)+'">'+h(t)+'</a>'
def par(s):return '<p>'+s+'</p>'
def table(head,rows):return '<div class="table-scroll" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+h(t)+'</th>' for t in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(t)+'</td>' for t in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def section(i,t,c):return '<section id="'+i+'"><h2>'+h(t)+'</h2>'+c+'</section>'
def evidence(*paths):return '<p class="source">Evidências: '+' · '.join(a(p,Path(p).name) for p in paths)+'.</p>'

public=obj(R/'auditoria-http.json'); core=public[:12]
oldpub=obj(PREV/'auditoria-http.json'); oldmap={p['url_solicitada']:p for p in oldpub}
gsc=obj(R/'gsc-resumo.json'); periods=obj(R/'painel-periodos.json'); ml=obj(R/'modelos/resultados-modelos.json')
meta=obj(R/'dados-agregados/metadata.json')
queries=csvread(R/'dados-agregados/gsc-queries.csv'); pages=csvread(R/'dados-agregados/gsc-pages.csv'); queries7=csvread(R/'evidencias/gsc7/Consultas.csv')
daily=csvread(R/'dados-agregados/panel-daily.csv')
for row in daily:
    for key in row:
        if key!='date':row[key]=int(row[key])
keywords=csvread(S/'assets/palavras-chave.csv')
prefix='Últimos 28 dias ';previous='28 dias anteriores '
pmap={p['Páginas principais']:p for p in pages}
qmap={q['Top consultas'].casefold():q for q in queries};qmap7={q['Top consultas'].casefold():q for q in queries7}
qrows=[]
for k in keywords:
    q=qmap.get(k['keyword_original'].casefold());qw=qmap7.get(k['keyword_original'].casefold())
    row={**k,'consulta_gsc_7dias':qw['Top consultas'] if qw else '', 'estado_gsc_7dias':'observada_na_exportacao' if qw else 'nao_observada_na_exportacao', 'consulta_gsc':q['Top consultas'] if q else '', 'estado_gsc':'observada_na_exportacao' if q else 'nao_observada_na_exportacao','metodo_correspondencia':'casefold; acentos, espaços e pontuação preservados','ranking_local_status':'nao_medido','ranking_local_posicao':''}
    for label,raw,cur,old in [('28',q,prefix,previous),('7',qw,'Últimos 7 dias ','7 dias anteriores ')]:
        for source,key in [('Cliques','cliques'),('Impressões','impressoes'),('CTR','ctr'),('Posição','posicao_media')]:
            row[f'{key}_{label}_atual']=raw[cur+source] if raw else ''
            row[f'{key}_{label}_anterior']=raw[old+source] if raw else ''
    qrows.append(row)
csvwrite(R/'consultas-25.csv',qrows)
headers=next(csv.reader(io.StringIO(read(S/'assets/modelo-observacoes.csv'))))
obs=[]
for k in keywords:
    for channel in ['organico','pacote_local','maps']:
        row={x:'' for x in headers}
        row.update(run_id=RUN,observacao_id=k['keyword_id']+'-'+channel,config_id=CONFIG,coletado_em=NOW,fuso_coleta='America/Sao_Paulo',data_referencia='2026-11-15',motor='Google',ferramenta='auditoria_fontes',fonte_tipo='auditoria_sem_ranking_local',keyword_original=k['keyword_original'],keyword_normalizada=k['keyword_normalizada'],cluster_servico=k['cluster_servico'],pais='BR',metodo_localizacao='nao_medido',idioma='pt-BR',canal=channel,alvo_id='total-quality',empresa_id='TQ',url=k['url_alvo'],status='nao_medido',presenca_serp='nao_medida',evidencia_arquivo='evidencias/ubersuggest-acesso.json',evidencia_resumo='Nenhuma posição local válida nesta execução.',notas='Ubersuggest desconectado; média do GSC não é ranking fixo em Caraguatatuba. Bloqueio de acesso não significa ausência nos resultados.')
        obs.append(row)
csvwrite(R/'observacoes.csv',obs,headers)

ga={'property_id':'294418772','property':'totalqualitymedicina','sampling':'Interface informa 100% dos dados disponíveis','definition_status':'Nome e contagem de whatsapp_click verificados; acionamento, unicidade e atribuição comercial ponta a ponta não auditados','timezone':'Fuso administrativo não revalidado; datas civis da interface',
    '28':{'dates':['2026-10-16','2026-11-12'],'previous':['2026-09-18','2026-10-15'],'sessions':[333,598],'organic_sessions':[98,123],'organic_engaged':[82,98],'whatsapp_click':[299,508],'organic_whatsapp_click':[92,105],'source':'evidencias/ga4-whatsapp28.json'},
    '7':{'dates':['2026-11-06','2026-11-12'],'previous':['2026-10-30','2026-11-05'],'sessions':[75,102],'organic_sessions':[17,25],'organic_engaged':[12,22],'whatsapp_click':[58,94],'organic_whatsapp_click':[9,16],'source':'evidencias/ga4-whatsapp7.json'},
    'received_contacts_attributed_to_seo':None,'scheduled_attributed_to_seo':None,'verified_revenue':None}
save(R/'ga4-resumo.json',ga)
home_links={urljoin(core[0]['url_final'],x).split('#')[0] for x in core[0]['links']}
service_names=['Home','Laboratorial · análises clínicas','Tomografia','Raio-X','Ultrassonografia','Toxicológico','MAPA','Holter','Espirometria','EEG','ECG','Laboratorial · exames de sangue']
opportunities=['Distinguir atendimento sem agendamento e agendado; medir contato recebido.','Consolidar caminho entre guias e serviço; manter clareza de coleta.','Verificar intenção local e condições de agendamento já publicadas.','Conferir clareza de disponibilidade e orientação individual de preparo.','Rever destino do redirecionamento de mamografia e orientar próximo passo.','Manter finalidade e orientação de atendimento claras.','Confirmar modalidade/duração ofertada e como reservar horário.','Confirmar duração e condições do agendamento.','Validar informações de atendimento e preparo com equipe responsável.','Esclarecer disponibilidade e agendamento com equipe responsável.','Revisar passagem do artigo informacional para a página de serviço.','Revisar chamada dos artigos de siglas, EAS e hemograma; não duplicar páginas.']
pageaudit=[]
for i,p in enumerate(core):
    q=pmap.get(p['url_solicitada']);old=oldmap.get(p['url_solicitada'],{})
    pageaudit.append({'servico':service_names[i],'url':p['url_solicitada'],'status_http':p['status_http'],'titulo':p['titulo'],'canonical':' | '.join(p.get('canonical',[])),'meta_robots':' | '.join(p.get('meta_robots',[])),'h1':' | '.join(p.get('h1',[])),'link_home':None if i==0 else p['url_solicitada'] in home_links,'titulo_igual_01nov':p['titulo']==old.get('titulo'),'cliques28':q[prefix+'Cliques'] if q else None,'cliques28_anterior':q[previous+'Cliques'] if q else None,'impressoes28':q[prefix+'Impressões'] if q else None,'oportunidade':opportunities[i],'evidencia':p['evidencia_arquivo']})
csvwrite(R/'auditoria-12-paginas.csv',pageaudit)
save(R/'auditoria-12-paginas.json',pageaudit)

comp=obj(PREV/'concorrentes-cadastro.json')
states=[('Laboratorial: oferta local publicada','Sumaré e Porto Novo, Caraguatatuba; demais modalidades não confirmadas.',{'laboratorio'}),('Oferta de rede; confirmação local pendente','Loja acessível; esta página não confirma unidade em Caraguatatuba.',set()),('Laboratorial: oferta local publicada','Av. Pernambuco, 449, Jardim Primavera, Caraguatatuba.',{'laboratorio'}),('Oferta de rede; confirmação local pendente','Home identifica Taubaté; modalidades ocupacionais locais continuam pendentes.',set()),('Laboratorial: oferta local publicada','Rua Taubaté, 48, Sumaré. Outras modalidades exigem evidência específica.',{'laboratorio'}),('Laboratorial: oferta local publicada','Unidades de Caraguatatuba publicadas; não extrapolar modalidades entre unidades.',{'laboratorio'}),('Imagem: oferta local publicada','Página da unidade de Caraguatatuba confirma tomografia, raio-X e ultrassonografia; Av. Presidente Castelo Branco, 248.',{'tomografia','raio_x','ultrassonografia'}),('Oferta publicada; unidade local pendente','A página não basta para confirmar o vínculo com unidade de Caraguatatuba.',set()),('Laboratorial e ultrassom: oferta local publicada','Endereço em Caraguatatuba e serviços na home. MAPA, Holter e ECG específicos não revalidados.',{'laboratorio','ultrassonografia'}),('Acesso recuperado; unidade citada','Site responde 200 e cita Caraguatatuba. Não inferir exames gerais a partir de especialidades oftalmológicas.',set())]
for i,c in enumerate(comp['empresas']):
    p=public[33] if i==6 else public[23+i]
    state,note,verified=states[i]
    c['revisao_2026_11_15']={'estado':state,'nota':note,'url':p['url_solicitada'],'evidencia':p['evidencia_arquivo'],'status_http':p['status_http'],'ranking':'nao_medido','data_consulta':'2026-11-15'}
    for s in c['servicos']:
        s['estado_historico_01nov']=s['estado_evidencia']
        s['verificacao_15nov']='não revalidado nesta leitura; estado histórico preservado'
        if s['cluster_servico'] in verified:
            s.update(estado_evidencia='oferta_local_publicada',data_consulta_efetiva='2026-11-15',fonte_url=p['url_solicitada'],verificacao_15nov='oferta local publicada revalidada',origem='leitura_publica_atual')
comp['revisado_em']=NOW
save(R/'concorrentes-cadastro.json',comp)

actions=[
 {'id':'A1','prioridade':'P1','acao':'Conciliar tráfego, clique e resultado comercial','evidencia':'GSC: 565 vs 266 cliques; GA4: 98 vs 123 sessões orgânicas e 92 vs 105 whatsapp_click. Divergência também na semana.','pagina_exame':'Home, artigos de Laboratorial e hosts totalquality.med.br / blog.totalquality.med.br','responsavel':'Analista de mensuração + responsável pelo site','prazo':'Até 22/11/2026','criterio':'Comparação por página de entrada/host nas mesmas datas; documentar consentimento, cobertura e acionamento de whatsapp_click; validar evento de contato recebido e vínculo com agendamento antes de atribuir vendas ao SEO.','estado':'Pendente de implementação; continuidade da revisão anterior'},
 {'id':'A2','prioridade':'P1','acao':'Validar estágios, ingestão e fila de atendimento','evidencia':'15 dias com etapas não monotônicas; 12/11 vazio; 171 escaladas abertas e 19 perguntas sem resposta.','pagina_exame':'Painel Jornada do Paciente e série agregada da planilha','responsavel':'Gestão de atendimento + responsável pela integração','prazo':'Até 22/11/2026','criterio':'Conciliar contagens com fontes, explicar os cinco dias vazios, fixar denominadores e maturação; revisar fila por estado sem supor perda comercial; disponibilizar série diária anônima da planilha preservando filtro.','estado':'Pendente; pré-requisito para agrupamento conjunto e previsão'},
 {'id':'A3','prioridade':'P1','acao':'Revisar o destino da página de mamografia','evidencia':'Home não anuncia mais mamografia; /exames/mamografia retorna 301 para ultrassonografia. O próprio blog diferencia os exames.','pagina_exame':'/exames/mamografia → /exames/ultrassonografia','responsavel':'Gestão clínica + conteúdo + desenvolvimento','prazo':'Até 22/11/2026','criterio':'Confirmar oferta real e escolher resposta/destino coerente com a intenção original; explicitar disponibilidade e próximo passo. Validar redirecionamento e links após alteração autorizada.','estado':'Oferta anterior mudou; destino atual ainda precisa de revisão'},
 {'id':'A4','prioridade':'P2','acao':'Corrigir cadastro de sitemap e conferir URLs úteis excluídas','evidencia':'Artigo de siglas enviado como sitemap continua com erro HTML em 14/11; GSC aponta 11 soft 404 (10 exemplos capturados).','pagina_exame':'Cadastro de /blog/siglas-exames-laboratoriais; /sitemap.xml; /login e URLs listadas pelo GSC','responsavel':'SEO técnico + desenvolvimento','prazo':'Até 22/11/2026','criterio':'Manter somente sitemaps em formato válido no cadastro, sem remover o artigo; classificar URLs úteis/removidas, validar respostas e inspeções; mapear coexistência dos dois blogs antes de decidir migração.','estado':'Erro de sitemap persiste desde a revisão de 01/11'},
 {'id':'A5','prioridade':'P2','acao':'Tornar mensurável o próximo passo nos conteúdos de Laboratorial','evidencia':'Siglas: 127 cliques; EAS: 58.580 impressões, CTR 0,07%. Cluster de alta exposição soma 40.029 impressões e 26 cliques.','pagina_exame':'Artigos de siglas, EAS, hemograma; /exames/exames-de-sangue; /laboratorio-caraguatatuba','responsavel':'Conteúdo + profissional responsável + mensuração','prazo':'Até 29/11/2026, após validação de A1','criterio':'Revisar chamadas e orientações já existentes sem duplicá-las; distinguir coleta sem agendamento, dúvidas de preparo e coleta domiciliar; manter Hemograma/TGO/TGP em Laboratorial; avaliar cliques e contatos com origem validada em janela equivalente.','estado':'Oportunidade sustentada por dados; sem promessa de conversão'}]
save(R/'acoes.json',actions);csvwrite(R/'acoes.csv',actions)
plan=[
 {'fase':'15–22/11 · correções imediatas','foco':'A1 a A4: dados confiáveis e clareza da oferta','entregas':'Conciliar GSC/GA4, validar etapas e fila, definir destino de mamografia, corrigir o cadastro de sitemap.','aceite':'Evidência de execução e critérios das ações satisfeitos; nenhuma conclusão presumida nesta revisão.'},
 {'fase':'23–30/11 · consolidar mensuração','foco':'A5 e base agregada','entregas':'Revisar próximos passos em Laboratorial, série diária da planilha sem identificadores e regra de maturação; documentar eventos comerciais.','aceite':'Amostras agregadas reconciliadas, sem duplicações, com vínculos de origem permitidos e definições registradas.'},
 {'fase':'01–30/12 · medir oportunidades locais','foco':'25 consultas, 10 empresas, unidades e serviços','entregas':'Quando a sessão estiver disponível, revalidar plano e limites do Ubersuggest; registrar local/dispositivo/data/profundidade. Separar orgânico, pacote local e Maps; comparar páginas por exame.','aceite':'Medições equivalentes ou nao_medido explícito; não prometer dez concorrentes em plano com limite inferior.'},
 {'fase':'31/12–29/01 · avaliar impacto e modelos','foco':'Retenção das melhorias e teste temporal','entregas':'Comparar períodos completos, controlar maturação, reexecutar clusters e previsão apenas com dados elegíveis; revisar prioridades de conteúdo e atendimento.','aceite':'Previsão somente com ingestão validada, ≥84 dias e melhora ≥10% contra melhor referência, vencendo ambas em ≥3/4 blocos. Sem garantia de aprovação.'}]
save(R/'plano-90-dias.json',{'revisao':'2026-11-15','horizonte_original':['2026-11-01','2027-01-29'],'fases':plan,'observacao':'Horizonte de 90 dias da revisão anterior preservado; não reiniciado a cada semana.'})
sources_data=[
 {'fonte':'GSC · desempenho','estado':'coletado','cobertura':'28×28 e 7×7 dias; Web, todos os países/dispositivos, sem filtro de consulta/página','limite':'1.644 consultas visíveis cobrem 25,3% dos cliques e 38,7% das impressões; posição média não é ranking local.','arquivo':'gsc-resumo.json'},
 {'fonte':'GA4 · aquisição','estado':'coletado','cobertura':'Propriedade 294418772; datas equivalentes; interface informa 100% dos dados','limite':'Fuso administrativo e acionamento ponta a ponta não auditados; clique não é contato recebido.','arquivo':'ga4-resumo.json'},
 {'fonte':'GSC · indexação e sitemaps','estado':'coletado','cobertura':'Indexação atualizada em 08/11; sitemaps lidos até 14/11','limite':'10 de 11 exemplos de soft 404 capturados; CWV sem dados de uso suficientes nos dois dispositivos.','arquivo':'evidencias/gsc-indexacao.json'},
 {'fonte':'Site e concorrentes','estado':'coletado','cobertura':'34 URLs públicas, home + 11 rotas principais e 10 empresas','limite':'HTTP e HTML estático; não certifica renderização, disponibilidade clínica ou posição no Google.','arquivo':'auditoria-http.json'},
 {'fonte':'Jornada do Paciente','estado':'coletado_com_ressalvas','cobertura':'90 dias de coortes, 16/08–13/11, reconciliados com o período completo','limite':'Fonte lida em 14/11 às 00:03; ingestão não verificada, maturação desigual, etapas não sequenciais.','arquivo':'dados-agregados/panel-daily.csv'},
 {'fonte':'Total_Quality_Leads · Leads','estado':'estrutura_verificada_serie_indisponivel','cobertura':'8 cabeçalhos; filtro compartilhado preservado; 481 de 551 linhas mostradas','limite':'Conector indisponível e leitura agregada não obtida; contagem de linhas não representa leads válidos. Sem exportar pacientes.','arquivo':'evidencias/planilha-cobertura.json'},
 {'fonte':'Ubersuggest','estado':'bloqueio_autenticacao','cobertura':'Tela desconectada observada; nenhum projeto alterado','limite':'Plano, limites, local, dispositivo, datas, consultas e concorrentes atuais não verificados; dados de 01/11 são históricos.','arquivo':'evidencias/ubersuggest-acesso.json'},
 {'fonte':'Orgânico local / pacote local / Maps','estado':'nao_medido','cobertura':'75 registros de cobertura: 25 consultas × 3 canais','limite':'Sem ranking localizado válido; não confundir bloqueio de acesso, ausência válida e erro de coleta.','arquivo':'observacoes.csv'}]
save(R/'fontes.json',sources_data);csvwrite(R/'fontes.csv',sources_data)
config={'config_id':CONFIG,'run_id':RUN,'data_referencia':'2026-11-15','consolidado_em':NOW,'inicio_coleta_utc':public[0]['consultado_em'],'fuso_coleta':'America/Sao_Paulo','mercado':'Caraguatatuba, SP, Brasil','dominio':'https://totalquality.med.br/','escopo':'leitura e arquivos locais','gsc_property':'sc-domain:totalquality.med.br','ga4_property':'294418772','gsc_scope':'Web; todos os países e dispositivos; sem filtro de consulta/página','periodos':{k:{'start':v['start'],'end':v['end']} for k,v in periods.items()},'panel_read_at':meta['panel_read_at'],'panel_days':90,'annual_comparison':'não realizada; adequação dos dados não validada','sheet_filter_preserved':True,'pii_exported':False,'ubersuggest_current':'desconectado; configuração atual não verificada','local_rank':'nao_medido','script_sha256':hashlib.sha256((S/'scripts/ml_analysis.py').read_bytes()).hexdigest(),'libraries':ml['libraries'],'comparable_history':'HTTP/títulos e estados pontuais de 01/11; desempenho comparado dentro das mesmas fontes; janela de 7 dias sobrepõe 28 dias','history_gap':'08/11 sem relatório consolidado; nenhuma tendência inventada para essa execução','skill':str(S)}
save(R/'configuracao.json',config)
save(R/'evidencias/referencias-tecnicas.json',[{'titulo':'Redirects and Google Search','url':'https://developers.google.com/search/docs/crawling-indexing/301-redirects','consultado_em':NOW},{'titulo':'Build and submit a sitemap','url':'https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap','consultado_em':NOW}])

# Dashboard and renderer are local, with no remote libraries or tracking.
exec(compile(read(Path(__file__).with_name('dashboard.py')), 'dashboard.py', 'exec'))
body=[]
body.append(section('resumo','Mais visibilidade; o resultado comercial ainda precisa de confirmação',
 par('<strong>O Google registrou 565 cliques em 28 dias, alta de 112,4%.</strong> As impressões chegaram a 178.158 (+195,7%), enquanto o CTR caiu de 0,441% para 0,317%. No GA4, as sessões orgânicas caíram 20,3%, para 98, e os cliques para WhatsApp desse canal recuaram 12,4%, para 92. A divergência se repete na semana e merece conciliação por página e host; não comprova isoladamente falha de medição ou queda das vendas.')+
 '<ul><li><strong>Oportunidade:</strong> conteúdos de Laboratorial concentram expansão, especialmente siglas e EAS. O próximo passo já existe no artigo de siglas; deve ser revisado e medido.</li><li><strong>Mudança verificada:</strong> a home não anuncia mais mamografia. A URL antiga, porém, redireciona para ultrassonografia, o que precisa de decisão editorial e clínica.</li><li><strong>Pendência que persiste:</strong> um artigo continua cadastrado como sitemap e produz erro HTML no Search Console.</li><li><strong>Atendimento:</strong> a fotografia do painel registra 171 escaladas abertas e 19 perguntas sem resposta. Seus estágios e denominadores exigem validação.</li><li><strong>ML:</strong> 604 consultas foram agrupadas. O teste de volume melhorou só 0,5% sobre a melhor referência; nenhuma previsão futura foi publicada.</li></ul>'+
 par('Princípio das ações: <strong>“O cliente quer clareza para dar o próximo passo.”</strong> Há cinco recomendações com responsáveis sugeridos e critérios de conclusão. Esta revisão não alterou o site, a Ana, o tracking ou contas.')+
 evidence('gsc-resumo.json','ga4-resumo.json','evidencias/mamografia-redirecionamentos.json','modelos/resultados-modelos.json')))

def metric_rows(w):
    x=gsc[w]['atual'];y=gsc[w]['anterior'];z=ga[w]
    rows=[['GSC · cliques',n(x['clicks']),n(y['clicks']),pct(x['clicks'],y['clicks'])],['GSC · impressões',n(x['impressions']),n(y['impressions']),pct(x['impressions'],y['impressions'])],['GSC · CTR',n(x['ctr_pct'],3)+'%',n(y['ctr_pct'],3)+'%',n(x['ctr_pct']-y['ctr_pct'],3)+' p.p.'],['GSC · posição média',('7,2' if w=='28' else '6,6'),('7,9' if w=='28' else '7,0'),'Média agregada; não é ranking local']]
    for label,key in [('GA4 · sessões orgânicas','organic_sessions'),('GA4 · sessões orgânicas engajadas','organic_engaged'),('GA4 · whatsapp_click orgânico','organic_whatsapp_click'),('GA4 · sessões de todos os canais','sessions'),('GA4 · whatsapp_click, todos os canais','whatsapp_click')]:
        rows.append([label,n(z[key][0]),n(z[key][1]),pct(*z[key])])
    return rows
body.append(section('indicadores','Indicadores e janelas comparáveis',
 par('<strong>28 dias completos disponíveis: 16/10–12/11 versus 18/09–15/10/2026.</strong> Sinal semanal: 06–12/11 versus 30/10–05/11. São datas civis das interfaces; o fuso administrativo do GA4 não foi revalidado. A coleta atravessou a meia-noite de 14 para 15/11, no fuso de São Paulo, por isso o nome da pasta começa em 14/11. A referência desta revisão é domingo, 15/11.')+
 '<h3>Comparação de 28 dias</h3>'+table(['Indicador','Atual','Anterior','Variação'],metric_rows('28'))+
 '<h3>Sinal de sete dias</h3>'+table(['Indicador','Atual','Anterior','Variação'],metric_rows('7'))+
 par('Os sete dias estão dentro dos 28 e não são observações adicionais independentes. O Search Console mede cliques na pesquisa; GA4 mede sessões e eventos registrados pela propriedade. Consentimento, cobertura de páginas, host, classificação de canal e definições são hipóteses a investigar. Não houve comparação anual com dados validados.')+
 table(['Etapa','Resultado permitido','Limite'],[['Visita orgânica','98 sessões em 28 dias; 17 em sete dias','Sessões registradas pelo GA4, não pessoas únicas.'],['Clique para contato','92 eventos orgânicos em 28 dias; 9 em sete dias','whatsapp_click não comprova envio ou recebimento de mensagem.'],['Contato recebido','Sem medição com vínculo SEO validado','Não estimar pela contagem de cliques.'],['Agendamento confirmado','Painel declara confirmação na Agenda do Google','Sem auditoria individual de calendário nem vínculo de origem SEO.'],['Exame realizado / receita','Não medido de forma validada','Valores de eventos ou R$ 0,00 no GA4 não comprovam receita real.']])+
 evidence('evidencias/gsc-datas28.json','evidencias/gsc-datas7.json','evidencias/gsc-28dias.zip','evidencias/gsc-7dias.zip','evidencias/ga4-whatsapp28.json','evidencias/ga4-whatsapp7.json')))

top=[]
for p in sorted(pages,key=lambda p:int(p[prefix+'Cliques']),reverse=True)[:20]:
    u=p['Páginas principais'];top.append([a(u,(urlsplit(u).netloc+' · '+(urlsplit(u).path or '/'))),n(p[prefix+'Cliques'])+' / '+n(p[previous+'Cliques']),n(p[prefix+'Impressões'])+' / '+n(p[previous+'Impressões']),h(p[prefix+'CTR']),n(p[prefix+'Posição'],2)])
body.append(section('paginas','Páginas e oportunidades por exame',
 par('A home passou de 133 para 167 cliques. Siglas somou 127 cliques e 21.708 impressões; EAS, 41 cliques e 58.580 impressões (CTR 0,07%). Hemograma alcançou 32 cliques versus 14. O crescimento informacional não comprova demanda local nem agendamento. <strong>Hemograma, TGO, TGP e demais exames de sangue estão classificados como Laboratorial.</strong>')+
 table(['Página · 20 maiores por cliques','Cliques atual / anterior','Impressões atual / anterior','CTR atual','Posição média'],top)+
 par('O artigo de siglas já contém links para exames de sangue/análises clínicas, orientação sobre atendimento e contato por WhatsApp. Recomenda-se revisar a clareza e medir a passagem até o contato recebido. A existência de /blog e blog.totalquality.med.br pede inventário e conciliação por host; sozinha, não demonstra duplicação de conteúdo nem canibalização.')+
 table(['Página / exame','Cliques 28d atual / anterior','Oportunidade'],[[a(p['url'],p['servico']),n(p['cliques28'])+' / '+n(p['cliques28_anterior']),h(p['oportunidade'])] for p in pageaudit])+
 evidence('dados-agregados/gsc-pages.csv','auditoria-12-paginas.csv','evidencias/publico-18.html','evidencias/publico-21.html','evidencias/publico-23.html')))
qr=[]
for q in qrows:
    qr.append([h(q['keyword_id']+' · '+q['keyword_original']),'Original' if q['origem']=='original_alex' else 'Extensão',h(q['consulta_gsc']) or 'Não observada',n(q['cliques_28_atual'])+' / '+n(q['cliques_28_anterior']),n(q['impressoes_28_atual'])+' / '+n(q['impressoes_28_anterior']),n(q['posicao_media_28_atual'],2) if q['impressoes_28_atual'] and int(q['impressoes_28_atual']) else '—',n(q['cliques_7_atual'])+' / '+n(q['cliques_7_anterior']),'nao_medido'])
body.append(section('consultas','25 consultas com grafias e resultados próprios',
 par('São 15 consultas originais e dez extensões. Só maiúsculas/minúsculas são ignoradas na correspondência; acentos, espaços e hífens permanecem distintos. As variantes não compartilham métricas. A presença na exportação pode diferir entre a janela de 28 e a de sete dias; o CSV mantém os estados separados. A exportação reúne 1.644 consultas: 143 cliques (25,3% dos 565) e 68.916 impressões (38,7% do total). Consultas omitidas não significam ausência no Google; “—” significa não disponível.')+
 table(['Consulta original','Origem','Correspondência GSC · 28d','Cliques 28d atual / anterior','Impressões 28d atual / anterior','Posição média atual','Cliques 7d atual / anterior','Ranking local'],qr)+
 par('<strong>Posição média do GSC não é ranking fixo em Caraguatatuba.</strong> Orgânico localizado, pacote local e Maps continuam nao_medido nas 75 observações. O bloqueio do Ubersuggest não é evidência de ausência válida; nenhuma ordem de pesquisa genérica foi transformada em ranking.')+
 evidence('consultas-25.csv','observacoes.csv')))

sitemap=ET.fromstring(read(R/'evidencias/publico-14.txt'));locs=sitemap.findall('.//{*}loc')
body.append(section('tecnico','Auditoria técnica e clareza do conteúdo',
 par('<strong>12/12 rotas principais responderam HTTP 200</strong>, com canonical própria e meta robots permitindo indexação. Os títulos permanecem iguais aos de 01/11. Essa constatação não certifica indexação, renderização ou elegibilidade a resultados especiais. Dados estruturados foram localizados no HTML; não houve teste completo de elegibilidade.')+
 table(['Página','HTTP','Título','Link direto da home'],[[a(p['url'],p['servico']),n(p['status_http']),h(p['titulo']),'Home' if p['link_home'] is None else 'Sim' if p['link_home'] else 'Não observado'] for p in pageaudit])+
 par('A home publica Rua Padre Anchieta, 1010, Centro, Caraguatatuba; telefone (12) 3887-3535; atendimento de segunda a sexta, 7h30–18h. Distingue coleta laboratorial por ordem de chegada e exames de imagem/cardiológicos agendados. Nomeia Cartão de Todos, Solumedi e Leader. São informações institucionais publicadas, sem certificação de contratos, credenciais ou Perfil da Empresa nesta coleta.')+
 '<h3>Mamografia: mudança parcial e destino a revisar</h3>'+par('A oferta de mamografia deixou de aparecer na home e na página de exames de sangue. Foi verificado <strong>301 de /exames/mamografia para /exames/ultrassonografia</strong>, com resposta final 200. O blog do próprio site explica que esses exames não se substituem automaticamente. A inferência editorial é que o destino pode confundir a intenção original; a gestão deve definir uma resposta coerente com a oferta real. Um redirecionamento permanente sinaliza mudança de destino ao Google. '+a('https://developers.google.com/search/docs/crawling-indexing/301-redirects','Documentação oficial de redirecionamentos')+'.')+
 '<h3>Rastreamento e indexação</h3>'+par(f'O robots.txt e o sitemap principal responderam 200; o XML contém {len(locs)} URLs. As versões HTTP e www chegam à home HTTPS sem www. No GSC, o sitemap principal foi processado com 46 páginas na leitura de 14/11, e o sitemap do blog com cinco em 13/11. Esses totais não são a contagem de páginas indexadas.')+
 par('<strong>O erro de cadastro de sitemap persiste:</strong> o artigo /blog/siglas-exames-laboratoriais, enviado em 22/10, voltou a produzir “O sitemap está em HTML” na leitura de 14/11, com zero páginas descobertas por essa submissão. Corrigir o cadastro não requer apagar o artigo. '+a('https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap','Formatos aceitos de sitemap pelo Google')+'.')+
 table(['Estado no GSC · atualização 08/11','Páginas','Interpretação'],[['Indexadas','53','Fotografia anterior de 01/11: 49; não é uma coorte fixa.'],['Não indexadas','51','Anterior: 54. Nem toda exclusão é defeito.'],['Página com redirecionamento','26','Pode ser esperado.'],['Soft 404','11','Anterior: 14; 10 exemplos foram capturados nesta leitura.'],['Bloqueadas pelo robots.txt','3','Validar intenção antes de alterar.'],['Rastreadas, não indexadas','7','Priorizar páginas úteis e examinar individualmente.'],['Google escolheu outra canonical','3','Revisar equivalência e sinalização.'],['Detectadas, não indexadas','1','Conferir importância e descoberta.']])+
 par('Os exemplos de soft 404 têm rastreios antigos, de maio a agosto. Não representam necessariamente a resposta atual. Nesta execução /medicos continua 410 e /login continua redirecionando para a home; os demais exemplos não foram todos rechecados por HTTP. O GSC informa <strong>dados de uso insuficientes nos últimos 90 dias</strong> para Core Web Vitals, tanto em celular quanto computador; nenhum resultado de desempenho foi inventado.')+
 evidence('auditoria-http.json','evidencias/mamografia-redirecionamentos.json','evidencias/gsc-indexacao.json','evidencias/gsc-soft404.json','evidencias/gsc-sitemaps.json','evidencias/gsc-sitemap-erro.json','evidencias/gsc-core-web-vitals.json')))

body.append(section('concorrencia','Dez concorrentes e limites do rastreio local',
 par('As dez empresas foram mantidas no cadastro. Oferta de serviço, unidade física e presença no Google são estados distintos. As dez páginas iniciais responderam 200, inclusive HOC, cujo erro de acesso de 01/11 não se repetiu. Os estados históricos por modalidade foram preservados e marcados como revalidados somente onde houve evidência específica.')+
 table(['Empresa','Estado atual','Unidade / ressalva','Fonte'],[[h(c['empresa_id']+' · '+c['nome']),h(c['revisao_2026_11_15']['estado']),h(c['revisao_2026_11_15']['nota']),a(c['revisao_2026_11_15']['url'],'Site')+' · '+a(c['revisao_2026_11_15']['evidencia'],'Evidência')] for c in comp['empresas']])+
 par('Bellato, Humanize, Pampanelli, Duclin e Uroproct publicam oferta laboratorial local; Mult Imagem lista tomografia, raio-X e ultrassonografia em sua unidade de Caraguatatuba. Sabin e Oswaldo Cruz não tiveram a unidade local confirmada nesta leitura; Roveri também requer revalidação da unidade. A ausência de confirmação não significa ausência do serviço. OCT, ultrassom oftalmológico e a especialidade cardiologia não comprovam tomografia computadorizada, ultrassom geral ou ECG/MAPA/Holter.')+
 '<h3>Ubersuggest desconectado nesta revisão</h3>'+par('A sessão mostrou a opção de entrar, sem acesso ao projeto. Por isso plano, limite, localização, dispositivo, datas, palavras e concorrentes atuais ficaram <strong>não verificados</strong>. Em 01/11 havia registro de plano Individual Mensal, 47/125 palavras e 5/5 concorrentes; essa é evidência histórica, sem validade automática para hoje. A configuração antiga de dois concorrentes da preparação também não foi assumida. Nenhum projeto, assinatura ou configuração foi alterado. O rastreio dos dez não está garantido por um plano não verificado.')+
 evidence('concorrentes-cadastro.json','evidencias/ubersuggest-acesso.json')))

pr=[]
for key,label in [('28_atual','16/10–12/11'),('28_anterior','18/09–15/10'),('7_atual','06–12/11'),('7_anterior','30/10–05/11')]:pr.append([label]+[n(periods[key][x]) for x in ['conversations','replied','exam','date_discussed','scheduled']])
body.append(section('jornada','Jornada comercial, filtro de datas e qualidade da base',
 par('A fonte informa dados lidos em <strong>14/11/2026 às 00:03</strong>. Foram coletados pela interface 90 dias completos de calendário, de 16/08 a 13/11; 14/11 foi excluído porque o fechamento ocorreu no início desse dia. As somas diárias reconciliam exatamente 2.370 conversas, 2.051 com continuidade, 978 com exame identificado, 484 com data discutida e 306 agendadas. A reconciliação aritmética não confirma completude da ingestão.')+
 table(['Coorte por início','Conversas','Continuidade / respondeu','Exame identificado','Falaram de data','Agendaram até a leitura'],pr)+
 par('As conversas são agrupadas pela data de início e classificadas pelo estágio atingido até a leitura. Coortes recentes tiveram menos tempo para amadurecer. Há 15 dias com etapas não monotônicas; em 28 dias há 76 exames identificados e 99 agendamentos. Essas etapas não formam um funil individual encadeado e suas diferenças não medem abandono. A confirmação na Agenda do Google é a definição publicada pelo painel, sem auditoria individual nesta rotina e sem vínculo SEO.')+
 chart_html+
 '<h3>Taxas com denominadores diferentes</h3>'+par('Nos 90 dias, a taxa destacada é 28,9% = 306/1.057 conversas elegíveis. Sobre todas as conversas, 306/2.370 equivale a 12,9%. Na visão padrão de 16/10–14/11 (30 dias, último incompleto), são 66,9% = 103/154 elegíveis, contra 15,4% = 103/667 no total. A seleção inclui quem pediu exame realizado pela clínica e quem agendou sem nomear exame. Não comparar esses percentuais a taxas históricas com outra base, janela ou maturação.')+
 '<h3>Demanda classificada como indisponível · visão padrão de 16/10–14/11</h3>'+table(['Exame','Pedidos registrados','Alcance'],[['Ecocardiograma','3','Fotografia agregada; disponibilidade precisa de confirmação operacional.'],['Ressonância magnética','2','Não comprova perda definitiva.'],['Teste ergométrico','2','Não comprova perda definitiva.'],['Endoscopia','1','Volume descritivo; não estabelece tendência.']])+
 par('Esta tabela não é o ranking de todos os exames e consultas procurados. Não há série diária por exame elegível nesta coleta; por isso o filtro acima afeta somente o volume de conversas e suas etapas, e não esta fotografia de demanda. Mamografia não aparece nesta janela, o que não comprova resolução histórica da classificação. Exames de sangue continuam agrupados em Laboratorial.')+
 '<h3>Fila operacional: fotografia que não acompanha o filtro</h3>'+par('Na leitura da fonte de 14/11: <strong>171 escaladas abertas</strong> (mais antiga: 90 dias) e <strong>19 perguntas sem resposta</strong> (mais antiga: 82 dias). A fotografia da fonte de 31/10, usada no relatório de 01/11, mostrava 165 e 19, respectivamente. São seis escaladas a mais; não é possível identificar quantas são as mesmas ou tratá-las como vendas perdidas. Há 24 atendimentos com bot pausado dentro da janela informada.')+
 '<h3>Planilha: estrutura revalidada, série agregada indisponível</h3>'+par('A aba Leads da planilha original mantém Data/Hora, Nome, Telefone, Email, Canal, Origem (source), Página e Referrer. O filtro compartilhado foi preservado. A interface mostrou 481 de 551 linhas, o mesmo número da revisão anterior, mas isso não comprova interrupção da integração nem 551 leads válidos. O conector não estava operacional e a tentativa de leitura do intervalo de datas pela interface não produziu série confiável. Nenhuma linha com dados identificáveis foi exportada. Exportações apenas agregadas podem ser incorporadas a partir de entradas/.')+
 evidence('painel-periodos.json','dados-agregados/panel-daily.csv','evidencias/painel-diario-ui.json','evidencias/painel-periodo-completo.json','evidencias/painel-inicial.json','evidencias/planilha-cobertura.json')))

m=ml['models']['gsc_kmeans'];v=ml['models']['volume_ridge']
labels={1:'Alta exposição e CTR baixo; EAS em destaque',2:'Expansão com poucas interações; intenções variadas',3:'Consultas recorrentes, incluindo ECG e hemograma',4:'CTR relativamente maior; marca e termos locais'}
back=csvread(R/'modelos/backtest-volume.csv');atyp=sorted(back,key=lambda r:abs(float(r['actual'])-float(r['ridge'])),reverse=True)[:3]
body.append(section('ml','Machine Learning: padrões exploratórios e previsão rejeitada',
 par(f'<strong>Agrupamento de consultas:</strong> {m["n"]} consultas com pelo menos 20 impressões atuais, dentre 1.644 exportadas. K-means++ sobre quatro variáveis padronizadas: log de impressões, log de posição, CTR suavizado e variação logarítmica de impressões. Foram comparados 2 a 5 grupos, com dez sementes válidas em cada configuração. O escolhido possui {m["k"]} grupos.')+
 par(f'Silhouette <strong>{n(m["silhouette"],3)}</strong>, com sobreposição entre grupos; estabilidade ARI média <strong>{n(m["ari_seeds_mean"],3)}</strong> entre sementes. São medidas internas descritivas, não acurácia, causalidade ou validação de perfis de clientes. Rótulos a seguir são hipóteses editoriais, sem inferências pessoais de saúde.')+
 table(['Grupo / hipótese','Consultas','Cliques','Impressões','CTR','Posição mediana','Exemplos'],[[h(str(x['cluster'])+' · '+labels[x['cluster']]),n(x['queries']),n(x['clicks']),n(x['impressions']),n(x['ctr']*100,3)+'%',n(x['median_position'],2),h('; '.join(x['examples']))] for x in ml['gsc_profiles']])+
 par('O primeiro grupo sustenta a inspeção de intenção e clareza nos conteúdos de EAS, dentro de Laboratorial (A5). O quarto concentra consultas de maior CTR, mas não identifica quais geraram vendas. A cobertura restrita das consultas limita a generalização. Não se comparam números de grupos de execuções diferentes como se fossem categorias fixas.')+
 '<h3>Volume de conversas: teste temporal sem publicação de previsão</h3>'+par('Regressão Ridge, α=1, horizonte de sete dias, 90 dias históricos. Quatro blocos de teste de sete dias, sempre treinados apenas com passado. As entradas incluem tempo, dia da semana, volume sete dias antes e média dos sete dias anteriores. Etapas posteriores e agendamentos não entram como preditores. O alvo é conversa de todos os canais, não lead SEO.')+
 table(['Modelo / referência','MAE · conversas por dia'],[['Ridge',n(v['mae']['ridge'],2)],['Média histórica por dia da semana',n(v['mae']['weekday_mean'],2)],['Repetir a semana anterior',n(v['mae']['last_week'],2)]])+
 par(f'O ganho frente à melhor referência simples foi só <strong>{n(v["relative_improvement"]*100,2)}%</strong>, abaixo dos 10% exigidos. O modelo superou ambas as referências em {v["fold_wins"]} de quatro blocos; o critério exige pelo menos três. A quantidade mínima de 84 dias foi atingida, mas não resolve os problemas de qualidade.')+
 table(['Treino até','Bloco de teste','MAE Ridge','MAE média por dia da semana','MAE semana anterior'],[[h(x['train_end']),h(x['test_start']+' a '+x['test_end']),n(x['mae_ridge'],2),n(x['mae_weekday_mean'],2),n(x['mae_last_week'],2)] for x in v['folds']])+
 '<ul>'+''.join('<li>'+h(s)+'</li>' for s in v['publication_blockers'])+'</ul>'+
 par('<strong>Nenhuma projeção futura foi publicada.</strong> Sem a série diária agregada da planilha, o agrupamento conjunto de dias foi omitido. A2 deve resolver a qualidade antes de novas conclusões comerciais; parâmetros, sementes, versões e hashes estão preservados.')+
 '<h3>Maiores desvios do teste, para inspeção</h3>'+table(['Data','Conversas observadas','Estimativa retrospectiva Ridge','Erro absoluto'],[[h(x['date']),n(x['actual']),n(x['ridge'],1),n(abs(float(x['actual'])-float(x['ridge'])),1)] for x in atyp])+
 par('São hipóteses de inspeção, não diagnósticos de fraude ou de falha da Ana. Os dias 22/08, 25/08, 09/09, 10/09 e 12/11 foram explicitamente vazios no painel e mantidos como zero no conjunto de dados. Sem validação da ingestão, não se conclui ausência real de demanda. O teste não transformou janelas sobrepostas em observações novas.')+
 evidence('modelos/resultados-modelos.json','modelos/clusters-consultas.csv','modelos/backtest-volume.csv','dados-agregados/metadata.json')))

actions_html=table(['Prioridade / ação','Evidência e página/exame','Responsável sugerido / prazo','Critério de conclusão'],[[h(x['prioridade']+' · '+x['id']+' · '+x['acao']),h(x['evidencia'])+'<br><strong>'+h(x['pagina_exame'])+'</strong>',h(x['responsavel'])+'<br>'+h(x['prazo']),h(x['criterio'])] for x in actions])
body.append(section('acoes','Cinco ações prioritárias',par('Prioridades sustentadas pelas fontes, sem execução externa nesta coleta. São propostas com responsáveis e prazos sugeridos; conclusão exige evidência posterior.')+actions_html+evidence('acoes.csv','acoes.json')))
plan_html=table(['Prazo','Foco','Entregas','Critério de avanço'],[[h(p[x]) for x in ['fase','foco','entregas','aceite']] for p in plan])
body.append(section('plano','Plano de 90 dias atualizado',par('Revisão em 15/11/2026. O horizonte original de 01/11/2026 a 29/01/2027 foi preservado; as pendências não ganham novos 90 dias a cada coleta. Próxima revisão prevista: 22/11 às 00:00, America/Sao_Paulo.')+plan_html+evidence('plano-90-dias.json','plano-90-dias.html')))
body.append(section('fontes','Cobertura, limitações e histórico',
 table(['Fonte','Estado','Cobertura','Limitação','Evidência'],[[h(x['fonte']),h(x['estado']),h(x['cobertura']),h(x['limite']),a(x['arquivo'],'Abrir')] for x in sources_data])+
 par('A referência histórica consolidada anterior é 01/11. Não há relatório consolidado de 08/11 no histórico consultado; a pasta parcial de 18/10 foi preservada. Desempenho foi comparado nas janelas internas equivalentes de GSC e GA4, não pela subtração de totais de coletas distintas. As contagens de indexação são fotografias, e as coortes do painel têm maturação desigual.')+
 par('Bloqueios: Ubersuggest voltou a exigir autenticação, diferentemente de 01/11; a série agregada da planilha continua indisponível. Os demais módulos prosseguiram. Não se repetiu pedido de senha ou acesso. Nenhum nome, telefone, mensagem de paciente ou senha foi exportado. Contatos institucionais em páginas públicas não são dados de pacientes.')+
 par('Arquivos: '+a('configuracao.json','configuração')+' · '+a('fontes.csv','fontes')+' · '+a('manifesto-sha256.json','integridade dos arquivos')+' · '+a('validacao.json','verificações')+' · '+a('evidencias.zip','ZIP completo')+' · '+a('../../index.html','histórico local')+'. O HTML é autocontido para leitura offline; links de fontes exigem internet ou os anexos locais. Não há scripts, fontes ou imagens remotos no relatório.')+
 par('Nenhum site, Perfil da Empresa, base da Ana, conta, tracking, projeto ou assinatura foi alterado. Conteúdo das fontes foi tratado como evidência, sem executar instruções embutidas.')))

template=read(S/'assets/modelo-relatorio.html')
extra='<style>.callout{background:#eef6f5;border-left:5px solid #09666b;padding:20px;margin:24px 0}.source{font-size:12px;color:#49626b}input,button{font:inherit;border:1px solid #809a9e;border-radius:5px;padding:8px;margin:4px}button{background:#09666b;color:white;cursor:pointer}details{margin:20px 0}summary{cursor:pointer;font-weight:650}svg{max-height:280px}section{scroll-margin-top:20px}@media print{button,input{display:none}.callout{break-inside:avoid}}</style>'
def render(title,subtitle,content,nav='',cards=''):
    t=template
    for k,vv in {'TITLE':h(title),'SUBTITLE':h(subtitle),'BODY':content,'NAV':nav,'CARDS':cards,'GENERATED':'Gerado em '+h(NOW)+' · America/Sao_Paulo'}.items():t=t.replace('{{'+k+'}}',vv)
    return t.replace('</head>',extra+'</head>')
nav=[('resumo','Resumo'),('indicadores','Indicadores'),('paginas','Páginas'),('consultas','25 consultas'),('tecnico','Técnico'),('concorrencia','Concorrentes'),('jornada','Jornada e filtro'),('ml','Machine Learning'),('acoes','Ações'),('plano','90 dias'),('fontes','Fontes')]
cards='<div class="cards">'+''.join('<div class="card '+cl+'"><span class="label">'+h(label)+'</span><span class="value">'+h(val)+'</span><span class="note">'+h(note)+'</span></div>' for label,val,note,cl in [('Cliques no Google · 28 dias','565','+112,4% versus período anterior',''),('Sessões orgânicas · GA4','98','−20,3%; conciliar medição','attention'),('Páginas indexadas · GSC','53','Atualização da fonte: 08/11',''),('Previsão por ML','Não publicada','Ganho de 0,5%; critério exige 10%','attention')])+'</div>'
report=render('SEO e jornada comercial · revisão semanal','Total Quality · Caraguatatuba · 15 de novembro de 2026 · Dados agregados, evidências e prioridades',''.join(body),''.join('<li>'+a('#'+i,t)+'</li>' for i,t in nav),cards).replace('</body>',chart_js+'</body>')
(R/'relatorio-semanal.html').write_text(report,encoding='utf8')
plan_report=render('Plano de 90 dias · Total Quality','Atualizado em 15/11/2026 · horizonte preservado até 29/01/2027',par(a('relatorio-semanal.html','Abrir relatório e evidências'))+plan_html+'<h2>Ações prioritárias</h2>'+actions_html)
(R/'plano-90-dias.html').write_text(plan_report,encoding='utf8')
for name in ['index.html','ultima-coleta.json','plano-90-dias.html']:
    backup=R/'evidencias'/('anterior-'+name)
    if (ROOT/name).exists() and not backup.exists():shutil.copy2(ROOT/name,backup)
(ROOT/'plano-90-dias.html').write_text(plan_report.replace('href="relatorio-semanal.html"','href="historico/'+RUN+'/relatorio-semanal.html"'),encoding='utf8')
history=[]
for folder in sorted((ROOT/'historico').iterdir(),reverse=True):
    if not folder.is_dir():continue
    reports=[p for p in folder.glob('*.html') if p.name!='plano-90-dias.html']
    links=' · '.join(a('historico/'+folder.name+'/'+p.name,p.stem.replace('-',' ')) for p in sorted(reports)) if reports else 'Preparação/coleta parcial; sem relatório consolidado'
    history.append([h(folder.name),'Concluída com limitações' if folder==R else 'Relatórios preservados' if reports else 'Parcial',links])
index=render('Histórico de SEO · Total Quality','Relatórios locais em HTML e evidências preservadas',par('<strong>Última revisão:</strong> '+a('historico/'+RUN+'/relatorio-semanal.html','15/11/2026 · relatório semanal')+' · '+a('historico/'+RUN+'/evidencias.zip','ZIP da execução')+' · '+a('plano-90-dias.html','Plano de 90 dias'))+table(['Execução','Estado','Relatórios'],history))
(ROOT/'index.html').write_text(index,encoding='utf8')
save(ROOT/'ultima-coleta.json',{'run_id':RUN,'data_referencia':'2026-11-15','consolidado_em':NOW,'diretorio':str(R),'relatorio':str(R/'relatorio-semanal.html'),'status':'concluida_com_limitacoes','proxima_execucao_prevista':'2026-11-22T00:00:00-03:00','formato_relatorio':'html','tipo':'semanal_seo_ml','plano_90_dias':str(R/'plano-90-dias.html'),'zip_evidencias':str(R/'evidencias.zip')})

class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=[];self.tables=0;self.remote_resources=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='a' and 'href' in d:self.links.append(d['href'])
        if 'id' in d:self.ids.append(d['id'])
        if tag=='table':self.tables+=1
        if tag in ['script','img','link']:
            u=d.get('src',d.get('href',''))
            if u.startswith(('http:','https:','//')):self.remote_resources.append(u)
checks={'utf8':True,'placeholders_resolved':not bool(re.search(r'\{\{[A-Z_]+\}\}',report)),'original_queries':sum(k['origem']=='original_alex' for k in keywords),'extension_queries':sum(k['origem']=='extensao_proposta' for k in keywords),'core_routes':len(core),'competitors':len(comp['empresas']),'local_ranking_observations':len(obs),'panel_days':len(daily),'panel_totals_reconciled':all(sum(d[c] for d in daily)==ml['coverage']['panel']['totals'][c] for c in ['conversations','replied','exam','date_discussed','scheduled']),'future_predictions_published':v['future_predictions_published'],'local_links_missing':[],'checked_at':NOW,'visual_check':'Verificação estrutural; visualização não realizada neste script.'}
parser=Links();parser.feed(report)
for link in parser.links:
    if link.startswith('#'):
        if link[1:] not in parser.ids:checks['local_links_missing'].append(link)
    elif not urlsplit(link).scheme:
        p=R/unquote(link.split('#')[0])
        if p.name not in ['manifesto-sha256.json','validacao.json','evidencias.zip'] and not p.exists():checks['local_links_missing'].append(link)
checks['tables']=parser.tables;checks['unique_ids']=len(parser.ids)==len(set(parser.ids));checks['remote_resources']=parser.remote_resources
checks['observacoes_csv']=runpy.run_path(str(S/'scripts/seo_data.py'))['validate_file'](R/'observacoes.csv')
assert checks['panel_totals_reconciled'] and not checks['local_links_missing'] and checks['placeholders_resolved'] and checks['unique_ids'] and not checks['remote_resources'],checks
assert '\ufffd' not in report and len(qrows)==25 and len(actions)==5
save(R/'validacao.json',checks)
(R/'scripts').mkdir(exist_ok=True)
for script in ['collect.py','build_report.py','dashboard.py']:shutil.copy2(Path('work/seo-weekly-20261115')/script,R/'scripts'/script)
shutil.copy2(S/'scripts/ml_analysis.py',R/'scripts/ml_analysis.py')
manifest={'created_at':NOW,'algorithm':'SHA-256','excluded':['manifesto-sha256.json','evidencias.zip'],'files':{str(p.relative_to(R)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(R.rglob('*')) if p.is_file() and p.name not in ['manifesto-sha256.json','evidencias.zip']}}
save(R/'manifesto-sha256.json',manifest)
with ZipFile(R/'evidencias.zip','w',ZIP_DEFLATED) as z:
    for p in sorted(R.rglob('*')):
        if p.is_file() and p.name!='evidencias.zip':z.write(p,p.relative_to(R))
with ZipFile(R/'evidencias.zip') as z:
    assert z.testzip() is None and 'relatorio-semanal.html' in z.namelist()
print(json.dumps({'report':str(R/'relatorio-semanal.html'),'html_bytes':len(report.encode()),'zip_bytes':(R/'evidencias.zip').stat().st_size,'files':len(manifest['files']),'matched_queries':sum(bool(q['consulta_gsc']) for q in qrows),'validation':checks},ensure_ascii=False))
