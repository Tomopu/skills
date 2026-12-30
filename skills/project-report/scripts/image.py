#!/usr/bin/env python3
"""画像の下ごしらえ。主役を中央に置き、報告書の大きさにする。
  image.py center 元 出力 --at 0.46 0.5 --width 0.6 --ratio 1.5   主役の中心（割合）と切る幅を決めて、中央に置く
  image.py object 元 出力 [--size 1200 900] [--pad 60]            背景が透明な画像の余白を除き、同じ背景の中央に置く
  image.py fit 元 出力 [--max 1500]                              切らずに縮める"""
import argparse
from PIL import Image
a=argparse.ArgumentParser(); a.add_argument('mode',choices=['center','object','fit']); a.add_argument('src'); a.add_argument('out'); a.add_argument('--at',nargs=2,type=float,default=[.5,.5]); a.add_argument('--width',type=float,default=1); a.add_argument('--ratio',type=float,default=1.5); a.add_argument('--size',nargs=2,type=int,default=[1200,900]); a.add_argument('--pad',type=int,default=60); a.add_argument('--max',type=int,default=1500); a=a.parse_args()
i=Image.open(a.src); W,H=i.size; L=Image.LANCZOS
if a.mode=='center':
    w=a.width*W; h=w/a.ratio; x=a.at[0]*W-w/2; y=a.at[1]*H-h/2
    if x<-1 or y<-1 or x+w>W+1 or y+h>H+1: raise SystemExit(f'主役を中央に置くと画像の外に出る。--width を {min(a.at[0],1-a.at[0])*2:.2f} 以下にするか、撮り直す（左上 {x:.0f},{y:.0f}、大きさ {w:.0f}×{h:.0f}、元 {W}×{H}）')
    i=i.convert('RGB').crop((round(x),round(y),round(x+w),round(y+h)))
elif a.mode=='object':
    i=i.convert('RGBA'); b=i.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox(); i=i.crop(b); w,h=a.size; k=min((w-2*a.pad)/i.width,(h-2*a.pad)/i.height); i=i.resize((round(i.width*k),round(i.height*k)),L); c=Image.new('RGBA',(w,h),(226,230,231,255)); c.alpha_composite(i,((w-i.width)//2,(h-i.height)//2)); i=c.convert('RGB')
i=i.convert('RGB'); i.thumbnail((a.max,a.max*3),L); i.save(a.out,quality=88); print(a.out,i.size)
