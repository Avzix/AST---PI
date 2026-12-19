#!/usr/bin/env python3
"""Extrae métricas de línea base desde libros Excel AST (stdlib only).
Genera evidencia reproducible en evidence/baseline_excel/.
"""
from __future__ import annotations
import csv, hashlib, json, re, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
FILES = ["OP AST FEBRERO 2026.xlsx", "OP AST MARZO 2026.xlsx"]
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence" / "baseline_excel"


def read_xlsx(path: Path):
    with zipfile.ZipFile(path) as z:
        ss = []
        if 'xl/sharedStrings.xml' in z.namelist():
            root = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in root.findall('.//m:si', NS):
                ss.append(''.join(t.text or '' for t in si.findall('.//m:t', NS)))
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        sheets = []
        for sh in wb.findall('.//m:sheet', NS):
            sheets.append((sh.get('name'), sh.get('sheetId'), sh.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')))
        rels = {}
        r = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        for rel in r:
            rels[rel.get('Id')] = rel.get('Target')
        out = {}
        for name, sid, rid in sheets:
            target = rels.get(rid, '')
            cand = 'xl/' + target.lstrip('/')
            if cand not in z.namelist():
                cand = f'xl/worksheets/sheet{sid}.xml'
            root = ET.fromstring(z.read(cand))
            rows = []
            for row in root.findall('.//m:sheetData/m:row', NS):
                rv = {}
                for c in row.findall('m:c', NS):
                    ref = c.get('r')
                    col = re.sub(r'\d', '', ref)
                    t = c.get('t')
                    v = c.find('m:v', NS)
                    if v is None:
                        isel = c.find('m:is/m:t', NS)
                        val = isel.text if isel is not None else None
                    else:
                        val = v.text
                        if t == 's':
                            try:
                                val = ss[int(val)]
                            except Exception:
                                pass
                    rv[col] = val
                if any(v not in (None, '') for v in rv.values()):
                    rows.append(rv)
            out[name] = rows
        return out


def num(v):
    try:
        return float(str(v).replace(',', '').strip())
    except Exception:
        return 0.0


def diesel_records(rows):
    # rows[0]=title, rows[1]=header
    header = rows[1] if len(rows) > 1 else {}
    data = []
    for r in rows[2:]:
        b = str(r.get('B', '') or '').strip()
        if b and b.upper() not in ('PATENTE',):
            data.append(r)
    return header, data


def anon_patente(p):
    if not p:
        return p
    h = hashlib.sha1(p.encode()).hexdigest()[:4].upper()
    return f"EQ-{h}"


def anon_categoria(categoria, valor):
    s = re.sub(r"\s+", " ", str(valor or "").strip().upper())
    if not s:
        return ""
    h = hashlib.sha1(s.encode()).hexdigest()[:4].upper()
    return f"{categoria}-{h}"


def anon_proveedor(v):
    return anon_categoria("PROV", v)


def anon_folio(v):
    return anon_categoria("FOL", v)


def pct(v):
    return f"{v:.2f}".replace(".", ",")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    anon_rows = []
    for fn in FILES:
        path = ROOT / fn
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        sheets = read_xlsx(path)
        file_rec = {
            'archivo': fn,
            'sha256': sha,
            'hojas': list(sheets.keys()),
            'n_hojas': len(sheets),
        }
        # sheet row counts
        for name, rows in sheets.items():
            file_rec[f'filas_no_vacias_{name}'] = len(rows)
        # diesel
        header, data = diesel_records(sheets['DIESEL'])
        total = sum(num(r.get('L')) for r in data)
        litros = sum(num(r.get('H')) for r in data)
        folios = [str(r.get('E', '')).strip() for r in data]
        rut_missing = sum(1 for r in data if not str(r.get('C', '') or '').strip())
        file_rec.update({
            'diesel_registros': len(data),
            'diesel_litros_total': round(litros, 2),
            'diesel_total_clp': round(total, 0),
            'diesel_costo_l_promedio': round(total / litros, 2) if litros else None,
            'diesel_folios_duplicados': len(folios) - len(set(folios)),
            'diesel_rut_vacio': rut_missing,
            'diesel_rut_vacio_pct': round(100 * rut_missing / len(data), 1) if data else None,
            'diesel_columnas': list(header.values()),
        })
        # per equipo
        per = {}
        for r in data:
            p = str(r.get('B', '')).strip()
            per.setdefault(p, {'count': 0, 'litros': 0.0, 'total': 0.0})
            per[p]['count'] += 1
            per[p]['litros'] += num(r.get('H'))
            per[p]['total'] += num(r.get('L'))
        file_rec['diesel_por_equipo'] = {anon_patente(k): {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in per.items()}
        # CONS reconciliation
        cons_diesel = cons_ing = None
        for r in sheets.get('CONS', []):
            if str(r.get('C', '') or '').strip().upper() == 'TOTALES':
                cons_diesel = num(r.get('J'))
                cons_ing = num(r.get('D'))
                break
        file_rec['cons_diesel_real_clp'] = round(cons_diesel, 0) if cons_diesel is not None else None
        file_rec['cons_ingreso_total_clp'] = round(cons_ing, 0) if cons_ing is not None else None
        if cons_diesel:
            file_rec['delta_diesel_vs_cons_clp'] = round(total - cons_diesel, 0)
            file_rec['delta_diesel_vs_cons_pct'] = round(100 * (total - cons_diesel) / cons_diesel, 2)
        # anon diesel rows
        mes = 'FEB-2026' if 'FEBRERO' in fn.upper() else 'MAR-2026'
        for r in data:
            anon_rows.append({
                'mes': mes,
                'equipo_anon': anon_patente(str(r.get('B', '')).strip()),
                'fecha_serial': r.get('F'),
                'proveedor': anon_proveedor(r.get('D', '')),
                'folio': anon_folio(r.get('E', '')),
                'precio_litro': r.get('G'),
                'litros': r.get('H'),
                'neto': r.get('I'),
                'iva': r.get('J'),
                'imp_esp': r.get('K'),
                'total_clp': r.get('L'),
                'rut_presente': 1 if str(r.get('C', '') or '').strip() else 0,
                'comprobante_ref': '',  # no existe en fuente
                'odometro': '',  # no existe en fuente
            })
        summary.append(file_rec)

    # write summary json
    (OUT / 'resumen_metricas.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')

    # write summary csv (flat)
    flat_keys = ['archivo','sha256','n_hojas','diesel_registros','diesel_litros_total','diesel_total_clp','diesel_costo_l_promedio','diesel_folios_duplicados','diesel_rut_vacio','diesel_rut_vacio_pct','cons_diesel_real_clp','cons_ingreso_total_clp','delta_diesel_vs_cons_clp','delta_diesel_vs_cons_pct']
    with (OUT / 'resumen_metricas.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=flat_keys)
        w.writeheader()
        for r in summary:
            w.writerow({k: r.get(k) for k in flat_keys})

    # anon diesel extract
    if anon_rows:
        with (OUT / 'diesel_anonimizado.csv').open('w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(anon_rows[0].keys()))
            w.writeheader()
            w.writerows(anon_rows)

    # markdown report
    lines = []
    lines += ['# Línea base Excel AST Transportes (medición reproducible)', '',
              'Fuente: OP AST FEBRERO 2026.xlsx, OP AST MARZO 2026.xlsx (registro operativo interno, versión de trabajo; usar copia anonimizada para entrega).',
              'Generado por: `scripts/measure_excel_baseline.py`', '']
    for r in summary:
        lines += [f"## {r['archivo']}", '',
                  f"- SHA256: `{r['sha256']}`",
                  f"- Hojas ({r['n_hojas']}): {', '.join(r['hojas'])}",
                  f"- DIESEL: {r['diesel_registros']} registros, {r['diesel_litros_total']} L, $ {r['diesel_total_clp']:,.0f} CLP, costo/L prom $ {r['diesel_costo_l_promedio']}",
                  f"- RUT vacío: {r['diesel_rut_vacio']}/{r['diesel_registros']} ({r['diesel_rut_vacio_pct']}%) | folios duplicados: {r['diesel_folios_duplicados']}",
                  f"- CONS ingreso total: $ {r.get('cons_ingreso_total_clp',0):,.0f} | CONS diesel real: $ {r.get('cons_diesel_real_clp',0):,.0f}",
                  f"- Delta (ΣDIESEL.TOTAL - CONS.DIESEL REAL): $ {r.get('delta_diesel_vs_cons_clp',0):,.0f} ({r.get('delta_diesel_vs_cons_pct')}%)",
                  '- Por equipo:']
        for k,v in r['diesel_por_equipo'].items():
            lines.append(f"  - {k}: {v['count']} cargas, {v['litros']} L, $ {v['total']:,.0f}")
        lines.append('')
    lines += ['## Observaciones de calidad (evidencia D2/D6)',
              '- RUT proveedor ausente en 100% registros DIESEL.',
              '- La hoja DIESEL contiene el campo FOLIO; no incluye odómetro ni chofer.',
              f"- Diferencia entre suma DIESEL y CONS.DIESEL REAL (Feb {pct(summary[0]['delta_diesel_vs_cons_pct'])}%; Mar {pct(summary[1]['delta_diesel_vs_cons_pct'])}%): requiere regla de negocio/conciliación (no asumir causa).",
              '- CONS de marzo titula "AST TRANSPORTES MARZO 2025" (inconsistencia de periodo).',
              '- No hay hojas de OT mecánica, repuestos/precio real ni viáticos detallados: módulos nuevos se validan con datos semilla + AT.',
              '']
    (OUT / 'resumen_metricas.md').write_text('\n'.join(lines), encoding='utf-8')
    print('ok', len(summary), 'files ->', OUT)

if __name__ == '__main__':
    main()
