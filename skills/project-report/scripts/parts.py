"""報告書の部品。body.py から使う。1つの P(...) が1ページになる。"""
import glob,os,re
from PIL import Image
PAGES=[]; TOC=[]; CONF={}; _sec=['']; IMG=''
def setup(folder,conf):
    global IMG; IMG=os.path.join(folder,'img'); CONF.update(conf); PAGES.clear(); TOC.clear(); _sec[0]=''
def _src(n):
    f=[x for e in ('jpg','jpeg','png','webp') for x in [os.path.join(IMG,f'{n}.{e}')] if os.path.exists(x)]
    if not f: raise SystemExit(f'画像がない: img/{n}.*')
    return os.path.basename(f[0]),f[0]
def ratio(n): w,h=Image.open(_src(n)[1]).size; return round(w/h,4)
def _foot(n): return f'<div class="foot"><span>{CONF["version"]}　{CONF["date"]}</span><span>{n}</span></div>'
def _top(r): return f'<div class="top"><span>{CONF["title"]} {CONF["kind"]}</span><span>{r}</span></div>'
def COVER(img,pos='50% 50%'):
    """表紙。img は全面に敷く風景の画像。文字やボタンの入った画面は使わない"""
    rows=''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a,b in CONF.get('cover',[])+[['作成者',CONF['author']],['バージョン',f'{CONF["version"]}（{CONF["date"]}）']])
    PAGES.append(f'<section class="page cover"><img class="full" src="img/{_src(img)[0]}" style="object-position:{pos}"><div class="shade"></div><div class="in"><h1>{CONF["title"]}</h1><div class="ty">{CONF["kind"]}</div><div class="de">{CONF.get("subtitle","")}</div><table>{rows}</table></div></section>'); PAGES.append('@@TOC@@')
def DOOR(no,t,d,img,pos='50% 50%'):
    """章の扉。付録は no を空にする"""
    _sec[0]=f'{no}　{t}'.strip('　'); TOC.append((_sec[0],len(PAGES)+1,1)); PAGES.append(f'<section class="page door"><img class="full" src="img/{_src(img)[0]}" style="object-position:{pos}"><div class="shade"></div><div class="in"><div class="no">{no}</div><h1>{t}</h1><p>{d}</p></div></section>')
def P(t,lead,*body):
    """本文の1ページ。lead はそのページの結論を1〜2行で書く"""
    TOC.append((t,len(PAGES)+1,0)); PAGES.append(f'<section class="page">{_top(_sec[0])}<h1>{t}</h1><p class="lead">{lead}</p>{"".join(body)}{_foot(len(PAGES)+1)}</section>')
# ---- 画像。切らずに、縦横比のまま高さをそろえて並べる
LABELS={'初期案':0,'元の素材':0,'比較資料':0,'引用':0,'改善前':1,'制作途中':1,'制作工程':1,'テスト版':1,'最終版':2,'改善後':2,'初期案（採用）':2,'不採用':3,'初期案（不採用）':3,'未実装':3,'課題あり':3}
def label(l): return f'<span class="lb l{LABELS[l]}">{l}</span>' if l else ''
def _cap(l,c): return f'<div class="cp">{label(l)}'+(f'<span class="ct">{c}</span>' if len(re.sub("<[^>]+>","",c))<15 else c)+'</div>'
def ROW(items,maxh=0,gap=16,st=''):
    """items=[(画像, 段階, 説明), ...]。maxh を渡すと、その高さまでに抑えて中央に置く"""
    R=[ratio(x[0]) for x in items]; w=f'max-width:{round(sum(R)*maxh+gap*(len(items)-1))}px;' if maxh else ''
    return f'<div class="row" style="gap:{gap}px;{w}{st}">'+''.join(f'<figure style="flex:{r} 1 0"><img src="img/{_src(n)[0]}">{_cap(l,c)}</figure>' for (n,l,c),r in zip(items,R))+'</div>'
def GAP(px=12): return f'<div style="margin-top:{px}px"></div>'
def SOURCE(t): 
    """引用元。ROW のすぐ後に置く。例: SOURCE('出典：<a href="URL">題名</a>（制作者、公開日）')"""
    return f'<div class="cap" style="margin-top:4px">{t}</div>'
def ITEMS(items,cols,new=()):
    """全種類の一覧。items=[(画像, 名前), ...]。new に入れた画像には「追加」と付ける"""
    return f'<div class="its" style="grid-template-columns:repeat({cols},1fr)">'+''.join(f'<figure><img src="img/{_src(k)[0]}"><div>{"<b>追加</b> " if k in new else ""}{n}</div></figure>' for k,n in items)+'</div>'
