"""15 Aralık 2026 öncesi 301 koşuda ayarlanan sabit katsayılar."""
import math

WEIGHTS = (.41693783840939647, -.10655925996575794, -.040656914557939426, -.2150272570230127)
FIELDS = ('p_piyasa10', 'p_v9_agfli', 'p_v9_agfsiz')


def uygula(race):
    """Eksik temel olasılıkta veya tekrar çağrıda eski kayda dokunma."""
    if 'optuna_eski' in race or not race.get('atlar'):
        return False
    scores = []
    try:
        for horse in race['atlar']:
            base = horse['p_birlesik10']
            logp = math.log(base)
            diff = [math.log(horse.get(k) or base) - logp for k in FIELDS]
            diff.append(horse.get('h2h') or 0)
            score = logp + sum(w*x for w, x in zip(WEIGHTS, diff))
            if not math.isfinite(score):
                return False
            scores.append(score)
    except (KeyError, ValueError, TypeError, OverflowError):
        return False
    peak = max(scores)
    raw = [math.exp(s - peak) for s in scores]
    total = sum(raw)
    probs = [x / total for x in raw]
    names = [h['ad'] for h in race['atlar']]
    ordered = [names[i] for i in sorted(range(len(scores)), key=lambda i: -scores[i])]
    old = {k: race[k] for k in ('secim_1','secim_ilk3','secim_liste','guven')}
    selected = ordered[:race['liste_uzunlugu']]
    for horse, p in zip(race['atlar'], probs):
        horse['p_birlesik10_eski'] = horse['p_birlesik10']
        horse['p_birlesik10'] = p
    race.update(optuna_eski=old, model_10dk='optuna_v1', secim_1=ordered[0],
                secim_ilk3=ordered[:3], secim_liste=selected,
                guven='net' if max(probs)>=.4 else 'orta' if max(probs)>=.28 else 'düşük')
    return True
