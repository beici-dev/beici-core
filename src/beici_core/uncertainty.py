"""不确定度传播：蒙特卡洛。

输入独立正态扰动的量，输出派生量的 16/50/84 分位。
非有限输出（除零、对数负值等）被记录而不是让整个传播失败。
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np


@dataclass(frozen=True)
class Interval:
    """一个派生量的区间。"""

    p16: float
    p50: float
    p84: float
    n: int = 0          # 有效样本数
    n_dropped: int = 0  # 非有限输出数

    @property
    def sigma(self) -> float:
        """按正态近似的 1σ。"""
        return (self.p84 - self.p16) / 2


def propagate(fn: Callable[..., float], values: dict[str, float],
              sigma: dict[str, float] | None = None,
              n: int = 10000, seed: int = 0) -> Interval:
    """对 ``fn(**values)`` 做蒙特卡洛，输入按独立正态扰动。

    ``fn`` 的参数名必须与 ``values`` 的键一致。
    """
    if not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError("n 必须是 ≥ 1 的整数")
    sigma = sigma or {}
    bad = {k: s for k, s in sigma.items()
           if not np.isfinite(s) or s < 0 or (s > 0 and k not in values)}
    if bad:
        raise ValueError(f"sigma 必须为非负有限数，且键必须出现在 values 中：{bad}")
    rng = np.random.default_rng(seed)
    keys = list(values)
    draws = {k: rng.normal(values[k], sigma.get(k, 0.0), n) for k in keys}
    out = np.array([fn(**{k: draws[k][i] for k in keys}) for i in range(n)], float)
    finite = out[np.isfinite(out)]
    if finite.size == 0:
        raise ValueError("所有输出都非有限：检查函数与输入")
    p16, p50, p84 = np.percentile(finite, [16, 50, 84])
    return Interval(float(p16), float(p50), float(p84),
                    n=int(finite.size), n_dropped=int(n - finite.size))
