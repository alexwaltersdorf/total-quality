from pathlib import Path
import subprocess, os, json, re, hashlib

ROOT=Path(r'[caminho local]
REPO=ROOT/'work/tq-attribution-fix-20261210'
RUN=Path((ROOT/'work/attribution-20261210/run.txt').read_text().strip())
BASE=os.environ.copy()
for k in ['VITE_ADS_CLICK_TRACKING_MODE','VITE_ADS_CLICK_WEBHOOK_URL','ADS_CLICK_TRACKING_PAUSE_REASON']:
    BASE.pop(k,None)

def execute(name, args, env=None, expected=0):
    proc=subprocess.run(args,cwd=REPO,env=BASE| (env or {}),capture_output=True,text=True,encoding='utf-8',errors='replace')
    log=proc.stdout+'\n'+proc.stderr
    (RUN/'testes'/f'{name}.log').write_text(log,encoding='utf-8')
    result={'teste':name,'comando':args,'codigo_saida':proc.returncode,'esperado':expected,'ok':(proc.returncode==0 if expected==0 else proc.returncode!=0)}
    print(json.dumps(result),flush=True)
    return result,log

results=[]
r,_=execute('regressao',['corepack.cmd','pnpm','exec','vitest','run','server/ads-click-config.test.ts','server/gclid-utm.test.ts','server/whatsapp-funnel.test.ts','server/measurement-guardrails.test.ts','--reporter=json','--outputFile='+str(RUN/'testes/vitest.json')])
results.append(r)
r,log=execute('tipos',['corepack.cmd','pnpm','exec','tsc','--noEmit'])
r['erros']=re.findall(r'^.+error TS.+$',log,re.M)
results.append(r)
r,log=execute('build-sem-config',['corepack.cmd','pnpm','build'],expected=1)
r['motivo_esperado']='Set VITE_ADS_CLICK_TRACKING_MODE explicitly' in log
r['ok']=r['ok'] and r['motivo_esperado']
results.append(r)
r,_=execute('build-pausado',['corepack.cmd','pnpm','build'],{'VITE_ADS_CLICK_TRACKING_MODE':'paused','ADS_CLICK_TRACKING_PAUSE_REASON':'Local validation without production activation'})
results.append(r)
r,_=execute('build-habilitado-sintetico',['corepack.cmd','pnpm','build'],{'VITE_ADS_CLICK_TRACKING_MODE':'enabled','VITE_ADS_CLICK_WEBHOOK_URL':'https://collector.example.test/webhook/ads-whatsapp-click'})
results.append(r)
# The configured destination is synthetic. No site server, webhook or browser is started.
if r['ok']:
    html=(REPO/'dist/public/index.html').read_text(encoding='utf-8')
    main=re.search(r'src="([^"]+/index-[^"]+\.js)"',html).group(1)
    asset=REPO/'dist/public'/main.lstrip('/')
    js=asset.read_text(encoding='utf-8')
    results.append({'teste':'bundle-configurado','ok':'https://collector.example.test/webhook/ads-whatsapp-click' in js,'sha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'nota':'Bundle de teste; nao publicado, URL sintetica, sem eventos enviados.'})
(RUN/'testes/resultados.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
