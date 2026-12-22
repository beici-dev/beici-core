"""导出：CSV、JSON、LaTeX 表、图件哈希。"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Iterable

from .model import Measurement

FIELDS = [
    "sample_id", "sample_kind", "analyte", "value", "unit",
    "uncertainty", "lod", "qc_flag",
    "instrument", "standard", "calibration_batch", "commit", "operator", "date",
]


def rows(measurements: Iterable[Measurement]) -> list[dict[str, object]]:
    """把测量值展平成一行一条的表。"""
    out = []
    for m in measurements:
        prov = m.provenance.to_dict()
        out.append({
            "sample_id": m.sample.id,
            "sample_kind": m.sample.kind,
            "analyte": m.analyte,
            "value": m.quantity.value,
            "unit": m.quantity.unit.symbol,
            "uncertainty": "" if m.uncertainty is None else m.uncertainty,
            "lod": "" if m.lod is None else m.lod,
            "qc_flag": m.qc_flag,
            **{k: prov.get(k, "") for k in FIELDS[8:]},
        })
    return out


def to_csv(measurements: Iterable[Measurement], path: str | Path) -> Path:
    p = Path(path)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows(measurements))
    return p


def to_json(measurements: Iterable[Measurement], path: str | Path) -> Path:
    p = Path(path)
    p.write_text(json.dumps(rows(measurements), ensure_ascii=False, indent=2) + "\n",
                 encoding="utf-8")
    return p


_LATEX_ESCAPES = {
    "\\": r"\textbackslash{}", "_": r"\_", "%": r"\%", "&": r"\&",
    "#": r"\#", "$": r"\$", "{": r"\{", "}": r"\}",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}


def _tex(s: object) -> str:
    return "".join(_LATEX_ESCAPES.get(ch, ch) for ch in str(s))


def to_latex(measurements: Iterable[Measurement], caption: str = "",
             label: str = "") -> str:
    """生成 booktabs 风格的表。"""
    head = " & ".join(_tex(h) for h in ("sample", "analyte", "value", "unit", "unc", "QC"))
    lines = [
        r"\begin{table}[htbp]",
        r"\centering",
        r"\begin{tabular}{llrrrl}",
        r"\toprule",
        head + r" \\",
        r"\midrule",
    ]
    for m in measurements:
        unc = "" if m.uncertainty is None else f"{m.uncertainty:g}"
        lines.append(
            f"{_tex(m.sample.id)} & {_tex(m.analyte)} & {m.quantity.value:g} & "
            f"{_tex(m.quantity.unit.symbol)} & {unc} & {_tex(m.qc_flag)} \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}"]
    if caption:
        lines.append(rf"\caption{{{_tex(caption)}}}")
    if label:
        lines.append(rf"\label{{{_tex(label)}}}")
    lines.append(r"\end{table}")
    return "\n".join(lines) + "\n"


def figure_hash(path: str | Path) -> str:
    """图件的 SHA-256，用于把图与生成它的结果绑定。"""
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