def VIEWS(name,note,stage,main,others):
    """1つの物を多方向から見せる。main=(画像, 向き)、others はその4つ"""
    f=lambda x:f'<figure><img src="img/{_src(x[0])[0]}"><div class="cp">{label(stage)}{x[1]}</div></figure>'
    return f'<h2>{name}　<span style="font-weight:300;font-size:12.5px">{note}</span></h2><div class="gun">{f(main)}<div class="r">{"".join(map(f,others))}</div></div>'
# ---- 文字の部品
def H2(t): return f'<h2>{t}</h2>'
def TX(*p): return ''.join(f'<p>{x}</p>' for x in p)
def COLS(*c,k=None): 
    """横に並べる。k は c2 c3 c4 w57（5:7）w75（7:5）"""
    return f'<div class="{k or "c"+str(len(c))}" style="margin-top:16px">'+''.join(f'<div>{x}</div>' for x in c)+'</div>'
def T(head,rows,w=None,title='',num=()):
    """表。w は列の幅、num は右ぞろえにする列の番号"""
    w=w or ['']*len(head); th=''.join(f'<th{" class=n" if i in num else ""}{f" style=width:{w[i]}" if w[i] else ""}>{h}</th>' for i,h in enumerate(head)); tr=''.join('<tr>'+''.join(f'<td{" class=n" if i in num else ""}>{c}</td>' for i,c in enumerate(r))+'</tr>' for r in rows)
    return (f'<div class="tt">{title}</div>' if title else '')+f'<table><tr>{th}</tr>{tr}</table>'
def KEY(items):
    """要点の数字。items=[(値, 単位, 何の数か), ...]。6個まで"""
    return f'<div class="key" style="grid-template-columns:repeat({len(items)},1fr)">'+''.join(f'<div><b>{a}<small>{b}</small></b>{c}</div>' for a,b,c in items)+'</div>'
def TAG(t,k='a'): return f'<span class="st {k}">{t}</span>'      # a=達成 b=一部・未計測 c=未達成
def FLOW(st): return f'<div class="flow" style="grid-template-columns:repeat({len(st)},1fr)">'+''.join(f'<div><b><i>{i}</i>{t}</b><span>{d}</span></div>' for i,(t,d) in enumerate(st,1))+'</div>'
def CODE(t):
    import html; return f"<pre>{html.escape(t)}</pre>"
def BARS(rows,unit='',W=680,lab=150):
    """横の棒グラフ。rows=[(名前, 値), ...]"""
    m=max(v for _,v in rows) or 1; s=''
    for i,(k,v) in enumerate(rows): y=8+i*28; w=max(2,(W-lab-110)*v/m); s+=f'<text x="{lab-12}" y="{y+15}" text-anchor="end" font-size="13">{k}</text><rect x="{lab}" y="{y+2}" width="{w:.1f}" height="18" rx="4" fill="#a34a2c"/><text x="{lab+w+8:.1f}" y="{y+15}" font-size="13">{v}{unit}</text>'
    return f'<svg viewBox="0 0 {W} {16+len(rows)*28}" style="width:100%">{s}</svg>'
def GANTT(rows,ticks,hot=()):
    """担当ごとの期間。rows=[(名前, [(始まり, 終わり), ...]), ...]、ticks=[(位置, 表示), ...]。hot の名前は強調の色"""
    a,b=ticks[0][0],max(ticks[-1][0],max(e for _,r in rows for _,e in r)); x=lambda h:130+(h-a)*860/(b-a); H=36+len(rows)*25; s=''.join(f'<line x1="{x(h)}" x2="{x(h)}" y1="24" y2="{H}" stroke="#d3d9dc"/><text x="{x(h)}" y="16" font-size="11" text-anchor="middle">{t}</text>' for h,t in ticks)
    for i,(n,r) in enumerate(rows): y=36+i*25; s+=f'<text x="118" y="{y+11}" font-size="12" text-anchor="end">{n}</text>'+''.join(f'<rect x="{x(p):.1f}" y="{y}" width="{max(3,x(q)-x(p)):.1f}" height="14" rx="2" fill="{"#a34a2c" if n in hot else "#5a666c"}"/>' for p,q in r)
    return f'<svg viewBox="0 0 1010 {H+8}" style="width:100%">{s}</svg>'
