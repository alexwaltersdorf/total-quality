from pathlib import Path
from urllib.parse import urlsplit,unquote
import json,hashlib,zipfile,shutil,re
from bs4 import BeautifulSoup
ROOT=Path(r'[caminho local]
RUN=Path((ROOT/'work/attribution-20261210/run.txt').read_text().strip())
for name in ['prepare.py','validate.py','baseline.py','report.py','finalize.py']:
    dst=RUN/'reproducibilidade'/name
    dst.parent.mkdir(exist_ok=True)
    shutil.copy2(ROOT/'work/attribution-20261210'/name,dst)
checks=[]
for file in [RUN/'relatorio-correcao-atribuicao.html',RUN/'revisao-patch.html',RUN/'plano-90-dias.html',RUN/'verificacao-site/verificacao-atribuicao.html']:
    raw=file.read_text(encoding='utf-8')
    soup=BeautifulSoup(raw,'html.parser')
    assert soup.html.get('lang')=='pt-BR'
    assert soup.find('meta',attrs={'name':'viewport'}) and soup.style
    assert not soup.find('script',src=True) and not soup.find('link',rel='stylesheet')
    assert not re.search(r'\{\{(?:TITLE|BODY|NAV|CARDS|SUBTITLE|GENERATED)\}\}',raw)
    broken=[]
    for a in soup.find_all('a',href=True):
        href=a['href']
        if href.startswith(('http:','https:','mailto:')): continue
        dest=urlsplit(href)
        target=file.parent/unquote(dest.path) if dest.path else file
        if target.name in ['evidencias.zip','manifesto-sha256.json']:continue
        if not target.exists():broken.append(href)
        if not dest.path and dest.fragment and not soup.find(id=dest.fragment):broken.append(href)
    assert not broken,(file,broken)
    checks.append({'arquivo':str(file.relative_to(RUN)),'html_ptbr_responsivo_offline':True,'links_locais_validos':True})
write=lambda p,obj:p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
write(RUN/'validacao-html.json',checks)
manifest=[]
for f in sorted(RUN.rglob('*')):
    if f.is_file() and f.name not in ['manifesto-sha256.json','evidencias.zip']:
        manifest.append({'arquivo':f.relative_to(RUN).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
write(RUN/'manifesto-sha256.json',manifest)
with zipfile.ZipFile(RUN/'evidencias.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(RUN.rglob('*')):
        if f.is_file() and f.name!='evidencias.zip':z.write(f,f.relative_to(RUN))
with zipfile.ZipFile(RUN/'evidencias.zip') as z:
    assert z.testzip() is None
    assert 'relatorio-correcao-atribuicao.html' in z.namelist()
print(json.dumps({'arquivos_hash':len(manifest),'html_validado':len(checks),'zip_bytes':(RUN/'evidencias.zip').stat().st_size,'relatorio':str(RUN/'relatorio-correcao-atribuicao.html')},ensure_ascii=False))
