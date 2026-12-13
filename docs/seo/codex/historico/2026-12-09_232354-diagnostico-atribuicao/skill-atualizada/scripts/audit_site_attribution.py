"""Auditoria estática e somente leitura do caminho site -> atribuição.

Não chama webhooks, envia eventos nem executa JavaScript obtido do site.
Um resultado não reconhecido exige revisão humana, nunca vira aprovação.
"""
import argparse
import hashlib
import html
import json
import re
import urllib.request
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

VERSION = '1.0.0'
HOSTS = {'totalquality.med.br', 'www.totalquality.med.br'}
MAX_BYTES = 8_000_000


def inspect(code):
    findings = []
    nulls = re.finditer(r'function\s+([\w$]+)\s*\(\s*\)\s*\{\s*return\s+null\s*;?\s*\}', code)
    for null in nulls:
        name = null.group(1)
        pattern = re.compile(r'(?:const|let|var)\s+([\w$]+)\s*=\s*' + re.escape(name) + r'\(\s*\)\s*;\s*if\s*\(\s*!\s*\1\s*\|\|')
        for call in pattern.finditer(code):
            end = code.find('function ', call.end())
            section = code[call.start():min(end if end >= 0 else len(code), call.start()+2000)]
            var = call.group(1)
            has_early_return = re.search(r'\)\s*return\s*(?:!1|false)\s*;', section)
            has_beacon = re.search(r'navigator\.sendBeacon\(\s*'+re.escape(var)+r'\s*,', section)
            if has_early_return and has_beacon:
                findings.append({'id':'endpoint_nulo_beacon','status':'falha_confirmada_no_codigo',
                    'funcao_destino':name,'offset':call.start(),
                    'evidencia_destino':null.group(0),'evidencia_envio':section[:1600],
                    'alcance':'Este caminho retorna false antes de navigator.sendBeacon; não demonstra o estado de caminhos alternativos ou do banco.'})
    return {'status':'falha_confirmada_no_codigo' if findings else 'nao_verificado_estaticamente',
        'achados':findings,'termos':{x:code.count(x) for x in ['ads-whatsapp-click','gclid','gbraid','wbraid','TQ-','sendBeacon']}}


def read_public(url):
    parsed=urlparse(url)
    if parsed.scheme!='https' or parsed.hostname not in HOSTS or parsed.username or parsed.password:
        raise ValueError('Somente arquivos públicos HTTPS do domínio autorizado.')
    class SameHostRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            target=urlparse(newurl)
            if target.scheme!='https' or target.hostname not in HOSTS or target.username or target.password:
                raise ValueError('Redirecionamento fora do domínio autorizado.')
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    opener=urllib.request.build_opener(SameHostRedirect())
    req=urllib.request.Request(url,headers={'User-Agent':'TotalQuality-SEO-ReadOnly/1.0'})
    with opener.open(req,timeout=30) as r:
        raw=r.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES: raise ValueError('Arquivo ultrapassa o limite de leitura.')
        return raw,r.url,r.status


class Scripts(HTMLParser):
    def __init__(self): super().__init__();self.urls=[]
    def handle_starttag(self,tag,attrs):
        src=dict(attrs).get('src')
        if tag=='script' and src: self.urls.append(src)


def render(result):
    e=html.escape
    rows=''.join('<tr><td>'+e(str(x.get('url','arquivo local')))+'</td><td>'+e(x.get('status','erro'))+'</td><td>'+e(x.get('sha256','—'))+'</td></tr>' for x in result['assets'])
    snippets=''.join('<h3>'+e(a['funcao_destino'])+'</h3><pre>'+e(a['evidencia_destino']+'\n'+a['evidencia_envio'])+'</pre><p>'+e(a['alcance'])+'</p>' for x in result['assets'] for a in x.get('achados',[]))
    return '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Verificação da atribuição do site</title><style>body{font:16px/1.6 system-ui;background:#f4f7f8;color:#17323b;margin:0}main{max-width:1100px;margin:25px auto;padding:25px;background:white}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef6f5;padding:16px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #d7e2e5;padding:10px;text-align:left;overflow-wrap:anywhere}.scroll{overflow-x:auto}h1{font-size:clamp(26px,4vw,38px)}@media(max-width:650px){main{margin:12px;padding:16px}td{min-width:180px}}</style><main><h1>Verificação da atribuição do site</h1><p>'+e(result['coletado_em'])+'</p><h2>Resumo executivo</h2><p>Estado: <strong>'+e(result['status'])+'</strong>. Verificação de código público, sem envio de eventos.</p><h2>Indicadores e fontes</h2><div class="scroll"><table><thead><tr><th>Arquivo</th><th>Estado</th><th>SHA-256</th></tr></thead><tbody>'+rows+'</tbody></table></div><h2>Evidências</h2>'+snippets+'<h2>Ações</h2><p>Se houver destino nulo, revisar a configuração de origem e validar em homologação. Incorporar o achado às cinco prioridades da revisão. Não editar o bundle minificado nem publicar automaticamente.</p><h2>Limitações</h2><p>Ausência do padrão não comprova funcionamento. Código diferente exige inspeção. Esta análise não testa rede, banco, consentimento, conversões ou perda de pacientes. A resposta positiva de sendBeacon indica enfileiramento, não confirmação de gravação.</p></main></html>'


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--site',default='https://totalquality.med.br/')
    p.add_argument('--from-file',type=Path)
    p.add_argument('--asset-url')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    result={'versao':VERSION,'coletado_em':datetime.now().astimezone().isoformat(),'tipo':'auditoria_estatica_publica','assets':[],'limites':['nao_envia_eventos','nao_executa_javascript_remoto','nao_acessa_dados_de_pacientes']}
    entries=[]
    if a.from_file: entries=[(a.asset_url or a.from_file.name,a.from_file.read_bytes(),200)]
    else:
        try:
            page,final,status=read_public(a.site);parser=Scripts();parser.feed(page.decode('utf-8',errors='replace'))
            (a.output/'home.html').write_bytes(page)
            result['pagina']={'url':final,'status':status,'sha256':hashlib.sha256(page).hexdigest()}
            urls=list(dict.fromkeys(urljoin(final,u) for u in parser.urls))
            for url in [u for u in urls if urlparse(u).hostname in HOSTS][:12]:
                try: raw,final,status=read_public(url);entries.append((final,raw,status))
                except Exception as ex: result['assets'].append({'url':url,'status':'erro_de_coleta','erro':type(ex).__name__})
        except Exception as ex: result['assets'].append({'url':a.site,'status':'erro_de_coleta','erro':type(ex).__name__})
    for n,(url,raw,status) in enumerate(entries,1):
        f=f'asset-{n}.js';(a.output/f).write_bytes(raw)
        row={'url':url,'http_status':status,'arquivo':f,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),**inspect(raw.decode('utf-8',errors='replace'))}
        result['assets'].append(row)
    states=[x['status'] for x in result['assets']]
    result['status']='falha_confirmada_no_codigo' if 'falha_confirmada_no_codigo' in states else 'nao_verificado_estaticamente' if entries else 'fonte_indisponivel'
    (a.output/'verificacao-atribuicao.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (a.output/'verificacao-atribuicao.html').write_text(render(result),encoding='utf-8')
    print(json.dumps({'status':result['status'],'assets':len(result['assets']),'relatorio':str(a.output/'verificacao-atribuicao.html')},ensure_ascii=False))


if __name__=='__main__':main()
