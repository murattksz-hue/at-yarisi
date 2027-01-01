"""Read-only comparison of order-bar digits with existing color observations."""
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path

import cv2
import easyocr
import numpy as np

from video_ses import races

cv2.setNumThreads(2)


def frames(key):
    day, city, number = key.split('_')
    race = next(r for r in races(day, city) if int(r['NO']) == int(number))
    url = (race.get('VIDEO') or race.get('emiVideoUrl') or '').replace('http:', 'https:')
    if not re.fullmatch(r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4', url):
        raise ValueError('video URL')
    # Only decode the scoreboard, never extract an audio file.
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-protocol_whitelist', 'https,tls,tcp',
           '-tls_verify', '1', '-rw_timeout', '20000000', '-f', 'mov', '-i', url,
           '-t', '125', '-an', '-vf', 'fps=1,scale=864:486,crop=864:40:0:374',
           '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-']
    buf = subprocess.check_output(cmd, timeout=120)
    return np.frombuffer(buf, np.uint8).reshape(-1,40,864,3)


def check(reader, key, compare=False):
    data = json.loads((Path('veri/video_analiz') / (key+'.json')).read_bytes())
    images = frames(key)
    result = Counter()
    for t in range(5,len(images),5):
        for horse in data['atlar']:
            order = horse.get('saniye_sira',{})
            pos = order.get(str(t))
            if not isinstance(pos,int) or not 1 <= pos <= 10:
                continue
            if any(order.get(str(t+j)) != pos for j in (-1,1)):
                continue
            result['eligible'] += 1
            x = 240 + 56*(pos-1)
            roi = images[t,8:31,x-12:x+12]
            digits = np.where(roi.min(-1)>178,0,255).astype('uint8')
            masked = cv2.copyMakeBorder(cv2.resize(digits,(96,92)),18,18,18,18,cv2.BORDER_CONSTANT,value=255)
            variants = {'mask':masked}
            if compare:
                variants['raw'] = cv2.cvtColor(cv2.resize(images[t,6:33,x-21:x+21],(126,81)),cv2.COLOR_BGR2GRAY)
            for mode,tile in variants.items():
                out = reader.recognize(tile,allowlist='0123456789')
                if len(out)!=1 or out[0][2]<.95 or not re.fullmatch(r'[1-9]|1[0-8]',out[0][1]):
                    result[mode+'_skip'] += 1
                elif out[0][1]==str(horse['NO']):
                    result[mode+'_agree'] += 1
                else:
                    result[mode+'_different'] += 1
                    if mode=='mask':
                        print('REVIEW',key,t,pos,horse['NO'],repr(out[0][1]))
    return result


if __name__ == '__main__':
    keys = list(dict.fromkeys(os.environ['RACES'].split()))
    if not 1<=len(keys)<=8 or not all(re.fullmatch(r'20\d{6}_[A-Z]{3,16}_[1-9]\d?',k) for k in keys):
        raise SystemExit('1–8 yarış ID gerekli')
    reader = easyocr.Reader(['en'],gpu=False,detector=False)
    total = Counter()
    errors = 0
    for key in keys:
        try:
            counts = check(reader,key,os.environ.get('COMPARE')=='1')
            if not counts['eligible']:
                raise ValueError('no stable positions')
            print('OCR',key,dict(counts))
            total.update(counts)
        except Exception as exc:
            print('SKIP',key,type(exc).__name__,str(exc)[:120])
            errors += 1
    print('TOTAL',dict(total),'skipped races',errors)
    if errors:
        raise SystemExit(1)
