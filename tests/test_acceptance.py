import csv
import io

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app, database
from backend.seed_demo import seed

DAY = '2026-03-12'
FUEL = dict(vehicle=1, day=DAY, liters=10, total=10000, odometer=42, reference='CASO')
EXPENSE = dict(day=DAY, kind='Viático', amount=1200, reason='Colación', reference='CASO', vehicle=1)
ORDER = dict(vehicle=1, description='Revisar frenos', priority='alta', day=DAY)
TASK = dict(assignee=2, goal='Revisar pastillas', day=DAY)
PURCHASE = dict(supplier=1, day=DAY, reference='CASO', items=[dict(part=1, quantity=2, price=5500)])


@pytest.fixture(scope='session')
def template(tmp_path_factory):
    path = tmp_path_factory.mktemp('template')/'demo.sqlite'
    seed(path, 'only-for-tests-password')
    with TestClient(create_app(path, 'only-for-tests-jwt-signing-key-value')) as client:
        headers = {}
        for role in ('CHO', 'MEC', 'SUP', 'ADM'):
            response = client.post('/api/login', json={'email': f'{role.lower()}@demo.test', 'password': 'only-for-tests-password'})
            assert response.status_code == 200
            headers[role] = {'Authorization': 'Bearer '+response.json()['token']}
    return path.read_bytes(), headers


@pytest.fixture
def call(tmp_path, template):
    path = tmp_path/'case.sqlite'
    path.write_bytes(template[0])
    with TestClient(create_app(path,'only-for-tests-jwt-signing-key-value')) as client:
        def request(role, method, route, body=None, status=200):
            response=client.request(method,'/api'+route,json=body,headers=template[1].get(role,{}))
            assert response.status_code==status,response.text
            return response.json() if route.split('?')[0]!='/report.csv' or status!=200 else response.text
        request.db=path
        yield request


def task(call):
    order=call('SUP','POST','/orders',ORDER,201)
    return call('SUP','POST',f'/orders/{order["id"]}/tasks',TASK,201)


def test_at_f1_01(call):
    load=call('CHO','POST','/fuel',FUEL,201)
    assert all(load[k]==v for k,v in FUEL.items())


def test_at_f1_02(call):
    assert call('CHO','POST','/fuel',FUEL | {'price':1005},201)['price']==1000
    call('CHO','POST','/fuel',FUEL | {'price':1050},422)


def test_at_f1_03(call):
    call('CHO','POST','/fuel',FUEL,201)
    data=call('CHO','GET','/fuel?month=2026-03&vehicle=1')
    assert (data['total'],data['liters'],len(data['records']))==(10000,10,1)
    assert call('CHO','GET','/fuel?month=2026-02')['records']==[]


def test_at_f2_01(call):
    assert call('CHO','POST','/expenses',EXPENSE,201)['status']=='pendiente'


def test_at_f2_02(call):
    row=call('CHO','POST','/expenses',EXPENSE,201)
    assert next(r for r in call('SUP','GET','/expenses') if r['id']==row['id'])['reference']=='CASO'


def test_at_f2_03(call):
    row=call('CHO','POST','/expenses',EXPENSE,201)
    call('SUP','PATCH',f'/expenses/{row["id"]}',{'status':'rechazado','reason':'Sin respaldo'})
    assert next(r for r in call('CHO','GET','/expenses') if r['id']==row['id'])['decision']=='Sin respaldo'


def test_at_f3_01(call):
    for table in ('parts','suppliers'):
        row=call('ADM','POST','/catalogs/'+table,{'name':'Nuevo'},201)
        assert row in call('ADM','GET','/catalogs')[table]
        call('ADM','POST','/catalogs/'+table,{'name':'Nuevo'},422)
        assert call('ADM','PATCH',f'/catalogs/{table}/{row["id"]}',{'name':'Editado'})['name']=='Editado'
        call('ADM','DELETE',f'/catalogs/{table}/{row["id"]}')


def test_at_f3_02(call):
    row=call('SUP','POST','/purchases',PURCHASE,201)
    assert (row['total'],row['items'][0]['price'])==(11000,5500)


def test_at_f3_03(call):
    call('SUP','POST','/purchases',PURCHASE,201)
    call('SUP','POST','/purchases',PURCHASE | {'items':[dict(part=1,quantity=1,price=6500)]},201)
    r=call('ADM','GET','/parts/1/prices')
    assert (r['min'],r['max'],r['average'])==(5500,6500,6000)


def test_at_f4_01(call):
    assert call('SUP','POST','/orders',ORDER,201)['status']=='abierta'


def test_at_f4_02(call):
    r=task(call)
    assert r['status']=='pendiente' and all(r[k]==v for k,v in TASK.items())


