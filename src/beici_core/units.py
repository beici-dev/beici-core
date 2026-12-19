"""显式单位与量纲转换。

最小实现：只覆盖地球化学常用单位，不是通用单位库（非目标见 README）。
"""
from __future__ import annotations

from dataclasses import dataclass


class UnitError(ValueError):
    """单位不一致，或无法转换。"""


@dataclass(frozen=True)
class Unit:
    """一个带量纲的单位。

    ``to_base`` 是到该量纲基准单位的换算因子（例如质量分数以 ``1`` 为基准，
    ``ppm`` 为 1e-6）。
    """

    symbol: str
    dimension: str
    to_base: float

    def convert(self, value: float, other: "Unit") -> float:
        """把 ``value`` 从本单位换算到 ``other``。"""
        if self.dimension != other.dimension:
            raise UnitError(
                f"{self.symbol} ({self.dimension}) 不能转换为 "
                f"{other.symbol} ({other.dimension})"
            )
        # 温度需要仿射变换（偏移量），暂不支持，只允许同一单位。
        if self.dimension == "temperature":
            if self.symbol != other.symbol:
                raise UnitError("温度暂不支持换算（需要仿射变换），请使用同一单位")
            return value
        return value * self.to_base / other.to_base

    def quantity(self, value: float) -> "Quantity":
        return Quantity(value=value, unit=self)


@dataclass(frozen=True)
class Quantity:
    """数值 + 单位，换算后单位随值一起走。"""

    value: float
    unit: Unit

    def to(self, symbol: str) -> "Quantity":
        target = unit(symbol)
        return Quantity(value=self.unit.convert(self.value, target), unit=target)


_UNITS = {
    u.symbol: u
    for u in [
        # 质量分数（无量纲基准）
        Unit("1", "mass_fraction", 1.0),
        Unit("wt%", "mass_fraction", 1e-2),
        Unit("ppm", "mass_fraction", 1e-6),
        Unit("ppb", "mass_fraction", 1e-9),
        Unit("ug/g", "mass_fraction", 1e-6),
        # 长度
        Unit("m", "length", 1.0),
        Unit("km", "length", 1e3),
        Unit("cm", "length", 1e-2),
        Unit("mm", "length", 1e-3),
        Unit("um", "length", 1e-6),
        # 时间
        Unit("s", "time", 1.0),
        Unit("a", "time", 365.25 * 86400),
        # 温度（只允许同单位）
        Unit("degC", "temperature", 1.0),
        Unit("K", "temperature", 1.0),
    ]
}


def unit(symbol: str) -> Unit:
    """按符号取单位；未知单位直接报错并列出可用单位。"""
    try:
        return _UNITS[symbol]
    except KeyError:
        known = ", ".join(sorted(_UNITS))
        raise UnitError(f"未知单位：{symbol!r}（可用：{known}）") from None
