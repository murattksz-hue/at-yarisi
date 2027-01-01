"""15 Aralık 2026 öncesi 301 koşuda ayarlanan sabit katsayılar."""
import math

WEIGHTS = (.41693783840939647, -.10655925996575794, -.040656914557939426, -.2150272570230127)

def olasilik(base, piyasa=None, agfli=None, agfsiz=None, h2h=None):
    """Mevcut girdilerle tek düzeltme. Eksik sinyalin katkısı sıfırdır."""
    if not len(base) or all(x is None for x in (piyasa, agfli, agfsiz, h2h)):
        return base
    scores = []
    try:
        for i, p in enumerate(base):
            logp = math.log(p)
            delta = [math.log(col[i] or p) - logp if col is not None else 0.
                     for col in (piyasa, agfli, agfsiz)]
            delta.append((h2h[i] or 0.) if h2h is not None else 0.)
            score = logp + sum(w*x for w, x in zip(WEIGHTS, delta))
            if not math.isfinite(score):
                return base
            scores.append(score)
    except (IndexError, ValueError, TypeError, OverflowError):
        return base
    peak = max(scores)
    raw = [math.exp(s - peak) for s in scores]
    total = sum(raw)
    return [x / total for x in raw]


def uygula(race):
    """Eksik temel olasılıkta veya tekrar çağrıda eski kayda dokunma."""
    if 'optuna_eski' in race or not race.get('atlar'):
        return False
    def col(key):
        return [a.get(key) for a in race['atlar']]
    base = col('p_birlesik10')
    probs = olasilik(base, col('p_piyasa10'), col('p_v9_agfli'), col('p_v9_agfsiz'), col('h2h'))
    if probs is base:
        return False
    names = [h['ad'] for h in race['atlar']]
    ordered = [names[i] for i in sorted(range(len(probs)), key=lambda i: -probs[i])]
    old = {k: race[k] for k in ('secim_1','secim_ilk3','secim_liste','guven')}
    selected = ordered[:race['liste_uzunlugu']]
    for horse, p in zip(race['atlar'], probs):
        horse['p_birlesik10_eski'] = horse['p_birlesik10']
        horse['p_birlesik10'] = p
    race.update(optuna_eski=old, model_genel='optuna_v1', secim_1=ordered[0],
                secim_ilk3=ordered[:3], secim_liste=selected,
                guven='net' if max(probs)>=.4 else 'orta' if max(probs)>=.28 else 'düşük')
    return True
