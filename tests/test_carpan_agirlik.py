"""Canlı çarpan ağırlıkları dosyası: 28 özellik, jokey-at uyumu yok, ağırlıklar makul aralıkta."""
import json,os
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def test_canli_agirlik():
    J=json.load(open(os.path.join(K,'veri','carpan_agirliklar.json'),encoding='utf-8'))['canli_agirlik']
    assert len(J['ozellik'])==len(J['b'])==28 and 'jokeyat_cont' not in J['ozellik'] and 'kgs_ilk' in J['ozellik'] and 'jup' in J['ozellik']
    assert all(abs(b)<1.5 for b in J['b']) and J['b'][J['ozellik'].index('jk_cont')]>0
