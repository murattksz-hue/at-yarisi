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
@lru_cache(maxsize=8192)
def sound_key(text):
    # Compare Turkish ASR spellings and common English letter groups.
    text=text.replace('sh','s').replace('ch','c').replace('ck','k').replace('ph','f')
    text=re.sub('c(?=[aout])','k',text)
    text=re.sub('io$','i',text)
    text=text.replace('ee','i').replace('ey','e').replace('all','ol')
    text=text.translate(str.maketrans('aqwdgy','ekvtki'))
    return re.sub(r'(.)\1+',r'\1',re.sub('[ou]','u',text))

def identify(tokens,roster,number=None):
    hit=_identify(tokens,roster,number)
    if hit or number not in roster or not tokens:
        return hit
    # Tek yazım hatasına yalnız numara ve benzersiz ad birlikte uyarsa izin ver.
    spans=[''.join(tokens[:i]) for i in range(1,min(5,len(tokens))+1)]
    names={n:norm(row['AD']).replace(' ','') for n,row in roster.items()}
    name=names[number]
    if len(name)<4:
        return None
    for width,t in enumerate(spans,1):
        if len(t)<3 or abs(len(name)-len(t))>1 or name==t:
            continue
        if len(name)==len(t):
            diff=[i for i,(a,b) in enumerate(zip(name,t)) if a!=b]
            if len(diff)!=2 or diff[1]!=diff[0]+1 or name[diff[0]:diff[1]+1]!=t[diff[0]:diff[1]+1][::-1]:
                continue
        else:
            short,long=sorted((name,t),key=len)
            if not any(long[:i]+long[i+1:]==short for i in range(len(long))):
                continue
        if any(SequenceMatcher(None,other,s).ratio()>=.7 for n,other in names.items() if n!=number for s in spans):
            return None
        return number,width,.8
    return None

def _identify(tokens,roster,number=None):
    if not tokens:return None
    spans=[''.join(tokens[:i]) for i in range(1,min(5,len(tokens))+1)]
    candidates=[]
    for no,row in roster.items():
        name=norm(row['AD']).replace(' ','')
        if not name:continue
        best=(0,0)
        for i,t in enumerate(spans,1):
            if not t:continue
            if name==t:best=(1,i);break
            if min(len(name),len(t))<4:continue
            raw=SequenceMatcher(None,name,t).ratio()
            phon=SequenceMatcher(None,sound_key(name),sound_key(t)).ratio()
            score=max(raw,min(.98,.8*phon+.2*raw))
            best=max(best,(score,i))
        candidates.append((*best,no))
    if not candidates:return None
    candidates.sort(reverse=True)
    score,width,no=candidates[0]
    if number is not None and no!=number:return None
    if score<(.79 if number is not None else .91):return None
    if number is None and len(spans[width-1])<6:return None
    if len(candidates)>1 and score-candidates[1][0]<(.08 if number is not None else .12):return None
    return no,width,score

def mentions(parts,roster):
    # Keep segment times; never infer a result from an announcement.
    tokens=[]
    for p in parts:
        for word in norm(p['metin']).split():
            tokens.append((word,p['baslangic'],p['bitis']))
    out=[]
    for i,(word,start,end) in enumerate(tokens):
        if word!='numarali' or i==0:continue
        prev=tokens[i-1][0]
        pair=' '.join(t[0] for t in tokens[max(0,i-2):i])
        no=numbers.get(pair,numbers.get(prev,int(prev) if prev.isdigit() else -1))
        tail=[]
        for t in tokens[i+1:i+6]:
            if t[1]-end>1.5 or t[0]=='numarali':break
            tail.append(t)
        match=identify([t[0] for t in tail],roster,no)
        if match:
            _,n,score=match
            out.append(dict(no=no,ad=roster[no]['AD'],duyulan=' '.join(t[0] for t in tail[:n]),
                            benzerlik=round(score,3),baslangic=start,bitis=tail[n-1][2]))
    return out

