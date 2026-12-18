import json
import math
import secrets
import sqlite3
import statistics
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from fastapi.testclient import TestClient

from backend.main import ROOT, create_app, database
from backend.seed_demo import seed


def benchmark(path):
    secret = secrets.token_hex(16)
    seed(path, secret)
    with database(path) as db:
        db.executemany("INSERT INTO expenses(day,kind,amount,reason,reference,actor) VALUES ('2026-03-01','Viático',1000,'Benchmark',?,1)", [(f'BENCH-{n}',) for n in range(340)])
    instructions = {'email': 'cho@demo.test', 'password': secret}
    timings = {k: [] for k in ('login','list_fuel','create_expense','approve','dashboard')}
    with TestClient(create_app(path,secrets.token_hex(32))) as c:
        def ok(method, url, status=200, **kwargs):
            r = c.request(method, '/api'+url, **kwargs)
            assert r.status_code == status, (url,r.text)
            return r.json()

        def headers(login):
            return {'Authorization': 'Bearer '+login['token']}

        def measure(name, *args, **kwargs):
            started = perf_counter()
            result=ok(*args, **kwargs)
            timings[name].append((perf_counter()-started)*1000)
            return result

        staff = headers(ok('POST','/login',json={'email':'sup@demo.test','password':secret}))
        drive = headers(ok('POST','/login',json=instructions))
        expense = dict(day='2026-03-01',amount=500,kind='Viático',reference='BENCH',reason='Ensayo')
        with database(path) as db:
            assert sum(db.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in ('fuel','expenses','orders','tasks'))==500
        for _ in range(30):
            measure('login','POST','/login',json=instructions)
            measure('list_fuel','GET','/fuel?month=2026-03',headers=staff)
            r = measure('create_expense','POST','/expenses',status=201,headers=drive,json=expense)
            measure('approve','PATCH',f'/expenses/{r["id"]}',headers=staff,json={'status':'aprobado'})
            measure('dashboard','GET','/dashboard?month=2026-03',headers=staff)

        admin = headers(ok('POST','/login',json={'email':'adm@demo.test','password':secret}))
        mechanic = headers(ok('POST','/login',json={'email':'mec@demo.test','password':secret}))
        part = ok('POST','/catalogs/parts',201,headers=admin,json={'name':'Pieza de verificación'})
        ok('PATCH',f'/catalogs/parts/{part["id"]}',headers=admin,json={'name':'Pieza corregida'})
        purchase = ok('POST','/purchases',201,headers=staff,json={'supplier':1,'day':'2026-03-01','reference':'VR','items':[{'part':1,'quantity':1,'price':1500}]})
        item = purchase['items'][0]['id']
        ok('PATCH',f'/items/{item}/price',403,headers=staff,json={'price':1})
        assert ok('GET','/parts/1/prices',headers=staff)['max']==1500
        ok('PATCH',f'/items/{item}/price',headers=admin,json={'price':2500})
        ok('PATCH','/tasks/1',409,headers=mechanic,json={'status':'hecha'})
        ok('PATCH','/tasks/1',headers=mechanic,json={'status':'en_curso'})
        ok('PATCH','/tasks/1',headers=mechanic,json={'status':'hecha'})
        ok('POST','/orders/1/close',headers=staff)
        ok('PATCH','/expenses/1',headers=staff,json={'status':'rechazado','reason':'Verificación'})

    with database(path) as db:
        expected = {('users','login'):34,('parts','create'):1,('parts','update'):1,
                    ('expenses','create'):30,('expenses','update'):31,('purchases','create'):1,
                    ('items','create'):1,('items','update'):1,('tasks','update'):2,('orders','update'):2}
        actual = {(r['entity'],r['event']):r['n'] for r in db.execute('SELECT entity,event,count(*) n FROM audit WHERE actor IS NOT NULL AND at IS NOT NULL AND json_valid(before_json) AND json_valid(after_json) GROUP BY entity,event')}
        assert actual==expected,(actual,expected)
    raw_timings = {k:{'milliseconds':v,'p50_ms':statistics.median(v),'p95_ms':sorted(v)[math.ceil(.95*len(v))-1]} for k,v in timings.items()}
    assert all(v['p95_ms']<2000 for v in raw_timings.values()),raw_timings
    return raw_timings,sum(expected.values())


def restore(path):
    dump_path = path.with_name('backup.sql')
    with database(path) as db:
        dump_path.write_text('\n'.join(db.iterdump()),encoding='utf-8')
        expected = sorted(db.iterdump())
    started = perf_counter()
    restored = path.with_name('restored.sqlite')
    with database(restored) as db:
        db.execute('PRAGMA foreign_keys=OFF')
        db.executescript(dump_path.read_text())
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        assert sorted(db.iterdump())==expected
    seconds=perf_counter()-started
    assert seconds<600
    return seconds


if __name__ == '__main__':
    output=ROOT/'validation'
    output.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'bench.sqlite'
        times,events=benchmark(path)
        result={'condition':'TestClient local, 500 registros operativos iniciales, 30 repeticiones por operación, sin red',
                'VR-01':{'audit_events':events},'VR-02':times,'VR-03':{'seconds':restore(path),'records_lost':0},
                'VR-06':'Corrección de precio por ADM y rechazo por SUP verificados',
                'VR-07':'Transiciones inválidas y cierre con tareas resueltas verificados'}
        (output/'technical.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
        print({k:round(v['p95_ms'],2) for k,v in times.items()},'ms p95;',events,'eventos auditados;',round(result['VR-03']['seconds'],3),'s restauración')
