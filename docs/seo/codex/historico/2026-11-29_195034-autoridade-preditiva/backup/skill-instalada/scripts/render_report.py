"""Renderiza o Markdown simples dos relatórios da skill em HTML local, sem dependências.

Suporta títulos, parágrafos, listas simples, tabelas, links, negrito e código.
HTML bruto é escapado. O Markdown é insumo opcional; a entrega é sempre HTML.
"""
from pathlib import Path
from datetime import datetime, timezone
from html import escape
from urllib.parse import urlsplit
import argparse,json,re

TOKEN=re.compile(r'(`[^`]+`|\*\*[^*]+\*\*|\[[^\]]+\]\([^\s)]+\))')
def inline(value):
    pieces=[];start=0
    for m in TOKEN.finditer(value):
        pieces.append(escape(value[start:m.start()]));v=m.group()
        if v.startswith('`'):pieces.append('<code>'+escape(v[1:-1])+'</code>')
        elif v.startswith('**'):pieces.append('<strong>'+inline(v[2:-2])+'</strong>')
        else:
            label,url=re.fullmatch(r'\[([^\]]+)\]\(([^\s)]+)\)',v).groups()
            if urlsplit(url).scheme.lower() in ('','https','http') and not url.startswith('//'):
                pieces.append('<a href="'+escape(url,quote=True)+'">'+escape(label)+'</a>')
            else:pieces.append(escape(label))
        start=m.end()
    pieces.append(escape(value[start:]));return ''.join(pieces)

def render_blocks(markdown):
    lines=markdown.splitlines();blocks=[];nav=[];i=0;heading_count=0;title='Relatório de SEO'
    def cells(line):return [x.strip() for x in line.strip().strip('|').split('|')]
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        heading=re.match(r'^(#{1,6})\s+(.+)$',line)
        if heading:
            level=len(heading[1]);label=heading[2];heading_count+=1;anchor=f'secao-{heading_count}'
            if level==1 and title=='Relatório de SEO':title=label;i+=1;continue
            if level==2:nav.append((anchor,label))
            blocks.append(f'<h{level} id="{anchor}">{inline(label)}</h{level}>');i+=1;continue
        if line.startswith('```'):
            i+=1;code=[]
            while i<len(lines) and not lines[i].strip().startswith('```'):code.append(lines[i]);i+=1
            blocks.append('<pre><code>'+escape('\n'.join(code))+'</code></pre>');i+=1;continue
        if line.startswith('|') and i+1<len(lines) and all(re.fullmatch(r':?-{3,}:?',c) for c in cells(lines[i+1])):
            headers=cells(line);rows=[];i+=2
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=cells(lines[i])
                if len(row)!=len(headers):raise ValueError(f'Tabela com número de células divergente na linha {i+1}')
                rows.append(row);i+=1
            blocks.append('<div class="table-scroll" role="region" aria-label="Tabela do relatório" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+inline(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>');continue
        li=re.match(r'^(?:[-*]|\d+\.)\s+(.+)$',line)
        if li:
            ordered=bool(re.match(r'^\d+\.',line));items=[]
            while i<len(lines):
                item=re.match(r'^(?:[-*]|\d+\.)\s+(.+)$',lines[i].strip())
                if not item:break
                items.append('<li>'+inline(item[1])+'</li>');i+=1
            tag='ol' if ordered else 'ul';blocks.append(f'<{tag}>'+''.join(items)+f'</{tag}>');continue
        paragraph=[line];i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(?:#{1,6}\s|\||```|[-*]\s|\d+\.\s)',lines[i].strip()):paragraph.append(lines[i].strip());i+=1
        blocks.append('<p>'+inline(' '.join(paragraph))+'</p>')
    return title,'\n'.join(blocks),nav

def render(source,destination,title=None,subtitle='',cards=None,template=None):
    source=Path(source);destination=Path(destination)
    if destination.suffix.lower()!='.html':raise ValueError('A entrega do relatório deve usar extensão .html')
    parsed_title,body,nav=render_blocks(source.read_text(encoding='utf-8-sig'))
    template=Path(template) if template else Path(__file__).resolve().parents[1]/'assets/modelo-relatorio.html'
    tiles=[]
    for c in cards or []:
        tone=' attention' if c.get('attention') else ''
        tiles.append(f'<div class="card{tone}"><span class="label">{escape(str(c["label"]))}</span><span class="value">{escape(str(c["value"]))}</span><span class="note">{escape(str(c.get("note","")))}</span></div>')
    replacements={'TITLE':escape(title or parsed_title),'SUBTITLE':escape(subtitle),'BODY':body,'NAV':''.join(f'<li><a href="#{a}">{inline(t)}</a></li>' for a,t in nav),'CARDS':'<section class="cards" aria-label="Indicadores principais">'+''.join(tiles)+'</section>' if tiles else '', 'GENERATED':'Versão HTML gerada em '+datetime.now(timezone.utc).strftime('%d/%m/%Y %H:%M UTC')}
    html=template.read_text(encoding='utf-8')
    for key,value in replacements.items():html=html.replace('{{'+key+'}}',value)
    if any('{{'+k+'}}' in html for k in replacements):raise ValueError('Template não preenchido')
    destination.parent.mkdir(parents=True,exist_ok=True);destination.write_text(html,encoding='utf-8');return destination

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('destination');p.add_argument('--title');p.add_argument('--subtitle',default='');p.add_argument('--cards',help='JSON opcional: lista com label, value, note e attention');a=p.parse_args()
    cards=json.loads(Path(a.cards).read_text(encoding='utf-8-sig')) if a.cards else None
    print(render(a.source,a.destination,a.title,a.subtitle,cards))
if __name__=='__main__':main()
