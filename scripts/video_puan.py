"""Yalnız geçmiş görüntü hareketleri ve spiker olayları."""
import numpy as np
from kismi22 import COLUMNS, EVENTS, WIDTH

KEYS = ['erken','son','lider_sn','sira_artis','sira_kayip','viraj_sira','son_kazanc','trafik_kaybi','lider','ikinci','atak','fark_acti','geride']
INDEX = [[name for _,name in COLUMNS].index(k) if k not in EVENTS else len(COLUMNS)+EVENTS.index(k) for k in KEYS]


def signals(block):
    x = block[:, -WIDTH:][:, INDEX].astype(float)
    if not (np.isfinite(x[:, :8]).any() and np.isfinite(x[:, 8:]).any()):
        return None
    x[:, 8:] = np.log1p(np.nan_to_num(x[:, 8:]))
    mask = np.isfinite(x)
    avg = np.nansum(x, axis=0) / np.maximum(mask.sum(axis=0), 1)
    diff = np.where(mask, x-avg, 0)
    z = diff / np.maximum(diff.std(axis=0), 0.1)
    return z if np.any(z) else None
