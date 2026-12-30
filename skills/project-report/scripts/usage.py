#!/usr/bin/env python3
"""Claude Code の記録から、作業時間・トークン数・従量課金だった場合の費用を数える。
  usage.py <セッションの記録 .jsonl> [--prices prices.json] [--until 2026-01-31T12:00:00]（UTC）
prices.json: {"モデルの ID": {"input":4,"write5m":5,"write1h":8,"read":0.2,"output":20}}（100万トークンあたりドル）
単価は変わる。毎回、公式の料金ページで調べて書くこと。記録は ~/.claude/projects/ の中にある。"""
import argparse,json,glob,os,datetime as D,collections as C
a=argparse.ArgumentParser(); a.add_argument('log'); a.add_argument('--prices'); a.add_argument('--until',default='9999'); a=a.parse_args(); GAP=300      # 5分以上あいた所は作業時間に入れない
P=json.load(open(a.prices)) if a.prices else {}; seen={}; allt=[]; hours=0; T=lambda s:D.datetime.fromisoformat(s.replace('Z','+00:00')); run=lambda t:sum(x for x in ((q-p).total_seconds() for p,q in zip(t,t[1:])) if x<GAP)/3600
for f in [a.log]+glob.glob(a.log[:-6]+'/**/*.jsonl',recursive=True):
    t=[]
    for l in open(f,errors='ignore'):
        try: d=json.loads(l)
        except ValueError: continue
        s=d.get('timestamp'); m=d.get('message')
        if not s or s>a.until or d.get('type') not in('user','assistant'): continue
        t.append(T(s)); u=isinstance(m,dict) and m.get('usage')
        if u and (m['id'] not in seen or u.get('output_tokens',0)>=seen[m['id']][1].get('output_tokens',0)): seen[m['id']]=(m.get('model'),u)      # 同じ応答は1回だけ数える
    t.sort(); hours+=run(t); allt+=t
allt.sort(); R=C.defaultdict(C.Counter)
for m,u in seen.values():
    w=u.get('cache_creation_input_tokens') or 0; h=(u.get('cache_creation') or {}).get('ephemeral_1h_input_tokens') or 0
    for k,n in (('input',u.get('input_tokens')),('write5m',w-h),('write1h',h),('read',u.get('cache_read_input_tokens')),('output',u.get('output_tokens'))): R[m][k]+=n or 0
print(f'作業時間: 延べ {hours:.1f} 時間、重複を除くと {run(allt):.1f} 時間（5分以上あいた所は除く推計）'); total=0
for m,c in R.items():
    if not sum(c.values()): continue
    print(m,{k:f'{v:,}' for k,v in c.items()})
    if m in P: x={k:c[k]*P[m][k]/1e6 for k in P[m]}; total+=sum(x.values()); print('  費用',{k:f'${v:,.2f}' for k,v in x.items()},f'合計 ${sum(x.values()):,.2f}')
    elif P: print('  単価が無いので計算していない')
print(f'トークンの合計 {sum(sum(c.values()) for c in R.values()):,}'+(f'、費用の合計 ${total:,.2f}' if P else ''))
