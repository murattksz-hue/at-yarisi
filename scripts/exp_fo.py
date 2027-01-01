import cv2
import fiftyone as fo, fiftyone.brain as fob
cap=cv2.VideoCapture('sample.mp4')
ds=fo.Dataset()
for t in [30,40,50]:
 cap.set(cv2.CAP_PROP_POS_MSEC,t*1000+500)
 ok,img=cap.read()
 assert ok
 cv2.imwrite(str(t)+'.png',img)
 ds.add_sample(fo.Sample(filepath=str(t)+'.png'))
cv2.imwrite('duplicate.png',img)
ds.add_sample(fo.Sample(filepath='duplicate.png'))
print('RESULT duplicates',len(fob.compute_exact_duplicates(ds)))
import fiftyone.zoo as foz
model=foz.load_zoo_model("yolov8n-coco-torch")
ds.apply_model(model,label_field='detections')
print('RESULT horse boxes',[sum(d.label=='horse' for d in x.detections.detections) for x in ds])