def test_at_f4_03(call):
    t=task(call)
    with database(call.db) as db:
        other=db.execute("INSERT INTO users(email,password,role) VALUES ('other@test','unused','MEC')").lastrowid
        db.execute('UPDATE tasks SET assignee=? WHERE id=1',(other,))
    assert 1 not in [r['id'] for r in call('MEC','GET','/tasks')]
    assert [r['id'] for r in call('SUP','GET','/tasks?day='+DAY)]==[t['id']]


def test_at_f5_01(call):
    r=call('MEC','PATCH','/tasks/1',{'status':'en_curso'})
    assert r['updated_by']==2 and r['updated_at'] and r['status']=='en_curso'


def test_at_f5_02(call):
    r=call('MEC','PATCH','/tasks/1',{'status':'en_curso','progress':'Inspección','parts':[{'part':1,'quantity':2}]})
    assert r['progress']=='Inspección'
    with database(call.db) as db:
        assert db.execute('SELECT quantity FROM usage WHERE task=1 AND part=1').fetchone()[0]==2


def test_at_f5_03(call):
    call('SUP','POST','/orders/1/close',status=409)
    for status in ('en_curso','hecha'):
        call('MEC','PATCH','/tasks/1',{'status':status})
    r=call('SUP','POST','/orders/1/close')
    assert r['status']=='cerrada' and r['closed_at']


def test_at_f6_01(call):
    assert call('SUP','PATCH','/expenses/1',{'status':'aprobado'})['status']=='aprobado'
    call('SUP','PATCH','/expenses/2',{'status':'rechazado'},422)
    assert call('SUP','PATCH','/expenses/2',{'status':'rechazado','reason':'Sin respaldo'})['status']=='rechazado'


def test_at_f6_02(call):
    r=call('SUP','GET','/dashboard?month=2026-03')
    assert (r['fuel'],r['liters'],r['expenses'],r['purchases_global'],r['orders_open'])==(8732697,8291,410000,0,41)
    filtered=call('SUP','GET','/dashboard?month=2026-03&vehicle=1')
    assert filtered['purchases_global']==r['purchases_global']==0
    assert (filtered['fuel'],filtered['liters'],filtered['expenses'],filtered['orders_open'])==(4236806,4043,0,41)


def test_at_f6_03(call):
    call('CHO','POST','/expenses',EXPENSE,201)
    result=list(csv.DictReader(io.StringIO(call('SUP','GET','/report.csv?month=2026-03&vehicle=1'))))
    assert result and all(r['vehicle']=='1' and r['day'].startswith('2026-03') for r in result)
    assert any(r['type']=='expenses' and r['total_clp']=='1200' for r in result)


def test_at_neg_01(call):
    call('CHO','POST','/fuel',FUEL | {'liters':0},422)


def test_at_neg_02(call):
    call('CHO','POST','/expenses',EXPENSE | {'amount':-1},422)


def test_at_neg_03(call):
    call('CHO','POST','/expenses',EXPENSE | {'day':'2026-02-30'},422)


def test_at_neg_04(call):
    call('CHO','POST','/fuel',{k:v for k,v in FUEL.items() if k!='reference'},422)


def test_at_neg_05(call):
    call('SUP','PATCH','/expenses/1',{'status':'aprobado'})
    call('SUP','PATCH','/expenses/1',{'status':'rechazado','reason':'Duplicado'},409)


def test_at_neg_06(call):
    call('SUP','POST','/purchases',PURCHASE | {'items':[PURCHASE['items'][0],{'part':999,'quantity':1,'price':100}]},422)
    with database(call.db) as db:
        for name, count in (('purchases',0),('items',0),('fuel',37),('expenses',41)):
            assert db.execute(f'SELECT count(*) FROM {name}').fetchone()[0]==count


def denied(call, cases):
    for role,method,route,body,status in cases:
        call(role,method,route,body,status)


def test_at_seg_01(call):
    denied(call,[(None,'GET','/catalogs',None,401),(None,'GET','/expenses',None,401),(None,'GET','/dashboard?month=2026-03',None,401)])


def test_at_seg_02(call):
    denied(call,[('CHO','GET','/tasks',None,403),('CHO','PATCH','/expenses/1',{'status':'aprobado'},403),('CHO','POST','/orders',ORDER,403)])


def test_at_seg_03(call):
    denied(call,[('MEC','POST','/fuel',FUEL,403),('MEC','GET','/report.csv?month=2026-03',None,403),('MEC','POST','/purchases',PURCHASE,403)])


def test_at_seg_04(call):
    item=call('SUP','POST','/purchases',PURCHASE,201)['items'][0]['id']
    denied(call,[('SUP','PATCH',f'/items/{item}/price',{'price':10},403),('SUP','POST','/catalogs/parts',{'name':'X'},403),('ADM','POST','/orders/1/close',None,403)])
