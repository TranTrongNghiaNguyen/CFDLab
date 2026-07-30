# Aero External Flow Adapter/Journal Pack

Mục tiêu: tạo một bộ mẫu chuyên sâu cho bài toán khí động học ngoài quanh cánh/airfoil/wing.

Pipeline mẫu:

```text
CAD:       build123d/FreeCAD/NX journal -> wing.step
Meshing:   Gmsh/ICEM/OpenFOAM blockMesh -> mesh.su2 / mesh.cas / OpenFOAM polyMesh
Solving:   SU2 / Fluent / OpenFOAM simpleFoam
Post:      ParaView / Tecplot -> contour.png + polar metrics
```

Các file này là **template tham chiếu**. CFDLab Orchestrator sẽ render hoặc truyền tham số vào chúng rồi gọi phần mềm ngoài. CFDLab không tự CAD/mesh/solve.

## Tham số thường dùng

```toml
[parameters.geometry]
airfoil = "NACA0012"
chord = 1.0
span = 0.3
sweep_deg = 15.0
twist_deg = -2.0
aoa = 2.0

[parameters.mesh]
farfield_radius = 20.0
size = 0.02
wall_size = 0.001
boundary_layer_first_cell = 1e-5
boundary_layer_layers = 20

[parameters.physics]
reynolds = 1000000.0

[parameters.solve]
mach = 0.3
iterations = 1000
cfl = 5.0

[parameters.resources]
ranks = 8
```

## Cách dùng nhanh

1. Copy cả thư mục này vào case của bạn.
2. Chỉnh `project.aero.toml` cho đúng đường dẫn phần mềm.
3. Chạy `--doctor`.
4. Chạy `--run`.
5. Vào REPL dùng `set geometry.aoa 4.0`, `set mesh.size 0.01`, `watch`.
