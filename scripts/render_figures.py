"""Render report figures from Graphviz sources and the OE5 evidence CSV."""

import csv
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "evidence" / "figuras"


def render_timings():
    csv_path = ROOT / "evidence" / "baseline_excel" / "cronometraje_excel_mvp.csv"
    with csv_path.open(encoding="utf-8", newline="") as source:
        rows = [row for row in csv.DictReader(source) if row["incluido_oe5"] == "si"]
    if len(rows) != 15:
        raise ValueError("El gráfico OE5 requiere los 15 pares incluidos en el informe")

    left, width, top, spacing = 90, 535, 62, 23
    height = top + spacing * len(rows) + 53
    axis_y = height - 50
    max_s = max(int(row[key]) for row in rows for key in ("excel_segundos", "mvp_segundos"))
    limit = (max_s // 20 + 1) * 20

    def x(seconds):
        return left + width * seconds / limit

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 {height}" width="650" height="{height}">',
        '<title>Tiempos pareados de llenado, OE5</title>',
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="DejaVu Sans, sans-serif" font-size="14" fill="#172634">',
        '<rect x="92" y="19" width="10" height="10" fill="#194d78"/>',
        '<text x="110" y="29">Excel en computador</text>',
        '<circle cx="337" cy="24" r="5" fill="#8e420e"/>',
        '<text x="351" y="29">PWA en móvil</text>',
    ]
    for tick in range(0, limit + 1, 20):
        pos = x(tick)
        svg.append(f'<path d="M{pos:.2f} 46V{axis_y}" stroke="#cbd5e1"/>')
        svg.append(f'<text x="{pos:.2f}" y="{axis_y + 19}" text-anchor="middle">{tick}</text>')
    for n, row in enumerate(rows):
        y = top + n * spacing
        xl, xp = (x(int(row[key])) for key in ("excel_segundos", "mvp_segundos"))
        svg.extend([
            f'<text x="12" y="{y + 5}">{row["id_caso"]}</text>',
            f'<path d="M{xp:.2f} {y}H{xl:.2f}" stroke="#64748b" stroke-width="1.5"/>',
            f'<rect x="{xl - 4:.2f}" y="{y - 4}" width="8" height="8" fill="#194d78"/>',
            f'<circle cx="{xp:.2f}" cy="{y}" r="4.5" fill="#8e420e"/>',
        ])
    svg.append(f'<text x="{left + width / 2}" y="{height - 9}" text-anchor="middle">Tiempo de llenado (segundos)</text>')
    svg.append('</g></svg>')
    (FIGURES / "tiempos-oe5.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for name in ("arquitectura", "datos", "gastos", "taller"):
        subprocess.run(["dot", "-Tsvg", str(FIGURES / f"{name}.dot"), "-o", str(FIGURES / f"{name}.svg")], check=True)
    render_timings()
