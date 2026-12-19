# API

## `beici_core.units`

- `Unit(symbol, dimension, to_base)`：带量纲的单位；`convert(value, other)`。
- `Quantity(value, unit)`：数值 + 单位；`to(symbol)`。
- `unit(symbol) -> Unit`：按符号取单位，未知单位抛 `UnitError`。
- `UnitError`：量纲不一致或未知单位。

## `beici_core.provenance`

- `Provenance(instrument, standard, calibration_batch, commit, operator, date, notes)`
  - `to_dict()`：省略空字段。

## `beici_core.model`

- `Sample(id, kind, meta)`
- `Measurement(sample, analyte, quantity, provenance, uncertainty, lod, qc_flag)`
- `Result(name, quantity, inputs, note)`
  - `Result.derive(name, quantity, from_measurements, note)`

## `beici_core.export`

- `to_csv(measurements, path)` / `to_json(...)`：一行一条测量。
- `to_latex(measurements, caption, label)`：booktabs 表，含转义。
- `figure_hash(path)`：图件的 SHA-256。

## `beici_core.uncertainty`

- `propagate(fn, values, sigma, n, seed) -> Interval`
  - `Interval(p16, p50, p84, n, n_dropped)`，`sigma` 为 `(p84 - p16) / 2`。
  - 非有限输出被计数；全部非有限时抛 `ValueError`。
