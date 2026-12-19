"""溯源对象：一个数值是怎么来的。"""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Provenance:
    """记录产生一个测量值所需的最小溯源信息。

    字段全部可选，空值在导出时被省略。
    """

    instrument: str = ""
    standard: str = ""
    calibration_batch: str = ""
    commit: str = ""            # 生成该值的代码提交哈希
    operator: str = ""
    date: str = ""              # ISO 日期
    notes: str = ""

    def to_dict(self) -> dict[str, str]:
        return {k: v for k, v in asdict(self).items() if v}
