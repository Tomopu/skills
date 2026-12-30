#!/usr/bin/env python3
"""python3 publish_check.py <公開するフォルダ> [--terms 語の一覧.txt]
公開する前に、鍵、メール、電話、手元の場所、撮影情報、配布できない種類のファイル、大きすぎるファイルを調べる。
--terms には、勤務先や取引先など、出してはいけない語を1行に1つ書く（このファイルは公開しない）。"""
import os,re,subprocess as S,sys,shutil
D=sys.argv[1]; TERMS=[x.strip() for x in open(sys.argv[sys.argv.index('--terms')+1]) if x.strip()] if '--terms' in sys.argv else []
PAT={'鍵':r'sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|gh[pousr]_\w{20,}|github_pat_\w{20,}|xox[abp]-\S+|AIza[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY','鍵らしい代入':r'(?i)(?:api[_-]?key|secret|token|password)\s*[:=]\s*["\'][^"\'\s]{12,}["\']','メール':r'[\w.+-]+@(?!users\.noreply|noreply|example)[\w-]+\.(?:com|jp|net|org|io|dev)\b','電話':r'(?<![\d.-])0\d{1,4}-\d{2,4}-\d{4}(?![\d-])','手元の場所':r'/(?:Users|home)/(?!you\b|user\b)[\w.-]+|/private/tmp/\S+','端末の番号':r'\b0000[0-9A-F]{4}-[0-9A-F]{16}\b','ID らしい値':r'(?i)(?:flow|voice|account|team)_?id["\']?\s*[:=]\s*["\'][\w-]{12,}'}
if TERMS: PAT['出してはいけない語']='|'.join(map(re.escape,TERMS))
ASSET=('wav','mp3','ogg','m4a','flac','fbx','blend','glb','gltf','unity','prefab','ttf','otf','p12','mobileprovision','env','pem'); n=0
def hit(k,f,x):
    global n; n+=1; print(f'[{k}] {f}: {x[:120]}')
for d,ds,fs in os.walk(D):
    ds[:]=[x for x in ds if x!='.git']
    for q in fs:
        f=os.path.join(d,q); e=q.rsplit('.',1)[-1].lower(); mb=os.path.getsize(f)/1e6
        if e in ASSET: hit('配布してよいか確かめる種類',f,'')
        if mb>95: hit('GitHub に置けない大きさ',f,f'{mb:.0f}MB')
        elif mb>10 and e!='mp4': hit('GitHub の画面で開けない大きさ',f,f'{mb:.0f}MB。PDF や画像は 10MB 未満にする')
        if e=='pdf' and shutil.which('pdftotext'): t=S.run(['pdftotext',f,'-'],capture_output=True,text=True).stdout
        else:
            b=open(f,'rb').read(); t=b.decode('utf-8','ignore') if b'\0' not in b[:4000] else '\n'.join(re.findall(r'[\x20-\x7e]{8,}',b.decode('latin1')))
            if e in('jpg','jpeg','png') and b'Exif\0' in b[:20000]: hit('撮影情報',f,'Exif が入っている')
        for k,p in PAT.items():
            for m in list(re.finditer(p,t))[:5]: hit(k,f,t[max(0,m.start()-20):m.end()+30].replace('\n',' '))
print('見つかった数:',n); sys.exit(1 if n else 0)
