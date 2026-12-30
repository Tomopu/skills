#!/usr/bin/env python3
"""python3 new_report.py <作るフォルダ> --title 作品名 --author 名前 --date 2026年1月31日 [--status 開発完了]
報告書のフォルダを作る。body.py（本文）、report.json（表紙と版）、img/（画像）。【要確認】の所を、事実で埋めていく。"""
import argparse,json,pathlib
a=argparse.ArgumentParser(); a.add_argument('folder'); [a.add_argument('--'+x,required=x!='status',default='開発完了' if x=='status' else None) for x in ('title','author','date','status')]; a=a.parse_args(); D=pathlib.Path(a.folder); (D/'img').mkdir(parents=True,exist_ok=True)
if (D/'body.py').exists(): raise SystemExit('すでに body.py がある')
json.dump(dict(title=a.title,kind='開発完了報告書',version='第1.0版',date=a.date,author=a.author,subtitle='【要確認】何を作り、何を振り返る報告書か',aim=f'本書は、{a.title}{" " if a.title[-1].isascii() else ""}の開発を終えるにあたり、得られた成果と課題を整理し、今後の開発に活かすことを目的としてまとめたものである。',cover=[['開発期間','【要確認】'],['開発状況',a.status]]),open(D/'report.json','w'),ensure_ascii=False,indent=1)
(D/'body.py').write_text((pathlib.Path(__file__).resolve().parent/'body_template.py').read_text().replace('{{TITLE}}',a.title)); print('作成:',D,'\n次: img/ に画像を入れて body.py を書き、build.py を動かす')
