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
 ('gec_cikis',r'gerisinde basla|gerisina basla|gerisine basla|gec (?:cikti|basla)'),
 ('geride',r'geride (?:kaldi|kalan)'),
 ('liderligi_aldi',r'liderligi (?:ele gecirdi|aldi|aliyor)'),
 ('lider',r'liderligini (?:koru|surdur)|lider durumda|onde gidiyor'),
 ('ikinci',r'ikincilikte|ikincilige (?:geldi|yukseldi)'),
 ('atak',r'ataklari var|atak yap|atakta|yuklendi|onlere dogru gel'),
 ('ic_kulvar',r'ic kulvar|iceride'),('dis_kulvar',r'dis kulvar|distan'),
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
        chunk=[x for x in words[i+1:stop] ]
        if not chunk:continue
        name=norm(roster[n]['AD']).replace(' ','')
        scores=[(SequenceMatcher(None,name,''.join(x[0] for x in chunk[:k])).ratio(),k)
                for k in range(1,min(5,len(chunk))+1)]
        score,k=max(scores)
        phrase=' '.join(x[0] for x in chunk)
        for kind,pattern in rules:
            match=re.search(pattern,phrase)
            if not match:continue
            a=words[i-1][1]
            b=chunk[phrase[:match.end()].count(' ')][2]
            out.append((n,kind,round(a,1),round(b,1),score))
    return out

def combine(first,second,roster):
    result=[]
    for index,items in enumerate((first,second)):
        other=(second,first)[index]
        for n,kind,a,b,score in items:
            agreed=any(x[:2]==(n,kind) and max(a,x[2])<=min(b,x[3]) for x in other)
            trace=roster[n].get('saniye_sira',{})
            positions=sorted({int(p) for t,p in trace.items() if int(a)<=int(t)<=int(b) and p})
            expected={'lider':1,'liderligi_aldi':1,'ikinci':2}.get(kind)
            if not positions: state='görüntü sırası yok'
            elif not expected: state='sıra ile karşılaştırılamaz'
            elif expected not in positions: state='olası çelişki'
            elif len(positions)>1: state='aralıkta sıra değişiyor'
            else: state='uyumlu'
            result.append(dict(no=n,at_adayi=roster[n]['AD'],olay=kind,anons_baslangic=a,anons_bitis=b,
                cozum=['serbest','isim_listeli'][index],isim_benzerligi=round(score,3),
                guven='iki çözüm ve tam ad eşleşti' if agreed and score==1 else 'belirsiz',
                iki_cozumde=agreed,goruntu_sirasi_yok=not positions,goruntu_siralari=positions,
                goruntu_karsilastirma=state))
    return sorted(result,key=lambda x:x['anons_baslangic'])

def listen(model,source,roster):
    import numpy as np
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-protocol_whitelist','file,https,tls,tcp,crypto',
        '-i',str(source),'-map','0:a:0','-ac','1','-ar','16000','-f','f32le','-'],timeout=100)
    if not raw:raise ValueError('ses yok')
    audio=np.frombuffer(raw,dtype='float32').copy()
    passes=[]
    transcripts={}
    for prompt in [None,'At yarışları. '+', '.join(sorted(r['AD'] for r in roster.values()))]:
        segs,_=model.transcribe(audio,language='tr',initial_prompt=prompt,word_timestamps=True,
                                vad_filter=False,no_speech_threshold=None,condition_on_previous_text=False,beam_size=3)
        segs=list(segs)
        transcripts['isim_listeli' if prompt else 'serbest']=[dict(baslangic=s.start,bitis=s.end,metin=s.text) for s in segs]
        words=[(norm(w.word),w.start,w.end) for s in segs for w in s.words or []]
        passes.append(events(words,roster))
    return dict(ses_surum=3,anlatim=transcripts,kaynak='spiker',durum='tüm anonslar, olaylar adaydır',tam_analiz=False,
                dinlenen_saniye=round(len(audio)/16000,1),olaylar=combine(*passes,roster))

@lru_cache(maxsize=16)
def races(day,city):
    url=f'https://ebayi.org/s/d/sonuclar/{day}/full/{city}.json'
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as resp:
        return json.load(resp)['kosular']

def render(key,report):
    lines=[key,'Spiker anlatımı • Otomatik çözüm, anons zamanları yaklaşık.','']
    for label,parts in report['anlatim'].items():
        lines.append('At adlarıyla çözüm' if label=='isim_listeli' else 'Serbest çözüm')
        for p in parts:
            lines.append(f"[{p['baslangic']:.2f}–{p['bitis']:.2f} sn] {p['metin'].strip()}")
        lines.append('')
    return ('\n'.join(lines)+'\n').encode('utf-8')

