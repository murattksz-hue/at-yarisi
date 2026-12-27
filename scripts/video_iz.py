"""Anonim kısa izler. Görüntü koordinatları 864x374, zaman video saniyesi."""
import cv2 as cv
import numpy as np
import os
from itertools import combinations
from collections import defaultdict
from functools import lru_cache
cv.setNumThreads(2)

@lru_cache(None)
def model():
    net=cv.dnn.readNetFromONNX(os.environ.get('AT_MODEL','yolox_nano.onnx'))
    grid=[];scale=[]
    for s in (8,16,32):
        n=416//s
        grid.extend((x,y) for y in range(n) for x in range(n))
        scale.extend([s]*(n*n))
    return net,np.array(grid),np.array(scale)[:,None]

def detect(img):
    net,grid,scale=model()
    z=np.full((416,416,3),114,np.uint8)
    z[:180]=cv.resize(img,(416,180))[:,:,::-1]
    net.setInput(cv.dnn.blobFromImage(z))
    a=net.forward()[0]
    prob=a[:,4]*a[:,22]
    ok=(prob>.28)&(a[:,5:].argmax(1)==17)
    xy=(a[ok,:2]+grid[ok])*scale[ok]*864/416
    wh=np.exp(a[ok,2:4])*scale[ok]*864/416
    b=np.column_stack([xy-wh/2,wh]).astype(int)
    result=[]
    for i in np.ravel(cv.dnn.NMSBoxes(b.tolist(),prob[ok].tolist(),.28,.48)):
        x,y,w,h=map(int,b[i]);r=min(864,x+w);d=min(374,y+h)
        if r-max(x,0)>=15 and d-max(y,0)>=15:
            result.append([max(0,x),max(0,y),r,d,round(float(prob[ok][i]),3)])
    return result

def overlap(a,b):
    x,y,r,d=a[:4];u,v,s,t=b[:4]
    area=max(0,min(r,s)-max(x,u))*max(0,min(d,t)-max(y,v))
    return area/((r-x)*(d-y)+(s-u)*(t-v)-area)

def camera(prev,img,boxes):
    mask=np.full_like(prev,255)
    for x,y,r,d,*_ in boxes:mask[y:d,x:r]=0
    p=cv.goodFeaturesToTrack(prev,120,.012,12,mask=mask)
    if p is None or len(p)<12:return
    q,ok,err=cv.calcOpticalFlowPyrLK(prev,img,p,None,winSize=(19,19),maxLevel=3)
    keep=(ok.ravel()>0)&(err.ravel()<24)
    if keep.sum()<12:return
    m,k=cv.estimateAffinePartial2D(p[keep],q[keep],ransacReprojThreshold=3)
    if m is None or k.sum()<12 or k.mean()<.55 or not .90<np.linalg.norm(m[0,:2])<1.1:return
    return m

def rail(img):
    # Long bright line segments are candidates only.
    lines=cv.HoughLinesP(cv.inRange(img,192,255),1,np.pi/180,80,minLineLength=145,maxLineGap=12)
    if lines is None:return
    valid=[list(map(int,l)) for l in lines[:,0] if abs(l[2]-l[0])>140 and min(l[1],l[3])>30]
    if valid:return max(valid,key=lambda l:abs(l[2]-l[0]))

def rhythm(seq):
    if len(seq)<36:return
    z=np.asarray(seq);z=z-np.polyval(np.polyfit(np.arange(len(z)),z,1),np.arange(len(z)))
    if z.std()<.025:return
    power=abs(np.fft.rfft(z*np.hanning(len(z))))**2
    hz=np.fft.rfftfreq(len(z),1/12)
    i=power.argmax()
    if 1.4<=hz[i]<=3.5 and power[i]>.32*power.sum():
        return round(float(hz[i]),2)

