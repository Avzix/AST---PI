#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import re
import zipfile
from collections import Counter
from html import escape, unescape
from pathlib import Path
from posixpath import normpath
from xml.etree import ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
M = NS["m"]
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "OP AST MARZO 2026.xlsx"
OUT = ROOT / "evidence" / "baseline_excel" / "OP_AST_MARZO_2026_ANONIMIZADO.xlsx"
REPORT = ROOT / "evidence" / "baseline_excel" / "anonimizacion_marzo.md"
SERVICE_SHEETS = {"INTER", "MB ACTROS", "MB NARANJO"}
CELL_RE = re.compile(r"<c\b([^>]*?)(?:/>|>(.*?)</c>)", re.S)
FORMULA_RE = re.compile(r"<f\b[^>]*>.*?</f>|<f\b[^>]*/>", re.S)
REF_RE = re.compile(r"\br=\"([A-Z]+\d+)\"")

spec = importlib.util.spec_from_file_location(
    "measure_excel_baseline", ROOT / "scripts" / "measure_excel_baseline.py"
)
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)


def canon(value):
    return re.sub(r"\s+", " ", str(value or "").strip().upper())


def numeric_text(value):
    return bool(re.fullmatch(r"\d+(?:\.\d+)?", str(value).strip()))


def load_parts(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        rels_root = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rels = {r.get("Id"): r.get("Target") for r in rels_root}
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        sheet_paths = {}
        for sh in wb.findall(".//m:sheet", NS):
            rid = sh.get(f"{{{REL_NS}}}id")
            target = rels.get(rid, "")
            candidate = "xl/" + target.lstrip("/")
            if candidate not in names:
                candidate = f"xl/worksheets/sheet{sh.get('sheetId')}.xml"
            sheet_paths[sh.get("name")] = candidate
        sst = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", NS):
                sst.append("".join(t.text or "" for t in si.findall(".//m:t", NS)))
        parts = {}
        for name in names:
            data = z.read(name)
            parts[name] = data.decode("utf-8") if name.endswith((".xml", ".rels")) else data
    return parts, sheet_paths, sst


def strip_document_metadata(parts):
    """Remove document properties and optional Google workbook metadata."""
    removed = {name for name in parts if name.startswith("docProps/") or name == "xl/metadata"}
    for name in removed:
        del parts[name]

    for name, base in (("_rels/.rels", ""), ("xl/_rels/workbook.xml.rels", "xl/")):
        relationships = ET.fromstring(parts[name])
        for item in list(relationships):
            target = item.get("Target", "")
            path = normpath(target.lstrip("/") if target.startswith("/") else base + target)
            if path in removed:
                relationships.remove(item)
        parts[name] = ET.tostring(relationships, encoding="utf-8", xml_declaration=True)

    name = "[Content_Types].xml"
    content_types = ET.fromstring(parts[name])
    for item in list(content_types):
        if item.get("PartName", "").lstrip("/") in removed:
            content_types.remove(item)
    parts[name] = ET.tostring(content_types, encoding="utf-8", xml_declaration=True)


def split_ref(ref):
    matched = re.fullmatch(r"([A-Z]+)(\d+)", ref)
    if not matched:
        return "", 0
    return matched.group(1), int(matched.group(2))


def cell_value(attrs, inner, sst):
    t_match = re.search(r'\bt="([^"]+)"', attrs)
    t = t_match.group(1) if t_match else None
    if t == "inlineStr":
        return unescape("".join(re.findall(r"<t[^>]*>(.*?)</t>", inner, re.S)))
    v_match = re.search(r"<v[^>]*>(.*?)</v>", inner, re.S)
    if v_match is None:
        return ""
    raw = unescape(v_match.group(1))
    if t == "s":
        try:
            return sst[int(raw)]
        except (ValueError, IndexError):
            return raw
    return raw


def parse_values(xml, sst):
    values = {}
    rows = {}
    for matched in CELL_RE.finditer(xml):
        ref_match = REF_RE.search(matched.group(1))
        if not ref_match:
            continue
        ref = ref_match.group(1)
        col, row = split_ref(ref)
        value = cell_value(matched.group(1), matched.group(2) or "", sst)
        values[ref] = value
        rows.setdefault(row, {})[col] = value
    return values, rows


def build_context(sheet_paths, parts, sst):
    service_rows = {}
    diesel_rows = {}
    for sheet, path in sheet_paths.items():
        _, rows = parse_values(parts[path], sst)
        if sheet in SERVICE_SHEETS:
            service_rows[sheet] = {
                r
                for r, vals in rows.items()
                if r >= 3
                and str(vals.get("B", "")).strip()
                and str(vals.get("B", "")).strip().upper() != "EQUIPO"
            }
        if sheet == "DIESEL":
            diesel_rows[sheet] = {
                r
                for r, vals in rows.items()
                if r >= 3
                and str(vals.get("B", "")).strip()
                and str(vals.get("B", "")).strip().upper() != "PATENTE"
            }
    return {"service_rows": service_rows, "diesel_rows": diesel_rows}


def classify(sheet, col, row, value, context):
    s = str(value).strip()
    if not s:
        return None
    if sheet in SERVICE_SHEETS:
        if row == 2 and col == "N":
            had_month = bool(re.search(r"\s+MARZO\s+2026$", s, re.I))
            name = re.sub(r"\s+MARZO\s+2026$", "", s, flags=re.I).strip()
            return ("PER", name, had_month)
        if row in context["service_rows"].get(sheet, set()):
            if col == "B":
                return ("EQ-SERV", canon(s), False)
            if col == "D":
                return ("CLI", canon(s), False)
            if col == "E":
                return ("GUIA", s, False)
            if col in ("F", "G"):
                return ("LOC", canon(s), False)
            if col == "H":
                return ("FACT", s, False)
    if sheet == "DIESEL" and row in context["diesel_rows"].get(sheet, set()):
        if col == "B":
            return ("PLATE", s, False)
        if col == "C":
            return ("RUT", s, False)
        if col == "D":
            return ("PROV", s, False)
        if col == "E":
            return ("FOL", s, False)
    if sheet == "CONS" and 6 <= row <= 8 and col == "C":
        return ("EQ-SERV", canon(s), False)
    if sheet == "TARIFAS":
        if col in ("L", "M") and row >= 3 and not numeric_text(s) and s.upper() not in ("ORIGEN", "DESTINO", "% CHOFER", "PEAJES"):
            return ("LOC", canon(s), False)
        if row >= 17 and col == "C" and s.upper() != "CLIENTE":
            return ("CLI", canon(s), False)
        if row >= 17 and col in ("D", "E") and s.upper() not in ("ORIGEN", "DESTINO"):
            return ("LOC", canon(s), False)
    if sheet == "NODOS" and row >= 6:
        if col == "B" and row in (7, 13, 19, 25):
            return ("GRUPO", s, False)
        if col == "C" and s.upper() != "CLIENTE":
            return ("CLI", canon(s), False)
        if col in ("D", "E") and s.upper() not in ("ORIGEN", "DESTINO"):
            return ("LOC", canon(s), False)
    if sheet == "Resumen Tesoro" and 4 <= row <= 23:
        if col == "C":
            return ("EQ-SERV", canon(s), False)
        if col == "E":
            return ("CLI", canon(s), False)
        if col == "F":
            return ("GUIA", s, False)
        if col in ("G", "H"):
            return ("LOC", canon(s), False)
        if col == "I":
            return ("FACT", s, False)
    return None


def pseudonym(category, value, keep_month=False):
    if category == "PLATE":
        return measure.anon_patente(value)
    if category == "PROV":
        return measure.anon_proveedor(value)
    if category == "FOL":
        return measure.anon_folio(value)
    result = measure.anon_categoria(category, value)
    if keep_month:
        result += " MARZO 2026"
    return result


def make_cell(attrs, inner, text):
    formula = FORMULA_RE.search(inner)
    formula_part = formula.group(0) if formula else ""
    attrs = re.sub(r'\s+t="[^"]*"', "", attrs)
    attrs = re.sub(r"\s+t='[^']*'", "", attrs)
    space = ' xml:space="preserve"' if text != text.strip() else ""
    return f'<c{attrs} t="inlineStr">{formula_part}<is><t{space}>{escape(text)}</t></is></c>'


def rewrite_sheet(xml, sheet, sst, context, counts, originals):
    values, _ = parse_values(xml, sst)

    def replace(matched):
        attrs = matched.group(1)
        inner = matched.group(2) or ""
        ref_match = REF_RE.search(attrs)
        if not ref_match:
            return matched.group(0)
        ref = ref_match.group(1)
        col, row = split_ref(ref)
        raw = values.get(ref, "")
        t_match = re.search(r'\bt="([^"]+)"', attrs)
        is_shared = bool(t_match and t_match.group(1) == "s")
        detected = classify(sheet, col, row, raw, context)
        if detected is None and not is_shared:
            return matched.group(0)
        if detected is None:
            counts["shared_to_inline"] += 1
            return make_cell(attrs, inner, raw)
        category, value, keep_month = detected
        counts[category] += 1
        originals.setdefault(category, set()).add(str(raw).strip())
        return make_cell(attrs, inner, pseudonym(category, value, keep_month))

    return CELL_RE.sub(replace, xml)


def metrics_from(sheets):
    _, data = measure.diesel_records(sheets["DIESEL"])
    litros = round(sum(measure.num(r.get("H")) for r in data), 2)
    total = round(sum(measure.num(r.get("L")) for r in data))
    cons = None
    for row in sheets.get("CONS", []):
        if str(row.get("C", "")).strip().upper() == "TOTALES":
            cons = measure.num(row.get("J"))
            break
    delta = round(total - cons) if cons is not None else None
    return {
        "registros": len(data),
        "litros": litros,
        "total_clp": total,
        "cons_diesel_clp": round(cons) if cons is not None else None,
        "delta_clp": delta,
    }


def verify(parts, source_parts, sheet_paths, sst, originals, counts):
    errors = []
    for sheet, path in sheet_paths.items():
        source_xml = source_parts[path]
        output_xml = parts[path]
        if source_xml.count("<f") != output_xml.count("<f"):
            errors.append(f"formula_count:{sheet}")
        if re.search(r'\bt="s"', output_xml):
            errors.append(f"shared_ref:{sheet}")
    output_texts = set()
    for name, xml in parts.items():
        if isinstance(xml, str) and name.endswith(".xml"):
            for text in re.findall(r"<t[^>]*>(.*?)</t>", xml, re.S):
                output_texts.add(unescape(text).strip())
    leaks = Counter()
    for category, values in originals.items():
        for value in values:
            if value and value in output_texts:
                leaks[category] += 1
    for text in output_texts:
        if re.fullmatch(r"[A-Z]{2}\d{4}", text):
            leaks["PATRON_PATENTE"] += 1
    source_sheets = measure.read_xlsx(SOURCE)
    output_sheets = measure.read_xlsx(OUT)
    if list(source_sheets) != list(output_sheets):
        errors.append("sheet_names")
    for sheet in source_sheets:
        if len(source_sheets[sheet]) != len(output_sheets.get(sheet, [])):
            errors.append(f"row_count:{sheet}")
    source_metrics = metrics_from(source_sheets)
    output_metrics = metrics_from(output_sheets)
    if source_metrics != output_metrics:
        errors.append("metrics")
    return errors, leaks, source_metrics, output_metrics


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    source_sha = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    parts, sheet_paths, sst = load_parts(SOURCE)
    source_parts = dict(parts)
    context = build_context(sheet_paths, parts, sst)
    counts = Counter()
    originals = {}
    for sheet, path in sheet_paths.items():
        parts[path] = rewrite_sheet(parts[path], sheet, sst, context, counts, originals)
    parts["xl/sharedStrings.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'count="0" uniqueCount="0"/>'
    )
    strip_document_metadata(parts)
    with zipfile.ZipFile(SOURCE) as source_zip, zipfile.ZipFile(OUT, "w") as output_zip:
        for item in source_zip.infolist():
            if item.filename not in parts:
                continue
            data = parts[item.filename]
            if isinstance(data, str):
                data = data.encode("utf-8")
            output_zip.writestr(item, data)
    errors, leaks, src_metrics, out_metrics = verify(
        parts, source_parts, sheet_paths, sst, originals, counts
    )
    lines = [
        "# Anonimización de OP AST MARZO 2026",
        "",
        f"- Fuente: `{SOURCE.name}` (SHA256 `{source_sha}`).",
        f"- Salida: `{OUT.relative_to(ROOT)}`.",
        "- Seudónimos deterministas SHA1 de 4 caracteres; sin tabla original→seudónimo en la entrega.",
        "- `sharedStrings.xml` quedó vacío; todas las celdas de texto usan `inlineStr`.",
        "- Se eliminaron las propiedades del documento (incluidos autor y última modificación) y los metadatos opcionales de Google, junto con sus referencias internas.",
        "",
        "## Celdas transformadas",
        "",
    ]
    for category in sorted(counts):
        lines.append(f"- {category}: {counts[category]}")
    lines += [
        "",
        "## Verificación",
        "",
        f"- Hojas: {len(sheet_paths)}.",
        f"- Métricas fuente: {src_metrics}.",
        f"- Métricas salida: {out_metrics}.",
        f"- Errores estructurales/métricos: {len(errors)}.",
        f"- Identificadores residuales: {sum(leaks.values())}.",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("ok", OUT.name, "errores", len(errors), "fugas", sum(leaks.values()))
    if errors or leaks:
        print("ERROR", sorted(errors), dict(leaks))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