def events(words,roster):
    # A Whisper word can include spaces or punctuation. Keep the time span.
    words=[(tok,a,b) for w,a,b in words for tok in norm(w).split()]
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
        match=identify([x[0] for x in chunk],roster,n)
        score=match[2] if match else 0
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
            if not score:continue
            partner=max((x[4] for x in other if x[:2]==(n,kind)
                         and max(a,x[2])<min(b,x[3])),default=0)
            agreed=partner>0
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
                guven='iki çözüm ve tam ad eşleşti' if partner==score==1 else 'belirsiz',
                iki_cozumde=agreed,ortak_isim_puani=round(min(score,partner),3),goruntu_sirasi_yok=not positions,goruntu_siralari=positions,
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

def transcript(key,text):
    lines=text.splitlines()
    if lines and re.fullmatch(r'\[[0-9.]+-[0-9.]+\] .+',lines[0]):
        lines=[key,'Serbest çözüm',*lines]
    if not lines or lines[0]!=key:raise ValueError('transcript race')
    sections={}
    target=None
    for line in lines[1:]:
        if line in ('Serbest çözüm','At adlarıyla çözüm'):
            label='serbest' if line.startswith('Serbest') else 'isim_listeli'
            target=sections.setdefault(label,[])
            continue
        m=re.fullmatch(r'\[([0-9.]+)[-–—]([0-9.]+)(?: sn)?\] (.+)',line)
        if m and target is not None:
            a,b=map(float,m.groups()[:2])
            if not 0<=a<=b:raise ValueError('segment time')
            target.append(dict(baslangic=a,bitis=b,metin=m[3]))
    if not any(sections.values()):raise ValueError('empty transcript')
    return sections

def from_archive(key,sections,roster,sha):
    passes=[]
    for label in ('serbest','isim_listeli'):
        words=[(word,p['baslangic'],p['bitis']) for p in sections.get(label,[])
               for word in norm(p['metin']).split()]
        passes.append(events(words,roster))
    observations=combine(*passes,roster)
    for e in observations:
        e['guven']='arşiv metni, yaklaşık zaman'
    return dict(kosu=key,ses_surum=3,metin_sha256=sha,kaynak='arşiv spiker metni',
                durum='segment zamanları, anonslar adaydır',tam_analiz=False,
                olaylar=observations,anlatim=sections)

def annotate(report,sections,roster):
    if not roster:return
    report['isim_eslesmeleri']={label:mentions(parts,roster) for label,parts in sections.items()}
    # Old transcripts have segment timestamps only. Keep the original event
    # times and require a matching number in both surrounding segments.
    for event in report.get('olaylar',[]):
        if 'ortak_isim_puani' in event or not event.get('iki_cozumde'):continue
        start=event['anons_baslangic']
        scores=[]
        for label in ('serbest','isim_listeli'):
            same=[x for x in report['isim_eslesmeleri'].get(label,[])
                  if x['no']==event['no'] and x['ad']==event.get('at_adayi')
                  and x['baslangic']<=start<=x['bitis']]
            scores.append(same[0]['benzerlik'] if len(same)==1 else 0)
        event['ortak_isim_puani']=min(scores)
    report['isim_surum']=1

def replay(ro,files,out,queue,tmp):
    from video_drive import download
    import tempfile
    for key,data in queue:
        try:
            path=out/(key+'.json')
            record=json.loads(path.read_text())
            if record.get('kosu')!=key:raise ValueError('record race')
            item,=files[key+'_01.txt']
            if not 0<int(item['size'])<2000000:raise ValueError('text size')
            with tempfile.TemporaryDirectory(dir=tmp) as stage:
                txt=Path(stage)/'source.txt'
                download(ro,item,txt)
                sections=transcript(key,txt.read_text(encoding='utf-8-sig'))
            roster={int(x['NO']):x for x in data['atlar']}
            annotate(record,sections,roster)
            record['metin_sha256']=item['sha256Checksum']
            temp=path.with_suffix('.tmp')
            temp.write_text(json.dumps(record,ensure_ascii=False))
            temp.replace(path)
        except Exception as exc:
            print('::warning::',key,type(exc).__name__,'satır',exc.__traceback__.tb_lineno,flush=True)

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


