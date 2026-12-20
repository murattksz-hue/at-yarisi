"""Gerçek tahmin kodunu geçici yarış verileriyle çalıştırır."""
import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    scripts = folder/'scripts'
    scripts.mkdir()
    for file in ['kosu_tipi.py','tahmin_10dk.py']:
        shutil.copy(root/'scripts'/file,scripts/file)
    now = dt.datetime.fromisoformat('2026-12-20T14:30:00+03:00')
    runner = scripts/'run.py'
    runner.write_text('''import datetime,sys,runpy
from unittest.mock import patch
sys.argv=sys.argv[1:]
class Clock(datetime.datetime):
    @classmethod
    def now(cls,tz=None):
        return cls.fromisoformat("2026-12-20T14:30:03+03:00").astimezone(tz)
with patch("datetime.datetime",Clock):
    runpy.run_path(sys.argv[0],run_name="__main__")
''')
    day = now.date().isoformat()
    data = folder/'veri'
    shots = data/'agf_kayit'/day
    shots.mkdir(parents=True)
    (data/'plan').mkdir()
    stages = [60,30,10,5,1]
    schedule = {str(m):(now+dt.timedelta(minutes=m)).strftime('%H:%M') for m in stages}
    (data/'plan'/f'{day}.json').write_text(json.dumps({'kosular':{'İzmir':schedule}}))
    for age in [2,-1]:
        clock = (now-dt.timedelta(minutes=age)).astimezone(dt.timezone.utc)
        rows = {s:{'A':[60,None,'1,70',False],'B':[40,None,'2,50',False]} for s in schedule}
        (shots/f'İzmir_{clock:%H%M}UTC_ebayi.json').write_text(json.dumps(rows))
    for m in stages:
        subprocess.run([sys.executable,'-I',str(runner),str(scripts/'tahmin_10dk.py'),day,'İzmir',str(m),str(m)],check=True)
    models = json.loads((shots/'ara.json').read_text())['kosular']
    assert len(models)==5
    for v in models.values():
        assert v['clock']==(now-dt.timedelta(minutes=2)).strftime('%H:%M')
        assert abs(sum(p for _,p in v['values'])-1)<0.001
    assert not (data/'tahminler_10dk'/f'{day}.json').exists()
    print('5/5 OK')
