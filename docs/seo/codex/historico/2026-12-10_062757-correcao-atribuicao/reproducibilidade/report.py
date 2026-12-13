from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape as e
import json, subprocess, shutil, hashlib, tomllib
from bs4 import BeautifulSoup

ROOT=Path(r'[caminho local]
REPO=ROOT/'work/tq-attribution-fix-20261210'
RUN=Path((ROOT/'work/attribution-20261210/run.txt').read_text().strip())
HISTORY=ROOT/'outputs/seo-total-quality'
SKILL=Path(r'[caminho local]
now=datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat()
template=(SKILL/'assets/modelo-relatorio.html').read_text(encoding='utf-8')
def write_json(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
def render(name,title,subtitle,sections,cards=''):
    body=''.join(f'<section id="{sid}"><h2>{e(label)}</h2>{content}</section>' for sid,label,content in sections)
    nav=''.join(f'<li><a href="#{sid}">{e(label)}</a></li>' for sid,label,_ in sections)
    out=template
    for k,v in {'TITLE':e(title),'SUBTITLE':e(subtitle),'CARDS':cards,'NAV':nav,'BODY':body,'GENERATED':e(now+' · America/Sao_Paulo')}.items(): out=out.replace('{{'+k+'}}',v)
    (RUN/name).write_text(out,encoding='utf-8')
def table(headers,rows):
    return '<div class="table-scroll" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+e(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(str(x))+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'

commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
branch=subprocess.check_output(['git','branch','--show-current'],cwd=REPO,text=True).strip()
patch=RUN/'correcao-atribuicao.patch'
patch.write_bytes(subprocess.check_output(['git','diff','--binary','--full-index'],cwd=REPO))
check=subprocess.run(['git','apply','--check',str(patch)],cwd=ROOT/'work/attribution-20261210/baseline',capture_output=True,text=True)
write_json(RUN/'testes/patch-aplicavel.json',{'exit_code':check.returncode,'stdout':check.stdout,'stderr':check.stderr,'base':commit})
assert check.returncode==0,check.stderr
changed=subprocess.check_output(['git','diff','--name-only'],cwd=REPO,text=True).splitlines()
sources=[]
for f in changed:
    dest=RUN/'codigo-proposto'/f
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(REPO/f,dest)
    old=subprocess.run(['git','show','HEAD:'+f],cwd=REPO,capture_output=True)
    sources.append({'arquivo':f,'antes_sha256':hashlib.sha256(old.stdout).hexdigest() if old.returncode==0 else None,'proposto_sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
write_json(RUN/'codigo-origem.json',{'repositorio':'https://github.com/alexwaltersdorf/total-quality','base_commit':commit,'branch_local':branch,'arquivos':sources,'publicado':False})
validation=json.loads((RUN/'testes/resultados.json').read_text(encoding='utf-8'))
baseline=json.loads((RUN/'testes/comparacao-tipos.json').read_text(encoding='utf-8'))
assert baseline['mesmos_diagnosticos'] and not baseline['novos']
vitest=json.loads((RUN/'testes/vitest.json').read_text(encoding='utf-8'))
assert vitest['numPassedTests']==35 and vitest['numFailedTests']==0

actions=[
 ['P1','Revisar e homologar a captura','Site / todos os botões WhatsApp','Engenharia + mensuração','Patch local com 35 testes; build sem configuração bloqueado','Configurar modo e destino no build autorizado; validar captura, persistência e vínculo com dados sintéticos em homologação. Produção pendente.'],
 ['P2','Conciliar a origem do banco','ana_ads_clicks e ana_mensagens','Dados + n8n','Studio atualizado; alias n8n não comprova identidade física','Confirmar instância/esquema da conexão do ADS-01 e reconciliar a migração sem somar bases ou duplicar contatos.'],
 ['P3','Medir falhas de ingestão','ADS-01 / recepção dos cliques','Automação','172 registros; último em 22/11; mensagens atuais','Contadores agregados de aceitos, rejeitados e persistidos; investigar falhas e ordem de chegada sem guardar dados individuais no relatório.'],
 ['P4','Reconciliar desfechos antes de otimizar','Campanhas e serviços; sangue em Laboratorial','Mídia + recepção + dados','Vínculo de mensagem não comprova agendamento; não há receita validada','Separar clique, contato e agendamento confirmado em pelo menos 7 dias completos após restauração. ML pago/CAC/ROAS permanecem inelegíveis sem base adequada.'],
 ['P5','Revalidar na rotina semanal','SEO e aquisição integrada','Rotina de domingo','Skill recebe o achado e o novo procedimento','Executar checagem pública e SELECT agregado; atualizar HTML, cinco prioridades e plano. Padrão desconhecido não vale como aprovação.'],
]
write_json(RUN/'acoes.json',[dict(zip(['prioridade','acao','escopo','responsavel','evidencia','conclusao'],r)) for r in actions])

sources_html=f'''<ul>
<li><a href="https://github.com/alexwaltersdorf/total-quality/tree/{commit}">Código-fonte no commit {commit[:12]}</a>: tracker, configuração Vite, contexto WhatsApp e workflow de deploy. Inspecionados em 10/12/2026. A presença do código no repositório não comprova sua versão servida.</li>
<li><a href="verificacao-site/verificacao-atribuicao.html">Inspeção pública de 10/12 às 06:28, horário de São Paulo</a>: bundle servido continua com destino nulo. Fonte: <a href="https://totalquality.med.br/">site Total Quality</a>.</li>
<li><a href="supabase-agregado.json">Supabase: resultado agregado</a>, leitura autenticada em 10/12 às 06:24. Somente SELECT; esquema revalidado. <a href="trigger-atribuicao.sql">Corpo estático da função de vínculo</a>, sem dados de mensagens.</li>
<li><a href="https://vite.dev/guide/env-and-mode">Vite: variáveis de ambiente e modo</a>, consultado em 10/12: valores são incorporados na compilação; VITE_* fica público.</li>
<li><a href="https://developer.mozilla.org/en-US/docs/Web/API/Navigator/sendBeacon">MDN: sendBeacon</a>: retorno true indica enfileiramento, não confirmação de persistência.</li>
<li><a href="../2026-12-09_232354-diagnostico-atribuicao/relatorio-diagnostico-atribuicao.html">Diagnóstico anterior</a> e <a href="../2026-12-05_235819-semanal/relatorio-semanal.html">última coleta semanal</a> preservados como históricos.</li></ul>'''

rollout='''<ol>
<li>Revisar o <a href="revisao-patch.html">patch de oito arquivos</a>. O repositório publica automaticamente ao receber push na main; esta entrega está somente no checkout local.</li>
<li>Definir no ambiente que compila: <code>VITE_ADS_CLICK_TRACKING_MODE</code>, <code>VITE_ADS_CLICK_WEBHOOK_URL</code> e, quando pausado, <code>ADS_CLICK_TRACKING_PAUSE_REASON</code>. No GitHub, usar Repository variables mapeadas no passo Build. Caso a Hostinger compile novamente, aplicar o mesmo contrato naquele ambiente. Configuração apenas no processo servidor não altera o bundle.</li>
<li>Em homologação, validar com dados sintéticos: consentimento aceito/negado, código da mensagem, gravação única, vínculo à mensagem e indisponibilidade do receptor. Confirmar a instância usada pelo ADS-01. Não usar pacientes, disparar conversões reais ou enviar mensagens a terceiros.</li>
<li>Após autorização específica para publicação/configuração de tracking, ativar o destino validado e inspecionar o artefato servido. O build ativo feito nesta auditoria usa <code>collector.example.test</code> e não deve ser publicado.</li>
<li>Reconciliar ao menos sete dias completos de recebimento e vínculo. Se necessário, pausar com motivo e recompilar. ADS-02, metas de campanhas e conversões offline exigem revisão separada.</li></ol>'''

cards='<div class="cards">'+''.join(f'<div class="card {cls}"><span class="label">{e(label)}</span><strong class="value">{e(value)}</strong><span class="note">{e(note)}</span></div>' for cls,label,value,note in [
 ('attention','Dias completos sem atribuição','17','23/11 a 09/12, na tabela consultada'),
 ('','Registros no banco','172','105 vinculados a mensagens'),
 ('','Testes de regressão','35/35','Transporte simulado; sem eventos reais'),
 ('attention','Publicação','Pendente','Patch local e procedimento prontos'),
])+'</div>'
metrics=table(['Indicador','Leitura atual','Interpretação'],[
 ['Registros ana_ads_clicks','172','Registros de atribuição, não todos os cliques dos anúncios nem pessoas únicas'],
 ['Vinculados','105 (61,0% dos registros)','Vínculo técnico a mensagem; não é taxa de agendamento'],
 ['Marcados como conversão enviada','0','Marcador interno; não prova ausência global de conversões no Google'],
 ['Último registro','22/11/2026 22:59:51','America/Sao_Paulo; UTC: 23/11 01:59:51'],
 ['Janela diária consultada','20/11 a 09/12 completos','4, 9 e 3 registros em 20, 21 e 22/11; nenhum de 23/11 a 09/12'],
 ['Mensagens totais','64.651','Volume de mensagens, não contatos distintos'],
 ['Mensagem mais recente','10/12/2026 06:06:55','Atendimento segue recebendo mensagens nesta base'],
 ['Cache mais recente','10/12/2026 00:03:00','Atualidade do cache não comprova captura de anúncios'],
 ['Trigger de vínculo','Ativo; formato compatível','Regex aceita TQ-XXXXX dentro dos colchetes; vincula se phone ainda é nulo'],
])
coverage=table(['Fonte','Cobertura nesta etapa','Limite'],[
 ['Site publicado','HTML e JavaScript principal atuais','Inspeção estática, sem gerar eventos'],
 ['GitHub','Fonte e workflow no commit identificado','Variáveis privadas e histórico exato do deploy não inspecionados'],
 ['Supabase','Schema, agregados e função estática atuais','Não leu conversas; identidade com conexão física do n8n pendente'],
 ['Google Ads / Meta / GSC / GA4 / GTM','Não recoletados nesta etapa','Usar relatório semanal de 06/12 apenas como histórico'],
 ['Hostinger','Código do procedimento de deploy disponível no GitHub','Ferramentas de infraestrutura não expostas nesta sessão; configuração real não conferida'],
 ['Machine Learning','Elegibilidade permanece insuficiente para otimizar mídia','Sem novo treino/previsão: faltam atribuição íntegra, desfechos e série reconciliada'],
])
tests=table(['Verificação','Resultado','Alcance'],[
 ['Regressão em 4 arquivos','35 passaram','18 novos cenários + 17 testes existentes; sem rede de produção'],
 ['Build sem configuração','Falhou como esperado','Mensagem explícita de configuração obrigatória'],
 ['Build pausado','Passou','Pausa declarada e justificada'],
 ['Build ativo sintético','Passou','Destino de teste presente no bundle; não publicado'],
 ['TypeScript','13 erros no original e 13 no patch','Mesmos diagnósticos; nenhum novo. Verificação global de tipos continua falhando'],
 ['Aplicação do patch','git apply --check passou','Snapshot original do commit de referência'],
 ['Teste integrado com n8n / banco','Pendente','Não simulou INSERT nem disparou webhook real'],
])
render('relatorio-correcao-atribuicao.html','Atribuição: correção preparada e banco validado','10/12/2026 · Total Quality · Continuação da auditoria de aquisição paga e WhatsApp. Nenhuma mudança em produção.',[
 ('resumo','Resumo executivo','''<p><strong>A falha de atribuição continua no site publicado; a correção no fonte está preparada e testada localmente.</strong> O caminho observado retorna antes do envio porque o destino compilado é nulo. No código-fonte, esse destino depende de uma variável que o passo Build do GitHub não injeta explicitamente.</p><p>O banco confirma 17 dias completos sem novas linhas de atribuição até 09/12, enquanto as mensagens continuam atuais. Isto sustenta a prioridade de reparar a medição, mas não quantifica contatos ou vendas perdidos nem prova que toda a lacuna veio desse único caminho.</p><p>O patch exige estado ativo/configurado ou pausa justificada e respeita o consentimento de marketing. Não ativa campanhas, não envia conversões, não modifica o banco e não publica o site.</p>'''),
 ('banco','Dados atuais e definições',metrics),
 ('causa','Causa localizada e correção proposta','''<p>O arquivo <code>adsClickTracker.ts</code> lia <code>VITE_ADS_CLICK_WEBHOOK_URL</code>; sem valor válido retornava null. A documentação descrevia a pausa como deliberada até validar a integração. O bundle atual confirma esse estado, mas não revela qual compilador o produziu ou desde quando.</p><p>O workflow de deploy compila no runner do GitHub e não mapeava a variável no passo Build. Configurar somente o ambiente do servidor não resolve uma variável incorporada ao JavaScript pelo Vite. A configuração privada da Hostinger/GitHub não foi inspecionada, portanto não se afirma que ela nunca existiu.</p><ul><li>Validação compartilhada: estado obrigatório e URL HTTPS válida, sem credenciais, query ou fragmento, no caminho do webhook de produção.</li><li>Pausa exige justificativa; captura ativa sem destino válido impede o build.</li><li>Workflow passa variáveis explicitamente; CI usa pausa documentada.</li><li>Runtime verifica consentimento, formato do código e disponibilidade do beacon. Falha mantém o retorno seguro já usado pela abertura do WhatsApp.</li><li>Documentação distingue enfileiramento de persistência e atualiza o procedimento de ativação.</li></ul><p><a href="revisao-patch.html">Revisar o diff completo em HTML</a> · <a href="correcao-atribuicao.patch">Baixar patch</a></p>'''),
 ('testes','Validação e limites',tests+'<p><a href="testes/resultados.json">Resultados dos testes</a> · <a href="testes/comparacao-tipos.json">Comparação com o original</a>. Nenhum teste confirma entrega em produção; falta homologação ponta a ponta.</p>'),
 ('acoes','Cinco prioridades',table(['Prioridade','Ação','Escopo','Responsável','Evidência','Critério de conclusão'],actions)),
 ('ativacao','Publicação e critério de aceite',rollout),
 ('cobertura','Cobertura, ML e recorrência',coverage+'''<p>A base da skill recebe a descoberta do ambiente de build, a validação do trigger e os dados datados. A automação existente continua aos domingos, 00:00, America/Sao_Paulo; não foi criada outra rotina. A revisão deve revalidar cada fonte e atualizar o <a href="plano-90-dias.html">plano de 90 dias</a>. A diretriz “O cliente quer clareza para dar o próximo passo” e a classificação Laboratorial para exames de sangue permanecem.</p><p>Não foram inferidos perfis clínicos de pessoas nem públicos de anúncios. Sem nova previsão, ranking prometido, CAC ou ROAS. A recuperação da medição melhora a capacidade de avaliar decisões; não garante aumento de posições ou vendas.</p>'''),
 ('fontes','Fontes e arquivos',sources_html+'<p><a href="evidencias.zip">ZIP de evidências</a> · <a href="manifesto-sha256.json">Manifesto SHA-256</a> · <a href="../../index.html">Histórico preservado</a>.</p>'),
],cards)

diff=patch.read_text(encoding='utf-8')
render('revisao-patch.html','Revisão do patch de atribuição','Proposta local · não publicada · base '+commit[:12],[
 ('escopo','Escopo e aplicação',f'<p>Checkout local: <code>{e(str(REPO))}</code>. Branch: <code>{e(branch)}</code>. Oito arquivos, sem dependências adicionadas ou lockfile alterado. Não aplicar o bundle de teste.</p>'+rollout),
 ('diff','Diff completo','<p><a href="correcao-atribuicao.patch">Patch para revisão</a>. A aplicação foi validada contra o commit base.</p><pre>'+e(diff)+'</pre>'),
 ('validacao','Validação',tests),
 ('fontes','Fontes',sources_html),
])
render('plano-90-dias.html','Plano de 90 dias — medição e crescimento','Atualizado em 10/12/2026 · priorização integrada à revisão semanal',[
 ('imediato','Dias 1–7: medição confiável','<p>Revisar e homologar o patch; confirmar conexão física do ADS-01, destino de compilação e consentimento. Após autorização específica, publicar e reconciliar ingestão e vínculo. Não aumentar verba com base em atribuição incompleta.</p>'+table(['Prioridade','Ação','Escopo','Responsável','Evidência','Conclusão'],actions[:3])),
 ('mes1','Dias 8–30: reconstruir uma base comparável','<p>Reconciliar ao menos sete dias completos; separar intenção, contato e agendamento confirmado. Validar definições de GTM/GA4/Ads/Meta e deduplicação. Revalidar a oferta por exame, mantendo exames de sangue em Laboratorial. O histórico interrompido permanece documentado; não preencher falhas com previsão.</p>'),
 ('mes2','Dias 31–60: experimentos por serviço','<p>Usar consultas e páginas do Search Console em janelas equivalentes, conteúdo com revisão clínica e clareza de próximo passo. Priorizar páginas existentes e demanda comprovada; testar hipóteses de anúncio/página somente com rastreamento confiável e autorização de publicação. Não usar pacientes como públicos de anúncios.</p>'),
 ('mes3','Dias 61–90: validação temporal','<p>Reavaliar elegibilidade dos modelos com séries diárias agregadas, sem janelas sobrepostas como novas amostras. Comparar referências simples, estabilidade e erro fora da amostra; publicar projeção somente quando os critérios da skill forem atendidos. Não usar resultados futuros como preditores nem prometer ranking.</p>'),
 ('criterios','Critérios e fontes','<p>Até cinco prioridades totais por semana; responsáveis, cobertura e conclusão visíveis no HTML. Este plano substitui o ponteiro atual, mantendo os anteriores no histórico.</p>'+sources_html),
])

addition='''

## Fonte, build e banco — validação de 10/12/2026

- Repositório identificado: `alexwaltersdorf/total-quality`, base `5903ebfa52f2b4647021b2acc74a220a05f1283e`. `adsClickTracker.ts` depende de `VITE_ADS_CLICK_WEBHOOK_URL`; o passo Build do deploy no GitHub não a injetava explicitamente. O site servido ainda retornava destino nulo em 10/12. Variáveis privadas e origem exata do build não foram inspecionadas; não concluir quando a falha começou.
- Patch local preparado na execução `2026-12-10_062757-correcao-atribuicao`: modo enabled/paused, URL validada, pausa justificada, mapeamento de variáveis do runner, consentimento de marketing antes do beacon. 35 testes passaram; builds ativo sintético e pausado passaram; sem configuração falhou como esperado. TypeScript tem os mesmos 13 diagnósticos na base e no patch. **Não publicado.** Não tratar a proposta local como estado do site.
- VITE_* é público e substituído durante o build. Se Hostinger recompilar, revalidar o mesmo contrato naquele ambiente. Não guardar segredo na URL. Enfileiramento do beacon não comprova persistência; falta homologação integrada antes da ativação autorizada.
- Supabase Studio autenticado em 10/12 06:24 São Paulo: 172 registros em ana_ads_clicks, 105 vinculados, 0 marcados enviados; último em 22/11 22:59:51. Janela diária 20/11–09/12: 4, 9, 3 nos primeiros três dias; nenhum nos 17 dias completos seguintes. Mensagens atuais até 10/12 06:06:55; cache 00:03. Não confundir registros com pessoas e marcador de envio com recibo do Google.
- Trigger ativo `trg_ana_ads_vincula_codigo`: extrai `TQ-([A-HJ-NP-Z2-9]{5})` de mensagem user e vincula registro com phone ainda nulo. Formato com colchetes compatível. Leitura estática não prova fluxo ponta a ponta nem que a linha do clique chegue antes da mensagem.
- Instância física do Studio versus alias Postgres account 2 continua por conciliar. Não fundir séries de bases distintas. Contas de anúncios não foram recoletadas nesta etapa; não calcular perda, custo, CAC ou ROAS com estas contagens. Manter ML pago sem treino até histórico e desfechos reconciliados.
- Nas próximas revisões, verificar se houve publicação efetiva: se a checagem estática não reconhecer o novo código, registrar nao_verificado_estaticamente e inspecionar configuração/recebimento, nunca aprovar por ausência do padrão antigo. Preservar cinco ações totais, HTML e privacidade na origem.
'''
for skill in [SKILL,ROOT/'outputs/total-quality-seo-local']:
    ref=skill/'references/aquisicao-paga-e-jornada.md'
    old=ref.read_text(encoding='utf-8')
    backup=RUN/'backup-skill'/('instalada' if skill==SKILL else 'copia')/'aquisicao-paga-e-jornada.md'
    backup.parent.mkdir(parents=True,exist_ok=True)
    if not backup.exists(): backup.write_text(old,encoding='utf-8')
    if '## Fonte, build e banco — validação de 10/12/2026' not in old: ref.write_text(old+addition,encoding='utf-8')
    target=RUN/'skill-atualizada'/('instalada' if skill==SKILL else 'copia')/'aquisicao-paga-e-jornada.md'
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(ref,target)

automation=tomllib.loads(Path(r'[caminho local]
write_json(RUN/'automacao-verificada.json',{k:automation.get(k) for k in ['id','name','status','rrule'] } | {'verificado_em':now,'alterada':False,'skill_referenciada':'total-quality-seo-local' in automation.get('prompt',''),'fuso_operacional':'America/Sao_Paulo'})
write_json(RUN/'configuracao.json',{'tipo':'correcao_local_atribuicao','coleta':'2026-12-10','fuso':'America/Sao_Paulo','consolidado_em':now,'base_commit':commit,'publicado':False,'sem_eventos_reais':True,'somente_agregados':True,'escopo':'Site, fonte e Supabase; sem nova coleta das contas de anuncios','modelos':'nao_treinados_nesta_etapa'})
write_json(RUN/'observacoes.json',{'site':'falha_confirmada_no_codigo','fonte':'dependencia de variavel de build e ausencia de mapeamento explicito no workflow','correcao':'patch local testado','banco':'atualizado via SELECT agregado','trigger':'formato compativel, ativo','limites':['conexao fisica n8n/Studio nao conciliada','teste ponta a ponta pendente','nao publicado','tipos globais com 13 erros preexistentes','sem leitura atual de contas de anuncios']})

pointer=HISTORY/'ultima-coleta.json'
old=json.loads(pointer.read_text(encoding='utf-8'))
backup=RUN/'ponteiros-anteriores'
backup.mkdir(exist_ok=True)
for name in ['ultima-coleta.json','index.html','plano-90-dias.html']:
    if not (backup/name).exists(): shutil.copy2(HISTORY/name,backup/name)
new={k:v for k,v in old.items() if k.startswith('ultima_') or k.startswith('ultimo_') or k=='coleta_anterior'}
meta={'run_id':RUN.name,'data_referencia':'2026-12-10','consolidado_em':now,'diretorio':str(RUN),'relatorio':str(RUN/'relatorio-correcao-atribuicao.html'),'tipo':'correcao_local_atribuicao','status':'patch_testado_nao_publicado_banco_revalidado','formato_relatorio':'html','plano_90_dias':str(RUN/'plano-90-dias.html'),'zip_evidencias':str(RUN/'evidencias.zip')}
new.update(meta)
new['ultima_correcao_atribuicao']=meta
new['proxima_execucao_prevista']='2026-12-13T00:00:00-03:00'
write_json(pointer,new)
soup=BeautifulSoup((HISTORY/'index.html').read_text(encoding='utf-8'),'html.parser')
if not soup.find(id='correcao-20261210'):
    fragment=BeautifulSoup(f'<section id="correcao-20261210"><h2>10/12/2026 · Correção local e validação do banco</h2><p>172 registros de atribuição, 17 dias completos sem novas linhas. Patch preparado, 35 testes passaram; ainda não publicado.</p><p><a href="historico/{RUN.name}/relatorio-correcao-atribuicao.html">Abrir relatório HTML atualizado</a> · <a href="historico/{RUN.name}/revisao-patch.html">Revisar o patch</a> · <a href="historico/{RUN.name}/evidencias.zip">Evidências</a></p></section>','html.parser')
    soup.find('main').insert(0,fragment)
subtitle=soup.select_one('.subtitle')
if subtitle: subtitle.string='Relatórios preservados · última atualização 10/12/2026 · última coleta semanal 06/12/2026'
(HISTORY/'index.html').write_text(str(soup),encoding='utf-8')
shutil.copy2(RUN/'plano-90-dias.html',HISTORY/'plano-90-dias.html')
# Root plan uses run-relative links; normalize them for its different location.
rootplan=BeautifulSoup((HISTORY/'plano-90-dias.html').read_text(encoding='utf-8'),'html.parser')
for link in rootplan.find_all('a',href=True):
    href=link['href']
    if not href.startswith(('http:','https:','#')): link['href']='historico/'+RUN.name+'/'+href
(HISTORY/'plano-90-dias.html').write_text(str(rootplan),encoding='utf-8')
print(json.dumps({'relatorio':meta['relatorio'],'patch':str(patch),'arquivos_patch':len(changed),'testes':vitest['numPassedTests'],'tipos':baseline,'automacao_status':automation.get('status')},ensure_ascii=False))
