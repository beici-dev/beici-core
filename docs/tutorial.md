# 教程：从测量到表格

## 1. 建立样品与测量

```python
from beici_core import Measurement, Provenance, Sample, unit

sample = Sample(id="S-001", kind="clay")
prov = Provenance(instrument="ICP-MS", standard="NIST 610",
                  calibration_batch="2026-12-A", commit="abc1234")

measurements = [
    Measurement(sample=sample, analyte="Li",
                quantity=unit("ppm").quantity(42.0),
                provenance=prov, uncertainty=1.2, lod=0.5),
    Measurement(sample=sample, analyte="Cd",
                quantity=unit("ppm").quantity(0.10),
                provenance=prov, uncertainty=0.01),
]
```

## 2. 换单位

```python
print(measurements[0].quantity.to("wt%"))
```

跨量纲换算会直接报错：

```python
from beici_core import UnitError
try:
    unit("ppm").quantity(1).to("km")
except UnitError as e:
    print(e)
```

## 3. 导出

```python
from beici_core import to_csv, to_json, to_latex

to_csv(measurements, "out.csv")
to_json(measurements, "out.json")
print(to_latex(measurements, caption="测量值", label="tab:m"))
```

## 4. 不确定度传播

```python
from beici_core import propagate

# Li2O wt% -> Li ppm 的换算：Li = Li2O * 0.4645
out = propagate(lambda li2o: li2o * 0.4645,
                {"li2o": 0.18}, {"li2o": 0.01}, n=10000, seed=0)
print(out.p50, out.sigma, out.n_dropped)
```

`n_dropped` 记录非有限输出的次数，而不是让传播失败。

## 5. 图件哈希

```python
from beici_core import figure_hash
print(figure_hash("results/figures/example.png"))
```

把哈希写进结果表，图与生成它的结果就绑定在一起了。
