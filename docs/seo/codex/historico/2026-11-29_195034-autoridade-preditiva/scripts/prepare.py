from pathlib import Path
from datetime import datetime,timezone,timedelta
import json,shutil,hashlib
W=Path('work/seo-growth-20261129');S=Path('[caminho local]
R=ROOT/'historico'/('2026-11-29_'+datetime.now(timezone(timedelta(hours=-3))).strftime('%H%M%S')+'-autoridade-preditiva')
R.mkdir();(R/'evidencias').mkdir();(R/'inputs').mkdir();(R/'scripts').mkdir();(R/'backup').mkdir()
W.joinpath('run.txt').write_text(str(R),encoding='utf8')
shutil.copytree(S,R/'backup/skill-instalada');shutil.copytree(B,R/'backup/skill-copia')
for n in ['index.html','ultima-coleta.json','plano-90-dias.html']:
 if (ROOT/n).exists():shutil.copy2(ROOT/n,R/'backup'/n)
shutil.copy2(Path('[caminho local]
old=ROOT/'historico/2026-11-29_090915-semanal'
for source,target in [('evidencias/gsc_queries_current_all.json','queries-current.json'),('evidencias/gsc_queries_previous_all.json','queries-previous.json'),('evidencias/gsc_page_current.json','pages-current.json'),('evidencias/gsc_page_previous.json','pages-previous.json')]:shutil.copy2(old/source,R/'inputs'/target)
meta={'as_of':'2026-11-29','property':'sc-domain:totalquality.med.br','search_type':'web','gsc_timezone':'America/Los_Angeles','data_state':'final','daily_complete_verified':True,'source_run':str(old),'reuse':'Consultas e páginas reutilizam coleta datada de hoje; série de 184 dias e consulta×página são novas leituras. Não é nova auditoria semanal completa.','query_page_scope':'Exportação paginada; limitações do GSC permanecem mesmo após hasMore=false.'}
(R/'inputs/metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
transcript=Path('[caminho local]
(R/'evidencias/video-proveniencia.json').write_text(json.dumps({'url':'https://www.youtube.com/watch?v=JjRqqRKjdkA','titulo_observado':'Topical Authority in 2027 and How Google Ranks Websites Now','autor':'Koray Tuğberk GÜBÜR','publicado_em':'2026-11-17','acessado_em':'2026-11-29','metodo':'Página original e exportação de transcrição pela ferramenta do navegador','legendas':'en, auto-generated','transcricao_sha256':hashlib.sha256(transcript.read_bytes()).hexdigest(),'transcricao_bytes':transcript.stat().st_size,'limite':'Transcrição automática pode conter erros. Minutagem da descrição diverge da transcrição; referências usam a transcrição. Arquivo integral não redistribuído.'},ensure_ascii=False,indent=2),encoding='utf8')
print(R)
