from pathlib import Path
import subprocess,zipfile,json,re
ROOT=Path(r'[caminho local]
REPO=ROOT/'work/tq-attribution-fix-20261210'
RUN=Path((ROOT/'work/attribution-20261210/run.txt').read_text().strip())
BASE=ROOT/'work/attribution-20261210/baseline'
BASE.mkdir(exist_ok=False)
archive=ROOT/'work/attribution-20261210/baseline.zip'
subprocess.run(['git','archive','--format=zip','HEAD','-o',str(archive)],cwd=REPO,check=True)
with zipfile.ZipFile(archive) as z: z.extractall(BASE)
subprocess.run(['powershell.exe','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{BASE/'node_modules'}' -Target '{REPO/'node_modules'}' | Out-Null"],check=True)
p=subprocess.run(['corepack.cmd','pnpm','exec','tsc','--noEmit'],cwd=BASE,capture_output=True,text=True,encoding='utf-8',errors='replace')
log=p.stdout+'\n'+p.stderr
(RUN/'testes/tipos-baseline.log').write_text(log,encoding='utf-8')
original=re.findall(r'^.+error TS.+$',log,re.M)
patched=re.findall(r'^.+error TS.+$',(RUN/'testes/tipos.log').read_text(encoding='utf-8'),re.M)
res={'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),'erros_original':len(original),'erros_patch':len(patched),'mesmos_diagnosticos':sorted(original)==sorted(patched),'novos':sorted(set(patched)-set(original)),'codigo_saida_original':p.returncode}
(RUN/'testes/comparacao-tipos.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(res),flush=True)
