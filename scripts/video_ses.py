"""Spiker anonslarını görüntü ölçümlerinden ayrı tutar."""
import json, re, subprocess, time, os, urllib.request
from pathlib import Path
from functools import lru_cache
from difflib import SequenceMatcher

def norm(text):
    return ' '.join(re.findall('[a-z0-9]+',text.translate(str.maketrans('İıŞşÜüĞğÖöÇç','IiSsUuGgOoCc')).lower()))

nums='sifir bir iki uc dort bes alti yedi sekiz dokuz on'.split()
numbers={name:i for i,name in enumerate(nums)}
for tens,n in [('on',10),('yirmi',20)]:
    numbers[tens]=n
    numbers.update({tens+' '+nums[i]:n+i for i in range(1,10)})
rules=[
 ('gec_cikis',r'gerisinde basla|gerisina basla|gerisine basla|gec (?:cikti|basla)|geride (?:kaldi|kalan)'),
 ('liderligi_aldi',r'liderligi (?:ele gecirdi|aldi|aliyor)'),
 ('lider',r'liderligini (?:koru|surdur)|lider durumda|onde gidiyor'),
 ('ikinci',r'ikincilikte|ikincilige (?:geldi|yukseldi)'),
 ('atak',r'ataklari var|atak yap|atakta|yuklendi|onlere dogru gel'),
 ('trafik',r'onu kapandi|yol bulam|sikisti'),
 ('fark_acti',r'farki .{0,45}boy.{0,15}cikar')]
def events(words,roster):
    hits=[]
    for i,(w,_,end) in enumerate(words):
        if w!='numarali' or not i:continue
        pair=' '.join(x[0] for x in words[i-2:i]) if i>=2 else ''
        token=words[i-1][0]
        n=numbers.get(pair,numbers.get(token,int(token) if token.isdigit() else -1))
        hits.append((i,n,end))
    out=[]
    for j,(i,n,end) in enumerate(hits):
        if n not in roster:continue
        stop=hits[j+1][0]-1 if j+1<len(hits) else len(words)
        chunk=[x for x in words[i+1:stop] if x[1]-end<6]
        if not chunk:continue
        name=norm(roster[n]['AD']).replace(' ','')
        scores=[(SequenceMatcher(None,name,''.join(x[0] for x in chunk[:k])).ratio(),k)
                for k in range(1,min(5,len(chunk))+1)]
        score,k=max(scores)
        if score<0.63:continue
        phrase=' '.join(x[0] for x in chunk[k:])
        for kind,pattern in rules:
            match=re.search(pattern,phrase)
            if not match or (kind=='gec_cikis' and end>22):continue
            a=words[i-1][1]
            b=chunk[k+phrase[:match.end()].count(' ')][2]
            out.append((n,kind,round(a,1),round(b,1)))
    return out

def combine(first,second,roster):
    result=[]
    unused=list(second)
    for n,kind,a,b in first:
        match=next((x for x in unused if x[:2]==(n,kind) and abs(x[2]-a)<=3 and abs(x[3]-b)<=4),None)
        if not match:continue
        unused.remove(match)
        trace=roster[n].get('saniye_sira',{})
        result.append(dict(no=n,at=roster[n]['AD'],olay=kind,anons_baslangic=a,anons_bitis=b,
                           goruntu_sirasi_yok=not any(int(a)<=int(t)<=int(b) for t in trace)))
    return result

def listen(model,source,roster):
    import numpy as np
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-protocol_whitelist','file,https,tls,tcp,crypto',
        '-i',str(source),'-map','0:a:0','-t','360','-ac','1','-ar','16000','-f','f32le','-'],timeout=100)
    if not raw:raise ValueError('ses yok')
    audio=np.frombuffer(raw,dtype='float32').copy()
    passes=[]
    for prompt in [None,'At yarışları. '+', '.join(sorted(r['AD'] for r in roster.values()))]:
        segs,_=model.transcribe(audio,language='tr',initial_prompt=prompt,word_timestamps=True,
                                condition_on_previous_text=False,beam_size=3)
        words=[(norm(w.word),w.start,w.end) for s in segs for w in s.words or []]
        passes.append(events(words,roster))
    return dict(ses_surum=2,kaynak='spiker',durum='iki çözümde ortak adaylar',tam_analiz=False,
                dinlenen_saniye=round(len(audio)/16000,1),olaylar=combine(*passes,roster))

@lru_cache(maxsize=16)
def races(day,city):
    url=f'https://ebayi.org/s/d/sonuclar/{day}/full/{city}.json'
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as resp:
        return json.load(resp)['kosular']

def main():
    from faster_whisper import WhisperModel
    folder=Path('veri/video_ses')
    folder.mkdir(parents=True,exist_ok=True)
    queue=[]
    for path in Path('veri/video_analiz').glob('20*_*.json'):
        if not re.fullmatch(r'20\d{6}_[A-Z]{3,16}_\d{1,2}',path.stem):continue
        if (folder/path.name).exists():
            prior=json.loads((folder/path.name).read_text())
            if prior.get('ses_surum')==2 or prior.get('olaylar'):continue
        data=json.loads(path.read_text())
        queue.append((bool(data.get('okunan_saniye')),path))
    if not queue:return
    model=WhisperModel(os.environ['SES_MODEL'],device='cpu',compute_type='int8',cpu_threads=3)
    start=time.monotonic()
    done=0
    # Rotate failures without treating an unreadable source as a completed race.
    queue.sort()
    offset=int(os.getenv('GITHUB_RUN_NUMBER','1'))-1
    queue=queue[offset%len(queue):]+queue[:offset%len(queue)]
    for _,path in queue[:16]:
        if done>=int(os.getenv('SES_LIMIT','8')) or time.monotonic()-start>1350:break
        day,city,num=path.stem.split('_')
        try:
            roster={int(x['NO']):x for x in json.loads(path.read_text())['atlar']}
            race=next(r for r in races(day,city) if int(r['NO'])==int(num))
            if any(not any(str(x['NO'])==str(n) and str(x['KOD'])==str(h['KOD']) for x in race['atlar']) for n,h in roster.items()):
                raise ValueError('kadro')
            for field in ['VIDEO','emiVideoUrl']:
                url=(race.get(field) or '').replace('http:','https:')
                if not re.fullmatch(r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4',url):continue
                try: report=listen(model,url,roster)
                except (subprocess.SubprocessError,ValueError):continue
                break
            else: raise ValueError('kaynak')
            report['kosu']=path.stem
            tmp=folder/(path.stem+'.tmp')
            tmp.write_text(json.dumps(report,ensure_ascii=False))
            tmp.replace(folder/path.name)
            print(path.stem,len(report['olaylar']),flush=True)
            done+=1
        except Exception as exc:print('::warning::',path.stem,type(exc).__name__,flush=True)
    if not done:raise SystemExit('Ses kaydı işlenemedi')
if __name__=='__main__':main()
