"""At koduna bağlı, yalnız geçmiş günlerden biriken gözlemler."""
import json
import math
import re
from collections import defaultdict
from datetime import date

import numpy as np

FIELDS = """start erken
son
lider_sn sira_artis sira_kayip okunan_sn
viraj_sira
son_kazanc ilk_atak_video_sn
trafik_kaybi
jokey_uyumu jokey_degisti
mesafe ayni_pist yakin_mesafe ayni_hipodrom mesafe_farki baba_mesafe
dinlenme kilo kilo_farki taki_degisti galop_gun galop_400
son_atak_kazanamadi dusuk_agf_ilk3
tempo_lider_adet tempo_verili_at erken_lider_adayi
rakip_ortalama
ayrik_sira_kazanim_sn
yeniden_lider
onceki_kosu_ic_start_kazanc onceki_kosu_diger_start_kazanc
onceki_uc_sira_iyilesme
erken_bitis_sira_farki
ekuri_es
adim_boyu
antrenor_son100
agf agf_fark sonuc
p hata_kare sira""".splitlines()
EVENTS = ('lider', 'liderligi_aldi', 'ikinci', 'atak', 'fark_acti',
          'gec_cikis', 'geride', 'ic_kulvar', 'dis_kulvar')
COLUMNS = [(str(i), name) for i, line in enumerate(FIELDS, 1) for name in line.split()]
WIDTH = len(COLUMNS) + len(EVENTS)
RACE = re.compile(r'20\d{6}_[A-Z]+_\d+')


def read(path):
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_bytes())
        if isinstance(data, dict):
            return data
    except (ValueError, OSError):
        pass
    print('::warning::Okunamayan analiz', path.name)
    return {}


def number(x):
    if isinstance(x, bool):
        return int(x)
    try:
        n = float(str(x).replace(',', '.'))
        if math.isfinite(n) and abs(n) < 1e7:
            return n
    except ValueError:
        pass
    return None


def signals(groups, raw, events):
    fallback = {'start': 'START', 'erken': 'erken', 'son': 'son',
                'son_kazanc': 'sira_kazanci', 'kilo': 'KILO', 'agf': 'AGF1',
                'sonuc': 'SONUC'}
    values = {}
    for i, (group, key) in enumerate(COLUMNS):
        x = (groups.get(group) or {}).get(key)
        if key == 'ayrik_sira_kazanim_sn' and isinstance(x, list):
            x = len(x)
        if x is None and key in fallback:
            x = raw.get(fallback[key])
        n = number(x)
        if n is not None:
            values[i] = n
    for event in events:
        if event in EVENTS:
            values[len(COLUMNS) + EVENTS.index(event)] = 1
    return values


class History:
    def __init__(self, root):
        self.root = root
        self.paths = defaultdict(set)
        self.stats = {}
        self.rosters = {}
        self.through = 0
        for folder in ('video_analiz', 'video_ses'):
            for p in (root / folder).glob('20*_*.json'):
                if RACE.fullmatch(p.stem):
                    self.paths[p.stem[:8]].add(p.stem)
        for p in (root / 'video_analiz/analiz22').glob('20??????.json'):
            if p.stem.isdigit():
                self.paths[p.stem]
        self.days = sorted(self.paths, reverse=True)

    def remember(self, rows):
        for a in rows:
            city = a['hip'].upper().translate(str.maketrans('İĞÜŞÖÇ', 'IGUSOC'))
            key = a['tarih'].replace('-', '') + '_' + city + '_' + a['kosu']
            if key in self.paths.get(key[:8], ()):
                self.rosters.setdefault(key, {}).setdefault(a['at'], set()).add(a['kod'])

    def advance(self, day):
        limit = day.replace('-', '')
        while self.days and self.days[-1] < limit:
            stamp = self.days.pop()
            folder = self.root / 'video_analiz'
            races = read(folder / 'analiz22' / (stamp + '.json')).get('kosular', {})
            for key in sorted(self.paths[stamp] | set(races)):
                if not RACE.fullmatch(key) or key[:8] != stamp:
                    continue
                groups = races.get(key, {}).get('atlar', {})
                video = read(folder / (key + '.json'))
                sound = read(self.root / 'video_ses' / (key + '.json'))
                raw = {}
                if video.get('kosu', key) == key:
                    for a in video.get('atlar') or []:
                        code = str(a.get('KOD', ''))
                        raw[code] = a if code not in raw else {}
                roster = self.rosters.pop(key, {})
                events = defaultdict(set)
                if sound.get('kosu', key) == key:
                    for e in sound.get('olaylar') or []:
                        name = e.get('at_adayi') or e.get('at')
                        if not name or not (e.get('iki_cozumde') or e.get('isim_benzerligi') == 1):
                            continue
                        ids = [c for c, a in raw.items() if a.get('AD') == name
                               and str(a.get('NO')) == str(e.get('no'))]
                        if not raw and e.get('isim_benzerligi') == 1:
                            ids = list(roster.get(name, ()))
                        if len(ids) == 1:
                            events[ids[0]].add(e.get('olay'))
                for code in groups.keys() | raw.keys() | events.keys():
                    if not code.isdigit() or int(code) <= 0:
                        continue
                    row = signals(groups.get(code) or {}, raw.get(code, {}), events[code])
                    if not row:
                        continue
                    if code not in self.stats:
                        self.stats[code] = [0, np.zeros(WIDTH), np.zeros(WIDTH)]
                    state = self.stats[code]
                    state[0] += 1
                    for i, value in row.items():
                        state[1][i] += value
                        state[2][i] += 1
            self.through = date.fromisoformat(stamp[:4] + '-' + stamp[4:6] + '-' + stamp[6:]).toordinal()

    def block(self, rows, now):
        if self.through >= now:
            raise ValueError('Aynı veya sonraki gün kullanılamaz')
        result = np.full((len(rows), WIDTH + 1), np.nan, dtype='f')
        result[:, 0] = 0
        for j, a in enumerate(rows):
            state = self.stats.get(str(a.get('kod')))
            if state:
                n, sums, counts = state
                result[j, 0] = n
                np.divide(sums, counts, out=result[j, 1:], where=counts > 0)
                # Bir anonsun duyulmadığı koşuyu olumsuz örnek sayma.
                for i in range(len(COLUMNS), WIDTH):
                    if counts[i]:
                        result[j, i + 1] = counts[i]
        return result
