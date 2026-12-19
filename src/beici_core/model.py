"""核心数据模型：Sample → Measurement → Result。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .provenance import Provenance
from .units import Quantity


@dataclass
class Sample:
    """一个样品。位置等敏感信息默认留空，组内数据默认私有。"""

    id: str
    kind: str = ""
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class Measurement:
    """一个分析值：样品 + 分析物 + 数值/单位 + 溯源 + 质量控制。"""

    sample: Sample
    analyte: str
    quantity: Quantity
    provenance: Provenance
    uncertainty: float | None = None   # 与 quantity 同单位
    lod: float | None = None           # 检出限，同单位
    qc_flag: str = ""                 # ok / below_lod / duplicate / ...


@dataclass
class Result:
    """由若干测量推导出的结果。"""

    name: str
    quantity: Quantity
    inputs: list[str] = field(default_factory=list)  # 参与推导的 sample/measurement id
    note: str = ""

    @classmethod
    def derive(cls, name: str, quantity: Quantity,
               from_measurements: list[Measurement], note: str = "") -> "Result":
        return cls(name=name, quantity=quantity,
                   inputs=[m.sample.id for m in from_measurements], note=note)
