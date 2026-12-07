"""Extract the visible <main> copy, title and meta description of prototype pages into one Markdown copy deck.
Usage: extract_copy.py <client prototype folder> <slug> [<slug> ...]  e.g. about services conditions/neck-pain
"""
import sys,re
from html.parser import HTMLParser
from pathlib import Path
class P(HTMLParser):
    def __init__(s): super().__init__(); s.out=[]; s.cur=''; s.skip=0; s.inmain=False; s.tag=None
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='main': s.inmain=True
        if t in('svg','script','iframe'): s.skip+=1
        if t in('h1','h2','h3','p','li','summary','td','th','strong') : s.flush(); s.tag=t
        if t=='a' and s.inmain and a.get('href'): s.cur+=''; s.href=a['href']
        if t=='img' and s.inmain and a.get('alt'): s.out.append(f'[image: {a["alt"]}]')
    def handle_endtag(s,t):
        if t in('svg','script','iframe'): s.skip-=1
        if t in('h1','h2','h3','p','li','summary','td','th'): s.flush()
        if t=='main': s.flush(); s.inmain=False
    def handle_data(s,d):
        if s.inmain and not s.skip: s.cur+=d
    def flush(s):
        t=re.sub(r'\s+',' ',s.cur).strip()
        if t:
            pre={'h1':'# ','h2':'## ','h3':'### ','li':'- ','summary':'**Q:** ','td':'  ','th':'- '}.get(s.tag,'')
            s.out.append(pre+t)
        s.cur=''; s.tag=None
root=Path(sys.argv[1]); slugs=sys.argv[2:]
doc=['# Draft page copy','','Generated from the prototype HTML. Status: draft, not client-approved.','']
for slug in slugs:
    name=slug
    h=(root/slug/'index.html').read_text()
    title=re.search(r'<title>(.*?)</title>',h).group(1); desc=re.search(r'name="description" content="(.*?)"',h).group(1)
    p=P(); p.feed(h)
    doc+=['---','',f'## PAGE: {name}  (`/{slug}/`)','',f'- Title tag: {title}',f'- Meta description: {desc}','']+['#'+l if l.startswith('#') else l for l in p.out]+['']
print('\n'.join(doc))
