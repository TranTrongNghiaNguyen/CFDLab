# CFDLab Orchestrator Adapter/Journal Templates

Thư mục này chứa các adapter/journal mẫu chuyên sâu để CFDLab Orchestrator gọi phần mềm ngoài. Nguyên tắc thiết kế:

- CFDLab chỉ điều phối, render tham số, gọi command và quản lý artifact/state.
- CAD/mesh/solve/post do backend ngoài thực hiện.
- Mỗi template có hợp đồng input/output rõ ràng để hot-reload biết node nào cần chạy lại.

## Packs hiện có

| Pack | Bài toán | Backend mẫu |
| --- | --- | --- |
| `aero_external_flow/` | Khí động học ngoài quanh cánh/airfoil/wing | build123d, FreeCAD, NX, Gmsh, ICEM, SU2, Fluent, ParaView, Tecplot |
| `internal_flow/` | Dòng chảy trong duct/nozzle/manifold | build123d, Fluent, OpenFOAM |
| `structural_fea/` | Kết cấu tĩnh bracket/panel/rib | Abaqus, Nastran |

## Cách nối vào orchestrator

1. Copy pack vào workspace case.
2. Chỉnh file `project.*.toml` hoặc tự tạo backend command:

```toml
[backends.my_backend]
command = ["solver_exe", "--input", "{artifacts.input}", "--param", "{physics.reynolds}"]
```

3. Khai báo node:

```toml
[[nodes]]
id = "solve"
stage = "solve"
backend = "my_backend"
depends_on = ["mesh"]
watches = ["solve", "physics"]
```

4. Khi sửa tham số hoặc file template, hot-reload chỉ chạy lại các node bị ảnh hưởng.

## Lưu ý production

Các journal thương mại như NX/ICEM/Fluent/Abaqus/Nastran thường phụ thuộc version, license và workflow nội bộ. Vì vậy template ở đây cung cấp contract, biến môi trường, command-line pattern và skeleton chuyên sâu; khi dùng thật cần ghi lại journal từ phần mềm của bạn rồi thay phần TODO bằng lệnh chính xác của version đang dùng.
