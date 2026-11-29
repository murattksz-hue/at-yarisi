"""v2 risk modeli sabit dosyası: ağaçlar JSON, saf Python tahmin (lightgbm gerekmez)."""
import json,os,math
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def test_model_dosyasi():
    J=json.load(open(os.path.join(K,'veri','kosu_riski','v2_model.json'),encoding='utf-8'))
    assert len(J['agaclar3'])==300 and len(J['agaclar4'])==300
    assert 0<J['q3'][0]<J['q3'][1]<1
    def tahmin(trees,f):
        raw=0.0
        for n in trees:
            while 'leaf_value' not in n: n=n['left_child'] if f[n['split_feature']]<=n['threshold'] else n['right_child']
            raw+=n['leaf_value']
        return 1/(1+math.exp(-raw))
    f=[0.2,10,.3,.2,.1,2.0,.1,5,20,2,5,1,1400,5,2,6,1,15]
    p=tahmin(J['agaclar3'],f); assert 0<p<1
