"""SEO semântico e previsão auditável de GSC; apenas arquivos agregados, sem rede.
python seo_growth.py --inputs PASTA --output PASTA_NOVA
Regras editoriais não são ML. Ridge prevê cliques/impressões, jamais rankings.
"""
from pathlib import Path
from datetime import date,datetime,timedelta,timezone
from urllib.parse import urlsplit
from html import escape
from collections import defaultdict
import argparse,csv,hashlib,json,math,re,sys,unicodedata
import numpy as np
from ml_analysis import ridge_fit,time_features

VERSION='1.0.0'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c))
def path_of(s):return urlsplit(s).path.rstrip('/') or '/'
def classify(query,registry):
    q=norm(query);local=bool(re.search(r'\bcaragua\w*\b',q));brand=bool(re.search(r'\btotal\s*quality\b',q))
    matches=[g['id'] for g in registry['groups'] if re.search(g['pattern'],q)]
    exception=next((x for x in registry['exceptions'] if re.search(x['pattern'],q)),None)
    topic='oferta_pendente' if exception else matches[0] if len(matches)==1 else 'ambiguo' if matches else 'nao_classificado'
    clinical_value=bool(re.search(r'\b(referencia|normal|normais|resultado|resultados|alto|alta|baixo|baixa|significa|sintomas)\b',q))
    buying=bool(re.search(r'\b(preco|custo|agendar|agendamento|onde fazer|convenio|particular)\b|quanto custa|\bvalor\b.*\b(exame|consulta|hemograma|ultrassom|tomografia|eletrocardiograma)\b',q))
    intent='marca' if brand else 'local' if local else 'informacional' if clinical_value else 'comercial' if buying else 'informacional' if re.search(r'\b(o que|como|para que|diferenca|preparo|jejum|avalia)\b',q) else 'a_revisar'
    return {'topic':topic,'intent':intent,'local':local,'brand':brand,'matches':matches,'exception':exception['id'] if exception else None}

def validate_export(data,dimensions,meta):
    if not data.get('ok') or data.get('siteUrl')!=meta['property'] or data.get('dimensions')!=dimensions:raise ValueError('Propriedade/dimensões/resposta GSC divergentes')
    rows=data.get('rows',[]);seen=set()
    start=date.fromisoformat(data['startDate']);end=date.fromisoformat(data['endDate'])
    if end>date.fromisoformat(meta['as_of']) or start>end:raise ValueError('Período futuro ou invertido')
    for r in rows:
        keys=tuple(r['keys'])
        if len(keys)!=len(dimensions) or keys in seen:raise ValueError('Chave GSC duplicada ou inválida')
        seen.add(keys)
        for k in ['clicks','impressions']:
            v=r[k]
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 or int(v)!=v:raise ValueError('Contagem GSC inválida')
        if r['clicks']>r['impressions']:raise ValueError('Cliques maiores que impressões')
        if not 0<=r['ctr']<=1:raise ValueError('CTR fora de 0–1')
        if 'position' in r and (not math.isfinite(r['position']) or r['position']<0):raise ValueError('Posição inválida')
        if dimensions==['date'] and not start<=date.fromisoformat(keys[0])<=end:raise ValueError('Dia fora do período')
    return rows

def fit_predict(values,dates,start,horizon=7):
    """Nenhuma observação após start entra no treino ou no horizonte recursivo."""
    train=np.asarray(values[:start],dtype=float)
    x=np.array([time_features(dates[i],train[:i],i) for i in range(7,start)])
    mean,scale,coef=ridge_fit(x,train[7:]);history=list(train);preds=[]
    for i in range(start,start+horizon):
        day=dates[0]+timedelta(days=i)
        value=max(0.,float(np.r_[1,(time_features(day,history,i)-mean)/scale]@coef))
        history.append(value);preds.append(value)
    return preds,{'mean':mean.tolist(),'scale':scale.tolist(),'coefficients':coef.tolist(),'alpha':1.0}

