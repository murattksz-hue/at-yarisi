import fiftyone as fo,fiftyone.brain as fob
from PIL import Image
import json,pathlib
ds=fo.Dataset()
for p in pathlib.Path('veri/video_analiz').glob('20*_*.json'):
 boxes=json.loads(p.read_bytes()).get('goruntu_at_kutulari') or {}
 for t,b in boxes.items():
  if not b:continue
  img=Image.new('RGB',(864,486))
  for x,y,r,s,*_ in b:img.paste('white',(int(x),int(y),int(r),int(s)))
  img.save('a.png');img.save('b.png')
  ds.add_samples([fo.Sample(filepath=n) for n in ['a.png','b.png']])
  print('RESULT duplicate control',len(fob.compute_exact_duplicates(ds)))
  import fiftyone.zoo as foz
  print('RESULT inference models',len(foz.list_zoo_models()))
  raise SystemExit
