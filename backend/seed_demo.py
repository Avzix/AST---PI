import argparse
import csv
import os
from datetime import date, timedelta

from backend.main import ROOT, database, init, password


def seed(path, secret):
    init(path)
    with database(path) as db:
        if db.execute('SELECT 1 FROM users LIMIT 1').fetchone():
            raise ValueError('Use una base nueva para el sembrado de demostración')
        for role in ('CHO', 'MEC', 'SUP', 'ADM'):
            db.execute('INSERT INTO users(email,password,role) VALUES (?,?,?)',
                       (f'{role.lower()}@demo.test', password(secret), role))
        with (ROOT/'evidence/baseline_excel/diesel_anonimizado.csv').open() as file:
            for row in csv.DictReader(file):
                db.execute('INSERT OR IGNORE INTO vehicles(name) VALUES (?)',(row['equipo_anon'],))
                vehicle=db.execute('SELECT id FROM vehicles WHERE name=?',(row['equipo_anon'],)).fetchone()[0]
                day=date(1899,12,30)+timedelta(days=int(float(row['fecha_serial'])))
                db.execute('INSERT INTO fuel(vehicle,day,liters,total,reference) VALUES (?,?,?,?,?)',
                           (vehicle,day.isoformat(),float(row['litros']),int(row['total_clp']),row['folio']))
        db.execute("INSERT INTO suppliers(name) VALUES ('Proveedor de demostración')")
        db.execute("INSERT INTO parts(name) VALUES ('Filtro de demostración')")
        for id in range(1,42):
            db.execute("INSERT INTO expenses(day,kind,amount,reason,reference,actor) VALUES ('2026-03-01','Viático',10000,'Caso sintético',?,1)",(f'DEMO-{id:02}',))
            db.execute("INSERT INTO orders(vehicle,description,priority,day) VALUES (1,?,'media','2026-03-01')",(f'OT sintética {id:02}',))
            db.execute("INSERT INTO tasks(work_order,assignee,goal,day) VALUES (?,2,'Inspeccionar vehículo','2026-03-01')",(id,))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--db',default=os.getenv('AST_DB',str(ROOT/'ast.sqlite')))
    args=parser.parse_args()
    secret=os.getenv('AST_DEMO_PASSWORD','')
    if len(secret)<12:
        parser.error('Configure AST_DEMO_PASSWORD (al menos 12 caracteres)')
    seed(args.db,secret)