def save_text(ro,rw,folder,item,body):
    from video_yaz import unique
    from googleapiclient.http import MediaIoBaseUpload
    from googleapiclient.discovery import build
    from google_auth_httplib2 import AuthorizedHttp
    import httplib2,io,hashlib
    name=item['name'][:-4]+'_01.txt'
    current=unique(ro,folder,item['name'])
    if not current or current['id']!=item['id'] or current['sha256Checksum']!=item['sha256Checksum']:
        raise ValueError('video changed')
    found=unique(ro,folder,name)
    if not found:
        drive=build('drive','v3',http=AuthorizedHttp(rw.credentials,http=httplib2.Http(timeout=55)),cache_discovery=False)
        response=drive.files().create(body={'parents':[folder],'name':name,'mimeType':'text/plain'},
            media_body=MediaIoBaseUpload(io.BytesIO(body),mimetype='text/plain'),fields='id').execute(num_retries=0)
        found=unique(ro,folder,name)
        if not found or response['id']!=found['id']:raise ValueError('readback')
    if found['parents']!=[folder] or found['name']!=name or found['mimeType']!='text/plain' or int(found['size'])!=len(body) or found['sha256Checksum']!=hashlib.sha256(body).hexdigest():
        raise ValueError('conflict')
    print('TXT_SHA256_OK',name,flush=True)

def restore_adana(ro,rw,folder,tmp):
    import hashlib
    from video_yaz import unique,save
    key='20260315_ADANA_2'
    name=key+'.mp4'
    if unique(ro,folder,name):return
    hashes=['f1fa401cd477943a03b6069e13d26074e156e56dc32672973be8e2482094b8a2',
            '8a05d49948a5ef8766c226cc26114e8d0eaa4472e953ff0bf09b5c6684e3e72b']
    for i,h in enumerate(hashes,1):
        part=unique(ro,folder,key+f'_parca_{i:02}.mp4')
        if not part or part['sha256Checksum']!=h:return
    # Restore the exact pre-split container so the local archive receipt still matches.
    p=Path(tmp)/name
    subprocess.run(['curl','-fsS','--max-time','120','--retry','1','--max-filesize','108943458',
                    '-o',str(p),'https://video-cdn.tjk.org/videoftp/2026/3/26031512.mp4'],check=True)
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!='3cad211ba24ebe51ca5db9b9b9089e21b6310b9d8ba2abe5c961571b81d3ba3f':
            raise ValueError('Adana source mismatch')
    save(ro,rw,folder,p,name)


def main():
    from faster_whisper import WhisperModel
    from video_drive import select,download
    from video_yaz import get_sessions
    import tempfile
    os.environ['AT_DRIVE_WRITER']=json.dumps({k:os.environ.pop('AT_'+k.upper()).strip() for k in ('client_id','client_secret','refresh_token')})
    ro,rw,folder=get_sessions()
    out=Path('veri/video_ses')
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        import datetime as dt
        today=dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).strftime('%Y%m%d')
        from video_ses22 import index
        try:restore_adana(ro,rw,folder,tmp)
        except Exception as exc:print('::warning::Adana',type(exc).__name__,flush=True)
        files=index(ro,folder)
        queue=[]
        for item in select(ro,folder,Path(tmp)):
            key=item['name'][:-4]
            path=out/(key+'.json')
            texts=files.get(key+'_01.txt',[])
            if len(texts)>1:
                print('::warning::duplicate transcript',key)
                continue
            existing=json.loads(path.read_text()) if path.exists() else {}
            if existing.get('ses_surum')==3 and texts and int(texts[0]['size'])>0:continue
            video=Path('veri/video_analiz')/path.name
            data=json.loads(video.read_text()) if video.exists() else {}
            queue.append(((key!='20260315_ADANA_2',not bool(existing or texts),key[:8]!=today,key not in {'20260917_IZMIR_2','20260917_IZMIR_4','20260917_IZMIR_5','20260917_ANKARA_7','20260917_ANKARA_8'},bool(data.get('okunan_saniye'))),key,item,data))
        if not queue:return
        model=WhisperModel(os.environ['SES_MODEL'],device='cpu',compute_type='int8',cpu_threads=3)
        start=time.monotonic()
        done=0
        for _,key,item,data in sorted(queue):
            if time.monotonic()-start>1350:break
            try:
                day,city,num=key.split('_')
                runners=data.get('atlar',[])
                if not runners:
                    try:
                        race=next(r for r in races(day,city) if int(r['NO'])==int(num))
                        runners=[h for h in race['atlar'] if not h.get('KOSMAZ')]
                    except Exception:
                        print('::warning::Kadro yok, serbest çözüm',key)
                roster={int(x['NO']):x for x in runners}
                with tempfile.TemporaryDirectory(dir=tmp) as stage:
                    source=Path(stage)/'race.mp4'
                    download(ro,item,source)
                    report=listen(model,source,roster)
                if not any(report['anlatim'].values()):raise ValueError('no transcript')
                save_text(ro,rw,folder,item,render(key,report))
                del report['anlatim']
                report['kosu']=key
                path=out/(key+'.json')
                if path.exists():report['onceki_kayit']=json.loads(path.read_text())
                temp=path.with_suffix('.tmp')
                temp.write_text(json.dumps(report,ensure_ascii=False))
                temp.replace(path)
                print(key,len(report['olaylar']),flush=True)
                done+=1
            except Exception as exc:
                print('::warning::',key,type(exc).__name__,flush=True)
                if type(exc).__name__ in ('RefreshError','HttpError','HTTPError'):break
        if not done:raise SystemExit('Ses kaydı işlenemedi')
if __name__=='__main__':main()
