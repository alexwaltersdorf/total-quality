from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin, urlsplit, unquote
from html import escape as esc
from html.parser import HTMLParser
from zipfile import ZipFile, ZIP_DEFLATED
import json, csv, io, re, hashlib, shutil, runpy, xml.etree.ElementTree as ET

ROOT=Path('outputs/seo-total-quality').resolve()
R=Path(Path('work/seo-weekly-20261122/run.txt').read_text().strip()).resolve()
S=Path('[caminho local]
PREV=ROOT/'historico/2026-11-14_235908-semanal'
NOW=datetime.now(timezone(timedelta(hours=-3))).isoformat()
RUN=R.name
CONFIG='tq-semanal-20261122-publico-ubersuggest-ml-v1'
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

public=obj(R/'auditoria-http.json'); core=public[:12]; follow=obj(R/'auditoria-seguimento.json')
oldpub=obj(PREV/'auditoria-http.json'); oldmap={p['url_solicitada']:p for p in oldpub}
ml=obj(R/'modelos/resultados-modelos.json');meta=obj(R/'dados-agregados/metadata.json');periods=obj(R/'painel-periodos.json')
daily=csvread(R/'dados-agregados/panel-daily.csv')
for x in daily:
    for k in x:
        if k!='date':x[k]=int(x[k])
sheet=obj(R/'dados-agregados/sheet-daily-extended.json');sheetcov=obj(R/'dados-agregados/planilha-cobertura.json')
sheetpages=obj(R/'dados-agregados/sheet-pages-coverage.json')['pages']
sheetdaypages=obj(R/'dados-agregados/sheet-daily-pages.json')['rows']
uber={d:obj(R/('evidencias/ubersuggest-local-'+d+'.json')) for d in ['desktop','mobile']}
brazil=obj(R/'evidencias/ubersuggest-brasil-desktop.json');project=obj(R/'evidencias/ubersuggest-projeto.json');limits=obj(R/'evidencias/ubersuggest-limites.json')
kw=csvread(S/'assets/palavras-chave.csv'); headers=next(csv.reader(io.StringIO(read(S/'assets/modelo-observacoes.csv'))))
obs=[]; qrows=[]
for q in kw:
    queryrow={**q,'gsc_atual':'bloqueado_autenticacao'}
    for device in ['desktop','mobile']:
        match=next((x for x in uber[device]['keywords'] if x['keyword'].casefold()==q['keyword_original'].casefold()),None)
        pos=match.get('new_position') if match else None
        if match and match['status']=='ok' and pos and pos.get('date'):
            state='encontrado' if pos['position'] is not None else 'nao_encontrado_ate_limite'
        elif match and match['status']=='unstable':state='erro_coleta'
        else:state='nao_medido'
        queryrow[device+'_status']=state;queryrow[device+'_posicao']=pos.get('position') if pos else None;queryrow[device+'_data']=pos.get('date') if pos else None
        row={k:'' for k in headers};valid=state in ['encontrado','nao_encontrado_ate_limite']
        row.update(run_id=RUN,observacao_id=q['keyword_id']+'-organico-'+device,config_id=CONFIG+'-'+device,coletado_em=NOW,fuso_coleta='America/Sao_Paulo',data_referencia=pos.get('date','') if pos else '',motor='Google',ferramenta='Ubersuggest',fonte_tipo='exportacao_ranking',keyword_original=q['keyword_original'],keyword_normalizada=q['keyword_normalizada'],cluster_servico=q['cluster_servico'],pais='BR',cidade_efetiva='Caraguatatuba, Estado de São Paulo, Brasil',metodo_localizacao='localidade do fornecedor 1031546',idioma='pt',dispositivo=device,canal='organico',profundidade='100' if valid else '',criterio_posicao='posição orgânica reportada pelo fornecedor',alvo_id='total-quality',empresa_id='TQ',url=(pos.get('url') or q['url_alvo']) if pos else q['url_alvo'],status=state,presenca_serp='observada' if state=='encontrado' else 'nao_observada_na_profundidade' if state=='nao_encontrado_ate_limite' else 'nao_medida',posicao=str(pos['position']) if state=='encontrado' else '',evidencia_arquivo='evidencias/ubersuggest-local-'+device+'.json',evidencia_resumo='Leitura do relatório armazenado do fornecedor; localização confirmada por location_suggest.',notas='Grafia própria; correspondência ignora somente maiúsculas/minúsculas. Ausência válida segundo cobertura Top 100 declarada pela ferramenta. Data por palavra; não é medição ao vivo de 22/11. Comparação antiga preservada na evidência, sem tendência semanal inferida.')
        obs.append(row)
    for channel in ['pacote_local','maps']:
        row={k:'' for k in headers};row.update(run_id=RUN,observacao_id=q['keyword_id']+'-'+channel,config_id=CONFIG,coletado_em=NOW,fuso_coleta='America/Sao_Paulo',data_referencia='2026-11-22',motor='Google',ferramenta='auditoria_fontes',fonte_tipo='auditoria_sem_ranking_local',keyword_original=q['keyword_original'],keyword_normalizada=q['keyword_normalizada'],cluster_servico=q['cluster_servico'],pais='BR',idioma='pt-BR',canal=channel,alvo_id='total-quality',empresa_id='TQ',url=q['url_alvo'],status='nao_medido',presenca_serp='nao_medida',evidencia_resumo='Nenhuma medição válida do canal nesta execução.',notas='Ranking orgânico não equivale a pacote local nem Maps.')
        obs.append(row)
    qrows.append(queryrow)
csvwrite(R/'observacoes.csv',obs,headers);csvwrite(R/'consultas-25.csv',qrows)
rankcoverage={d:sum(q[d+'_status'] in ['encontrado','nao_encontrado_ate_limite'] for q in qrows) for d in ['desktop','mobile']}
save(R/'cobertura-rankings.json',{'consultas':25,'por_dispositivo':rankcoverage,'criterio':'Mesma grafia, preservando acentos e hífens. Referência real por palavra; Brasil e Caraguatatuba separados.','maps':'nao_medido','pacote_local':'nao_medido'})

names=['Home','Laboratorial · análises clínicas','Tomografia','Raio-X','Ultrassonografia','Toxicológico','MAPA','Holter','Espirometria','EEG','ECG','Laboratorial · sangue']
opps=['Preservar distinção entre coleta sem agendamento e exames agendados.','Revisar CTAs e vincular contato recebido com origem validada.','Conferir adequação da página à intenção; fornecedor mostra também artigo informacional.','Não transferir ranking da grafia sem hífen para “Raio-x”.','Título agora inclui “Ultrassom”; monitorar efeito somente com dados posteriores equivalentes.','Distinguir “Toxicológico” de “exame toxicológico”; instabilidade do fornecedor não é ausência.','Validar intenção, modalidade e duração; consulta exata não encontrada no Top 100 nesta leitura.','A variante “holter 24 horas” não substitui “Holter”; manter medições próprias.','Revisar conteúdo local sem tratar ausência do fornecedor como prova de falta de demanda.','Preservar disponibilidade e preparo validado; posição local não encontrada no limite informado.','Revisar passagem do artigo informacional ao serviço; não atribuir vendas ao ranking.','Consolidar Hemograma, TGO e TGP em Laboratorial e medir o próximo passo.']
home_links={urljoin(core[0]['url_final'],u).split('#')[0] for u in core[0]['links']}
pageaudit=[]
for i,p in enumerate(core):
    old=oldmap[p['url_solicitada']]
    pageaudit.append({'servico':names[i],'url':p['url_solicitada'],'status_http':p['status_http'],'titulo':p['titulo'],'titulo_anterior':old.get('titulo'),'canonical':' | '.join(p.get('canonical',[])),'meta_robots':' | '.join(p.get('meta_robots',[])),'link_home':None if i==0 else p['url_solicitada'] in home_links,'oportunidade':opps[i],'evidencia':p['evidencia_arquivo']})
csvwrite(R/'auditoria-12-paginas.csv',pageaudit);save(R/'auditoria-12-paginas.json',pageaudit)
comp=obj(PREV/'concorrentes-cadastro.json')
for i,c in enumerate(comp['empresas']):
    p=public[33] if i==6 else public[23+i]
    revision=dict(c['revisao_2026_11_15']);revision.update(evidencia=p['evidencia_arquivo'],status_http=p['status_http'],data_consulta='2026-11-22')
    if i==4:revision.update(estado='Laboratorial e toxicológico: oferta local publicada',nota='Rua Taubaté, 48, Sumaré, Caraguatatuba; toxicológico explicitamente publicado.')
    if i==9:revision.update(estado='Unidade citada; modalidades gerais pendentes',nota='Site acessível e cita Caraguatatuba. OCT/ultrassom oftalmológico não comprovam modalidades gerais.')
    c['revisao_2026_11_22']=revision
    verified=[{'laboratorio'},set(),{'laboratorio'},set(),{'laboratorio','toxicologico'},{'laboratorio'},{'tomografia','raio_x','ultrassonografia'},set(),{'laboratorio','ultrassonografia'},set()][i]
    for s in c['servicos']:
        s['verificacao_22nov']='Não revalidado nesta leitura; estado histórico preservado'
        if s['cluster_servico'] in verified:s.update(estado_evidencia='oferta_local_publicada',data_consulta_efetiva='2026-11-22',fonte_url=p['url_solicitada'],verificacao_22nov='Oferta local publicada revalidada')
comp['revisado_em']=NOW;save(R/'concorrentes-cadastro.json',comp)

actions=[
 {'id':'A1','prioridade':'P1','acao':'Restabelecer dados atuais e validar ingestão','evidencia':'GSC/GA4 exigem reautenticação; conector sem vínculo. Leads contém 551 registros, todos até 29/10. Painel termina em 20/11 e reporta três dias vazios na semana.','pagina_exame':'Medição de todas as páginas; aba Leads e painel','responsavel':'Responsável pelos acessos + mensuração + integração','prazo':'Até 29/11/2026','criterio':'Retomar leitura autorizada ou receber exportações agregadas; explicar ausência de datas recentes na planilha e dias vazios do painel; documentar fuso e capturas; reconciliar 28×28 e 7×7 sem preencher lacunas como zero.','estado':'Novo bloqueio Google; leitura da planilha recuperada, mas base antiga'},
 {'id':'A2','prioridade':'P1','acao':'Revisar fila e definição das etapas de atendimento','evidencia':'181 escaladas e 20 perguntas sem resposta; 17 dias com etapas não monotônicas; 50 exames identificados versus 78 agendamentos em 28 dias.','pagina_exame':'Jornada do Paciente e operação da Ana','responsavel':'Gestão de atendimento + responsável pela integração','prazo':'Até 29/11/2026','criterio':'Validar estados e denominadores, separar fila atual de coortes, conferir encerramentos e janela de maturação; demonstrar redução de pendências com contagens reconciliadas, sem presumir vendas perdidas.','estado':'Pendência permanece; +10 escaladas e +1 pergunta nas fotografias das fontes'},
 {'id':'A3','prioridade':'P1','acao':'Alinhar informação sobre mamografia e destino da URL','evidencia':'/exames/mamografia ainda termina em ultrassonografia. Resumo armazenado no Ubersuggest ainda declara mamografia digital.','pagina_exame':'/exames/mamografia, /exames/ultrassonografia e descrição do negócio no fornecedor','responsavel':'Gestão clínica + conteúdo + desenvolvimento','prazo':'Até 29/11/2026','criterio':'Confirmar oferta real; escolher destino ou resposta compatível com a intenção original; alinhar descrições somente após autorização específica. Não anunciar substituição entre exames.','estado':'Destino questionado na revisão anterior continua; descrição do fornecedor acrescenta evidência'},
 {'id':'A4','prioridade':'P2','acao':'Conferir conteúdo renderizado e cadastro de sitemaps','evidencia':'Auditoria OpenSEO de 20/11 apontou /cartao dependente de JavaScript e 429 em artigo. Hoje o artigo retorna 200; /cartao tem só 49 caracteres no HTML recebido.','pagina_exame':'/cartao, /blog/saude-do-coracao-prevencao, sitemaps principal e do blog','responsavel':'SEO técnico + desenvolvimento','prazo':'Até 29/11/2026','criterio':'Verificar renderização/indexabilidade real de /cartao e logs do 429 antes de mudar proteção; revalidar submissão incorreta de artigo como sitemap quando GSC estiver disponível. Não declarar resolvido sem inspeção.','estado':'429 não reproduzido; dependência de renderização permanece como hipótese'},
 {'id':'A5','prioridade':'P2','acao':'Medir o próximo passo por serviço e validar posições divergentes','evidencia':'Histórico da planilha: 95 registros em ultrassonografia e 71 em exames de sangue. Ubersuggest local: ultrassom 1º desktop e não encontrado no Top 100 mobile em 16/11.','pagina_exame':'Ultrassonografia, Laboratorial e páginas de contato','responsavel':'Conteúdo + SEO + mensuração','prazo':'Até 06/12/2026, após A1','criterio':'Preservar CTAs existentes, revisar clareza e classificar sangue em Laboratorial; observar posições com mesma grafia/local/dispositivo e validar contato recebido. Usar dados históricos como hipótese, sem extrapolar demanda atual ou planejar gasto por cluster.','estado':'Nova linha de base de rankings e agrupamento exploratório; sem promessa de conversão'}]
save(R/'acoes.json',actions);csvwrite(R/'acoes.csv',actions)
plan=[
 {'fase':'22–29/11 · dados e atendimento','foco':'A1, A2 e A3','entrega':'Recuperar leitura Google, verificar captura da planilha, dias vazios e fila; decidir informação de mamografia.','aceite':'Fontes reconciliadas, fusos documentados e critérios das ações comprovados.'},
 {'fase':'30/11–06/12 · páginas e mensuração','foco':'A4 e A5','entrega':'Validar /cartao, revisar sitemaps e o próximo passo em Laboratorial/ultrassom; distinguir clique, contato e agendamento.','aceite':'Teste documentado por página/evento e primeira janela comercial com origem validada.'},
 {'fase':'07–30/12 · presença local','foco':'25 grafias, dois dispositivos, dez empresas','entrega':'Acompanhar dados armazenados equivalentes; completar unidades/serviços pendentes e registrar separadamente Maps/pacote local. Nenhuma inclusão automática em projeto.','aceite':'Cobertura explícita e datas por palavra; até cinco concorrentes por projeto segundo limite atual, zero configurados.'},
 {'fase':'31/12–29/01 · impacto e modelos','foco':'Avaliação e manutenção','entrega':'Repetir validação temporal, maturação e padrões com dados atuais; testar somente hipóteses sustentadas.','aceite':'Previsão exige ingestão validada, ≥84 dias, ganho de MAE ≥10% e vitória em ≥3/4 blocos; caso contrário continuar sem projeção.'}]
save(R/'plano-90-dias.json',{'revisao':'2026-11-22','horizonte':['2026-11-01','2027-01-29'],'fases':plan})
sources_data=[
 {'fonte':'Site público','estado':'coletado','cobertura':'34 URLs da coleta principal + 2 verificações de achados; home + 11 rotas de serviço','limite':'HTML recebido e HTTP; não substitui renderização, inspeção Google ou validação clínica.','arquivo':'auditoria-http.json'},
 {'fonte':'Ubersuggest','estado':'acesso_recuperado','cobertura':'47 combinações palavra/local; Caraguatatuba desktop e mobile, Brasil desktop; dados por palavra em 26/10–16/11','limite':'Lacunas e instabilidades; limites de conta verificados, nome comercial do plano não informado pelo conector. Zero concorrentes configurados.','arquivo':'evidencias/ubersuggest-projeto.json'},
 {'fonte':'Search Console','estado':'bloqueado','cobertura':'Propriedade autorizada identificada, mas sem dados novos','limite':'Navegador exige verificação de identidade; OpenSEO sem propriedade vinculada. Última coleta válida preservada como histórica.','arquivo':'evidencias/gsc-conector.json'},
 {'fonte':'GA4','estado':'bloqueado','cobertura':'Propriedade 294418772 identificada, mas sem dados novos','limite':'Mesma barreira de reautenticação; configuração de eventos não revalidada nesta semana.','arquivo':'evidencias/ga4-conector.json'},
 {'fonte':'Planilha · Leads','estado':'leitura_recuperada_base_historica','cobertura':'551 registros, 48 datas, 12/09–29/10; A2:A994 e E2:G994; 25 cabeçalhos','limite':'Leitura API inclui linhas ocultas; filtro preservado. Não há registros de novembro nessa aba. Fuso declarado Los Angeles; fuso dos textos de data não confirmado.','arquivo':'dados-agregados/planilha-cobertura.json'},
 {'fonte':'Painel Jornada','estado':'coletado_com_ressalvas','cobertura':'97 dias, 16/08–20/11; fonte lida em 22/11 às 00:03; totais reconciliados','limite':'Oito dias vazios reportados; 17 dias não monotônicos; sem vínculo SEO nem ingestão validada.','arquivo':'dados-agregados/panel-daily.csv'},
 {'fonte':'OpenSEO · auditoria existente','estado':'leitura_de_resultado_armazenado','cobertura':'49 páginas, execução em 20/11; dois alertas; sem Lighthouse','limite':'Não foi iniciado novo rastreamento nem gasto crédito. Achados não equivalem automaticamente a problemas atuais do Google.','arquivo':'evidencias/openseo-auditoria-problemas.json'},
 {'fonte':'Maps / pacote local','estado':'nao_medido','cobertura':'25 consultas por canal com estado próprio','limite':'Rankings orgânicos do fornecedor não são posições no Maps ou no pacote local.','arquivo':'observacoes.csv'}]
save(R/'fontes.json',sources_data);csvwrite(R/'fontes.csv',sources_data)
config={'config_id':CONFIG,'run_id':RUN,'data_referencia':'2026-11-22','consolidado_em':NOW,'fuso_coleta':'America/Sao_Paulo','escopo':'leitura e arquivos locais','mercado':'Caraguatatuba, SP, Brasil','gsc_property':'sc-domain:totalquality.med.br','ga4_property':'294418772','gsc_current':None,'ga4_current':None,'annual_comparison':'não realizada; sem dados adequados novos','periodos_painel':periods,'sheet_period':['2026-09-12','2026-10-29'],'sheet_scope':'todas as linhas subjacentes; filtro visual preservado','ubersuggest_dates_requested':['2026-10-23','2026-11-19'],'ubersuggest_dates_actual':'por palavra; datas preservadas nas evidências','ubersuggest_location_id':1031546,'ubersuggest_country_id':2076,'ranking_devices':['desktop','mobile'],'machine_learning_version':ml['version'],'libraries':ml['libraries'],'gsc_cluster_current':'omitido por fonte indisponível','no_patient_data_exported':True,'no_remote_changes':True,'comparison':'HTTP e conteúdo equivalente a 15/11; ranks iniciam linha de base com datas reais; desempenho Google não atualizado','skill':str(S)}
save(R/'configuracao.json',config)

body=[]
body.append(section('resumo','Dados recuperados, lacunas expostas e prioridades',
 par('<strong>Esta semana trouxe uma nova linha de base de rankings e acesso à planilha, mas não permite atualizar o desempenho do Google.</strong> Search Console e GA4 exigem nova verificação de identidade no navegador; no OpenSEO as propriedades estão disponíveis para a conta, porém não vinculadas ao projeto. Nenhuma vinculação foi alterada.')+
 '<ul><li><strong>Planilha:</strong> 551 registros históricos até 29/10. Não há linhas de novembro na aba Leads lida; ausência de registros não comprova ausência de contatos.</li><li><strong>Painel:</strong> 52 conversas na semana disponível, ante 129 na anterior. Três dias dessa semana estão explicitamente vazios; validar ingestão antes de concluir queda de demanda.</li><li><strong>Site:</strong> 12/12 rotas principais acessíveis. /login passou de redirecionamento para resposta 410; o título de ultrassonografia ganhou “Ultrassom”.</li><li><strong>Rastreio local recuperado:</strong> sete das 25 grafias têm medição válida por dispositivo. As datas das observações são 09 ou 16/11, não uma pesquisa ao vivo de hoje.</li><li><strong>ML:</strong> três grupos exploratórios de dias históricos; previsão rejeitada porque o erro foi 14,0% maior que a melhor referência.</li></ul>'+
 par('As ações aplicam o princípio <strong>“O cliente quer clareza para dar o próximo passo.”</strong> Hemograma, TGO, TGP e demais exames de sangue continuam em <strong>Laboratorial</strong>.')+
 evidence('configuracao.json','painel-periodos.json','dados-agregados/planilha-cobertura.json','modelos/resultados-modelos.json')))

body.append(section('indicadores','O que está medido — e o que não está',
 table(['Indicador','Estado nesta revisão','Última referência disponível'],[
 ['GSC · cliques, impressões, CTR e posição','Sem nova coleta; não calcular variação semanal','Histórico de 15/11: 565 cliques, 178.158 impressões, CTR 0,317%, posição 7,2; janela 16/10–12/11.'],
 ['GA4 · tráfego e clique orgânico','Sem nova coleta; eventos não revalidados','Histórico de 15/11: 98 sessões orgânicas e 92 whatsapp_click; janela 16/10–12/11.'],
 ['Contato recebido atribuível ao SEO','Não validado','Registros de CTA e cliques não comprovam recebimento de mensagem ou pessoas únicas.'],
 ['Agendamento confirmado','Painel declara confirmação na Agenda do Google','78 em coortes de 24/10–20/11, atingidos até 22/11; sem atribuição SEO.'],
 ['Exame realizado / receita comprovada','Não medido','Valores estimados da planilha não foram tratados como faturamento.']])+
 par('Os números históricos acima são contexto, <strong>não resultados da semana de 22/11</strong>. Os bloqueios impedem comparar 28×28 e 7×7 no GSC/GA4 e executar agrupamento de consultas atualizado. Exportações agregadas podem ser incorporadas de entradas/. Não se repetiu pedido de senha.')+
 par('Posição média do Search Console é uma média de impressões em locais e dispositivos diversos, nunca ranking fixo em Caraguatatuba. Para eventos comerciais, a definição deve corresponder à ação real: o Google distingue solicitação de informações, contato com representante e conversão. '+a('https://support.google.com/analytics/answer/9267735?hl=pt-BR','Definições oficiais de eventos recomendados')+'.')+
 evidence('evidencias/acesso-google.json','evidencias/gsc-conector.json','evidencias/ga4-conector.json')))

def rankcell(q,device):
    state=q[device+'_status'];date=q[device+'_data']
    return (n(q[device+'_posicao'])+'º' if state=='encontrado' else 'Não encontrado até 100' if state=='nao_encontrado_ate_limite' else state)+(('<br><small>'+h(date)+'</small>') if date else '')
body.append(section('consultas','25 consultas: grafias próprias e canais separados',
 par('As 15 originais e dez extensões foram preservadas. A correspondência ignora somente maiúsculas/minúsculas. Assim, “Raio-x” não recebe métricas de “raio x”, nem “Holter” de “holter 24 horas”. O relatório local usa português e Caraguatatuba (localidade 1031546), confirmado pelo fornecedor.')+
 table(['Consulta','Origem','Orgânico desktop · data','Orgânico mobile · data','Pacote local / Maps'],[[h(q['keyword_id']+' · '+q['keyword_original']),'Original' if q['origem']=='original_alex' else 'Extensão',rankcell(q,'desktop'),rankcell(q,'mobile'),'nao_medido / nao_medido'] for q in qrows])+
 par('<strong>Cobertura exata: 7/25 consultas em desktop e 7/25 em mobile (28% por dispositivo).</strong> São 14 observações válidas, três posições encontradas e 11 ausências até o Top 100 informado pela ferramenta. As outras 36 combinações consulta/dispositivo não têm medição equivalente. Os dois canais locais adicionais permanecem não medidos: ao todo, 100 registros de cobertura no CSV.')+
 par('O relatório final do fornecedor, com status ok e posição vazia, informa ausência no Top 100 naquela medição; não é posição 101 nem desaparecimento do Google. Status unstable é erro/instabilidade, não ausência. Consulta não rastreada com a mesma grafia permanece nao_medido. Datas diferentes impedem comparar todos os resultados como fotografia de um único dia.')+
 evidence('consultas-25.csv','observacoes.csv','cobertura-rankings.json','evidencias/ubersuggest-localidade.json')))

national=[[h(x['keyword']),h(x['status']),n((x.get('new_position') or {}).get('position')),h((x.get('new_position') or {}).get('date') or '—'),a((x.get('new_position') or {}).get('url'),urlsplit(x['new_position']['url']).path) if (x.get('new_position') or {}).get('url') else '—'] for x in brazil['keywords']]
body.append(section('fornecedor','Ubersuggest: configuração e ressalvas',
 par('A leitura pelo conector recuperou o projeto totalquality.med.br. Limites atuais: <strong>47 de 125 combinações palavra/local, duas de 20 localidades e zero de cinco concorrentes</strong>. A periodicidade é semanal; mobile está habilitado. O nome comercial da assinatura não veio no retorno. Não se assume o plano antigo nem se promete acompanhamento dos dez concorrentes. Na leitura histórica de 01/11 havia cinco concorrentes configurados; agora a lista está vazia, sem inferir quem mudou ou por quê.')+
 par('Foram lidos relatórios armazenados de desktop/mobile em Caraguatatuba e desktop no Brasil, solicitando 23/10–19/11. As observações retornadas usam datas reais de 26/10, 02/11, 09/11 e 16/11; a próxima atualização indicada é 23/11. Há lacunas de série e instabilidade. A evolução resumida do fornecedor não foi apresentada como ganho semanal, pois mistura datas e ausências.')+
 par('<strong>Exemplos locais:</strong> “ultrassom” aparece em 1º no desktop em 16/11 e não foi encontrado no Top 100 mobile na mesma data. “laboratório” aparece em 2º mobile em 16/11; o desktop está em 51º, mas com referência de 09/11. São hipóteses para verificação por dispositivo, sem promessa de permanência nessas posições.')+
 '<details><summary>Resultados nacionais — separados do ranking local</summary>'+table(['Consulta','Estado','Posição','Data real','Página retornada'],national)+'</details>'+
 par('O projeto também mantém descrição comercial que cita mamografia digital e exclusividade local. São declarações armazenadas do negócio, não fatos certificados por esta auditoria. Recomenda-se revisar a consistência com a oferta real e com o site; nenhuma descrição foi alterada.')+
 evidence('evidencias/ubersuggest-projeto.json','evidencias/ubersuggest-limites.json','evidencias/ubersuggest-local-desktop.json','evidencias/ubersuggest-local-mobile.json','evidencias/ubersuggest-brasil-desktop.json')))

site_urls=ET.fromstring(public[13]['conteudo']).findall('.//{*}loc')
body.append(section('tecnico','Site, indexabilidade e conteúdo por exame',
 par('<strong>Home e 11 rotas de serviço responderam 200</strong>, com canonical própria e meta robots permitindo indexação. Há títulos, descrições, conteúdo e links internos no HTML recebido. Isso não certifica a indexação pelo Google. O título de ultrassonografia agora é “Ultrassonografia (Ultrassom) Caraguatatuba | Total Quality”; os outros 11 títulos principais não mudaram em relação à coleta de 15/11.')+
 table(['Página / exame','HTTP','Título atual','Link da home','Oportunidade'],[[a(p['url'],p['servico']),n(p['status_http']),h(p['titulo']),'Home' if p['link_home'] is None else 'Sim' if p['link_home'] else 'Não observado',h(p['oportunidade'])] for p in pageaudit])+
 par('O site publica Rua Padre Anchieta, 1010, Centro, Caraguatatuba, telefone (12) 3887-3535 e atendimento de segunda a sexta, 7h30–18h. A home distingue Laboratorial sem agendamento e imagem/cardiológicos com hora marcada. Não houve certificação de convênios, credenciais ou condições clínicas; recomendações de preparo precisam de revisão profissional.')+
 '<h3>Mudanças e pendências verificadas</h3>'+table(['Item','Coleta de 15/11','Coleta de 22/11','Conclusão'],[
 ['/login','Redirecionava à home (200 final)','410 na URL solicitada','Mudança confirmada; o estado de indexação Google ainda não foi revalidado.'],
 ['/medicos','410','410','Resposta preservada.'],
 ['/exames/mamografia','Destino ultrassonografia','Mesmo destino, 200 final','A adequação à intenção original continua pendente.'],
 ['Sitemap principal','46 URLs no XML','49 URLs no XML','Mudança de inventário; não significa três novas páginas indexadas.'],
 ['Sitemap do blog','Arquivo acessível','Índice com três sitemaps filhos','Não confundir três arquivos filhos com três artigos.'],
 ['Artigo cadastrado como sitemap no GSC','Erro HTML observado','Não revalidado por bloqueio de acesso','Não declarar resolvido ou persistente como fato atual.']])+
 par('HTTP e www chegam à home HTTPS sem www. Robots.txt permite o site público e restringe áreas administrativas/API e buscas ?q=. /blog e blog.totalquality.med.br continuam coexistindo; isso não prova canibalização. O redirecionamento de mamografia para outro tipo de exame precisa de revisão da intenção e da oferta real. '+a('https://developers.google.com/search/docs/crawling-indexing/301-redirects','Orientação oficial sobre destinos de redirecionamento')+'.')+
 '<h3>Auditoria já existente no OpenSEO · 20/11</h3>'+par('Foram lidos os resultados de um rastreamento concluído de 49 páginas em 20/11, sem executar outro. Ele registrou dois alertas: possível dependência de JavaScript em /cartao e HTTP 429 em /blog/saude-do-coracao-prevencao. Na verificação pública atual, ambos retornaram 200; /cartao mantém somente 49 caracteres no texto recebido, enquanto o artigo tem conteúdo extenso. O 429 não se reproduziu nesse teste, e a dependência de JavaScript não comprova falha de indexação.')+
 par('Essa auditoria não executou Lighthouse. Sem nova leitura do GSC, Core Web Vitals e contagens atuais de indexação permanecem não medidos. A fotografia histórica de 08/11 (53 indexadas e 51 não indexadas) não foi reutilizada como estado atual.')+
 evidence('auditoria-http.json','auditoria-12-paginas.csv','auditoria-seguimento.json','evidencias/openseo-auditorias.json','evidencias/openseo-auditoria-problemas.json')))

body.append(section('concorrentes','Cadastro dos dez concorrentes',
 par('As dez empresas e seus estados por modalidade foram preservados. As páginas iniciais responderam 200 nesta execução; a unidade de Caraguatatuba da Mult Imagem também foi lida. Oferta publicada, unidade e posição no Google são coisas diferentes.')+
 table(['Empresa','Estado de evidência','Unidade / limite','Fontes'],[[h(c['empresa_id']+' · '+c['nome']),h(c['revisao_2026_11_22']['estado']),h(c['revisao_2026_11_22']['nota']),a(c['revisao_2026_11_22']['url'],'Site')+' · '+a(c['revisao_2026_11_22']['evidencia'],'Evidência')] for c in comp['empresas']])+
 par('Laboratorial: Bellato, Humanize, Pampanelli, Duclin e Uroproct apresentam oferta local publicada; Pampanelli também cita toxicológico. Imagem: Mult Imagem confirma tomografia, raio-X e ultrassonografia na unidade local. Sabin e Oswaldo Cruz exigem confirmação específica da unidade; Roveri continua com localização a revalidar. HOC: OCT não comprova tomografia computadorizada, ultrassom oftalmológico não comprova geral e cardiologista não comprova ECG/MAPA/Holter. Estados pendentes não significam ausência de oferta.')+
 evidence('concorrentes-cadastro.json')))

panelrows=[]
for key in ['28_atual','28_anterior','7_atual','7_anterior']:
    p=periods[key];panelrows.append([h(p['start']+' a '+p['end'])]+[n(p[k]) for k in ['conversations','replied','exam','date_discussed','scheduled']])
body.append(section('jornada','Painel: volume, maturação e fila',
 par('A fonte foi lida em <strong>22/11 às 00:03</strong> e declara dados disponíveis de 16/08 a 20/11. Foram coletados 97 dias pela interface e reconciliados com o período inteiro: 2.422 conversas, 2.093 com mais de uma mensagem, 982 com exame identificado, 498 com data discutida e 318 agendadas. Não há dados de 21/11 na cobertura declarada; esse dia não foi preenchido com zero.')+
 table(['Coorte por data de início','Conversas','Mais de uma mensagem','Exame identificado','Falaram de data','Agendaram até leitura'],panelrows)+
 par('Em 28 dias, são 508 conversas versus 770 (−34,0%); na semana, 52 versus 129 (−59,7%). <strong>Esses recuos descrevem o painel, não uma queda confirmada de demanda ou SEO.</strong> Os dias 15, 17 e 19/11 estão explicitamente vazios na semana atual. A ingestão não foi validada. Agendamentos atingidos até a leitura têm maturação desigual; não comparar taxas de coortes recentes e antigas como conversão final.')+
 '<div class="callout"><strong>Filtro de datas · conversas de todos os canais</strong><p>Etapas alcançadas até 22/11; sem atribuição ao SEO.</p><label>De <input id="panel-from" type="date" min="2026-08-16" max="2026-11-20" value="2026-10-24"></label><label>Até <input id="panel-to" type="date" min="2026-08-16" max="2026-11-20" value="2026-11-20"></label><button id="panel-apply" type="button">Aplicar</button><p id="panel-summary" aria-live="polite"></p><div id="panel-chart"></div><details><summary>Tabela diária do intervalo</summary><div class="table-scroll"><table><thead><tr><th>Data</th><th>Conversas</th><th>Continuidade</th><th>Exame</th><th>Data discutida</th><th>Agendaram</th></tr></thead><tbody id="panel-body"></tbody></table></div></details><noscript>Os totais permanecem disponíveis na tabela acima e no CSV diário.</noscript></div>'+
 par('Há 17 dias com estágios não monotônicos. Em 28 dias, 50 conversas têm exame identificado e 78 agendamentos; a subtração entre etapas não mede abandono. Nos 97 dias, o destaque do painel é 29,7% = 318/1.071 conversas elegíveis; sobre todas as 2.422, é 13,1%. Na visão padrão de 22/10–20/11, são 70,3% = 90/128 elegíveis, ou 15,4% = 90/585 no total. Não misturar denominadores.')+
 '<h3>Pendências atuais, independentes do filtro</h3>'+table(['Indicador','Fonte lida em 14/11','Fonte lida em 22/11','Interpretação'],[['Escaladas abertas','171; pior caso 90 dias','181; pior caso 98 dias','+10 registros na fotografia; não presume serem os mesmos casos nem vendas perdidas.'],['Perguntas sem resposta','19; pior caso 82 dias','20; pior caso 90 dias','+1 registro; revisar estado e regra de encerramento.'],['Bot pausado','24 dentro da janela','1 dentro da janela','Estado operacional, não resultado de SEO.']])+
 '<h3>Demanda classificada como indisponível · 22/10–20/11</h3>'+table(['Exame','Pedidos reportados'],[['Ecocardiograma','3'],['Ressonância magnética','2'],['Teste ergométrico','2']])+
 par('Essa fotografia não é o ranking completo de exames ou consultas. Não identifica motivo definitivo de não comprar nem disponibilidade clínica validada. O filtro de volume não altera esta tabela fixa de demanda.')+
 evidence('painel-periodos.json','dados-agregados/panel-daily.csv','evidencias/painel-periodo-completo.json','evidencias/painel-diario-ui.json','evidencias/painel-inicial.json')))

for x in sheetdaypages:
    page=x['page']
    if page in ['/laboratorio-caraguatatuba','/exames/exames-de-sangue','/exames/hemograma','/exames/sexagem-fetal']:cat='Laboratorial'
    elif page.startswith('/exames/'):cat=page.split('/')[-1].replace('-',' ').capitalize()
    elif page.startswith('/especialidades/'):cat='Consulta · '+page.split('/')[-1].replace('-',' ')
    elif page=='/bioimpedancia':cat='Bioimpedância'
    elif page=='/checkup':cat='Check-up'
    else:cat='Sem exame determinado · home, blog e outras páginas'
    x['category']=cat
body.append(section('planilha','Planilha: base histórica e interesse por página',
 par('A aba Leads foi acessada pelo conector em faixas delimitadas. Foram lidos somente data/hora, canal, origem do CTA e página; os 25 cabeçalhos foram revalidados. A API retornou 551 registros de <strong>12/09 a 29/10</strong>, cobrindo 48 datas. A interface mostra 481 de 551 linhas porque existe filtro; ele foi preservado. A análise usa todas as linhas subjacentes, portanto não é equivalente a uma contagem apenas das linhas visíveis.')+
 table(['Canal declarado','Registros históricos'],[[h(k),n(v)] for k,v in sheetcov['channels'].items()])+
 par('Há 147 registros classificados como Google Orgânico, 355 como Google Ads e 49 em outros canais ou sem canal. Esses registros incluem CTAs de WhatsApp, telefone e formulário; não comprovam leads únicos, contato recebido ou agendamento. Os 12 registros de Referência, Outras Campanhas UTM e canal vazio foram preservados em categorias próprias, sem reclassificá-los como tráfego direto. Valores estimados, identificadores e dados pessoais não foram lidos.')+
 par('A planilha declara fuso America/Los_Angeles, enquanto a rotina usa São Paulo. As datas são textos da coluna A e foram mantidas como exibidas, sem conversão inventada. O fuso da captura original precisa ser confirmado. Não há linhas após 29/10; os dias posteriores são <strong>sem cobertura</strong>, não zero. Na janela atual do painel, somente 24–29/10 têm registros nessa aba, por isso não se calcula conversão entre as fontes.')+
 '<div class="callout"><strong>Filtro por data · registros por página de exame/consulta</strong><p>Histórico de 12/09–29/10. Mede registros de CTA em páginas, não exames solicitados. Hemograma e demais exames de sangue integram Laboratorial.</p><label>De <input id="sheet-from" type="date" min="2026-09-12" max="2026-10-29" value="2026-09-12"></label><label>Até <input id="sheet-to" type="date" min="2026-09-12" max="2026-10-29" value="2026-10-29"></label><button id="sheet-apply" type="button">Aplicar</button><p id="sheet-summary" aria-live="polite"></p><div class="table-scroll"><table><thead><tr><th>Categoria da página</th><th>Registros</th><th>Orgânico Google + Bing</th><th>Google Ads</th><th>Outros</th></tr></thead><tbody id="sheet-body"></tbody></table></div><noscript>Consulte a tabela de páginas abaixo ou os anexos para os dados históricos.</noscript></div>'+
 table(['Página de origem · dez maiores','Registros','Orgânico Google + Bing','Google Ads','Outros'],[[h(x['page']),n(x['records']),n(x['organic']),n(x['ads']),n(x['other'])] for x in sorted(sheetpages,key=lambda x:x['records'],reverse=True)[:10]])+
 par('Ultrassonografia tem 95 registros históricos; exames de sangue, 71. A home concentra 200 e não permite determinar o exame desejado. Essas contagens sugerem onde revisar a clareza dos CTAs, mas não justificam extrapolar procura atual ou investir em campanhas sem atualizar a captura.')+
 evidence('evidencias/planilha-metadados.json','evidencias/planilha-cabecalhos.json','evidencias/planilha-filtro.json','dados-agregados/sheet-daily.csv','dados-agregados/sheet-pages-coverage.json','dados-agregados/sheet-daily-pages.json')))

j=ml['models']['joint_daily_kmeans'];v=ml['models']['volume_ridge'];joint=csvread(R/'modelos/clusters-dias.csv');back=csvread(R/'modelos/backtest-volume.csv')
labels={1:'Mais registros Ads e maior volume de conversas',2:'Mais registros orgânicos e nenhum Ads registrado',3:'Menor volume; predominância de fins de semana'}
atyp=sorted(joint,key=lambda x:float(x['distance']),reverse=True)[:3]
body.append(section('ml','Machine Learning: padrões históricos e limites',
 par('<strong>Agrupamento conjunto executado em 48 dias civis coincidentes, de 12/09 a 29/10.</strong> Entradas: log1p de registros Google Orgânico, Google Ads e conversas de todos os canais do painel, padronizados. K-means++ testou dois e três grupos, mínimo de cinco dias por grupo, dez sementes e 100 iterações. A configuração escolhida tem três grupos.')+
 par(f'<strong>Silhouette {n(j["silhouette"],3)}</strong>; estabilidade ARI média <strong>{n(j["ari_seeds_mean"],3)}</strong>. São medidas internas, não acurácia preditiva. O alinhamento usa datas civis exibidas; a diferença de fuso declarada exige validação antes de interpretar relações entre fontes. Não são perfis de pacientes nem prova de que anúncios ou SEO causaram conversas.')+
 table(['Grupo / hipótese','Dias','Registros Google Orgânico/dia','Registros Google Ads/dia','Conversas/dia','Fins de semana'],[[h(str(x['cluster'])+' · '+labels[x['cluster']]),n(x['days']),n(x['organic_mean'],2),n(x['ads_mean'],2),n(x['conversations_mean'],2),n(x['weekend_fraction']*100,1)+'%'] for x in ml['joint_profiles']])+
 par('O grupo de menor volume tem 86,7% de fins de semana, compatível com hipótese de efeito do calendário de atendimento. O grupo com seis dias sem registros Ads não prova que não houve campanha ativa. A base da planilha é antiga; estes padrões não descrevem novembro e não orientam alocação de orçamento sem nova validação. A1 e A5 incorporam essas dependências.')+
 '<h3>Dias distantes do centro do grupo: inspecionar, não diagnosticar</h3>'+table(['Data','Grupo','Distância padronizada','Registros orgânicos','Registros Ads','Conversas'],[[h(x['date']),h(x['cluster']),n(x['distance'],3),h(x['google_organic']),h(x['google_ads']),h(x['conversations'])] for x in atyp])+
 par('A distância é um critério exploratório de seleção para inspeção de calendário e captura, sem limiar de anomalia confirmada. As verificações de dias vazios e estágios não monotônicos são controles determinísticos separados do ML.')+
 '<h3>Previsão de volume: rejeitada</h3>'+par('Ridge α=1, horizonte de sete dias, 97 dias consecutivos; quatro blocos temporais de sete dias. Usa somente tendência, dia da semana, lag de sete dias e média passada de sete dias. Agendamentos e outras etapas posteriores não são preditores. Não usa dados futuros nem soma janelas sobrepostas como novas observações.')+
 table(['Modelo / referência','MAE · conversas por dia'],[['Ridge',n(v['mae']['ridge'],2)],['Repetir a semana anterior',n(v['mae']['last_week'],2)],['Média histórica por dia da semana',n(v['mae']['weekday_mean'],2)]])+
 par('O erro do Ridge foi <strong>14,0% maior</strong> que a melhor referência, e venceu ambas as referências em somente um de quatro blocos. A ingestão ainda não está validada. Portanto <strong>nenhuma previsão futura foi publicada</strong>, apesar de haver mais de 84 dias.')+
 table(['Treino até','Teste','MAE Ridge','MAE semana anterior','MAE média por dia da semana'],[[h(f['train_end']),h(f['test_start']+' a '+f['test_end']),n(f['mae_ridge'],2),n(f['mae_last_week'],2),n(f['mae_weekday_mean'],2)] for f in v['folds']])+
 '<ul>'+''.join('<li>'+h(x)+'</li>' for x in v['publication_blockers'])+'</ul>'+
 par('Agrupamento de consultas GSC omitido por indisponibilidade atual. O motor da skill foi executado em cópia local com extensão explícita do esquema de canais (Referência, Outras Campanhas e vazio); os algoritmos e critérios foram mantidos, e a skill instalada não foi modificada. Versões, sementes, parâmetros, entradas agregadas e hashes estão anexos.')+
 evidence('modelos/resultados-modelos.json','modelos/clusters-dias.csv','modelos/backtest-volume.csv','scripts/extensao-canais.json','evidencias/validacao-esquema-ml.json')))

actions_html=table(['Prioridade / ação','Evidência e página','Responsável / prazo sugerido','Conclusão verificável'],[[h(x['prioridade']+' · '+x['id']+' · '+x['acao']),h(x['evidencia'])+'<br><strong>'+h(x['pagina_exame'])+'</strong>',h(x['responsavel'])+'<br>'+h(x['prazo']),h(x['criterio'])] for x in actions])
body.append(section('acoes','Cinco ações prioritárias',par('As ações anteriores foram reavaliadas: /login teve mudança confirmada; acesso e ingestão ganharam prioridade. Nenhuma recomendação externa foi executada nesta rotina.')+actions_html+evidence('acoes.csv','acoes.json')))
plan_html=table(['Prazo','Foco','Entrega','Critério de avanço'],[[h(x[k]) for k in ['fase','foco','entrega','aceite']] for x in plan])
body.append(section('plano','Plano de 90 dias atualizado',par('Revisão de 22/11. Mantido o horizonte de 01/11/2026 a 29/01/2027, sem reiniciar prazos a cada semana. Próxima revisão prevista: domingo, 29/11, às 00:00, America/Sao_Paulo.')+plan_html+evidence('plano-90-dias.html','plano-90-dias.json')))
body.append(section('fontes','Fontes, cobertura e limites',
 table(['Fonte','Estado','Cobertura','Limite','Arquivo'],[[h(x['fonte']),h(x['estado']),h(x['cobertura']),h(x['limite']),a(x['arquivo'],'Abrir')] for x in sources_data])+
 par('A execução consolidada anterior é 15/11; a ausência de relatório de 08/11 continua preservada, sem inventar uma coleta. As comparações técnicas usam as mesmas URLs. Os rankings desta semana iniciam uma linha de base local com fornecedor e datas documentados. Os períodos do painel são comparáveis em contagem, mas não em maturação de conversão. Os dados da planilha usam todas as linhas subjacentes e não apenas as filtradas na interface.')+
 par('Novo bloqueio: Google exige reautenticação, enquanto os conectores recuperaram Ubersuggest e a leitura agregada da planilha. Nenhuma senha foi solicitada ou armazenada. Não foram exportados pacientes, telefones, nomes ou mensagens. Não houve mudança no site, Ana, tracking, contas, projetos, assinaturas, configurações ou filtros compartilhados; não houve novo rastreamento pago nem envio a terceiros.')+
 par('Arquivos: '+a('configuracao.json','configuração')+' · '+a('fontes.csv','fontes')+' · '+a('manifesto-sha256.json','integridade')+' · '+a('validacao.json','verificações')+' · '+a('evidencias.zip','ZIP completo')+' · '+a('../../index.html','histórico local')+'. O relatório é autocontido e legível offline; links externos dependem de internet, e os anexos de evidência acompanham o ZIP.')))

chart_js='''<script>
const panelRows=__PANEL__,sheetPageRows=__SHEET__;
function drawPanel(){let from=document.getElementById('panel-from').value,to=document.getElementById('panel-to').value,rows=panelRows.filter(r=>r.date>=from&&r.date<=to),sum=k=>rows.reduce((s,r)=>s+r[k],0);document.getElementById('panel-summary').textContent=rows.length?`${rows.length} dias · ${sum('conversations')} conversas · ${sum('scheduled')} agendamentos até a leitura · sem atribuição SEO`:'Selecione um intervalo válido na cobertura.';let max=Math.max(1,...rows.map(r=>r.conversations)),bw=820/Math.max(rows.length,1),bars=rows.map((r,i)=>`<rect x="${50+i*bw}" y="${185-r.conversations/max*145}" width="${Math.max(1,bw-2)}" height="${r.conversations/max*145}" fill="#09666b"><title>${r.date}: ${r.conversations} conversas</title></rect>`).join('');document.getElementById('panel-chart').innerHTML=`<svg role="img" aria-label="Conversas por dia" viewBox="0 0 900 230" width="100%"><text x="10" y="40">${max}</text><text x="20" y="185">0</text>${bars}<text x="50" y="216">${rows[0]?.date||''}</text><text x="780" y="216">${rows.at(-1)?.date||''}</text></svg>`;document.getElementById('panel-body').innerHTML=rows.map(r=>`<tr><td>${r.date}</td><td>${r.conversations}</td><td>${r.replied}</td><td>${r.exam}</td><td>${r.date_discussed}</td><td>${r.scheduled}</td></tr>`).join('');}
function drawSheet(){let from=document.getElementById('sheet-from').value,to=document.getElementById('sheet-to').value,rows=sheetPageRows.filter(r=>r.date>=from&&r.date<=to),groups={};for(let r of rows){groups[r.category]??={category:r.category,records:0,organic:0,ads:0,other:0};for(let k of ['records','organic','ads','other'])groups[r.category][k]+=r[k];}document.getElementById('sheet-summary').textContent=rows.length?`${new Set(rows.map(r=>r.date)).size} datas observadas · ${rows.reduce((s,r)=>s+r.records,0)} registros históricos de CTA · não são agendamentos`:'Sem registros no intervalo; isso não prova zero demanda.';document.getElementById('sheet-body').innerHTML=Object.values(groups).sort((a,b)=>b.records-a.records).map(r=>`<tr><td>${r.category}</td><td>${r.records}</td><td>${r.organic}</td><td>${r.ads}</td><td>${r.other}</td></tr>`).join('');}
document.getElementById('panel-apply').addEventListener('click',drawPanel);document.getElementById('sheet-apply').addEventListener('click',drawSheet);drawPanel();drawSheet();
</script>'''.replace('__PANEL__',json.dumps(daily,ensure_ascii=False)).replace('__SHEET__',json.dumps(sheetdaypages,ensure_ascii=False))
template=read(S/'assets/modelo-relatorio.html')
extra='<style>.callout{background:#eef6f5;border-left:5px solid #09666b;padding:20px;margin:24px 0}.source{font-size:12px;color:#49626b}input,button{font:inherit;border:1px solid #809a9e;border-radius:5px;padding:8px;margin:4px}button{background:#09666b;color:white;cursor:pointer}summary{cursor:pointer;font-weight:650}svg{max-height:280px}small{color:#49626b}@media print{button,input{display:none}}</style>'
def render(title,subtitle,content,nav='',cards=''):
    t=template
    for k,val in {'TITLE':h(title),'SUBTITLE':h(subtitle),'BODY':content,'NAV':nav,'CARDS':cards,'GENERATED':'Gerado em '+h(NOW)+' · America/Sao_Paulo'}.items():t=t.replace('{{'+k+'}}',val)
    return t.replace('</head>',extra+'</head>')
nav=[('resumo','Resumo'),('indicadores','Indicadores'),('consultas','25 consultas'),('fornecedor','Ubersuggest'),('tecnico','Site'),('concorrentes','Concorrentes'),('jornada','Jornada'),('planilha','Planilha e filtro'),('ml','Machine Learning'),('acoes','Ações'),('plano','90 dias'),('fontes','Fontes')]
cards='<div class="cards">'+''.join('<div class="card '+cl+'"><span class="label">'+h(label)+'</span><span class="value">'+h(val)+'</span><span class="note">'+h(note)+'</span></div>' for label,val,note,cl in [('Google · dados atuais','Indisponíveis','GSC e GA4 exigem verificação de identidade','attention'),('Consultas locais medidas','7 de 25','Por dispositivo; datas 09 e 16/11',''),('Último registro · Leads','29/10','551 registros históricos; verificar ingestão','attention'),('Conversas · 14–20/11','52','129 na semana anterior; três dias vazios','attention')])+'</div>'
report=render('SEO e jornada comercial · revisão semanal','Total Quality · Caraguatatuba · 22 de novembro de 2026 · Evidências, cobertura e decisões',''.join(body),''.join('<li>'+a('#'+i,t)+'</li>' for i,t in nav),cards).replace('</body>',chart_js+'</body>')
(R/'relatorio-semanal.html').write_text(report,encoding='utf8')
plan_report=render('Plano de 90 dias · Total Quality','Atualizado em 22/11/2026 · horizonte até 29/01/2027',par(a('relatorio-semanal.html','Abrir relatório e evidências'))+plan_html+'<h2>Ações prioritárias</h2>'+actions_html)
(R/'plano-90-dias.html').write_text(plan_report,encoding='utf8')
for filename in ['index.html','ultima-coleta.json','plano-90-dias.html']:
    backup=R/'evidencias'/('anterior-'+filename)
    if (ROOT/filename).exists() and not backup.exists():shutil.copy2(ROOT/filename,backup)
(ROOT/'plano-90-dias.html').write_text(plan_report.replace('href="relatorio-semanal.html"','href="historico/'+RUN+'/relatorio-semanal.html"'),encoding='utf8')
history=[]
for folder in sorted((ROOT/'historico').iterdir(),reverse=True):
    if not folder.is_dir():continue
    reports=[p for p in folder.glob('*.html') if p.name!='plano-90-dias.html']
    links=' · '.join(a('historico/'+folder.name+'/'+p.name,p.stem.replace('-',' ')) for p in sorted(reports)) if reports else 'Preparação/coleta parcial; sem relatório consolidado'
    history.append([h(folder.name),'Concluída com limitações' if folder==R else 'Histórico preservado' if reports else 'Parcial',links])
(ROOT/'index.html').write_text(render('Histórico de SEO · Total Quality','Relatórios locais e evidências preservadas',par('<strong>Última revisão:</strong> '+a('historico/'+RUN+'/relatorio-semanal.html','22/11/2026 · relatório HTML')+' · '+a('historico/'+RUN+'/evidencias.zip','Evidências')+' · '+a('plano-90-dias.html','Plano de 90 dias'))+table(['Execução','Estado','Relatório'],history)),encoding='utf8')
save(ROOT/'ultima-coleta.json',{'run_id':RUN,'data_referencia':'2026-11-22','consolidado_em':NOW,'diretorio':str(R),'relatorio':str(R/'relatorio-semanal.html'),'status':'concluida_com_limitacoes','proxima_execucao_prevista':'2026-11-29T00:00:00-03:00','formato_relatorio':'html','tipo':'semanal_seo_ml','plano_90_dias':str(R/'plano-90-dias.html'),'zip_evidencias':str(R/'evidencias.zip')})

class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=[];self.tables=0;self.remote=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='a' and 'href' in d:self.links.append(d['href'])
        if 'id' in d:self.ids.append(d['id'])
        if tag=='table':self.tables+=1
        if tag in ['script','img','link'] and d.get('src',d.get('href','')).startswith(('http:','https:','//')):self.remote.append(d)
parse=Links();parse.feed(report);missing=[]
for link in parse.links:
    if link.startswith('#'):
        if link[1:] not in parse.ids:missing.append(link)
    elif not urlsplit(link).scheme:
        path=R/unquote(link.split('#')[0])
        if path.name not in ['manifesto-sha256.json','validacao.json','evidencias.zip'] and not path.exists():missing.append(link)
checks={'date_reference':'2026-11-22','original_queries':sum(k['origem']=='original_alex' for k in kw),'extension_queries':sum(k['origem']=='extensao_proposta' for k in kw),'core_routes':len(core),'competitors':len(comp['empresas']),'ranking_observations':runpy.run_path(str(S/'scripts/seo_data.py'))['validate_file'](R/'observacoes.csv'),'ranking_coverage':rankcoverage,'panel_days':len(daily),'panel_totals_reconciled':all(sum(x[k] for x in daily)==meta['panel_all_totals'][k] for k in meta['panel_all_totals']),'sheet_records':sum(x['total'] for x in sheet),'sheet_pages_reconciled':sum(x['records'] for x in sheetpages)==551,'model_input_hashes_match':all(hashlib.sha256((R/'dados-agregados'/f).read_bytes()).hexdigest()==digest for f,digest in ml['input_sha256'].items()),'future_predictions_published':v['future_predictions_published'],'missing_local_links':missing,'placeholders_resolved':not bool(re.search(r'\{\{[A-Z_]+\}\}',report)),'unique_ids':len(parse.ids)==len(set(parse.ids)),'remote_resources':parse.remote,'tables':parse.tables,'visual_check':'Verificação estrutural; não houve inspeção visual nesta execução.','checked_at':NOW}
assert checks['panel_totals_reconciled'] and checks['sheet_pages_reconciled'] and checks['model_input_hashes_match'] and not missing and checks['unique_ids'] and checks['placeholders_resolved'] and not parse.remote
assert '\ufffd' not in report and len(actions)==5 and len(kw)==25
save(R/'validacao.json',checks)
for name in ['collect.py','build_report.py']:shutil.copy2(Path('work/seo-weekly-20261122')/name,R/'scripts'/name)
manifest={'created_at':NOW,'algorithm':'SHA-256','excluded':['manifesto-sha256.json','evidencias.zip'],'files':{str(p.relative_to(R)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(R.rglob('*')) if p.is_file() and p.name not in ['manifesto-sha256.json','evidencias.zip']}}
save(R/'manifesto-sha256.json',manifest)
with ZipFile(R/'evidencias.zip','w',ZIP_DEFLATED) as z:
    for p in sorted(R.rglob('*')):
        if p.is_file() and p.name!='evidencias.zip':z.write(p,p.relative_to(R))
with ZipFile(R/'evidencias.zip') as z:assert z.testzip() is None and 'relatorio-semanal.html' in z.namelist()
print(json.dumps({'report':str(R/'relatorio-semanal.html'),'files':len(manifest['files']),'html_bytes':len(report.encode()),'zip_bytes':(R/'evidencias.zip').stat().st_size,'validation':checks},ensure_ascii=False))