def forecast(rows,target,meta):
    rows=sorted(rows,key=lambda r:r['keys'][0]);dates=[date.fromisoformat(r['keys'][0]) for r in rows];n=len(rows)
    base={'target':target,'n':n,'algorithm':'Regressão Ridge, alpha=1; parâmetros fixos antes do teste','horizon_days':7,'future':[],'features':['tendencia_semanal','dia_semana_0_a_5','lag7','media_7_passados'],'future_predictions_published':False}
    if n<56 or any((b-a).days!=1 for a,b in zip(dates,dates[1:])):
        return {**base,'status':'nao_elegivel','publication_blockers':['Requer pelo menos 56 dias consecutivos observados; não imputar zero.']},[]
    y=np.array([r[target] for r in rows],float);records=[];folds=[]
    for start in range(n-28,n,7):
        preds,_=fit_predict(y,dates,start)
        errors={k:[] for k in ['ridge','last_week','weekday_mean']}
        for j,pred in enumerate(preds):
            i=start+j;previous=float(y[i-7]);weekday=float(np.mean([y[k] for k in range(start) if dates[k].weekday()==dates[i].weekday()]))
            record={'target':target,'date':dates[i].isoformat(),'train_end':dates[start-1].isoformat(),'actual':float(y[i]),'ridge':pred,'last_week':previous,'weekday_mean':weekday};records.append(record)
            for method in errors:errors[method].append(abs(record['actual']-record[method]))
        folds.append({'train_end':dates[start-1].isoformat(),'test_start':dates[start].isoformat(),'test_end':dates[start+6].isoformat(),'train_n':start,'mae':{k:float(np.mean(v)) for k,v in errors.items()}})
    mae={k:float(np.mean([abs(r['actual']-r[k]) for r in records])) for k in ['ridge','last_week','weekday_mean']}
    best=min(['last_week','weekday_mean'],key=lambda k:mae[k]);gain=1-mae['ridge']/mae[best] if mae[best]>0 else None
    wins=sum(f['mae']['ridge']<min(f['mae']['last_week'],f['mae']['weekday_mean']) for f in folds);block=[]
    if n<84:block.append('Histórico menor que 84 dias completos.')
    if meta.get('data_state')!='final' or meta.get('daily_complete_verified') is not True:block.append('Completude e estado final não confirmados.')
    if meta.get('known_break_in_series'):block.append('Quebra conhecida de propriedade/filtros/medição.')
    if gain is None or gain<.10:block.append('Não reduz MAE em pelo menos 10% contra a melhor referência.')
    if wins<3:block.append('Não supera ambas as referências em 3 dos 4 blocos.')
    origin=dates[-1];asof=date.fromisoformat(meta['as_of'])
    if (asof-origin).days>=7:block.append('Horizonte da última observação já expirou.')
    model={**base,'status':'rejeitado' if block else 'experimental','train_start':dates[0].isoformat(),'origin':origin.isoformat(),'mae':mae,'best_baseline':best,'relative_improvement':gain,'fold_wins':wins,'folds':folds,'publication_blockers':block,'data_lag_days':(asof-origin).days,'limitation':'Desempenho do site observado no GSC, não volume total do mercado. Sem interpretação causal, ranking local ou receita. Não calibrado para sazonalidade anual ou core updates.'}
    if not block:
        preds,params=fit_predict(y,dates,n);band=float(np.quantile([abs(r['actual']-r['ridge']) for r in records],.90));model['fit']=params
        model['empirical_error_band']=band;model['band_limitation']='Quantil empírico do erro absoluto em 28 dias; não é intervalo com cobertura probabilística garantida.'
        model['future']=[{'date':(origin+timedelta(days=i+1)).isoformat(),'prediction':v,'empirical_low':max(0.,v-band),'empirical_high':v+band} for i,v in enumerate(preds) if origin+timedelta(days=i+1)>asof]
        model['skipped_elapsed_horizon_days']=sum(origin+timedelta(days=i+1)<=asof for i in range(7));model['future_predictions_published']=bool(model['future'])
    return model,records

def write_csv(path,rows):
    if not rows:return
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
        for row in rows:w.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in row.items()})

