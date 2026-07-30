# CFDLab CAE Orchestrator — Sổ tay tra cứu điều khiển / Operator API Reference

> Tài liệu này **không dump toàn bộ source code**. Mục tiêu là để người vận hành/nhà phát triển nhìn vào biết dùng **module, class, function, lệnh terminal, file TOML** nào để điều khiển CAE workflow.
>
> CFDLab Orchestrator chỉ điều phối: nhận tham số → render command → gọi phần mềm ngoài → theo dõi dirty stages → chạy lại phần bị ảnh hưởng. Nó không tự CAD/mesh/solve.

---

## 1. Bản đồ hệ thống nhanh

| Nhu cầu | Dùng gì | File/module |
|---|---|---|
| Chạy terminal REPL | `python -m cfdlab.orchestrator project.toml` | `cli.py` |
| Đọc project TOML | `load_project_config(path)` | `config.py` |
| Điều phối CAD→Mesh→Solve→Post | `OrchestrationEngine` | `engine.py` |
| Gọi phần mềm ngoài | `CommandBackend` | `backend.py` |
| Hot-reload khi sửa file | `ProjectWatcher` | `watch.py` |
| Lưu lại TOML | `dumps(document)` | `serialize.py` |
| Xem preset backend mẫu | `list_presets()`, `render_preset_toml()` | `catalog.py` |
| Parametric sweep / DOE | `build_overrides()`, `full_factorial()` | `plan.py`, `study.py` |
| Chạy nhiều case song song | `LocalScheduler`, `SlurmScheduler` | `scheduler.py` |
| Trích CL/CD/residual từ log | `MetricSpec`, `ResultTable` | `results.py` |
| Tối ưu tham số | `grid_search()`, `coordinate_descent()` | `optimize.py` |
| Kiểm tra hội tụ | `residual_converged()`, `grid_convergence()` | `convergence.py` |

---

## 2. CLI — dùng khi vận hành bằng terminal

### Mở máy lên bắt đầu phiên làm việc

Mỗi lần mở máy/terminal mới, chạy 3 lệnh này từ project CFDLab:

```bash
cd /home/nghia/Research/CFDLab
export PYTHONPATH=src
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml
```

Khi thấy dấu nhắc:

```text
cfdlab>
```

thì phiên làm việc đã bắt đầu. Các lệnh khởi động thường dùng:

```text
doctor                  # kiểm tra phần mềm/backend có thấy không
presets                 # xem mẫu backend có sẵn
run                     # chạy workflow hiện tại
set mesh.size 0.005     # đổi tham số và chạy lại phần phụ thuộc
watch                   # bật hot-reload theo file TOML
save                    # lưu tham số
exit                    # thoát phiên
```

Nếu dùng case riêng, thay file mẫu bằng file project của case:

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator /duong/dan/toi/case/project.toml
```

### Chạy project tương tác

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator examples/orchestrator/project.toml
```

### Chạy một lần rồi thoát

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --run
```

### Kiểm tra phần mềm/backend có tồn tại không

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --doctor
```

### Chạy sweep/DOE và xuất CSV

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --sweep results.csv
```

### Lệnh trong REPL

| Lệnh | Công dụng |
|---|---|
| `run` | chạy các stage đang dirty |
| `run cad mesh solve post` | ép chạy stage cụ thể |
| `set mesh.size 0.005` | đổi tham số, tự invalidate stage phụ thuộc, rồi chạy lại |
| `show` | in toàn bộ parameters |
| `show solve.mach` | in một parameter |
| `params` | in cây parameters |
| `status` | xem stage nào dirty/up-to-date |
| `backends` | xem stage nào dùng backend nào |
| `doctor` | kiểm tra executable của backend |
| `presets` | liệt kê backend command templates có sẵn |
| `preset gmsh-step-3d` | in TOML snippet cho một backend preset |
| `sweep out.csv` | chạy DOE từ `[study]` và ghi CSV |
| `save` | ghi parameters hiện tại về file TOML |
| `watch` | hot-reload theo file TOML |
| `help` | xem help |
| `exit` / `quit` | thoát |

---

## 3. Project TOML — điểm điều khiển chính

Một project tối thiểu gồm 3 phần:

```toml
[parameters.geometry]
length = 1.0
height = 0.2

[parameters.mesh]
size = 0.01
input = "model.step"
output = "mesh.su2"

[parameters.solve]
mach = 0.3
config = "case.cfg"

[workflow]
cad = "freecad"
mesh = "gmsh"
solve = "su2"

[backends.freecad]
command = ["FreeCADCmd", "make_geometry.py", "--length", "{geometry.length}", "--output", "model.step"]

[backends.gmsh]
command = ["gmsh", "{mesh.input}", "-clmax", "{mesh.size}", "-3", "-o", "{mesh.output}"]

[backends.su2]
command = ["SU2_CFD", "{solve.config}"]
```

### Quy tắc placeholder

- `{geometry.length}` lấy từ `[parameters.geometry].length`.
- `{mesh.size:.4f}` hỗ trợ format Python.
- Command là argv array, **không chạy qua shell**.
- Có thể thêm:

```toml
cwd = "case_dir"
environment = { OMP_NUM_THREADS = "8", LICENSE_FILE = "1055@server" }
```

---

## 4. Backend presets — tra cứu mẫu lệnh có sẵn

Dùng terminal:

```text
cfdlab> presets
cfdlab> preset gmsh-step-3d
```

Hoặc dùng Python:

```python
from cfdlab.orchestrator import list_presets, render_preset_toml

for preset in list_presets():
    print(preset.name, preset.stage, preset.description)

