"""Render ADD social slides from a JSON spec.
Usage: python3 tools/make_slides.py spec.json OUTDIR
spec = {"prefix": "why-malta", "slides": [
  {"kind": "cover", "title": "...", "body": "..."},
  {"kind": "point", "kicker": "01", "title": "...", "body": "..."},
  {"kind": "cta", "title": "...", "body": "..."},          # ends with addcorporate.com in yellow
  {"kind": "single", "kicker": "...", "title": "...", "body": "..."}  # standalone post, no counter/swipe
]}
All slides are 1080x1350 (Instagram 4:5). Text must fit: keep titles <= ~40 chars, bodies <= ~200 chars.
"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W,H=1080,1350; BG=(43,43,43); Y=(255,199,29); WH=(255,255,255); GR=(190,190,190); MUT=(120,120,120)
FD=os.path.join(ROOT,'brand','fonts')
def f(w,s): return ImageFont.truetype(os.path.join(FD,{'b':'Inter-Bold.otf','s':'Inter-SemiBold.otf','r':'Inter-Regular.otf','m':'Inter-Medium.otf'}[w]),s)
lg=Image.open(os.path.join(ROOT,'brand','logo.png')).convert('RGBA'); lg=lg.crop(lg.getbbox()); small=lg.resize((56,56),Image.LANCZOS)
def wrap(d,text,font,maxw):
    out=[]
    for para in text.split('\n'):
        line=''
        for w in para.split(' '):
            t=(line+' '+w).strip()
            if d.textlength(t,font=font)<=maxw: line=t
            else: out.append(line); line=w
        out.append(line)
    return out
def render(s,n,total,path):
    kind=s.get('kind','point'); cover=kind=='cover'; cta=kind=='cta'; single=kind=='single'
    im=Image.new('RGBA',(W,H),BG); d=ImageDraw.Draw(im); x=96; mw=W-2*x
    im.alpha_composite(small,(x,96)); d.text((x+76,104),"ADD",font=f('s',38),fill=WH)
    if total>1: d.text((W-x,110),f"{n}/{total}",font=f('m',30),fill=MUT,anchor='ra')
    y=420 if cover else 380
    if s.get('kicker'): d.text((x,y),s['kicker'].upper(),font=f('s',30),fill=Y); y+=70
    tf=f('b',124 if cover else 92)
    for l in wrap(d,s['title'],tf,mw): d.text((x,y),l,font=tf,fill=WH); y+=int(tf.size*1.15)
    y+=40; d.rectangle((x,y,x+90,y+8),fill=Y); y+=60
    bf=f('r',50)
    for l in wrap(d,s.get('body',''),bf,mw): d.text((x,y),l,font=bf,fill=WH if cta else GR); y+=72
    if cta or single:
        d.text((x,y+4 if cta else H-150),"addcorporate.com",font=f('s',56 if cta else 40),fill=Y); y+=80
    else:
        d.text((x,H-140),"Swipe  →",font=f('s',34),fill=Y)
    if y>H-170 and not single: raise SystemExit(f"Text overflows on slide {n}: shorten it")
    im.convert('RGB').save(path,quality=95)
if __name__=='__main__':
    spec=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
    sl=spec['slides']
    for i,s in enumerate(sl,1):
        p=os.path.join(out,f"{spec['prefix']}-{i}.jpg"); render(s,i,len(sl),p); print(p)
