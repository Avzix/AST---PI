import csv
import hashlib
import hmac
import io
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Annotated, Literal

import jwt
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StringConstraints

Positive = Annotated[int, Field(gt=0, le=10**10)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
ROOT = Path(__file__).resolve().parents[1]
bearer = HTTPBearer(auto_error=False)


def password(value, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', value.encode(), bytes.fromhex(salt), 600_000)
    return f'{salt}:{digest.hex()}'


@contextmanager
def database(path):
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init(path):
    with database(path) as db:
        db.executescript((ROOT / 'backend/schema.sql').read_text())


def rows(db, sql, *params):
    return [dict(r) for r in db.execute(sql, params)]


def get(db, table, id):
    result = rows(db, f'SELECT * FROM {table} WHERE id=?', id)
    if not result:
        raise HTTPException(404, 'Registro no encontrado')
    return result[0]


def audit(db, actor, event, table, id, before, after):
    db.execute('INSERT INTO audit(actor,event,entity,entity_id,before_json,after_json) VALUES (?,?,?,?,?,?)',
               (actor, event, table, id, json.dumps(before, default=str), json.dumps(after, default=str)))


def add(db, actor, table, data):
    try:
        id = db.execute(f'INSERT INTO {table} ({",".join(data)}) VALUES ({",".join("?" for _ in data)})',
                        tuple(data.values())).lastrowid
    except sqlite3.IntegrityError as exc:
        raise HTTPException(422, 'Referencia inválida o registro duplicado') from exc
    result = get(db, table, id)
    audit(db, actor, 'create', table, id, None, result)
    return result


def change(db, actor, table, before, data):
    id = before['id']
    db.execute(f'UPDATE {table} SET {",".join(k+"=?" for k in data)} WHERE id=?', (*data.values(), id))
    after = get(db, table, id)
    audit(db, actor, 'update', table, id, before, after)
    return after


class Login(BaseModel):
    email: Text
    password: Text


class Named(BaseModel):
    name: Text


class Fuel(BaseModel):
    vehicle: Positive
    day: date
    liters: Annotated[float, Field(gt=0, le=10**6, allow_inf_nan=False)]
    total: Positive
    odometer: Annotated[int, Field(ge=0, le=10**9)]
    reference: Text
    price: Annotated[float, Field(gt=0, allow_inf_nan=False)] | None = None


class Expense(BaseModel):
    vehicle: Positive | None = None
    day: date
    kind: Text
    amount: Positive
    reason: Text
    reference: Text


class Decision(BaseModel):
    status: Literal['aprobado', 'rechazado']
    reason: Text | None = None


class Item(BaseModel):
    part: Positive
    quantity: Positive
    price: Positive


class Purchase(BaseModel):
    supplier: Positive
    day: date
    reference: Text
    items: Annotated[list[Item], Field(min_length=1, max_length=100)]


class Price(BaseModel):
    price: Positive


class Order(BaseModel):
    vehicle: Positive
    description: Text
    priority: Literal['baja', 'media', 'alta']
    day: date


class Task(BaseModel):
    assignee: Positive
    goal: Text
    day: date


class Used(BaseModel):
    part: Positive
    quantity: Positive


class UpdateTask(BaseModel):
    status: Literal['en_curso', 'bloqueada', 'hecha']
    progress: Text | None = None
    parts: Annotated[list[Used], Field(max_length=100)] = Field(default_factory=list)


def create_app(path, key):
    app = FastAPI(title='AST Control Operativo')
    init(path)

    def session():
        with database(path) as db:
            yield db

    def roles(*allowed):
        def authorize(token: HTTPAuthorizationCredentials | None = Depends(bearer), db=Depends(session)):
            try:
                claims = jwt.decode(token.credentials if token else '', key, algorithms=['HS256'],
                                    options={'require': ['sub', 'exp']})
                result = rows(db, 'SELECT id,email,role FROM users WHERE id=?', int(claims['sub']))
            except (jwt.InvalidTokenError, ValueError):
                result = []
            if not result:
                raise HTTPException(401, 'Sesión inválida')
            if result[0]['role'] not in allowed:
                raise HTTPException(403, 'Rol sin permiso')
            return result[0]
        return Depends(authorize)

    db_dep = Depends(session)
    staff = roles('SUP', 'ADM')

    @app.get('/api/health')
    def health():
        return {'ok': True}

    @app.post('/api/login')
    def login(body: Login, db=db_dep):
        matches = rows(db, 'SELECT * FROM users WHERE email=?', body.email.lower())
        stored = matches[0]['password'] if matches else '00'*16 + ':' + '00'*32
        if not hmac.compare_digest(stored, password(body.password, stored.split(':')[0])) or not matches:
            raise HTTPException(401, 'Credenciales inválidas')
        user = matches[0]
        profile = {k: user[k] for k in ('id', 'email', 'role')}
        audit(db, user['id'], 'login', 'users', user['id'], None, profile)
        token = jwt.encode({'sub': str(user['id']), 'exp': datetime.now(timezone.utc)+timedelta(hours=2)}, key, algorithm='HS256')
        return {'token': token, 'user': profile}

    @app.get('/api/catalogs')
    def catalogs(user=roles('CHO', 'MEC', 'SUP', 'ADM'), db=db_dep):
        result = {'vehicles': rows(db, 'SELECT * FROM vehicles'), 'parts': rows(db, 'SELECT * FROM parts')}
        if user['role'] in ('SUP', 'ADM'):
            result |= {'suppliers': rows(db, 'SELECT * FROM suppliers'),
                       'mechanics': rows(db, "SELECT id,email FROM users WHERE role='MEC'")}
        return result

    @app.post('/api/catalogs/{table}', status_code=201)
    def catalog_create(table: Literal['vehicles','parts','suppliers'], body: Named, user=roles('ADM'), db=db_dep):
        return add(db, user['id'], table, body.model_dump())

    @app.patch('/api/catalogs/{table}/{id}')
    def catalog_edit(table: Literal['vehicles','parts','suppliers'], id: int, body: Named, user=roles('ADM'), db=db_dep):
        db.execute('BEGIN IMMEDIATE')
        try:
            return change(db, user['id'], table, get(db, table, id), body.model_dump())
        except sqlite3.IntegrityError as exc:
            raise HTTPException(422, 'Nombre duplicado') from exc

    @app.delete('/api/catalogs/{table}/{id}')
    def catalog_delete(table: Literal['vehicles','parts','suppliers'], id: int, user=roles('ADM'), db=db_dep):
        db.execute('BEGIN IMMEDIATE')
        before = get(db, table, id)
        try:
            db.execute(f'DELETE FROM {table} WHERE id=?', (id,))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, 'No se puede eliminar un registro en uso') from exc
        audit(db, user['id'], 'delete', table, id, before, None)
        return {'deleted': id}

    @app.post('/api/fuel', status_code=201)
    def fuel_create(body: Fuel, user=roles('CHO'), db=db_dep):
        price = body.total/body.liters
        if body.price is not None and abs(price-body.price)/price > .01:
            raise HTTPException(422, 'Precio por litro inconsistente')
        return add(db,user['id'],'fuel',body.model_dump(mode='json',exclude={'price'}) | {'actor': user['id']}) | {'price': price}

    @app.get('/api/fuel')
    def fuel_list(vehicle: int | None = None, month: Annotated[str | None, Query(pattern=r'^\d{4}-(0[1-9]|1[0-2])$')] = None,
                  user=roles('CHO','SUP','ADM'), db=db_dep):
        data = rows(db,'SELECT *, total/liters AS price FROM fuel WHERE (? IS NULL OR vehicle=?) AND (? IS NULL OR substr(day,1,7)=?) AND (? IS NULL OR actor=?) ORDER BY day DESC',
                    vehicle,vehicle,month,month,*([user['id'] if user['role']=='CHO' else None]*2))
        return {'records': data, 'liters': sum(r['liters'] for r in data), 'total': sum(r['total'] for r in data)}

    @app.post('/api/expenses', status_code=201)
    def expense_create(body: Expense, user=roles('CHO'), db=db_dep):
        return add(db,user['id'],'expenses',body.model_dump(mode='json') | {'actor':user['id']})

    @app.get('/api/expenses')
    def expense_list(user=roles('CHO','SUP','ADM'),db=db_dep):
        return rows(db,'SELECT * FROM expenses WHERE (? IS NULL OR actor=?) ORDER BY id DESC',*([user['id'] if user['role']=='CHO' else None]*2))

    @app.patch('/api/expenses/{id}')
    def expense_decide(id:int, body:Decision,user=staff,db=db_dep):
        db.execute('BEGIN IMMEDIATE')
        before=get(db,'expenses',id)
        if before['status']!='pendiente':
            raise HTTPException(409,'Gasto ya resuelto')
        if body.status=='rechazado' and not body.reason:
            raise HTTPException(422,'Indique motivo de rechazo')
        return change(db,user['id'],'expenses',before,{'status':body.status,'decision':body.reason})

    @app.post('/api/purchases', status_code=201)
    def purchase_create(body:Purchase,user=staff,db=db_dep):
        purchase=add(db,user['id'],'purchases',body.model_dump(mode='json',exclude={'items'}))
        items=[add(db,user['id'],'items',item.model_dump() | {'purchase':purchase['id']}) for item in body.items]
        return purchase | {'items':items,'total':sum(i['price']*i['quantity'] for i in items)}

    @app.get('/api/parts/{id}/prices')
    def price_history(id:int,user=staff,db=db_dep):
        get(db,'parts',id)
        data=rows(db,'SELECT items.*,purchases.day FROM items JOIN purchases ON purchase=purchases.id WHERE part=? ORDER BY day DESC,items.id DESC',id)
        values=[r['price'] for r in data]
        return {'records':data,'min':min(values,default=None),'max':max(values,default=None),'average':sum(values)/len(values) if values else None}

    @app.patch('/api/items/{id}/price')
    def price_edit(id:int,body:Price,user=roles('ADM'),db=db_dep):
        db.execute('BEGIN IMMEDIATE')
        return change(db,user['id'],'items',get(db,'items',id),body.model_dump())

    @app.post('/api/orders', status_code=201)
    def order_create(body:Order,user=staff,db=db_dep):
        return add(db,user['id'],'orders',body.model_dump(mode='json'))

    @app.get('/api/orders')
    def order_list(user=staff,db=db_dep):
        return rows(db,'SELECT * FROM orders ORDER BY id DESC')

    @app.post('/api/orders/{id}/tasks', status_code=201)
    def task_create(id:int,body:Task,user=roles('SUP'),db=db_dep):
        db.execute('BEGIN IMMEDIATE')
        order=get(db,'orders',id)
        if order['status'] not in ('abierta','en_curso'):
            raise HTTPException(409,'OT no activa')
        if get(db,'users',body.assignee)['role']!='MEC':
            raise HTTPException(422,'Seleccione un mecánico')
        return add(db,user['id'],'tasks',body.model_dump(mode='json') | {'work_order':id})

    @app.get('/api/tasks')
    def task_list(status:str|None=None, day:date|None=None,user=roles('MEC','SUP','ADM'),db=db_dep):
        day_filter = day.isoformat() if day else None
        return rows(db,'SELECT tasks.*,orders.description FROM tasks JOIN orders ON work_order=orders.id WHERE (? IS NULL OR assignee=?) AND (? IS NULL OR tasks.status=?) AND (? IS NULL OR tasks.day=?) ORDER BY tasks.day',
                    *([user['id'] if user['role']=='MEC' else None]*2),status,status,day_filter,day_filter)

    @app.patch('/api/tasks/{id}')
    def task_update(id:int,body:UpdateTask,user=roles('MEC'),db=db_dep):
        db.execute('BEGIN IMMEDIATE')
        task=get(db,'tasks',id)
        if task['assignee']!=user['id']:
            raise HTTPException(403,'Tarea de otro mecánico')
        edges={'pendiente':{'en_curso'},'en_curso':{'en_curso','hecha','bloqueada'},'bloqueada':{'en_curso'}}
        if body.status not in edges.get(task['status'],set()):
            raise HTTPException(409,'Transición no permitida')
        order=get(db,'orders',task['work_order'])
        if order['status']=='abierta':
            change(db,user['id'],'orders',order,{'status':'en_curso'})
        for part in body.parts:
            get(db,'parts',part.part)
            before=rows(db,'SELECT quantity FROM usage WHERE task=? AND part=?',id,part.part)
            db.execute('INSERT INTO usage(task,part,quantity) VALUES (?,?,?) ON CONFLICT(task,part) DO UPDATE SET quantity=excluded.quantity',(id,part.part,part.quantity))
            audit(db,user['id'],'upsert','usage',id,before,part.model_dump())
        return change(db,user['id'],'tasks',task,{'status':body.status,'progress':body.progress or task['progress'],
                      'updated_at':datetime.now(timezone.utc).isoformat(),'updated_by':user['id']})

    @app.post('/api/orders/{id}/close')
    def order_close(id:int,user=roles('SUP'),db=db_dep):
        db.execute('BEGIN IMMEDIATE')
        order=get(db,'orders',id)
        tasks=rows(db,'SELECT status FROM tasks WHERE work_order=?',id)
        if order['status']!='en_curso' or not tasks or any(t['status'] not in ('hecha','cancelada') for t in tasks):
            raise HTTPException(409,'La OT tiene tareas sin terminar o no está en curso')
        return change(db,user['id'],'orders',order,{'status':'cerrada','closed_at':datetime.now(timezone.utc).isoformat()})

    def report_rows(db, month, vehicle):
        return {
            'fuel': rows(db,'SELECT * FROM fuel WHERE substr(day,1,7)=? AND (? IS NULL OR vehicle=?)',month,vehicle,vehicle),
            'expenses': rows(db,'SELECT * FROM expenses WHERE substr(day,1,7)=? AND (? IS NULL OR vehicle=?)',month,vehicle,vehicle),
            'orders': rows(db,'SELECT * FROM orders WHERE substr(day,1,7)=? AND (? IS NULL OR vehicle=?)',month,vehicle,vehicle),
        }

    Month = Annotated[str, Query(pattern=r'^\d{4}-(0[1-9]|1[0-2])$')]

    @app.get('/api/dashboard')
    def dashboard(month:Month,vehicle:int|None=None,user=staff,db=db_dep):
        data=report_rows(db,month,vehicle)
        purchases=db.execute('SELECT coalesce(sum(quantity*price),0) FROM purchases JOIN items ON purchases.id=items.purchase WHERE substr(day,1,7)=?',(month,)).fetchone()[0]
        return {'fuel':sum(r['total'] for r in data['fuel']),'liters':sum(r['liters'] for r in data['fuel']),
                'expenses':sum(r['amount'] for r in data['expenses']),'purchases_global':purchases,
                'orders_open':sum(r['status']!='cerrada' for r in data['orders']),'orders_closed':sum(r['status']=='cerrada' for r in data['orders'])}

    @app.get('/api/report.csv')
    def report(month:Month,vehicle:int|None=None,user=staff,db=db_dep):
        output=io.StringIO()
        writer=csv.writer(output)
        writer.writerow(['type','id','day','vehicle','total_clp','status'])
        for table,data in report_rows(db,month,vehicle).items():
            for r in data:
                writer.writerow([table,r['id'],r['day'],r['vehicle'],r.get('total',r.get('amount','')),r.get('status','')])
        return Response(output.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=ast-report.csv'})

    for name in ('app-trabajador','app-admin'):
        dist = ROOT / name / 'dist'
        if dist.is_dir():
            app.mount('/'+name, StaticFiles(directory=dist,html=True), name=name)
    return app


def factory():
    key = os.environ.get('AST_SECRET','')
    if len(key)<32:
        raise RuntimeError('Configure AST_SECRET con al menos 32 caracteres aleatorios')
    return create_app(os.getenv('AST_DB', str(ROOT/'ast.sqlite')),key)
