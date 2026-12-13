from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit
import json,csv,collections,xml.etree.ElementTree as ET
R=Path(Path('work/seo-weekly-20261206/run.txt').read_text().strip());S=Path('[caminho local]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def csvwrite(p,rows,fields=None):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
kw=list(csv.DictReader((S/'assets/palavras-chave.csv').open(encoding='utf8')));fields=next(csv.reader((S/'assets/modelo-observacoes.csv').open(encoding='utf8')))
qc={r['keys'][0].casefold():r for r in read(R/'crescimento-inputs/queries-current.json')['rows']};qp={r['keys'][0].casefold():r for r in read(R/'crescimento-inputs/queries-previous.json')['rows']}
obs=[];kwout=[];ranksets={}
for loc in [2076,1031546]:
 for device in ['desktop','mobile']:
  ranksets[(loc,device)]=read(R/f'evidencias/ubersuggest-{loc}-{device}.json')
for k in kw:
 key=k['keyword_original'].casefold();a=qc.get(key);p=qp.get(key)
 row={**k,'gsc_query_observed':a['keys'][0] if a else None,'gsc_current_clicks':a['clicks'] if a else None,'gsc_current_impressions':a['impressions'] if a else None,'gsc_current_position':a['position'] if a else None,'gsc_previous_clicks':p['clicks'] if p else None,'gsc_previous_impressions':p['impressions'] if p else None,'case_matching':'Apenas caixa ignorada; acentos, grafia e espaços preservados.'}
 for (loc,device),result in ranksets.items():
  target=next((x for x in result['keywords'] if x['keyword'].casefold()==key),None);pos=target['new_position'].get('position') if target else None
  status='nao_medido' if target is None else 'erro_coleta' if target.get('status')!='ok' or target.get('marked_unstable') else 'encontrado' if pos and 1<=pos<=100 else 'nao_encontrado_ate_limite'
  measured=status in ['encontrado','nao_encontrado_ate_limite'];stamp=target['new_position'].get('date') if target else ''
  ob={f:'' for f in fields};ob.update(run_id=R.name,observacao_id=f'{k["keyword_id"]}-{loc}-{device}',config_id=f'ub-{loc}-pt-{device}-organic',coletado_em='2026-12-06T00:00:00-03:00',fuso_coleta='America/Sao_Paulo',data_referencia=stamp,fuso_fonte='não informado pelo provedor',motor='Google',ferramenta='Ubersuggest',fonte_tipo='exportacao_ranking',keyword_original=k['keyword_original'],keyword_normalizada=k['keyword_normalizada'],cluster_servico=k['cluster_servico'],pais='Brasil',cidade_efetiva='Caraguatatuba' if loc==1031546 else 'Brasil (sem recorte municipal)',metodo_localizacao='loc_id configurado no projeto; conferido por location_details',idioma='pt',dispositivo=device,canal='organico',profundidade=100 if measured else '',criterio_posicao='posição orgânica informada pelo Ubersuggest, limite 100',alvo_id='totalquality.med.br',empresa_id='TQ',url=target['new_position'].get('url') if target and status=='encontrado' else '',posicao=pos if status=='encontrado' else '',status=status,presenca_serp='observada' if status=='encontrado' else 'nao_observada_na_profundidade' if status=='nao_encontrado_ate_limite' else 'nao_medida',evidencia_arquivo=f'evidencias/ubersuggest-{loc}-{device}.json',evidencia_resumo=f'Leitura do resultado armazenado; consulta exata sem alterar projeto. loc_id={loc}.',notas='Data coletado_em representa o dia da coleta, horário não preservado; data_referencia é a medição do provedor. Sem comparação semanal quando snapshot anterior da ferramenta usa outra data.')
  ob['coletado_em']=datetime.fromtimestamp((R/f'evidencias/ubersuggest-{loc}-{device}.json').stat().st_mtime,timezone.utc).isoformat()
  ob['notas']='Timestamp de gravação da evidência nesta execução; data_referencia é a medição do provedor. Sem comparação semanal quando snapshot anterior usa outra data.'
  obs.append(ob);row[f'{loc}_{device}']={'status':status,'position':pos if status=='encontrado' else None,'date':stamp,'old':target.get('old_position') if target else None}
 for channel in ['pacote_local','maps']:
  ob={f:'' for f in fields};ob.update(run_id=R.name,observacao_id=k['keyword_id']+'-'+channel,config_id='nao-medido-'+channel,coletado_em='2026-12-06T00:00:00-03:00',fuso_coleta='America/Sao_Paulo',keyword_original=k['keyword_original'],keyword_normalizada=k['keyword_normalizada'],cluster_servico=k['cluster_servico'],canal=channel,alvo_id='totalquality.med.br',empresa_id='TQ',status='nao_medido',presenca_serp='nao_medida',notas='Não houve observação padronizada de Maps/pacote local nesta execução.');obs.append(ob)
 kwout.append(row)
for ob in obs:
 if ob['canal']!='organico':ob['coletado_em']=datetime.now(timezone.utc).isoformat()
save(R/'consultas-25.json',kwout);csvwrite(R/'observacoes.csv',obs,fields)
public=read(R/'auditoria-http.json')+read(R/'auditoria-http-adicional.json');prev=read(R.parent/'2026-11-29_090915-semanal/auditoria-http.json');old={x['url_solicitada']:x for x in prev}
diff=[{'url':r['url_solicitada'],'previous_observed_at':old.get(r['url_solicitada'],{}).get('consultado_em'),'current_observed_at':r['consultado_em'],'fields_changed':[k for k in ['titulo','canonical','meta_description','meta_robots','url_final','status_http'] if r.get(k)!=old.get(r['url_solicitada'],{}).get(k)]} for r in public if r['url_solicitada'] in old]
save(R/'comparacao-tecnica.json',diff)
sitemap=next(x for x in public if x['url_solicitada']=='https://totalquality.med.br/sitemap.xml');root=ET.fromstring(sitemap['conteudo']);locs=[x.text for x in root.iter() if x.tag.endswith('loc')];save(R/'sitemap-auditoria.json',{'count':len(locs),'urls':locs,'mamografia_in_sitemap':any('mamografia' in x for x in locs),'scope':'Presença em sitemap não comprova indexação no Google.'})
comp=read(R.parent/'2026-11-29_090915-semanal/concorrentes-cadastro.json')
for c in comp['empresas']:
 found=next((r for r in public if r['url_solicitada']==c['dominio']),None)
 c['leitura_06dez']={'http':found.get('status_http') if found else None,'evidence':found.get('evidencia_arquivo') if found else None,'scope':'Página institucional coletada; estados de serviço históricos preservados, exceto revalidações explícitas. Sem SERP comparativa.'}
 for service in c['servicos']:service['revalidacao_06dez']='Não revalidado integralmente; estado anterior preservado e datado.'
 if c['empresa_id']=='C07':
  for service in c['servicos']:
   if service['cluster_servico'] in ['tomografia','raio_x','ultrassonografia']:service.update(estado_evidencia='oferta_local_publicada',data_consulta_efetiva='2026-12-06',fonte_url='https://www.multimagem.med.br/unidade-caraguatatuba.asp',revalidacao_06dez='Lista de exames explicitamente vinculada à unidade Caraguatatuba; texto recebido contém ruído de codificação em acentos.')
comp['revisao_mais_recente']='2026-12-06';save(R/'concorrentes-cadastro.json',comp)
experiments=read(B/'experimentos-seo.json');experiments['updated_at']='2026-12-06'
for e in experiments.get('experiments',[]):
 e['weekly_review']={'date':'2026-12-06','run':R.name,'decision':'Sem evidência de publicação/aprovação. Preservar estado proposto; atualizar baseline antes de implementação.','new_opportunity_evidence':[{'query':q['query'],'clicks':q['clicks'],'impressions':q['impressions']} for q in read(R/'crescimento/resultados-crescimento.json')['opportunities'] if q['intent']=='local' and any(urlsplit(p['url']).path in e.get('urls',[]) for p in q['observed_pages'])][:4]}
save(R/'experimentos-seo.json',experiments)
save(R/'cobertura-ranking.json',{f'{loc}-{device}':{'queries_25_matched':sum(1 for k in kwout if k[f'{loc}_{device}']['status'] in ['encontrado','nao_encontrado_ate_limite']),'found':sum(k[f'{loc}_{device}']['status']=='encontrado' for k in kwout),'dates':sorted(set(k[f'{loc}_{device}']['date'] for k in kwout if k[f'{loc}_{device}']['date']))} for loc,device in ranksets})
print(json.dumps({'ranking':read(R/'cobertura-ranking.json'),'sitemap_urls':len(locs),'experiments_keys':list(experiments),'page_metadata_changes':sum(bool(x['fields_changed']) for x in diff)},ensure_ascii=False))