print(render_preset_toml("su2-mpi"))
```

Preset hiện có:

| Preset | Stage | Dùng cho |
|---|---|---|
| `freecad-step` | cad | FreeCAD script export STEP |
| `gmsh-step-3d` | mesh | Gmsh mesh 3D từ STEP/BREP/IGES |
| `gmsh-geo-2d` | mesh | Gmsh mesh 2D từ `.geo` |
| `su2-serial` | solve | SU2 chạy serial |
| `su2-mpi` | solve | SU2 chạy MPI |
| `openfoam-simplefoam` | solve | OpenFOAM steady simpleFoam |
| `openfoam-pimplefoam` | solve | OpenFOAM transient pimpleFoam |
| `paraview-pvpython` | post | ParaView pvpython post-processing |

---

## 5. Python API — dùng khi viết automation/script riêng

### 5.1 Load project và chạy engine

```python
from cfdlab.orchestrator import load_project_config, OrchestrationEngine

config = load_project_config("project.toml")
engine = OrchestrationEngine(config.parameters, config.backends, config.stages)
report = engine.run_dirty()
print(report.succeeded)
```

### 5.2 Đổi tham số và chạy lại phần phụ thuộc

```python
invalidated = engine.update_parameter("mesh.size", 0.005)
print(invalidated)       # mesh, solve, post nếu các stage này có khai báo
report = engine.run_dirty()
```

### 5.3 Tạo backend bằng code

```python
from cfdlab.orchestrator import CommandBackend

backend = CommandBackend(
    name="gmsh",
    command=("gmsh", "{mesh.input}", "-clmax", "{mesh.size}", "-3", "-o", "{mesh.output}"),
)
cmd = backend.render_command({"mesh": {"input": "model.step", "size": 0.01, "output": "mesh.su2"}})
print(cmd)
```

### 5.4 Hot-reload bằng code

```python
from cfdlab.orchestrator import ProjectWatcher, load_project_config

watcher = ProjectWatcher(load_project_config("project.toml"))
for report in watcher.watch():
    print(report.succeeded)
```

### 5.5 Sweep / DOE bằng code

```python
from cfdlab.orchestrator import build_overrides, build_cases, LocalScheduler, load_project_config

config = load_project_config("project.toml")
overrides = build_overrides(config.document)
cases = build_cases(config.parameters, overrides)
scheduler = LocalScheduler(config.backends, config.stages, max_workers=4)
results = scheduler.run(cases)
```

### 5.6 Extract metrics từ solver output

```python
from cfdlab.orchestrator import MetricSpec, extract_metrics

text = "CL 0.512\nCD 0.021"
metrics = [
    MetricSpec(name="CL", pattern=r"CL\s+([-0-9.]+)"),
    MetricSpec(name="CD", pattern=r"CD\s+([-0-9.]+)"),
]
print(extract_metrics(text, metrics))
```

### 5.7 Optimization

```python
from cfdlab.orchestrator import grid_search

result = grid_search(
    base_parameters={"solve": {"mach": 0.3}},
    factors={"solve.mach": [0.2, 0.3, 0.4]},
    objective=lambda params: params["solve"]["mach"] ** 2,
)
print(result.best_parameters, result.best_value)
```

### 5.8 Convergence

```python
from cfdlab.orchestrator import residual_converged, grid_convergence

res = residual_converged([1e-1, 1e-2, 1e-4, 1e-6], threshold=1e-5)
print(res.converged)

report = grid_convergence(fine=1.0, medium=1.02, coarse=1.08, refinement_ratio=2.0)
print(report.gci_fine)
```

---

## 6. Study/metrics/scheduler TOML

Thêm vào project để chạy `--sweep`:

```toml
[study]
design = "full_factorial"

[[study.factor]]
path = "solve.mach"
values = [0.2, 0.3, 0.4]

[[study.factor]]
path = "mesh.size"
values = [0.02, 0.01]

[[metrics]]
name = "CL"
pattern = "CL\\s+([-0-9.]+)"
occurrence = "last"

[[metrics]]
name = "CD"
pattern = "CD\\s+([-0-9.]+)"
occurrence = "last"

[scheduler]
workers = 4
```

Hỗ trợ design:

- `full_factorial`
- `one_at_a_time`
- `random`
- `latin_hypercube`

---

## 7. Quan hệ dirty stage

| Tham số đổi | Stage bị chạy lại |
|---|---|
| `geometry.*` hoặc `cad.*` | cad → mesh → solve → post |
| `mesh.*` | mesh → solve → post |
| `solve.*`, `solver.*`, `physics.*` | solve → post |
| `post.*`, `postprocess.*` | post |
| nhóm khác | mặc định coi như CAD |

---

## 8. Khi nối phần mềm thật cần chuẩn bị gì?

1. Tìm executable: `which gmsh`, `which SU2_CFD`, hoặc đường dẫn tuyệt đối.
2. Viết script/journal/macro cho phần mềm nếu phần mềm không nhận tham số trực tiếp.
3. Cho script đọc tham số qua argv hoặc environment.
4. Khai báo command trong `[backends.<name>]`.
5. Gán stage trong `[workflow]`.
6. Chạy `--doctor`.
7. Chạy `--run` hoặc vào REPL.
8. Dùng `set`, `watch`, `sweep` để vận hành.

---

## 9. Không nên đưa gì vào tài liệu này?

- Không dump full source code.
- Không copy nguyên file `.py` dài.
- Chỉ ghi API/lệnh cần dùng, ví dụ ngắn, và ý nghĩa vận hành.

Nếu cần xem implementation chi tiết thì mở trực tiếp file trong `src/cfdlab/orchestrator/`.
