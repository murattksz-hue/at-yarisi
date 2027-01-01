import subprocess as sp,shutil,cv2,numpy as np,librosa,json,pathlib
from scipy.signal import butter,sosfilt
for cmd in ['nvidia-smi','tao','deeplabcut']:print('RESULT',cmd,shutil.which(cmd))
pts=np.float32([[0,0],[90,10],[120,70],[10,80]])
h=cv2.getPerspectiveTransform(pts,np.float32([[0,0],[10,0],[10,5],[0,5]]))
print('RESULT synthetic roundtrip',np.max(abs(cv2.perspectiveTransform(cv2.perspectiveTransform(pts[None],h),np.linalg.inv(h))-pts)))
for url in ['2026/12/26122021_m.mp4','2026/3/26031512.mp4']:
 if sp.call(['curl','-fsS','--max-time','60','-o','sample.mp4','https://video-cdn.tjk.org/videoftp/'+url]):continue
 cap=cv2.VideoCapture('sample.mp4')
 if not cap.isOpened():continue
 print('RESULT source',url)
 for fx in ['anull','afftdn']:
  a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','sample.mp4','-t','60','-af',fx,'-ar','16000','-ac','1','-f','f32le','-']),dtype='f')
  for x in [a,sosfilt(butter(4,90,'highpass',fs=16000,output='sos'),a)]:
   print('RESULT audio',fx,len(x),np.mean(librosa.feature.rms(y=x)),np.mean(abs(x)>=1))
 cap.set(cv2.CAP_PROP_POS_MSEC,30500)
 ok,img=cap.read()
 if not ok:continue
 img=cv2.resize(img,(864,486))
 mask=np.zeros(img.shape[:2],np.uint8)
 cv2.grabCut(img,mask,(120,110,620,245),None,None,3,cv2.GC_INIT_WITH_RECT)
 print('RESULT segmentation foreground pixels',int((mask%2).sum()))
 from rapidocr_onnxruntime import RapidOCR
 eng=RapidOCR()
 for t in [30,40,50]:
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000+500)
  ok,img=cap.read()
  if not ok:continue
  im=cv2.resize(img,(864,486))
  print('RESULT PP-OCR',t,[str(eng(cv2.resize(im[382:405,x-19:x+19],None,fx=4,fy=4),use_det=False,use_cls=False)[0])[:25] for x in range(240,790,56)])
 break
