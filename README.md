# beici-core

[![CI](https://github.com/beici-dev/beici-core/actions/workflows/ci.yml/badge.svg)](https://github.com/beici-dev/beici-core/actions/workflows/ci.yml)

六件工具共享的最小核心：数据模型、单位、溯源、导出。

## 为什么

`minform`、`petrocalc`、`grainstat`、`sedchem`、`op1-pipeline`、`geoveribench` 各自实现了 I/O、单位、错误处理与导出。这个包把它们共享的那一层抽出来：

- 数据模型 `Sample → Measurement → Result`；
- 显式单位与量纲转换；
- 溯源对象：仪器、标准物质、校准批次、代码提交哈希；
- 导出：CSV、JSON、LaTeX 表。

## 安装

```bash
pip install -e .
# 或零安装运行：
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## 快速示例

```python
from beici_core import Measurement, Provenance, Sample, unit, to_csv

sample = Sample(id="S-001", kind="marine sediment")
m = Measurement(
    sample=sample,
    analyte="Li",
    quantity=unit("ppm").quantity(42.0),
    provenance=Provenance(instrument="ICP-MS", standard="NIST 610",
                          calibration_batch="2026-12-A", commit="abc1234"),
    uncertainty=1.2,
    lod=0.5,
)
print(m.quantity.to("wt%").value)   # 0.0042
to_csv([m], "out.csv")
```

### 不确定度传播

```python
from beici_core import propagate

out = propagate(lambda li: li * 2, {"li": 42.0}, {"li": 1.2}, n=10000, seed=0)
print(out.p50, out.sigma, out.n_dropped)
```

## 范围

- 单位：质量分数（`1`、`wt%`、`ppm`、`ppb`、`ug/g`）、长度、时间、温度（温度暂不支持仿射换算）。
- 溯源：`instrument`、`standard`、`calibration_batch`、`commit`、`operator`、`date`、`notes`。
- 导出：CSV、JSON、LaTeX 表、图件哈希（SHA-256）。

## 非目标

- 不是 LIMS（那是 `lims-lite` 的事）。
- 不是绘图库。
- 不做领域计算（CIPW、矿物分子式属于各工具）。

## 数据与隐私

本仓库不含任何样品数据、坐标或未发表结果。`Sample` 只有一个可选的位置字段，默认留空；组内数据默认私有，公开发布前需导师确认。

## 许可

代码 MIT。数据与文字 CC-BY-4.0。