def owns_race(key,worker):
    # Aynı yarış her turda aynı işçiye düşer. Klasör sırası değişebilir.
    from zlib import crc32
    if worker is None:return True
    if worker not in ('0','1'):raise ValueError('SES_WORKER')
    return crc32(key.encode('utf-8')) % 2 == int(worker)

def queue_priority(key, today, archived, measured):
    # 2026'nın eksiklerini önce tamamla. Aynı yıl içinde hazır metni kullan.
    return (not key.startswith('2026'), not archived, key[:8] != today,
            key not in {'20260315_ADANA_2','20260917_IZMIR_2','20260917_IZMIR_4',
                        '20260917_IZMIR_5','20260917_ANKARA_7','20260917_ANKARA_8'},
            not measured)

def main():
    from faster_whisper import WhisperModel
    from video_drive import select,download,in_scope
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
        worker=os.getenv('SES_WORKER')
        if owns_race('20260315_ADANA_2',worker):
            try:restore_adana(ro,rw,folder,tmp)
            except Exception as exc:print('::warning::Adana',type(exc).__name__,flush=True)
        files=index(ro,folder)
        # Numaralı arşiv metni varsa videoyu tekrar dinleme.
        numbered={m[1] for n in files if (m:=re.fullmatch(r'(20[0-9]{6}_[A-Z]+_[0-9]+)_[0-9]+[.]txt',n))}
        queue=[]
        history=[]
        for item in select(ro,folder,Path(tmp)):
            key=item['name'][:-4]
            if not in_scope(key) or not owns_race(key,worker):continue
            path=out/(key+'.json')
            texts=files.get(key+'_01.txt',[])
            if not texts and key in numbered:
                continue
            if len(texts)>1:
                print('::warning::duplicate transcript',key)
                continue
            existing=json.loads(path.read_text()) if path.exists() else {}
            video=Path('veri/video_analiz')/path.name
            data=json.loads(video.read_text()) if video.exists() else {}
            if existing.get('ses_surum') and not texts:
                print('::warning::Mevcut spiker kaydı korundu',key)
                continue
            if existing.get('ses_surum') and texts and int(texts[0]['size'])>0:
                if not existing.get('isim_surum') and data.get('atlar'):
                    history.append((key,data))
                continue
            queue.append((queue_priority(key,today,bool(texts),bool(data)),key,item,data))
        # Interleave old transcripts with new audio without rerunning Whisper.
        history.sort(key=lambda x:x[0]!='20260917_ANKARA_7')
        replay(ro,files,out,history[:40] if queue else history,tmp)
        print('Spiker kuyruğu',len(queue),'2026',sum(k.startswith('2026') for _,k,_,_ in queue),flush=True)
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
                    texts=files.get(key+'_01.txt',[])
                    if texts:
                        saved,=texts
                        if not 0<int(saved['size'])<2000000:raise ValueError('text size')
                        txt=Path(stage)/'source.txt'
                        download(ro,saved,txt)
                        sections=transcript(key,txt.read_text(encoding='utf-8-sig'))
                        report=from_archive(key,sections,roster,saved['sha256Checksum'])
                    else:
                        from video_yaz import unique
                        if unique(ro,folder,key+'_01.txt'):continue
                        source=Path(stage)/'race.mp4'
                        download(ro,item,source)
                        report=listen(model,source,roster)
                        if not any(report['anlatim'].values()):raise ValueError('no transcript')
                        save_text(ro,rw,folder,item,render(key,report))
                annotate(report,report['anlatim'],roster)
                del report['anlatim']
                report['kosu']=key
                path=out/(key+'.json')
                if path.exists():report['onceki_kayit']=json.loads(path.read_text())
                temp=path.with_suffix('.tmp')
                temp.write_text(json.dumps(report,ensure_ascii=False))
                temp.replace(path)
                print(key,len(report['olaylar']),flush=True)
                done+=1
                if done>=max(1,int(os.getenv("SES_LIMIT","8"))):break
            except Exception as exc:
                print('::warning::',key,type(exc).__name__,'satır',exc.__traceback__.tb_lineno,flush=True)
                if type(exc).__name__ in ('RefreshError','HttpError','HTTPError'):break
        if not done:raise SystemExit('Ses kaydı işlenemedi')
if __name__=='__main__':main()
