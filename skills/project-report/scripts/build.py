#!/usr/bin/env python3
"""python3 build.py <報告書のフォルダ> [画像の細かさ dpi]
body.py を PDF にし、はみ出し・説明の下の余白・画像の破損・残った【要確認】を調べ、pages/ に1ページずつの画像を作る。"""
import sys,os,json,html,re,shutil,subprocess as S,tempfile,pathlib
K=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(K)); import parts
D=pathlib.Path(sys.argv[1]).resolve(); C=json.load(open(D/'report.json')); parts.setup(str(D),C); g={k:v for k,v in vars(parts).items() if not k.startswith('_')}; g['__file__']=str(D/'body.py'); exec(compile((D/'body.py').read_text(),'body.py','exec'),g)
P=parts.PAGES; toc='<div class="toc">'+''.join(f'<a class="{"s" if s else ""}" href="#p{n}"><span>{t}</span><span>{n}</span></a>' for t,n,s in parts.TOC)+'</div>'
P=[f'<section class="page">{parts._top("目次")}<h1>目次</h1><p class="lead">{C.get("aim","")}</p>{toc}{parts._foot(i)}</section>' if x=='@@TOC@@' else x for i,x in enumerate(P,1)]; P=[x.replace('<section class="page',f'<section id="p{i}" class="page',1) for i,x in enumerate(P,1)]
css=(K/'style.css').read_text()+(D/'extra.css').read_text() if (D/'extra.css').exists() else (K/'style.css').read_text(); N=f'{C["title"]}_{C["kind"]}_{C["version"]}'.replace(' ','_').replace('/','_')
doc=f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>{C["title"]} {C["kind"]}</title><style>{css}</style></head><body>{"".join(P)}@@</body></html>'; h=D/(N+'.html'); h.write_text(doc.replace('@@</body>','</body>')); chk=D/'_check.html'
JS='''<script>onload=()=>{const r=[];document.querySelectorAll(".page:not(.cover):not(.door)").forEach(p=>{const b=p.getBoundingClientRect(),f=p.querySelector(".foot").getBoundingClientRect().top;let m=0;p.querySelectorAll(":scope>*:not(.top):not(.foot), :scope>* *").forEach(e=>{if(e.closest(".top,.foot,svg"))return;const q=e.getBoundingClientRect();if(q.height)m=Math.max(m,q.bottom);if(q.right>b.right-52)r.push(p.id+" 横にはみ出し "+e.textContent.slice(0,14))});if(f-m<8)r.push(p.id+" 下にはみ出し "+Math.round(f-m)+"px");else if(f-m>300)r.push("（参考）"+p.id+" 空きが多い "+Math.round(f-m)+"px")});
document.querySelectorAll(".row,.cap,.its,.gun").forEach(e=>{let n=e,x;while(!(x=n.nextElementSibling)){n=n.parentElement;if(!n||n.matches(".page,.c2,.c3,.c4,.w57,.w75"))break}if(!n)return;if(!x&&n.matches(".c2,.c3,.c4,.w57,.w75"))x=n.nextElementSibling;while(x&&!x.getBoundingClientRect().height)x=x.nextElementSibling;if(!x||x.matches(".row,figure,.foot,.its,.gun,.cap,.cp")||x.querySelector(":scope>.row:first-child"))return;const g=x.getBoundingClientRect().top-e.getBoundingClientRect().bottom;if(g>=0&&g<19)r.push(e.closest(".page").id+" 図の説明と本文が近い "+Math.round(g)+"px "+x.textContent.slice(0,12))});
document.querySelectorAll("img").forEach(i=>{if(!i.naturalWidth)r.push("画像を読めない "+i.src)});document.body.innerHTML="<pre id=R>"+r.join("\\n")+"</pre>"}</script>'''
chk.write_text(doc.replace('@@</body>',JS+'</body>'))
B=next((x for x in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',shutil.which('google-chrome') or '',shutil.which('chromium') or ''] if x and os.path.exists(x)),None) or sys.exit('Google Chrome が必要')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    o=['--headless=new','--disable-gpu',f'--user-data-dir={t}','--no-first-run','--virtual-time-budget=8000']; d=S.run([B,*o,'--dump-dom',chk.as_uri()],capture_output=True,text=True,timeout=90).stdout; m=re.search(r'<pre id="?R"?>(.*?)</pre>',d,re.S); r=[x for x in html.unescape(m.group(1)).split('\n') if x] if m else ['検査を実行できなかった']
    S.run([B,*o,'--no-pdf-header-footer',f'--print-to-pdf={D/(N+".pdf")}',h.as_uri()],check=True,stdout=S.DEVNULL,stderr=S.DEVNULL,timeout=90)
chk.unlink(); t=re.sub('<[^>]+>','\n',''.join(P)); W={'【要確認】':'未記入','本人':'本人と書いている','著者':'著者と書いている'}; r+=[f'{v}: {t.count(k)}か所' for k,v in W.items() if k in t]
J=sorted(x for x in (D/'img').rglob('*') if x.suffix.lower() in ('.jpg','.jpeg'))      # 末尾が壊れた JPEG（右下の角が欠けて見える）
if J and shutil.which('djpeg'): r+=[f'JPEG が壊れている（別の Python で保存し直す）: {x.relative_to(D)}' for x in J if S.run(['djpeg','-outfile',os.devnull,str(x)],capture_output=True).stderr]
elif J: r.append('（参考）djpeg が無いため、JPEG の破損は調べていない')
for p in P:      # 短く言い切った文が3つ続く所
    for q in re.findall(r'<p[^>]*>(.*?)</p>',p,re.S):
        s=[x for x in re.sub('<[^>]+>','',q).split('。') if x]
        if any(all(len(y)<17 for y in s[i:i+3]) for i in range(len(s)-2)): r.append('短い文が3つ続く: '+''.join(s)[:24])
O=D/'pages'; O.mkdir(exist_ok=True); [f.unlink() for f in O.glob('p-*.png')]
if shutil.which('pdftoppm'): S.run(['pdftoppm','-r',sys.argv[2] if len(sys.argv)>2 else '75','-png',str(D/(N+'.pdf')),str(O/'p')],check=True,stderr=S.DEVNULL)
print('\n'.join(r) or '検査: 問題なし'); print(len(P),'ページ →',D/(N+'.pdf')); sys.exit(1 if any(not x.startswith('（参考）') for x in r) else 0)