def analyze(inputs):
    meta=read(inputs/'metadata.json');registry=read(inputs/'service-map.json');out={'version':VERSION,'created_utc':datetime.now(timezone.utc).isoformat(),'metadata':meta,'versions':{'python':sys.version.split()[0],'numpy':np.__version__},'quality':[],'models':{},'coverage':{},'opportunities':[],'topics':[],'coexistence':[]};backtest=[]
    if (inputs/'gsc-daily.json').exists():
        d=read(inputs/'gsc-daily.json');dr=validate_export(d,['date'],meta)
        if d.get('hasMore'):out['quality'].append('Série diária truncada; previsão omitida.')
        elif dr and (min(r['keys'][0] for r in dr)!=d['startDate'] or max(r['keys'][0] for r in dr)!=d['endDate']):out['quality'].append('Extremos da série não cobrem o período informado; previsão omitida.')
        else:
            out['coverage']['daily']={'start':d['startDate'],'end':d['endDate'],'rows':len(dr)}
            for target in ['clicks','impressions']:
                m,b=forecast(dr,target,meta);out['models'][target]=m;backtest.extend(b)
            # Evitar publicar duas projeções incompatíveis mesmo que passem isoladamente.
            cm=out['models']['clicks'];im=out['models']['impressions'];ipr={r['date']:r['prediction'] for r in im['future']}
            if any(r['date'] in ipr and r['prediction']>ipr[r['date']] for r in cm['future']):
                for m in [cm,im]:m.update(status='rejeitado',future=[],future_predictions_published=False);m['publication_blockers'].append('Projeções independentes incompatíveis: cliques excedem impressões.')
    else:out['quality'].append('Série diária ausente; módulo preditivo omitido.')
    qcur=read(inputs/'queries-current.json') if (inputs/'queries-current.json').exists() else None
    qprev=read(inputs/'queries-previous.json') if (inputs/'queries-previous.json').exists() else None
    qp=read(inputs/'query-pages.json') if (inputs/'query-pages.json').exists() else None
    pairmap=defaultdict(list)
    if qp:
        for r in validate_export(qp,['query','page'],meta):pairmap[r['keys'][0]].append({'url':r['keys'][1],'clicks':r['clicks'],'impressions':r['impressions'],'position':r.get('position')})
        out['coverage']['query_pages']={'rows':len(qp['rows']),'truncated':bool(qp.get('hasMore')),'start':qp['startDate'],'end':qp['endDate'],'note':'Pares realmente observados. Soma por par não equivale a totais da propriedade; fragmentos e múltiplos resultados podem sobrepor impressões.'}
    if qcur:
        qr=validate_export(qcur,['query'],meta);previous={r['keys'][0]:r for r in validate_export(qprev,['query'],meta)} if qprev else {}
        if qprev and (date.fromisoformat(qprev['endDate'])+timedelta(days=1)!=date.fromisoformat(qcur['startDate']) or date.fromisoformat(qcur['endDate'])-date.fromisoformat(qcur['startDate'])!=date.fromisoformat(qprev['endDate'])-date.fromisoformat(qprev['startDate'])):raise ValueError('Janelas comparativas não equivalentes')
        if qp and (qp['startDate'],qp['endDate'])!=(qcur['startDate'],qcur['endDate']):raise ValueError('Consulta×página tem período diferente')
        groups={g['id']:g for g in registry['groups']};stats={k:{'id':k,'name':g['name'],'queries':0,'clicks':0,'impressions':0,'local_impressions':0,'commercial_impressions':0,'brand_impressions':0,'info_impressions':0,'unreviewed_impressions':0,'core_paths':g['core_paths']} for k,g in groups.items()}
        excluded=defaultdict(int)
        for r in qr:
            query=r['keys'][0];c=classify(query,registry);topic=c['topic'];prior=previous.get(query);pairs=pairmap.get(query,[])
            if topic not in groups:excluded[topic]+=r['impressions'];continue
            t=stats[topic];t['queries']+=1;t['clicks']+=r['clicks'];t['impressions']+=r['impressions']
            field={'local':'local_impressions','comercial':'commercial_impressions','marca':'brand_impressions','informacional':'info_impressions','a_revisar':'unreviewed_impressions'}[c['intent']];t[field]+=r['impressions']
            tier=1 if c['intent'] in ['local','comercial'] else 2 if c['intent']=='informacional' else 3
            priority='avaliar' if r['impressions']>=20 else 'amostra_baixa'
            out['opportunities'].append({'query':query,'topic':topic,'intent':c['intent'],'classification':'regra_editorial_revisavel','priority_tier':tier,'status':priority,'clicks':r['clicks'],'impressions':r['impressions'],'ctr':r['clicks']/r['impressions'] if r['impressions'] else None,'position':r.get('position'),'previous_impressions':prior['impressions'] if prior else None,'delta_impressions':r['impressions']-prior['impressions'] if prior else None,'observed_pages':pairs,'candidate_core_paths':groups[topic]['core_paths'],'limitation':'Intenção inferida, posição média não local; página candidata não implica vínculo de consulta sem pares observados.'})
            coreurls=sorted({path_of(p['url']) for p in pairs if urlsplit(p['url']).hostname=='totalquality.med.br' and path_of(p['url']) in groups[topic]['core_paths']})
            if len(coreurls)>1 and r['impressions']>=20:out['coexistence'].append({'query':query,'topic':topic,'paths':coreurls,'status':'coexistencia_sem_diagnostico_de_canibalizacao','next':'Inspecionar intenção, série por consulta/URL e perda combinada antes de propor fusão.'})
        for t in stats.values():t['ctr']=t['clicks']/t['impressions'] if t['impressions'] else None
        out['topics']=sorted(stats.values(),key=lambda x:-(x['local_impressions']+x['commercial_impressions']))
        out['opportunities'].sort(key=lambda x:(x['priority_tier'],-x['impressions'],x['query']))
        out['coverage']['queries']={'rows':len(qr),'classified_rows':len(out['opportunities']),'clicks_visible':sum(r['clicks'] for r in qr),'impressions_visible':sum(r['impressions'] for r in qr),'unassigned_impressions_by_reason':dict(excluded),'truncated':bool(qcur.get('hasMore')),'start':qcur['startDate'],'end':qcur['endDate'],'note':'Consultas filtradas/anonimizadas pelo GSC; não são demanda total nem ranking local. Não imputar ausentes como zero.'}
    else:out['quality'].append('Consultas ausentes; mapa de oportunidades omitido.')
    for key in ['pages-current','pages-previous']:
        if (inputs/(key+'.json')).exists():out[key]=validate_export(read(inputs/(key+'.json')),['page'],meta)
    out['content']=read(inputs/'content-audit.json') if (inputs/'content-audit.json').exists() else []
    out['input_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(inputs.iterdir()) if p.is_file()}
    out['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return out,backtest

def html_report(result,skill):
    h=escape
    def n(v,d=0):return 'não observado' if v is None else f'{v:,.{d}f}'.replace(',','@').replace('.',',').replace('@','.')
    def table(headers,rows):return '<div class="table-scroll" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+h(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
    body='<h2 id="resumo">Decisões com evidência</h2><p>Extensão de SEO semântico e previsão de desempenho para Total Quality, Caraguatatuba. O objetivo é visibilidade qualificada para serviços efetivamente oferecidos e clareza para o próximo passo. Este relatório não promete liderança ou primeira posição.</p>'
    body+='<p>Classificação de intenção e famílias usa regras editoriais revisáveis. Machine Learning é a regressão Ridge testada nas séries diárias. “Predictive information retrieval”, discutido por Koray, descreve sua interpretação de mecanismos de busca; o modelo local não reproduz o algoritmo do Google.</p>'
    body+='<h2 id="mapa">Mapa de serviços e intenção</h2><p>As contagens abaixo pertencem às consultas visíveis da propriedade. “Local” identifica consultas que mencionam Caraguatatuba/Caraguá, não a localização física do usuário. Buscas genéricas sobre saúde não comprovam intenção de atendimento. Hemograma, TGO, TGP e demais exames de sangue integram Laboratorial. Oferta publicada exige confirmação operacional para campanhas.</p>'
    body+=table(['Família','Consultas','Cliques','Impressões','Local','Comercial','Informacional','Marca','A revisar'],[[h(t['name']),n(t['queries']),n(t['clicks']),n(t['impressions']),n(t['local_impressions']),n(t['commercial_impressions']),n(t['info_impressions']),n(t['brand_impressions']),n(t['unreviewed_impressions'])] for t in result['topics']])
    body+='<h2 id="oportunidades">Consultas para inspeção</h2><p>Primeiro intenção local/comercial, depois informacional, ordenadas por impressões. Esta é uma regra de triagem, não probabilidade de sucesso. As páginas da última coluna são pares observados no GSC, não uma junção de tabelas independentes.</p>'
    body+=table(['Consulta preservada','Família / intenção','Cliques / impressões','CTR','Posição média','Páginas observadas'],[[h(q['query']),h(q['topic']+' / '+q['intent']),n(q['clicks'])+' / '+n(q['impressions']),n(q['ctr']*100,2)+'%' if q['ctr'] is not None else '—',n(q['position'],1),'<br>'.join('<a href="'+h(p['url'],quote=True)+'">'+h(p['url'].replace('https://totalquality.med.br',''))+'</a>' for p in q['observed_pages'][:4]) or 'não observado'] for q in result['opportunities'][:35]])
    body+='<h2 id="modelos">Previsões: teste antes de publicar</h2><p>Quatro blocos temporais de sete dias, treino somente no passado, ajuste fixo, horizonte recursivo. Referências: repetir a semana anterior e a média histórica do mesmo dia da semana. Exigir 84 dias completos, ganho de MAE ≥10% e vitória em ≥3/4 blocos. São critérios internos, não garantia estatística.</p>'
    body+=table(['Alvo / amostra','MAE Ridge','MAE semana anterior','MAE dia da semana','Ganho contra melhor referência','Vitórias','Decisão'],[[h(k)+' · '+str(m['n'])+' dias',n(m.get('mae',{}).get('ridge'),2),n(m.get('mae',{}).get('last_week'),2),n(m.get('mae',{}).get('weekday_mean'),2),n(m['relative_improvement']*100,1)+'%' if m.get('relative_improvement') is not None else '—',str(m.get('fold_wins','—'))+'/4',h(m['status'])+'<br>'+h(' '.join(m.get('publication_blockers',[])))] for k,m in result['models'].items()])
    for k,m in result['models'].items():
        if m['future']:
            body+='<h3>'+h(k)+' · projeção experimental</h3><p>Origem: '+h(m['origin'])+'. Apenas datas posteriores à execução; dias já transcorridos foram omitidos. Faixa baseada em erros anteriores, sem cobertura probabilística garantida. Não mede novos pacientes, mercado ou posição futura.</p>'+table(['Data','Projeção','Faixa empírica'],[[x['date'],n(x['prediction'],1),n(x['empirical_low'],1)+' a '+n(x['empirical_high'],1)] for x in m['future']])
    body+='<h2 id="paginas">Evidência de conteúdo</h2><p>HTML recebido pelo servidor; sem teste visual ou de renderização. Coexistência de URLs não comprova canibalização. Os vínculos e os responsáveis clínicos precisam ser revisados antes de publicação.</p>'
    body+=table(['URL','HTTP','H1','Leitura / método'],[['<a href="'+h(x['url'],quote=True)+'">'+h(x['path'])+'</a>',h(str(x['status'])),'<br>'.join(h(a['text']) for a in x.get('headings',[]) if a['tag']=='h1'),h(x['observed_at']+' · '+x.get('method','erro'))] for x in result['content']])
    body+='<h2 id="limites">Cobertura e limitações</h2><pre>'+h(json.dumps(result['coverage'],ensure_ascii=False,indent=2))+'</pre><p>Posição média não é ranking fixo em Caraguatatuba. Não há atribuição comprovada de agendamentos ao SEO. Consultas anônimas e filtros do Search Console limitam cobertura; não somar janelas sobrepostas. Sem série diária por serviço, previsões são somente da propriedade. Modelos não estabelecem causalidade de alterações editoriais.</p>'
    if result['quality']:body+='<p>'+h(' '.join(result['quality']))+'</p>'
    body+='<p><a href="resultados-crescimento.json">Resultados, parâmetros e hashes</a>'
    if result['opportunities']:body+=' · <a href="oportunidades.csv">Consultas e pares observados</a>'
    if result['metadata'].get('context_report'):body+=' · <a href="'+h(result['metadata']['context_report'],quote=True)+'">Plano editorial, fontes e implementação</a>'
    body+='</p>'
    t=(skill/'assets/modelo-relatorio.html').read_text(encoding='utf8')
    for k,v in {'TITLE':'Crescimento SEO · análise semântica e preditiva','SUBTITLE':'Total Quality · referência '+h(result['metadata']['as_of'])+' · dados agregados','BODY':body,'CARDS':'','NAV':'<a href="#mapa">Serviços</a> · <a href="#modelos">Validação temporal</a> · <a href="#limites">Cobertura</a>','GENERATED':h(result['created_utc'])}.items():t=t.replace('{{'+k+'}}',v)
    return t

def run(inputs,output):
    if output.exists() and any(output.iterdir()):raise ValueError('Saída deve ser nova ou vazia; preservar histórico')
    result,backtest=analyze(inputs);output.mkdir(parents=True,exist_ok=True)
    save(output/'resultados-crescimento.json',result);write_csv(output/'backtest-seo.csv',backtest)
    write_csv(output/'familias.csv',result['topics'])
    write_csv(output/'oportunidades.csv',[{**q,'observed_pages':json.dumps(q['observed_pages'],ensure_ascii=False),'candidate_core_paths':' | '.join(q['candidate_core_paths'])} for q in result['opportunities']])
    (output/'relatorio-crescimento.html').write_text(html_report(result,Path(__file__).resolve().parents[1]),encoding='utf8')
    print(json.dumps({'output':str(output),'coverage':result['coverage'],'models':{k:{a:m.get(a) for a in ['status','mae','relative_improvement','fold_wins','n']} for k,m in result['models'].items()}},ensure_ascii=False))
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();run(a.inputs,a.output)