class Tracker:
    def __init__(self):
        self.ids=0;self.active={};self.last=None;self.logs=defaultdict(list)
        self.colors=defaultdict(list);self.legs=defaultdict(list)
        self.boxes={};self.events=[];self.lines=[];self.good=0;self.total=0;self.motion=[]
    def step(self,i,img):
        gray=cv.cvtColor(img,cv.COLOR_RGB2GRAY)
        t=round(i/12,3);self.total+=1
        m=camera(self.last,gray,self.active.values()) if i else None
        if m is None:self.active={}
        else:
            self.good+=1
            if i%6==0:self.motion.append([t,*np.round(m.flatten(),4).tolist()])
        if i%3==0:
            det=detect(img)
            if i%12==6:self.boxes[i//12]=det
            if i%6==0:
                line=rail(gray)
                if line:self.lines.append([t,*line])
            pairs=sorted(((overlap(a,b),j,k) for j,a in self.active.items() for k,b in enumerate(det)),reverse=True)
            current={};used=set()
            for score,j,k in pairs:
                if score<.32 or j in current or k in used:continue
                if any((u==j or v==k) and (u,v)!=(j,k) and s>score-.1 for s,u,v in pairs):continue
                current[j]=det[k];used.add(k)
            for k,b in enumerate(det):
                if k not in used:
                    self.ids+=1;current[self.ids]=b
            self.active=current
            for (j,a),(k,b) in combinations(current.items(),2):
                o=overlap(a,b)
                if o>.12:self.events.append([t,j,k,round(o,3)])
        elif self.active:
            # Track local texture between detector frames, retire uncertain matches.
            nxt={}
            for j,(x,y,r,d,p) in self.active.items():
                patch=self.last[y:d,x:r];u=max(0,x-32);v=max(0,y-24)
                z=cv.matchTemplate(gray[v:d+24,u:r+32],patch,cv.TM_CCOEFF_NORMED)
                _,s,_,(a,b)=cv.minMaxLoc(z)
                if s>.48:nxt[j]=[u+a,v+b,u+a+r-x,v+b+d-y,p]
            self.active=nxt
        for j,(x,y,r,d,p) in self.active.items():
            roi=gray[y+(d-y)//2:d,x:r]
            energy=np.abs(cv.Sobel(roi,cv.CV_32F,1,0)).mean(1)
            centroid=float(np.average(np.arange(len(energy)),weights=energy+1))/len(energy)
            if d-y>=42 and r-x>=48 and p>=.45 and not any(k!=j and overlap(self.active[j],b)>.06 for k,b in self.active.items()):
                lower=roi[len(roi)//2:]
                edges=np.abs(cv.Sobel(lower,cv.CV_32F,1,0)).mean(0)
                self.legs[j].append((t,float(np.average(np.arange(len(edges)),weights=edges+1))/len(edges)))
                if i%3==0:
                    from video_gorsel import color
                    patch=img[y:y+(d-y)//3,x+(r-x)//4:r-(r-x)//4,::-1]
                    hist=color(patch)
                    if hist is not None:self.colors[j].append(hist)
            delta=None
            if self.logs[j] and m is not None:
                _,a,b,c,e,*_=self.logs[j][-1]
                delta=np.round(np.array([(x+r)/2,d])-m@[(a+c)/2,e,1],2).tolist()
            self.logs[j].append([t,x,y,r,d,p,centroid,delta])
        self.last=gray
    def finish(self):
        tracks={};rh=[];events=[]
        for j,log in self.logs.items():
            if len(log)<7:continue
            tracks[j]=[[*r[:6],r[-1]] for r in log if round(r[0]*12)%3==0]
            for k in range(0,len(log)-35,18):
                window=log[k:k+36]
                f=rhythm([r[6] for r in window])
                if f and min(r[4]-r[2] for r in window)>=36 and not any(j in e[1:3] and window[0][0]<=e[0]<=window[-1][0] for e in self.events):
                    rh.append([j,window[0][0],f,[round(r[6],7) for r in window]])
        for t,j,k,o in self.events:
            if j in tracks and k in tracks:events.append([t,j,k,o])
        return dict(**geometry(tracks,self.lines,events),kare=self.total,kamera_eslesme=self.good,kamera=self.motion,izler=tracks,
                    cizgi_adaylari=self.lines,ortusme=events,ritim_aday_hz=rh,
                    uyari='Anonim izler. Çizgi, örtüşme ve doku ritmi kulvar, temas veya adım doğrulamaz.')

def geometry(tracks,lines,events):
    """Project hoof-area proxy onto a nearby line in the same frame only."""
    lookup={t:(x,y,r,d) for t,x,y,r,d in lines}
    positions=[];runs=[];last={}
    for j,log in tracks.items():
        for t,x,y,r,d,*_ in log:
            if t not in lookup:continue
            a,b,c,e=lookup[t];u=(x+r)/2
            if not min(a,c)<=u<=max(a,c):continue
            dist=(d-b-(e-b)*(u-a)/(c-a))/np.hypot(1,(e-b)/(c-a))
            positions.append([t,j,round(float(dist),1)])
    for t,j,k,o in events:
        pair=tuple(sorted((j,k)))
        old=last.get(pair)
        if old and t-old[1]==.25:
            old[1]=t;old[-1]=max(o,old[-1])
        else:
            last[pair]=[t,t,*pair,o];runs.append(last[pair])
    return dict(cizgiye_gore_piksel=positions,surekli_ortusme=[s for s in runs if s[1]>s[0]])
