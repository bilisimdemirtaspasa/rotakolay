import json,re,subprocess,glob,os
import numpy as np
from PIL import Image
from scipy import ndimage
from collections import Counter
S=50/72; Y0,Y1=40,800; CELL=4
LEV={'BODRUM':(-1,'Bodrum kat'),'ZEMIN':(0,'Zemin kat'),'1KAT':(1,'1. kat'),'2KAT':(2,'2. kat'),'3KAT':(3,'3. kat')}
# uydu görüntüsünden ölçülen bina boyutları (uzun kenar, kısa kenar) metre; ölçek 0,21 m/piksel (araba ve basketbol sahasından)
DIM={'A':(64.5,38),'B':(65,19.5),'C':(45,22.5),'D':(64.5,29)}
# manual: seed, stairs (orig px), entrances
CFG={
 'A_BLOK_BODRUM':dict(seed=(400,293),st={'TL':(600,260),'TR':(787,260),'L':(400,460),'R':(973,460)}),
 'A_BLOK_ZEMIN':dict(seed=(400,293),st={'TL':(597,285),'TR':(787,285),'L':(400,473),'R':(960,470)},ent={'a_giris':((693,625),(0,-1))}),
 'A_BLOK_1KAT':dict(seed=(250,220),st={'TL':(585,200),'TR':(800,200),'L':(380,425),'R':(1010,425)}),
 'A_BLOK_2KAT':dict(seed=(400,227),st={'TL':(573,213),'TR':(800,213),'L':(320,440),'R':(1027,440)}),
 'A_BLOK_3KAT':dict(seed=(400,227),st={'TL':(573,213),'TR':(800,213),'L':(320,440),'R':(1027,440)}),
 'B_BLOK_BODRUM':dict(seed=(667,433),st={'L':(133,433),'R':(1253,433)}),
 'B_BLOK_ZEMIN':dict(seed=(667,433),st={'L':(133,433),'R':(1253,433)},ent={'b_giris':((693,780),(0,-1))}),
 'B_BLOK_1KAT':dict(seed=(667,433),st={'L':(133,433),'R':(1240,433)}),
 'C_BLOK_BODRUM':dict(seed=(800,367),st={'A':(473,427),'B':(1144,427)},ent={'y_giris':((653,320),(0,1))}),
 'C_BLOK_ZEMIN':dict(clip=(175,600),seed=(800,367),st={'A':(447,440),'B':(1147,440)},ent={'c_giris':((640,533),(0,-1))}),
 'C_BLOK_1KAT':dict(seed=(800,367),st={'A':(440,440),'B':(1153,440)}),
 'C_BLOK_2KAT':dict(seed=(800,367),st={'A':(447,440),'B':(1153,433)}),
 'D_BLOK_BODRUM':dict(seed=(667,427),st={'L':(53,427),'R':(1320,427)}),
 'D_BLOK_ZEMIN':dict(seed=(667,427),st={'L':(53,427),'R':(1320,427)},ent={'d_giris':((687,767),(0,-1))}),
 'D_BLOK_1KAT':dict(seed=(667,427),st={'L':(53,427),'R':(1320,427)}),
}
EL={'A_BLOK_BODRUM': {'EL': (467, 293), 'ER': (913, 293)}, 'A_BLOK_ZEMIN': {'EL': (473, 293), 'ER': (907, 293)}, 'A_BLOK_1KAT': {'EL': (443, 225), 'ER': (937, 225)}, 'A_BLOK_2KAT': {'EL': (433, 227), 'ER': (927, 227)}, 'A_BLOK_3KAT': {'EL': (429, 227), 'ER': (929, 227)}, 'B_BLOK_BODRUM': {'EL': (633, 427), 'ER': (753, 427)}, 'B_BLOK_ZEMIN': {'EL': (633, 427), 'ER': (753, 427)}, 'B_BLOK_1KAT': {'EL': (633, 427), 'ER': (753, 427)}, 'C_BLOK_BODRUM': {'E': (320, 367)}, 'C_BLOK_ZEMIN': {'E': (320, 367)}, 'C_BLOK_1KAT': {'E': (320, 367)}, 'C_BLOK_2KAT': {'E': (320, 367)}, 'D_BLOK_BODRUM': {'EL': (607, 427), 'ER': (760, 427)}, 'D_BLOK_ZEMIN': {'EL': (607, 427), 'ER': (760, 427)}, 'D_BLOK_1KAT': {'EL': (607, 427), 'ER': (760, 427)}}
TYPE={'DERSLİK':'Derslik','ATÖLYE':'Atölye','ÖĞRETMEN ODASI':'Öğretmen odası','DEPO':'Depo','SİSTEM ODASI':'Sistem odası','TUVALET':'Tuvalet','ASANSÖR':'Asansör','MESCİD':'Mescit','DİĞER BİRİM':'Diğer birim','DİĞER ODALAR':'Diğer birim','KONFERANS SALONU':'Konferans salonu','YEMEKHANE':'Yemekhane','MUTFAK':'Mutfak','ISI TEHSİN MERKEZİ':'Isı merkezi'}
def rle(bits):
    out=[];cur=0;n=0
    for b in bits:
        if b==cur:n+=1
        else: out.append(n);cur=b;n=1
    out.append(n);return out
