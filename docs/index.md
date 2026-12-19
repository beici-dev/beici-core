# beici-core

六件工具共享的最小核心：数据模型、单位、溯源、导出、不确定度传播。

## 安装

```bash
pip install -e .
```

## 三十秒

```python
from beici_core import Measurement, Provenance, Sample, unit, to_csv

m = Measurement(
    sample=Sample(id="S-001", kind="marine sediment"),
    analyte="Li",
    quantity=unit("ppm").quantity(42.0),
    provenance=Provenance(instrument="ICP-MS", standard="NIST 610", commit="abc1234"),
    uncertainty=1.2,
)
print(m.quantity.to("wt%").value)   # 0.0042
to_csv([m], "out.csv")
```

## 范围

- 单位：质量分数、长度、时间、温度（温度暂不支持仿射换算）
- 溯源：仪器、标准物质、校准批次、提交哈希、操作者、日期
- 导出：CSV、JSON、LaTeX 表、图件哈希
- 不确定度：蒙特卡洛传播

## 非目标

- 不是 LIMS
- 不是绘图库
- 不做领域计算

## 数据与隐私

不含任何样品数据。`Sample` 的位置字段可选，默认留空。