data={}
for f in sorted(glob.glob('/mnt/user-data/uploads/*BLOK*.pdf')):
    key=os.path.basename(f).split('-',1)[1][:-4]; blk=key[0]; lv,lname=LEV[key.split('_')[2]]
    cfg=CFG[key]
    img=Image.open(f'/tmp/plans/{key}.png').convert('RGB'); a=np.asarray(img).astype(int)
    dark=a.max(axis=2)<90
    gray=(abs(a[...,0]-218)<8)&(abs(a[...,1]-217)<8)&(abs(a[...,2]-216)<8)
    w=~dark&~gray; w[:62]=False; w[790:]=False
    if 'clip' in cfg: w[:cfg['clip'][0]]=False; w[cfg['clip'][1]:]=False
    lab,_=ndimage.label(w); sx,sy=cfg['seed']
    sub=lab[sy-6:sy+7,sx-6:sx+7]; cid=Counter(sub[sub>0].ravel()).most_common(1)[0][0]
    cor=lab==cid
    print(key,'corridor px',cor.sum())
    # rooms
    x=subprocess.run(['pdftotext','-bbox',f,'-'],capture_output=True,text=True).stdout
    words=[(float(p)*S,float(q)*S,float(r)*S,float(s)*S,t) for p,q,r,s,t in re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<',x)]
    leg=[w_ for w_ in words if w_[0]>900 and w_[1]>830]
    lines=[]
    for w_ in sorted(leg,key=lambda z:(round(z[1]/6),z[0])):
        if lines and abs(lines[-1][-1][1]-w_[1])<8 and w_[0]-lines[-1][-1][2]<20: lines[-1].append(w_)
        else: lines.append([w_])
    legend=[]
    for ws in lines:
        name=' '.join(z[4] for z in ws); x0=ws[0][0]; ym=int((ws[0][1]+ws[0][3])/2)
        col=Counter(tuple(a[ym+dy,int(x0)-xx]) for xx in range(12,32) for dy in (-3,0,3)).most_common(1)[0][0]
        legend.append((TYPE.get(name,name.title()),np.array(col)))
    grayl,ng=ndimage.label(gray)
    gsz=ndimage.sum(gray,grayl,range(ng+1))
    rooms=[]
    for w_ in words:
        if not re.match(r'^[A-D]B?-\d+$',w_[4]) or w_[1]>790: continue
        cx=(w_[0]+w_[2])/2; cy=(w_[1]+w_[3])/2
        # room region: gray component near label
        best=None
        s=grayl[int(cy)-22:int(cy)+22,int(cx)-30:int(cx)+30]
        ids=np.unique(s[s>0])
        if len(ids): best=max(ids,key=lambda i:gsz[i])
        t=''
        if best:
            ys,xs=np.nonzero(grayl==best)
            y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
            reg=a[y0:y1+1,x0:x1+1].reshape(-1,3)
            cnt=Counter()
            for n,c in legend:
                cnt[n]=int((np.abs(reg-c).sum(axis=1)<24).sum())
            n,v=cnt.most_common(1)[0]
            if v>15: t=n
            rx,ry=(x0+x1)/2,(y0+y1)/2
        else: rx,ry=cx,cy
        rooms.append([w_[4],t,round(cx),round(cy)])
    # dedupe codes (C-03 twice)
    seen=Counter()
    for r in rooms:
        seen[r[0]]+=1
        if seen[r[0]]>1: r[0]=r[0]+' ('+str(seen[r[0]])+')'
    if key=='C_BLOK_BODRUM':
        for r in rooms:
            if r[0]=='C-03 (2)': r[0]='Yemekhane'; r[1]=''
    # grid
    H=(Y1-Y0)//CELL; W=1378//CELL
    c=cor[Y0:Y0+H*CELL,:W*CELL].reshape(H,CELL,W,CELL).mean(axis=(1,3))>=0.4
    gl,gn=ndimage.label(c,structure=np.ones((3,3)))
    gs=ndimage.sum(c,gl,range(1,gn+1)); print('   grid comps',sorted(gs.astype(int))[-4:])
    c=gl==(int(np.argmax(gs))+1)
    bm=(gray|cor); bm[:62]=False; bm[790:]=False
    ys_,xs_=np.nonzero(bm); bw=xs_.max()-xs_.min(); bh=ys_.max()-ys_.min()
    sxm,sym=DIM[blk][0]/bw,DIM[blk][1]/bh
    data[key]={'b':blk,'lv':lv,'name':f'{blk} Blok · {lname}'+(' (Yemekhane)' if key=='C_BLOK_BODRUM' else ''),'img':f'plans/{key}.png','sx':round(sxm,4),'sy':round(sym,4),
      'W':W,'H':H,'rle':rle(c.ravel().astype(int).tolist()),
      'st':{k:[v[0],v[1]-Y0] for k,v in list(cfg['st'].items())+list(EL[key].items())},
      'ent':{k:[v[0][0],v[0][1]-Y0,v[1][0],v[1][1]] for k,v in cfg.get('ent',{}).items()},
      'rooms':[[r[0],r[1],r[2],r[3]-Y0] for r in rooms]}
    print('  ',len(rooms),Counter(r[1] for r in rooms),'sx',data[key]['sx'],'sy',data[key]['sy'],'walk cells',int(c.sum()))
    # check stairs/entrances on walkable
    for k,v in list(cfg['st'].items())+list(EL[key].items())+[(k,v[0]) for k,v in cfg.get('ent',{}).items()]:
        gx,gy=v[0]//CELL,(v[1]-Y0)//CELL
        ys,xs_=np.nonzero(c); d=np.hypot(xs_-gx,ys-gy).min()*CELL
        if d>30: print('   !! far from corridor',k,round(d))
    im=img.crop((0,Y0,1378,Y1)).quantize(colors=48,method=Image.Quantize.MEDIANCUT)
    im.save(f'/tmp/rkb/out/plans/{key}.png',optimize=True)
json.dump(data,open('/tmp/rkb/out/plans.json','w'),ensure_ascii=False,separators=(',',':'))
print(os.path.getsize('/tmp/rkb/out/plans.json'))
