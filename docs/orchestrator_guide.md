# CFDLab CAE Orchestrator — Hướng dẫn sử dụng / User Guide

> Song ngữ Tiếng Việt + English. Phần Tiếng Việt trước, English section below.

---

# PHẦN 1 — TIẾNG VIỆT

## 1. CFDLab Orchestrator là gì?

CFDLab Orchestrator là một công cụ chạy trên terminal, đóng vai trò **người điều phối
(orchestrator)** cho các phần mềm kỹ thuật (CAE): CAD, chia lưới (mesh), giải (solver)
và hậu xử lý (post-processing).

Điểm mấu chốt cần nhớ:

- CFDLab **không tự vẽ CAD, không tự chia lưới, không tự giải**. Nó chỉ **gọi lệnh**
  và **truyền tham số** cho các phần mềm bên ngoài (Gmsh, SU2, FreeCAD, ParaView, ...).
- Bạn chỉ cần **nhập tham số**, CFDLab sẽ ghép tham số vào dòng lệnh rồi chạy phần mềm
  tương ứng.
- Mọi phần mềm được **cắm-rút (plug-and-play)** thông qua một file cấu hình `.toml`.
  Muốn thêm phần mềm thì viết dòng lệnh của nó; muốn bỏ thì xóa dòng đó. Không cần
  sửa code CFDLab.
- Có cơ chế **hot-reload**: khi bạn sửa tham số (gõ trên terminal hoặc sửa file), hệ
  thống chỉ chạy lại đúng các bước bị ảnh hưởng — giống ANSYS Workbench.

## 2. Yêu cầu

- Python 3.12 trở lên.
- Các phần mềm CAE mà bạn muốn dùng (Gmsh, SU2, FreeCAD, ...) phải được cài sẵn và
  nằm trong PATH (hoặc bạn khai báo đường dẫn tuyệt đối trong file cấu hình).

CFDLab không đi kèm bất kỳ phần mềm CAE nào — bạn tự cài chúng.

## 3. Cài đặt & chạy nhanh

### Mở máy lên bắt đầu phiên làm việc

Mỗi lần mở máy hoặc mở terminal mới, anh chạy:

```bash
cd /home/nghia/Research/CFDLab
export PYTHONPATH=src
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml
```

Khi terminal hiện `cfdlab>`, bắt đầu dùng các lệnh:

```text
doctor                  # kiểm tra phần mềm/backend
presets                 # xem mẫu backend có sẵn
preset gmsh-step-3d     # lấy mẫu TOML cho Gmsh 3D
run                     # chạy workflow
set mesh.size 0.005     # đổi tham số, tự chạy lại phần phụ thuộc
autoreload              # xem trạng thái hot-reload nền (mặc định: on)
save                    # lưu tham số
exit                    # thoát
```

Nếu dùng case thật của anh:

```bash
cd /home/nghia/Research/CFDLab
PYTHONPATH=src python3 -m cfdlab.orchestrator /duong/dan/toi/case/project.toml
```

Từ thư mục gốc dự án:

```bash
export PYTHONPATH=src
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml
```

`project.toml` mẫu dùng lệnh `echo` để bạn thử ngay mà không cần cài phần mềm nào.

Chạy một lần rồi thoát (không vào chế độ tương tác):

```bash
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml --run
```

Kiểm tra các phần mềm đã khai báo có tồn tại không:

```bash
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml --doctor
```

## 4. Cấu trúc file dự án (`.toml`)

Một file dự án gồm 3 phần: `[parameters]`, `[workflow]`, `[backends]`.

```toml
# 1) THAM SỐ: giá trị bạn sẽ nhập/chỉnh
[parameters.geometry]
length = 1.0
height = 0.2

[parameters.mesh]
size = 0.01

[parameters.solve]
mach = 0.3
iterations = 500

[parameters.post]
format = "vtk"

# 2) QUY TRÌNH: mỗi giai đoạn dùng backend nào
[workflow]
cad = "cad_backend"
mesh = "mesh_backend"
solve = "solver_backend"
post = "post_backend"

# 3) BACKEND: dòng lệnh thực thi của từng phần mềm
[backends.cad_backend]
command = ["FreeCADCmd", "model.py", "--length", "{geometry.length}"]

[backends.mesh_backend]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]

[backends.solver_backend]
command = ["SU2_CFD", "case.cfg"]

[backends.post_backend]
command = ["pvpython", "report.py", "--format", "{post.format}"]
```

### Cách chèn tham số vào lệnh

Dùng cú pháp `{nhóm.tên}`, ví dụ `{mesh.size}`. CFDLab sẽ thay bằng giá trị trong
`[parameters]` trước khi chạy.

- Định dạng số cũng được: `{mesh.size:.4f}` → `0.0100`.
- Lệnh **không chạy qua shell**, nên giá trị tham số không bao giờ bị hiểu nhầm là mã
  shell (an toàn, không lo command injection).

### Tùy chọn nâng cao cho backend

```toml
[backends.solver_backend]
command = ["SU2_CFD", "case.cfg"]
cwd = "solve"                       # thư mục làm việc (tương đối so với file .toml)
environment = { OMP_NUM_THREADS = "8" }  # biến môi trường thêm
timeout = 3600.0                    # giây; quá hạn thì CFDLab kill tiến trình
retries = 2                         # chạy lại tối đa 2 lần nếu lệnh thất bại
retry_delay = 5.0                   # chờ 5 giây giữa các lần thử
```

`timeout` chống treo vô hạn (solver phân kỳ, license server không trả lời).
`retries` dùng cho lỗi tạm thời (license bận, NFS chậm) — không dùng để che lỗi
cấu hình, vì lệnh sai thì chạy lại bao nhiêu lần cũng sai.


## 5. Bốn giai đoạn và quan hệ phụ thuộc

Thứ tự chuẩn: **CAD → Mesh → Solve → Post**.

Khi một tham số thay đổi, CFDLab chỉ chạy lại các giai đoạn phía sau bị ảnh hưởng:

| Bạn sửa tham số nhóm | Các giai đoạn chạy lại |
|----------------------|------------------------|
| `geometry` (CAD)     | CAD, Mesh, Solve, Post |
| `mesh`               | Mesh, Solve, Post      |
| `solve`              | Solve, Post            |
| `post`               | Post                   |

Bạn không bắt buộc phải khai báo cả 4 giai đoạn — chỉ cần khai báo những cái bạn dùng.

### Các stage có chạy độc lập được không?

Có. CAD, Meshing, Solving và Post-processing **có thể hoạt động độc lập** nếu bạn khai
báo backend và dữ liệu đầu vào phù hợp cho stage đó.

Ví dụ:

- Chỉ chạy CAD:

```toml
[workflow]
cad = "freecad"

[backends.freecad]
command = ["FreeCADCmd", "make_geometry.py", "--output", "model.step"]
```

- Chỉ chạy meshing, dùng file CAD đã có sẵn:

```toml
[parameters.mesh]
input_cad = "existing_model.step"
mesh_file = "mesh.su2"
size = 0.01

[workflow]
mesh = "gmsh"

[backends.gmsh]
command = ["gmsh", "{mesh.input_cad}", "-clmax", "{mesh.size}", "-3", "-o", "{mesh.mesh_file}"]
```

- Chỉ chạy solver, dùng mesh đã có sẵn:

```toml
[parameters.solve]
config = "case.cfg"

[workflow]
solve = "su2"

[backends.su2]
command = ["SU2_CFD", "{solve.config}"]
```

- Chỉ chạy post-processing, dùng kết quả solver đã có sẵn:

```toml
[parameters.post]
format = "vtk"

[workflow]
post = "paraview"

[backends.paraview]
command = ["pvpython", "postprocess.py", "--format", "{post.format}"]
```

Kết luận: pipeline đầy đủ là CAD → Mesh → Solve → Post, nhưng CFDLab không ép buộc bạn
phải dùng đủ pipeline. Bạn có thể dùng từng module độc lập, hoặc dùng bất kỳ tổ hợp nào:
CAD-only, Mesh-only, Solve-only, Post-only, CAD+Mesh, Mesh+Solve, Solve+Post, v.v.

## 6. Các lệnh trong chế độ tương tác (REPL)

Sau khi chạy, bạn sẽ thấy dấu nhắc `cfdlab>`. Các lệnh:

| Lệnh | Ý nghĩa |
|------|---------|
| `set nhóm.tên GIÁ_TRỊ` | Đặt lại một tham số; các giai đoạn phụ thuộc tự chạy lại |
| `show` | In toàn bộ cây tham số |
| `show mesh.size` | In một giá trị cụ thể |
| `params` | In toàn bộ tham số (giống `show` không tham số) |
| `status` | Cho biết giai đoạn nào đang "dirty" (cần chạy lại) |
| `run` | Chạy các giai đoạn đang dirty |
| `run cad mesh` | Ép chạy các giai đoạn được chỉ định |
| `run -j 4` | Chạy song song 4 tiến trình cho các node độc lập trong cùng một lớp |
| `resume [-j N]` | Tiếp tục một lần chạy bị ngắt; giữ nguyên phần đã xong |
| `loop [id]` | Lặp một nhóm `[[loops]]`: FSI/CHT hai chiều hoặc transient |
| `history` | Xem lệnh đã chạy, mã trả về, thời gian, digest của file xuất ra |
| `history mesh` | Xem lịch sử của một node cụ thể |
| `artifacts` | Xem file đầu vào/đầu ra đã khai báo của từng node |
| `graph` | Xem các node và quan hệ phụ thuộc |
| `backends` | Hiện mỗi giai đoạn đang dùng backend nào |
| `doctor` | Kiểm tra từng phần mềm đã khai báo có tìm thấy không, và tham số nào ngoài khoảng đơn vị |
| `units` | Xem khai báo `[units]`, giá trị đang sống, và khoảng cho phép |
| `presets` | Liệt kê mẫu backend có sẵn: FreeCAD, Gmsh, SU2, OpenFOAM, ParaView |
| `preset NAME` | In TOML snippet cho một preset, ví dụ `preset gmsh-step-3d` |
| `sweep out.csv` | Chạy parametric study/DOE và ghi kết quả CSV |
| `save` | Ghi các tham số hiện tại ngược lại file `.toml` |
| `autoreload [on\|off]` | Bật/tắt hot-reload nền (mặc định đã bật) |
| `watch` | Hot-reload ở tiền cảnh: theo dõi file tới khi nhấn Ctrl+C |
| `help` | Liệt kê tất cả lệnh |
| `exit` / `quit` | Thoát |

### Ví dụ giá trị cho `set`

- Số: `set mesh.size 0.004`
- Số nguyên: `set solve.iterations 1000`
- Chuỗi: `set post.format vtk`
- Danh sách/JSON: `set solve.ranks 8`

Giá trị được đọc theo kiểu JSON; nếu không phải JSON hợp lệ thì được coi là chuỗi.


## 7. Backend presets — dùng mẫu có sẵn

Nếu chưa nhớ command của Gmsh/SU2/OpenFOAM/ParaView, vào REPL gõ:

```text
presets
preset gmsh-step-3d
preset su2-mpi
```

`presets` liệt kê mẫu backend. `preset NAME` in đoạn TOML để copy vào project. Sau đó bạn sửa đường dẫn, input/output file, và parameters cho đúng case thật.

Preset hiện có: `freecad-step`, `gmsh-step-3d`, `gmsh-geo-2d`, `su2-serial`, `su2-mpi`, `openfoam-simplefoam`, `openfoam-pimplefoam`, `paraview-pvpython`.

## 8. Sweep / DOE / chạy nhiều case

Thêm vào `project.toml`:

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

[scheduler]
workers = 4
```

Chạy:

```bash
python3 -m cfdlab.orchestrator project.toml --sweep results.csv
```

Hoặc trong REPL: `sweep results.csv`.

### Lấy metric từ file kết quả của solver

Có hai cách khai báo `[[metrics]]`:

* `pattern` — regex quét stdout của chương trình (một nhóm bắt số).
* `source` + `column` — đọc một cột trong file CSV mà solver tự ghi.

Với hệ số khí động, hãy dùng `source`/`column`. Bảng in trên màn hình được định dạng cho người đọc và đổi layout giữa các phiên bản, còn `history.csv` thì không:

```toml
[[metrics]]
name = "CL"
source = "history.csv"
column = "CL"
occurrence = "last"    # giá trị đã hội tụ
```

Đường dẫn `source` tính theo thư mục làm việc của backend `solve` — nơi chương trình đó ghi file. Nếu case chết trước khi ghi file, metric trả về rỗng và hàng vẫn được ghi, nên một sweep dài không mất toàn bộ kết quả vì một case lỗi.

Khi metric đọc file, sweep tự động chạy **một case tại một thời điểm** và trích số ngay sau mỗi case, vì các case dùng chung một thư mục và ghi đè cùng tên file. Chạy song song sẽ cho ra bảng trông như đã hội tụ nhưng mọi hàng đều mang số của case cuối. Metric dạng `pattern` không bị giới hạn này và vẫn chạy song song theo `[scheduler] workers`.


## 9. Cơ chế hot-reload (giống Workbench)

Có 3 cách kích hoạt chạy lại:

1. **Gõ `set` trong terminal** → CFDLab cập nhật tham số trong bộ nhớ và chạy lại ngay
   các giai đoạn phụ thuộc.
2. **Chỉ cần sửa và lưu file `.toml`** → autoreload **mặc định đã bật**, chạy ở luồng
   nền. Bạn không cần gõ lệnh gì: CFDLab phát hiện file thay đổi, nạp lại cấu hình mới
   (kể cả backend mới) và chạy lại các giai đoạn dirty; kết quả được in ra terminal
   ngay khi xong. Tắt/bật bằng `autoreload off` / `autoreload on`.
3. **Gõ `watch`** → hot-reload ở tiền cảnh, chặn dấu nhắc và chỉ in kết quả reload cho
   tới khi bạn nhấn `Ctrl+C`. Dùng khi muốn theo dõi tập trung một chuỗi thay đổi.

Nếu file TOML bị sai cú pháp khi lưu, autoreload in lỗi rồi tiếp tục chạy — phiên làm
việc không chết.

Phần mềm bên ngoài **không bị khởi động lại toàn bộ hệ thống** — CFDLab chỉ gọi lại
đúng lệnh cần thiết.

## 10. Ví dụ thực tế: nối SU2

Xem file `examples/orchestrator/project.su2.toml`. Nối SU2 chỉ là viết dòng lệnh:

```toml
[workflow]
solve = "su2"

# Chạy tuần tự (serial):
[backends.su2]
command = ["SU2_CFD", "case.cfg"]

# Chạy song song qua MPI:
[backends.su2]
command = ["mpirun", "-np", "{solve.ranks}", "SU2_CFD", "case.cfg"]
```

Muốn SU2 dùng lưới do giai đoạn mesh tạo ra, hãy trỏ tới file lưới đó trong `case.cfg`
(khóa `MESH_FILENAME` của SU2). CFDLab không sửa file của SU2; nó chỉ chạy SU2 với
cấu hình bạn cung cấp.

## 11. Quy trình làm việc điển hình

```
1. Copy project.toml (hoặc project.su2.toml) vào thư mục case của bạn.
2. Sửa [backends] cho trỏ đúng phần mềm bạn có; sửa [parameters] cho đúng bài toán.
3. Chạy: python3 -m cfdlab.orchestrator project.toml
4. Gõ `doctor` để chắc chắn mọi phần mềm được tìm thấy.
5. Gõ `run` để chạy toàn bộ pipeline lần đầu.
6. Gõ `set mesh.size 0.005` để thử tham số mới — chỉ mesh/solve/post chạy lại.
7. Hài lòng thì gõ `save` để lưu tham số vào file.
8. Gõ `exit` để thoát.
```

## 12. Xử lý sự cố

| Hiện tượng | Nguyên nhân & cách xử lý |
|-----------|--------------------------|
| `doctor` báo `missing` | Phần mềm chưa cài hoặc không trong PATH. Cài đặt, hoặc dùng đường dẫn tuyệt đối trong `command`. |
| `No value supplied for '{...}'` | Bạn dùng `{nhóm.tên}` trong lệnh nhưng chưa khai báo tham số đó trong `[parameters]`. |
| Giai đoạn `failed (mã)` | Bản thân phần mềm bên ngoài trả về lỗi. Đọc phần stdout/stderr in ra để biết lý do. |
| `Configure at least one workflow stage` | File thiếu mục `[workflow]` hợp lệ. |

## 11. Cách nối phần mềm đã cài vào CFDLab Orchestrator

Phần này giải thích rõ: **sau khi bạn cài một phần mềm CAE, làm sao để CFDLab gọi được
phần mềm đó?**

CFDLab không tự động "biết" Gmsh, SU2, FreeCAD hay ParaView. Bạn phải nối chúng bằng
cách khai báo **dòng lệnh terminal** trong file `.toml`.

Nói đơn giản:

```text
Bạn cài phần mềm → lấy tên lệnh chạy trên terminal → đưa tên lệnh đó vào [backends]
→ gán backend đó vào [workflow] → chạy doctor → chạy run
```

### 11.0. Cài xong SU2 (hoặc phần mềm khác) rồi thì "cắm" vào hệ thống thế nào?

Đây là câu hỏi quan trọng nhất, nên trả lời thẳng:

**CFDLab KHÔNG tự động dò tìm phần mềm trên máy bạn.** Bạn phải "chỉ" cho nó biết bằng
cách viết tên lệnh (hoặc đường dẫn) vào file `.toml`. Nhưng trong đa số trường hợp,
bạn **chỉ cần gõ đúng tên lệnh, KHÔNG cần nhập đường dẫn đầy đủ**.

Vì sao? Khi bạn cài SU2, trình cài đặt thường tự thêm `SU2_CFD` vào biến môi trường
`PATH` của hệ điều hành. Khi CFDLab chạy lệnh `SU2_CFD`, chính hệ điều hành sẽ tìm file
đó trong `PATH`. CFDLab **mượn** cơ chế này của hệ điều hành, chứ không tự dò.

Có đúng 2 trường hợp:

**Trường hợp 1 — Phần mềm đã nằm trong PATH (phổ biến nhất)**

Mở terminal, gõ thử:

```bash
SU2_CFD --help
```

Nếu chạy được (không báo `command not found`) → SU2 đã trong PATH. Bạn chỉ cần viết
**tên lệnh**, không cần path:

```toml
[workflow]
solve = "su2"

[backends.su2]
command = ["SU2_CFD", "case.cfg"]
```

Xong. Đây đúng là ý "chỉ cần viết file vận hành là nó tự chạy" — với điều kiện SU2 đã
nằm trong PATH.

**Trường hợp 2 — Phần mềm KHÔNG nằm trong PATH**

Nếu gõ `SU2_CFD --help` mà báo `command not found`, bạn phải tìm đường dẫn tuyệt đối:

```bash
find / -name "SU2_CFD" 2>/dev/null
```

Giả sử kết quả là `/opt/SU2/bin/SU2_CFD`, thì viết:

```toml
[backends.su2]
command = ["/opt/SU2/bin/SU2_CFD", "case.cfg"]
```

**Kiểm tra CFDLab đã "thấy" phần mềm chưa**

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --doctor
```

- `ok`  → CFDLab tìm được phần mềm, cắm thành công.
- `missing` → chưa thấy; thêm phần mềm vào PATH hoặc dùng đường dẫn tuyệt đối như trên.

Tóm lại: **bạn khai báo tên lệnh → CFDLab nhờ hệ điều hành tìm qua PATH**. Chỉ khi PATH
không có thì mới cần path tuyệt đối. Dùng `doctor` để chắc chắn đã cắm đúng trước khi
chạy thật.

### 11.1. Khái niệm quan trọng: executable, command, backend, workflow


| Khái niệm | Nghĩa là gì? | Ví dụ |
|----------|--------------|-------|
| Executable | Tên chương trình chạy được từ terminal | `gmsh`, `SU2_CFD`, `FreeCADCmd`, `pvpython` |
| Command | Toàn bộ lệnh để chạy phần mềm | `gmsh model.step -3 -o mesh.su2` |
| Backend | Một phần mềm hoặc một script mà CFDLab sẽ gọi | backend `gmsh`, backend `su2` |
| Workflow | Stage nào dùng backend nào | `mesh = "gmsh"`, `solve = "su2"` |

CFDLab chỉ cần `command`. Nếu `command` chạy được trong terminal thì CFDLab cũng gọi
được.

### 11.2. Quy trình nối một phần mềm mới — từng bước thật rõ

Giả sử bạn vừa cài Gmsh, SU2, FreeCAD hoặc một solver riêng.

#### Bước 1 — Tìm lệnh chạy của phần mềm

Mở terminal và thử:

```bash
gmsh --version
SU2_CFD --help
FreeCADCmd --version
pvpython --version
```

Nếu chạy được, tên executable chính là:

```text
gmsh
SU2_CFD
FreeCADCmd
pvpython
```

Nếu báo `command not found`, bạn có 2 cách:

1. Thêm thư mục chứa phần mềm vào `PATH`.
2. Hoặc dùng đường dẫn tuyệt đối trong TOML, ví dụ:

```toml
command = ["/usr/bin/gmsh", "model.step", "-3", "-o", "mesh.su2"]
command = ["/opt/SU2/bin/SU2_CFD", "case.cfg"]
```

#### Bước 2 — Biến dòng lệnh terminal thành mảng TOML

Nếu ngoài terminal bạn chạy:

```bash
gmsh model.step -clmax 0.01 -3 -o mesh.su2
```

thì trong CFDLab bạn viết thành:

```toml
[backends.gmsh]
command = ["gmsh", "model.step", "-clmax", "0.01", "-3", "-o", "mesh.su2"]
```

Quy tắc: mỗi phần của dòng lệnh là một chuỗi riêng trong mảng `command`.

#### Bước 3 — Thay số cố định bằng tham số CFDLab

Thay vì ghi cứng `0.01`, dùng `{mesh.size}`:

```toml
[parameters.mesh]
size = 0.01

[backends.gmsh]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]
```

Khi chạy, CFDLab tự thay `{mesh.size}` thành `0.01`.

#### Bước 4 — Gán backend vào workflow

Nếu backend dùng cho meshing:

```toml
[workflow]
mesh = "gmsh"
```

Nếu backend dùng cho solver:

```toml
[workflow]
solve = "su2"
```

Tên bên phải phải trùng với tên trong `[backends.<tên>]`.

Ví dụ:

```toml
[workflow]
mesh = "gmsh"

[backends.gmsh]
command = ["gmsh", "model.step", "-3", "-o", "mesh.su2"]
```

#### Bước 5 — Kiểm tra kết nối bằng doctor

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --doctor
```

Nếu thấy `ok`, CFDLab tìm được executable.

Nếu thấy `missing`, nghĩa là executable đầu tiên trong `command` không tìm thấy:

```toml
command = ["gmsh", ...]
# CFDLab kiểm tra `gmsh`
```

Cách sửa: cài phần mềm, thêm vào PATH, hoặc đổi sang đường dẫn tuyệt đối.

#### Bước 6 — Chạy thử

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --run
```

Hoặc mở terminal tương tác:

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml
```

Trong `cfdlab>` gõ:

```text
doctor
run
set mesh.size 0.005
save
```

### 11.3. Nối CAD software

CAD stage thường nhận tham số hình học và xuất file CAD như `.step`, `.iges`, `.stl`.

#### Ví dụ nối FreeCADCmd

Bạn cần có một script CAD, ví dụ `make_geometry.py`, tự bạn viết cho FreeCAD. Script
này nhận tham số và xuất `model.step`.

File `project.toml`:

```toml
[parameters.geometry]
length = 1.0
height = 0.2
output = "model.step"

[workflow]
cad = "freecad"

[backends.freecad]
command = [
  "FreeCADCmd",
  "make_geometry.py",
  "--length", "{geometry.length}",
  "--height", "{geometry.height}",
  "--output", "{geometry.output}",
]
```

Ý nghĩa:

- CFDLab không vẽ hình.
- CFDLab chỉ chạy: `FreeCADCmd make_geometry.py --length 1.0 --height 0.2 --output model.step`.
- Việc tạo hình nằm trong `make_geometry.py` và FreeCAD.

### 11.4. Nối meshing software

Meshing stage thường nhận file CAD và xuất mesh.

#### Ví dụ nối Gmsh với file STEP

```toml
[parameters.mesh]
input = "model.step"
size = 0.01
output = "mesh.su2"

[workflow]
mesh = "gmsh"

[backends.gmsh]
command = [
  "gmsh",
  "{mesh.input}",
  "-clmax", "{mesh.size}",
  "-3",
  "-o", "{mesh.output}",
]
```

CFDLab sẽ gọi:

```bash
gmsh model.step -clmax 0.01 -3 -o mesh.su2
```

#### Ví dụ nối Gmsh với file GEO

```toml
[parameters.mesh]
size = 0.01
output = "mesh.msh"

[workflow]
mesh = "gmsh"

[backends.gmsh]
command = [
  "gmsh",
  "case.geo",
  "-setnumber", "mesh_size", "{mesh.size}",
  "-3",
  "-o", "{mesh.output}",
]
```

### 11.5. Nối solver

Solver stage thường nhận file cấu hình solver. File cấu hình đó tự trỏ tới mesh.

#### Ví dụ nối SU2

```toml
[parameters.solve]
config = "case.cfg"
ranks = 4

[workflow]
solve = "su2"

[backends.su2]
command = ["SU2_CFD", "{solve.config}"]
```

Chạy song song:

```toml
[backends.su2]
command = ["mpirun", "-np", "{solve.ranks}", "SU2_CFD", "{solve.config}"]
```

Trong file `case.cfg` của SU2, bạn phải tự trỏ tới mesh:

```text
MESH_FILENAME= mesh.su2
```

CFDLab không sửa `case.cfg`; CFDLab chỉ gọi SU2.

#### Ví dụ nối OpenFOAM

OpenFOAM thường cần nhiều lệnh nối tiếp. Cách dễ nhất là tạo script `run_openfoam.sh`:

```bash
#!/usr/bin/env bash
set -e
blockMesh
snappyHexMesh -overwrite
simpleFoam
```

Sau đó trong TOML:

```toml
[workflow]
solve = "openfoam"

[backends.openfoam]
command = ["bash", "run_openfoam.sh"]
cwd = "openfoam_case"
```

`cwd = "openfoam_case"` nghĩa là CFDLab sẽ chạy script trong thư mục case OpenFOAM.

### 11.6. Nối post-processing

Post stage thường đọc kết quả solver và xuất ảnh, bảng, file VTK, CSV hoặc report.

#### Ví dụ nối ParaView qua pvpython

```toml
[parameters.post]
format = "vtk"

[workflow]
post = "paraview"

[backends.paraview]
command = [
  "pvpython",
  "postprocess.py",
  "--format", "{post.format}",
]
```

CFDLab sẽ gọi:

```bash
pvpython postprocess.py --format vtk
```

### 11.7. File mẫu hoàn chỉnh: FreeCAD → Gmsh → SU2 → ParaView

```toml
[parameters.geometry]
length = 1.0
height = 0.2
output = "model.step"

[parameters.mesh]
input = "model.step"
size = 0.01
output = "mesh.su2"

[parameters.solve]
config = "case.cfg"
ranks = 4

[parameters.post]
format = "vtk"

[workflow]
cad = "freecad"
mesh = "gmsh"
solve = "su2"
post = "paraview"

[backends.freecad]
command = ["FreeCADCmd", "make_geometry.py", "--length", "{geometry.length}", "--height", "{geometry.height}", "--output", "{geometry.output}"]

[backends.gmsh]
command = ["gmsh", "{mesh.input}", "-clmax", "{mesh.size}", "-3", "-o", "{mesh.output}"]

[backends.su2]
command = ["mpirun", "-np", "{solve.ranks}", "SU2_CFD", "{solve.config}"]

[backends.paraview]
command = ["pvpython", "postprocess.py", "--format", "{post.format}"]
```

### 11.8. Cách đổi backend mà không sửa code

Ví dụ bạn không muốn dùng Gmsh mà muốn dùng mesher khác tên `my_mesher`.

Chỉ cần đổi:

```toml
[workflow]
mesh = "my_mesher"

[backends.my_mesher]
command = ["my_mesher", "--input", "model.step", "--size", "{mesh.size}", "--output", "mesh.su2"]
```

Không cần sửa Python code.

### 11.9. Checklist nối phần mềm mới

Khi muốn nối phần mềm bất kỳ, làm đúng checklist này:

```text
[ ] 1. Tôi đã cài phần mềm.
[ ] 2. Tôi biết lệnh terminal để chạy phần mềm.
[ ] 3. Tôi chạy thử lệnh đó ngoài terminal thành công.
[ ] 4. Tôi tách dòng lệnh thành mảng `command = [...]` trong TOML.
[ ] 5. Tôi thay các giá trị cần chỉnh bằng `{parameters}`.
[ ] 6. Tôi khai báo backend trong `[backends.<tên>]`.
[ ] 7. Tôi gán stage trong `[workflow]`.
[ ] 8. Tôi chạy `--doctor` thấy `ok`.
[ ] 9. Tôi chạy `--run` thấy stage chạy thành công.
```

---

## 13. Khai báo đơn vị (`[units]`) — chặn lỗi đơn vị trước khi chạy

Sai đơn vị là loại lỗi tệ nhất trong CAE: Gmsh và SU2 **không báo lỗi gì cả**, chúng
chạy xong và cho ra một con số trông rất hợp lý nhưng sai. Nhập chord `250` khi hình
học tính bằng mét nghĩa là một cánh dài 250 m; nhập áp suất bằng bar khi solver đọc
pascal là sai 5 bậc độ lớn.

Khai báo đơn vị biến lớp lỗi đó thành một thông báo, **trước khi** bất kỳ phần mềm nào
được gọi:

```toml
[units]
"geometry.chord" = { unit = "m", min = 0.0 }
"solve.aoa" = { unit = "deg", min = -20.0, max = 20.0 }
"solve.pressure" = { unit = "Pa", min = 0.0 }
"solve.mach" = "-"                 # dạng ngắn: chỉ đơn vị, không có biên
```

Mục `[units]` là **tùy chọn**. Dự án không khai báo gì vẫn chạy y như trước, và chỉ
những tham số được khai báo mới bị kiểm tra.

### Nhập giá trị kèm đơn vị

Khi tham số đã khai báo, bạn có thể gõ giá trị bằng **bất kỳ đơn vị cùng chiều
(dimension)**; hệ thống tự quy đổi về đơn vị của dự án:

```text
cfdlab> set geometry.chord 250 mm     # tới CAD là 0.25 (dự án dùng m)
cfdlab> set solve.pressure 1 atm      # tới solver là 101325.0
cfdlab> set solve.temperature 20 degC # tới solver là 293.15 K (đổi affine, không phải nhân hệ số)
```

Giá trị khác chiều bị **từ chối** thay vì bị hiểu sai:

```text
cfdlab> set geometry.chord 250 deg
cannot set parameter: Cannot convert deg (angle) to m (length).
```

Giá trị ngoài khoảng đã khai báo cũng bị từ chối — không có lý do gì để đốt một lần
chạy solver dài cho một giá trị mà chính dự án nói là bất khả:

```text
cfdlab> set solve.aoa 45
cannot set parameter: solve.aoa = 45.0 deg is above the declared maximum 20.0 deg.
```

Không kèm đơn vị thì `set` hoạt động như cũ (số thuần).

### Xem và kiểm tra

Lệnh `units` liệt kê mọi khai báo cùng giá trị đang sống và khoảng cho phép:

```text
cfdlab> units
geometry.chord = 1.0 m  [0, +inf]
solve.aoa = 2.0 deg  [-20, 20]
solve.pressure = 101325.0 Pa  [0, +inf]
```

`doctor` giờ kiểm tra cả hai loại lỗi tiền-chạy: phần mềm thiếu, **và** tham số ngoài
khoảng. Phần mềm thiếu sẽ báo lỗi ngay lần chạy đầu, còn đơn vị sai thì không bao giờ
báo — nên nó thuộc về cùng bước kiểm tra này:

```text
cfdlab> doctor
[mesh] gmsh -> gmsh (ok: /usr/bin/gmsh)
[solve] su2 -> SU2_CFD (ok: /home/nghia/su2_install/bin/SU2_CFD)
[units] solve.aoa = 45.0 deg is above the declared maximum 20.0 deg.
```

Tham số được khai báo nhưng không có trong `[parameters]` cũng bị báo: đó thường là dấu
hiệu tham số đã bị đổi tên và khai báo kia đang không kiểm tra gì nữa.

### Các đơn vị hiểu được

| Chiều | Đơn vị |
|-------|--------|
| length | `m`, `cm`, `mm`, `in`, `ft` |
| angle | `rad`, `deg` |
| pressure | `Pa`, `kPa`, `MPa`, `bar`, `atm` |
| temperature | `K`, `degC` |
| velocity | `m/s`, `km/h`, `kn` |
| density | `kg/m^3` |
| viscosity | `Pa*s` |
| time | `s` |
| không chiều | `-` |

## 14. Log trực tiếp — theo dõi solver đang chạy

Một lần mesh hay solve có thể chạy rất lâu mà terminal không hiện gì, vì output của
chương trình chỉ in ra sau khi nó kết thúc. Bây giờ mỗi stage/node ghi stdout và stderr
**ngay khi chúng được sinh ra** vào `logs/` trong thư mục dự án:

```text
logs/mesh.out.log    logs/mesh.err.log
logs/solve.out.log   logs/solve.err.log
```

Mở một terminal thứ hai và theo dõi tiến trình thật:

```bash
tail -f logs/solve.out.log
```

Nội dung log vẫn được trả về trong `result.stdout` như cũ, nên việc trích metric từ
stdout không thay đổi. Khi một stage bị timeout, dòng `Timed out ...` cũng được ghi vào
file log bạn đang `tail`, chứ không mất đi.

Trong `sweep`/`converge`/`optimize`, mỗi case có `logs/` riêng trong thư mục case của
nó:

```text
runs/sweep-20260730-160004/case_0000_.../logs/solve.out.log
runs/sweep-20260730-160004/case_0001_.../logs/solve.out.log
```

Nhờ vậy một batch chạy song song vẫn debug được: log của case này không bị case khác
ghi đè.

---

## 15. `resume` — tiếp tục một lần chạy bị ngắt

Mất điện, Ctrl+C, hay solver chết lúc 3 giờ sáng: mở lại phần mềm thì tiến trình mới
mặc định coi như **chưa có gì được làm**, và nó sẽ chia lưới lại từ đầu dù mesh đã xong
tám tiếng trước. Lệnh `resume` thay giả định đó bằng bằng chứng đã ghi trong
`.cfdlab/orchestrator-state.json`.

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml            # rồi gõ: resume
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --resume   # chạy một lần rồi thoát
```

Một node bị coi là **stale** (phải chạy lại) khi:

- chưa có bản ghi thành công nào, hoặc
- signature đã đổi (tham số, lệnh, input deck khác trước), hoặc
- file nó đã tạo ra **không còn đúng digest** — bị xóa hay bị sửa tay.

`resume` chạy các node stale **cộng toàn bộ node phía sau chúng**, vì một mesh làm lại
thì kết quả solve dựa trên mesh cũ không còn giá trị.

```text
cfdlab> resume
resuming from: solve
[solve] ok: SU2_CFD case.cfg
```

Nếu không còn gì phải làm, lệnh nói rõ chứ không chạy lại vô ích:

```text
cfdlab> resume
nothing to resume; every node's recorded work still matches the project.
```

Ví dụ thực tế: xóa tay file `mesh.su2` thì `resume` báo stale là `mesh, solve` — mesh vì
sản phẩm của nó biến mất, solve vì file nó tiêu thụ không còn tồn tại. Node `cad` phía
trên không bị chạm tới.

`resume` cần dự án khai báo `[[nodes]]`, vì bản ghi trạng thái là theo từng node. Dự án
kiểu `[workflow]` cũ sẽ được thông báo điều này thay vì chạy sai.

Có thể kèm `-j N` để chạy song song như `run`: `resume -j 4`.

---

## 16. `[[loops]]` — FSI/CHT hai chiều và transient marching

Một graph phụ thuộc chạy **một lượt**, từ trên xuống. Đủ cho chuỗi một chiều
(CAD → mesh → solve), nhưng không diễn tả được hai bài toán chính của CAE nghiêm túc:

- **Coupling hai chiều (FSI, CHT).** Dòng chảy làm kết cấu biến dạng, kết cấu đổi biên
  của dòng chảy, và phải giải lại **cặp** đó đến khi mặt tiếp xúc thôi thay đổi.
- **Transient marching.** Một nghìn bước thời gian là cùng một nhóm node chạy một nghìn
  lần, mỗi bước tăng một biến đếm mà solver đọc.

Ranh giới trách nhiệm cần nói rõ: **CFDLab không nội suy giữa hai lưới và không tự tính
residual mặt tiếp xúc.** Công cụ coupling (preCICE, ANSYS System Coupling, MpCCI) làm
việc truyền dữ liệu và **ghi residual ra file**; CFDLab đọc con số đó, so với ngưỡng dự
án khai báo, và quyết định duy nhất một điều: *chạy lại nhóm node, hay dừng*.

### Khai báo một vòng lặp FSI

```toml
[[loops]]
id = "fsi"
nodes = ["fluid", "transfer", "solid"]
max_iterations = 20
counter = "solve.coupling_step"   # tùy chọn: pass thứ mấy

[loops.until]
name = "interface_residual"
source = "coupling/residual.csv"  # file do coupling tool ghi
column = "residual"
below = 0.001
occurrence = "last"
```

Chạy:

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --loop        # hoặc gõ: loop
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --loop fsi    # chọn loop cụ thể
```

```text
loop 'fsi': fluid, transfer, solid — until interface_residual <= 0.001 (max 20)
  [1] interface_residual = 0.1
  [2] interface_residual = 0.01
  [3] interface_residual = 0.001
converged: interface_residual <= 0.001 reached at iteration 3
performed 3 iteration(s)
interface_residual history: 0.1, 0.01, 0.001
```

Pass 4 không chạy: đạt ngưỡng thì dừng ngay.

### Transient marching — bỏ `[loops.until]`

Không có `until` thì vòng lặp chạy đúng `max_iterations` lần, không kiểm tra hội tụ:

```toml
[[loops]]
id = "transient"
nodes = ["solve", "post"]
max_iterations = 1000
counter = "solve.step"
```

`counter` là cách bước thời gian đi vào input deck của chương trình: mỗi pass, CFDLab đặt
tham số đó bằng số pass, nên `{solve.step}` trong lệnh hoặc template luôn đúng bước hiện tại.

### Vì sao vòng lặp không cần chu trình trong graph

Các node trong loop vẫn là một DAG bình thường (fluid → transfer → solid). Phần "vòng" là
**sự lặp lại** của cả chuỗi, việc của loop chứ không phải của graph. Vì vậy chu trình trong
`depends_on` **vẫn là lỗi** — nó gần như luôn là gõ sai, chứ không phải ý muốn lặp.

### Bốn kết cục, mỗi cái được báo rõ

| Kết cục | Ý nghĩa |
|---------|---------|
| `converged: ... reached at iteration N` | Đạt ngưỡng, dừng ở pass N |
| `NOT converged: reached max_iterations=N` | Hết cap mà chưa đạt — case phân kỳ, và anh **được báo**, không nhận kết quả trông như đã xong |
| `NOT converged: iteration N failed` | Một pass thất bại; lặp tiếp trên một solve lỗi là vô nghĩa |
| `NOT converged: cannot read '<metric>'` | Không đọc được số; một ngưỡng không bao giờ thấy số sẽ âm thầm đốt hết mọi iteration |

Điểm quan trọng của mục thứ hai: `max_iterations` là **cầu chì**, không phải mục tiêu. Đạt
cap nghĩa là chưa hội tụ, và CFDLab nói thẳng thay vì trả về thứ trông giống kết quả tốt.

Mỗi pass đều **chạy lại thật** các node, dù tham số không đổi. Cơ chế bỏ qua việc đã làm
(dùng cho `run`/`resume`) bị tắt trong loop — nếu không, pass 2 sẽ bị bỏ qua và vòng lặp
quay vòng mà nghiệm không tiến triển, nhưng vẫn báo thành công.

---

# PART 2 — ENGLISH


## 1. What is the CFDLab Orchestrator?

The CFDLab Orchestrator is a terminal tool that acts as an **orchestrator** for
engineering (CAE) software: CAD, meshing, solving, and post-processing.

Key ideas to remember:

- CFDLab **does not draw CAD, does not mesh, and does not solve** by itself. It only
  **runs commands** and **passes parameters** to external programs (Gmsh, SU2, FreeCAD,
  ParaView, ...).
- You simply **enter parameters**; CFDLab injects them into the command line and runs
  the matching program.
- Every program is **plug-and-play** through a `.toml` configuration file. To add a
  program, write its command line; to remove it, delete that line. No CFDLab code
  changes are needed.
- It offers **hot-reload**: when you change a parameter (typed in the terminal or edited
  in the file), the system re-runs only the affected stages — just like ANSYS Workbench.

## 2. Requirements

- Python 3.12 or newer.
- The CAE programs you want to use (Gmsh, SU2, FreeCAD, ...) must be installed and on
  PATH (or you provide their absolute paths in the config file).

CFDLab ships with no CAE software — you install those yourself.

## 3. Quick start

### Start a working session after turning on the machine

Every time you open a new terminal, run:

```bash
cd /home/nghia/Research/CFDLab
export PYTHONPATH=src
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml
```

When the terminal shows `cfdlab>`, start operating with:

```text
doctor                  # check software/backends
presets                 # list built-in backend templates
preset gmsh-step-3d     # print a Gmsh 3D TOML snippet
run                     # run the workflow
set mesh.size 0.005     # change a parameter and re-run dependent stages
autoreload              # show background hot-reload status (default: on)
save                    # persist parameters
exit                    # leave
```

For a real case, replace the sample file:

```bash
cd /home/nghia/Research/CFDLab
PYTHONPATH=src python3 -m cfdlab.orchestrator /path/to/case/project.toml
```

From the project root:

```bash
export PYTHONPATH=src
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml
```

The sample `project.toml` uses `echo` so you can try it immediately without installing
any software.

Run once and exit (no interactive mode):

```bash
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml --run
```

Check that the declared programs are found:

```bash
python3 -m cfdlab.orchestrator examples/orchestrator/project.toml --doctor
```

## 4. Project file structure (`.toml`)

A project file has three parts: `[parameters]`, `[workflow]`, `[backends]`.

```toml
# 1) PARAMETERS: values you will enter / adjust
[parameters.geometry]
length = 1.0
height = 0.2

[parameters.mesh]
size = 0.01

[parameters.solve]
mach = 0.3
iterations = 500

[parameters.post]
format = "vtk"

# 2) WORKFLOW: which backend serves each stage
[workflow]
cad = "cad_backend"
mesh = "mesh_backend"
solve = "solver_backend"
post = "post_backend"

# 3) BACKENDS: the command line for each program
[backends.cad_backend]
command = ["FreeCADCmd", "model.py", "--length", "{geometry.length}"]

[backends.mesh_backend]
command = ["gmsh", "model.step", "-clmax", "{mesh.size}", "-3", "-o", "mesh.su2"]

[backends.solver_backend]
command = ["SU2_CFD", "case.cfg"]

[backends.post_backend]
command = ["pvpython", "report.py", "--format", "{post.format}"]
```

### Injecting parameters into commands

Use the `{group.name}` syntax, e.g. `{mesh.size}`. CFDLab replaces it with the value
from `[parameters]` before running.

- Number formatting works too: `{mesh.size:.4f}` → `0.0100`.
- Commands **do not run through a shell**, so parameter values can never be interpreted
  as shell code (safe against command injection).

### Advanced backend options

```toml
[backends.solver_backend]
command = ["SU2_CFD", "case.cfg"]
cwd = "solve"                            # working directory (relative to the .toml file)
environment = { OMP_NUM_THREADS = "8" }  # extra environment variables
timeout = 3600.0                         # seconds; CFDLab kills the process past this
retries = 2                              # re-launch up to twice if the command fails
retry_delay = 5.0                        # wait 5 seconds between attempts
```

`timeout` guards against a hang (a diverging solver, an unresponsive license server).
`retries` is for transient failures (a busy license, a slow network share) — it is not a
way to hide a configuration error, because a wrong command fails on every attempt.


## 5. The four stages and dependencies

Standard order: **CAD → Mesh → Solve → Post**.

When a parameter changes, CFDLab re-runs only the affected downstream stages:

| You change parameter group | Stages that re-run |
|----------------------------|--------------------|
| `geometry` (CAD)           | CAD, Mesh, Solve, Post |
| `mesh`                     | Mesh, Solve, Post  |
| `solve`                    | Solve, Post        |
| `post`                     | Post               |

You do not have to declare all four stages — declare only the ones you use.

## 6. Interactive (REPL) commands

After launching, you get a `cfdlab>` prompt. Commands:

| Command | Meaning |
|---------|---------|
| `set group.name VALUE` | Set a parameter; dependent stages re-run automatically |
| `show` | Print the whole parameter tree |
| `show mesh.size` | Print one specific value |
| `params` | Print all parameters (same as `show` with no argument) |
| `status` | Show which stages are dirty (need re-running) |
| `run` | Run the dirty stages |
| `run cad mesh` | Force-run the named stages |
| `run -j 4` | Run independent nodes of the same wave on 4 concurrent workers |
| `resume [-j N]` | Continue an interrupted run; keep the work that already finished |
| `loop [id]` | Iterate a `[[loops]]` group: two-way FSI/CHT or transient marching |
| `history` | Show the command that ran, its exit code, duration, and output digests |
| `history mesh` | Show the recorded run for one node |
| `artifacts` | Show the declared input/output files of each node |
| `graph` | Show graph nodes and their dependencies |
| `backends` | Show which backend serves each stage |
| `doctor` | Check whether each declared program is found, and which parameters are out of range |
| `units` | Show the `[units]` declarations, live values, and allowed ranges |
| `presets` | List built-in backend templates: FreeCAD, Gmsh, SU2, OpenFOAM, ParaView |
| `preset NAME` | Print a TOML snippet for one preset, e.g. `preset gmsh-step-3d` |
| `sweep out.csv` | Run parametric study/DOE and write a CSV |
| `save` | Write the current parameters back to the `.toml` file |
| `autoreload [on\|off]` | Turn background hot-reload on/off (on by default) |
| `watch` | Foreground hot-reload: watch the file until Ctrl+C |
| `help` | List every command |
| `exit` / `quit` | Leave |

### Example values for `set`

- Float: `set mesh.size 0.004`
- Integer: `set solve.iterations 1000`
- String: `set post.format vtk`
- List/JSON: `set solve.ranks 8`

Values are parsed as JSON; if not valid JSON, they are treated as strings.


## 7. Backend presets — start from ready templates

In the REPL, type:

```text
presets
preset gmsh-step-3d
preset su2-mpi
```

`presets` lists built-in backend command templates. `preset NAME` prints a TOML snippet that you can paste into your project, then edit paths, input/output files, and parameters for the real case.

Available presets: `freecad-step`, `gmsh-step-3d`, `gmsh-geo-2d`, `su2-serial`, `su2-mpi`, `openfoam-simplefoam`, `openfoam-pimplefoam`, `paraview-pvpython`.

## 8. Sweep / DOE / many-case runs

Add this to `project.toml`:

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

[scheduler]
workers = 4
```

Run:

```bash
python3 -m cfdlab.orchestrator project.toml --sweep results.csv
```

Or in the REPL: `sweep results.csv`.

### Reading metrics from the solver's own result file

A `[[metrics]]` entry works in one of two modes:

* `pattern` — a regex over the program's stdout, with one capturing group for the number.
* `source` + `column` — read a named column from a CSV file the solver wrote itself.

Prefer `source`/`column` for aerodynamic coefficients. A screen table is formatted for
humans and its layout shifts between versions; `history.csv` does not:

```toml
[[metrics]]
name = "CL"
source = "history.csv"
column = "CL"
occurrence = "last"    # the converged value
```

The `source` path is relative to the `solve` backend's working directory, which is where
that program left the file. If a case dies before writing it, the metric comes out empty
and the row is still recorded, so one bad case does not cost you a long sweep.

When a metric reads a file, the sweep automatically runs **one case at a time** and
extracts the number right after each case, because the cases share a working directory
and overwrite the same file name. Running them in parallel would produce a table that
looks like a converged polar while every row carries the last case's numbers. A
`pattern` metric has no such limit and still runs in parallel per `[scheduler] workers`.


## 9. Hot-reload (Workbench-like)

There are three ways to trigger a re-run:

1. **Type `set` in the terminal** → CFDLab updates the in-memory parameter and
   immediately re-runs dependent stages.
2. **Just edit and save the `.toml` file** → autoreload is **on by default** and runs on
   a background thread. You type nothing: CFDLab detects the change, reloads the new
   configuration (including new backends), re-runs the dirty stages, and prints the
   result as soon as it finishes. Toggle with `autoreload off` / `autoreload on`.
3. **Type `watch`** → foreground hot-reload, which holds the prompt and prints only
   reload results until you press `Ctrl+C`. Useful when following a focused series of
   edits.

If a saved TOML file is syntactically broken, autoreload reports the error and keeps
running; the session survives a bad edit.

The external programs are not restarted through a full system restart — CFDLab just
re-invokes exactly the commands that are needed.

## 10. Real example: connecting SU2

See `examples/orchestrator/project.su2.toml`. Connecting SU2 is just writing a command:

```toml
[workflow]
solve = "su2"

# Serial:
[backends.su2]
command = ["SU2_CFD", "case.cfg"]

# Parallel via MPI:
[backends.su2]
command = ["mpirun", "-np", "{solve.ranks}", "SU2_CFD", "case.cfg"]
```

To make SU2 use the mesh produced by the mesh stage, point to that mesh file in your
`case.cfg` (SU2's `MESH_FILENAME`). CFDLab does not edit SU2 files; it only launches SU2
with the configuration you provide.

## 11. Typical workflow

```
1. Copy project.toml (or project.su2.toml) into your case folder.
2. Edit [backends] to point to the software you have; edit [parameters] for your case.
3. Run: python3 -m cfdlab.orchestrator project.toml
4. Type `doctor` to make sure every program is found.
5. Type `run` to execute the full pipeline for the first time.
6. Type `set mesh.size 0.005` to try a new value — only mesh/solve/post re-run.
7. When satisfied, type `save` to persist parameters to the file.
8. Type `exit` to leave.
```

## 12. Troubleshooting

| Symptom | Cause & fix |
|---------|-------------|
| `doctor` reports `missing` | Program not installed or not on PATH. Install it, or use an absolute path in `command`. |
| `No value supplied for '{...}'` | You used `{group.name}` in a command but did not declare that parameter under `[parameters]`. |
| Stage `failed (code)` | The external program itself returned an error. Read the printed stdout/stderr for the reason. |
| `Configure at least one workflow stage` | The file is missing a valid `[workflow]` section. |

## 13. Declaring units (`[units]`) — catch unit mistakes before anything runs

A wrong unit is the worst class of CAE error: Gmsh and SU2 **report nothing**. They run
to completion and hand back a plausible-looking number that is wrong. A chord of `250`
in a metre-based model is a 250 m wing; a pressure typed in bar where the solver reads
pascals is off by five orders of magnitude.

Declaring the unit turns that class of mistake into a message **before** any program is
launched:

```toml
[units]
"geometry.chord" = { unit = "m", min = 0.0 }
"solve.aoa" = { unit = "deg", min = -20.0, max = 20.0 }
"solve.pressure" = { unit = "Pa", min = 0.0 }
"solve.mach" = "-"                 # short form: unit only, no bounds
```

The `[units]` section is **optional**. A project without it behaves exactly as before,
and only the parameters you declare get checked.

### Entering a value with a unit

Once a parameter is declared, you may type its value in **any unit of the same
dimension**; it is converted into the project's unit:

```text
cfdlab> set geometry.chord 250 mm     # reaches CAD as 0.25 (project uses m)
cfdlab> set solve.pressure 1 atm      # reaches the solver as 101325.0
cfdlab> set solve.temperature 20 degC # reaches the solver as 293.15 K (affine, not a bare factor)
```

A value from the wrong dimension is **refused** rather than misread:

```text
cfdlab> set geometry.chord 250 deg
cannot set parameter: Cannot convert deg (angle) to m (length).
```

So is a value outside the declared range — there is no reason to burn a long solver run
on a value the project itself called impossible:

```text
cfdlab> set solve.aoa 45
cannot set parameter: solve.aoa = 45.0 deg is above the declared maximum 20.0 deg.
```

Without a unit, `set` behaves exactly as before (a plain number).

### Inspecting and checking

The `units` command lists every declaration with its live value and allowed range:

```text
cfdlab> units
geometry.chord = 1.0 m  [0, +inf]
solve.aoa = 2.0 deg  [-20, 20]
solve.pressure = 101325.0 Pa  [0, +inf]
```

`doctor` now covers both kinds of pre-flight failure: a missing program **and** an
out-of-range parameter. A missing program fails loudly on the first run; a wrong unit
never fails at all, so it belongs in the same check:

```text
cfdlab> doctor
[mesh] gmsh -> gmsh (ok: /usr/bin/gmsh)
[solve] su2 -> SU2_CFD (ok: /home/nghia/su2_install/bin/SU2_CFD)
[units] solve.aoa = 45.0 deg is above the declared maximum 20.0 deg.
```

A declared parameter that is absent from `[parameters]` is reported too: it usually means
the parameter was renamed and the declaration is no longer checking anything.

### Units understood

| Dimension | Units |
|-----------|-------|
| length | `m`, `cm`, `mm`, `in`, `ft` |
| angle | `rad`, `deg` |
| pressure | `Pa`, `kPa`, `MPa`, `bar`, `atm` |
| temperature | `K`, `degC` |
| velocity | `m/s`, `km/h`, `kn` |
| density | `kg/m^3` |
| viscosity | `Pa*s` |
| time | `s` |
| dimensionless | `-` |

## 14. Streaming logs — watch a running solver

A mesh or solve can run for a long time with a silent terminal, because a program's
output only appears once it exits. Each stage and node now writes its stdout and stderr
**as they are produced** into `logs/` under the project directory:

```text
logs/mesh.out.log    logs/mesh.err.log
logs/solve.out.log   logs/solve.err.log
```

Open a second terminal and follow the real progress:

```bash
tail -f logs/solve.out.log
```

The same text is still returned in `result.stdout`, so stdout-based metric extraction is
unchanged. When a stage times out, the `Timed out ...` line is written into the log you
are tailing instead of being lost.

In `sweep`/`converge`/`optimize`, each case keeps its own `logs/` inside its own case
directory:

```text
runs/sweep-20260730-160004/case_0000_.../logs/solve.out.log
runs/sweep-20260730-160004/case_0001_.../logs/solve.out.log
```

That is what makes a parallel batch debuggable: one case's log is never overwritten by
another's.

## 15. `resume` — continue an interrupted run

A power cut, a Ctrl+C, or a solver that died at 3 a.m.: reopening the tool starts a fresh
process that assumes **nothing has been done**, so it re-meshes from scratch even though
the mesh finished eight hours earlier. `resume` replaces that assumption with the evidence
recorded in `.cfdlab/orchestrator-state.json`.

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml            # then type: resume
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --resume   # run once and exit
```

A node counts as **stale** (must run again) when:

- it has no successful record, or
- its signature changed (different parameters, command, or input deck), or
- the files it produced **no longer match their digest** — deleted or hand-edited.

`resume` runs the stale nodes **plus everything downstream of them**, because a remade
mesh invalidates any solve that was based on the old one.

```text
cfdlab> resume
resuming from: solve
[solve] ok: SU2_CFD case.cfg
```

When there is nothing left to do, it says so instead of re-running for no reason:

```text
cfdlab> resume
nothing to resume; every node's recorded work still matches the project.
```

A concrete case: delete `mesh.su2` by hand and `resume` reports `mesh, solve` as stale —
the mesh because its product is gone, the solve because the file it consumed no longer
exists. The upstream `cad` node is left untouched.

`resume` needs a project with `[[nodes]]`, because the state record is per node. A legacy
`[workflow]` project is told this rather than being run incorrectly.

Add `-j N` to run in parallel just like `run`: `resume -j 4`.

## 16. `[[loops]]` — two-way FSI/CHT and transient marching

A dependency graph runs **once**, top to bottom. That covers a one-way chain (CAD to mesh
to solve) but not the two problems that dominate serious CAE work:

- **Two-way coupling (FSI, CHT).** The fluid deforms the structure, the structure changes
  the fluid boundary, and the **pair** must be re-solved until the interface stops moving.
- **Transient marching.** A thousand time steps is the same node group run a thousand
  times, each step advancing a counter the solver reads.

The division of labour is worth stating plainly: **CFDLab does not interpolate between the
two meshes and does not compute an interface residual.** A coupling tool (preCICE, ANSYS
System Coupling, MpCCI) does the data transfer and **writes its residual to a file**;
CFDLab reads that number, compares it with the threshold the project declared, and decides
one thing only: *run the group again, or stop*.

### Declaring an FSI loop

```toml
[[loops]]
id = "fsi"
nodes = ["fluid", "transfer", "solid"]
max_iterations = 20
counter = "solve.coupling_step"   # optional: which pass this is

[loops.until]
name = "interface_residual"
source = "coupling/residual.csv"  # the file the coupling tool wrote
column = "residual"
below = 0.001
occurrence = "last"
```

Run it:

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --loop        # or type: loop
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --loop fsi    # pick one loop
```

```text
loop 'fsi': fluid, transfer, solid — until interface_residual <= 0.001 (max 20)
  [1] interface_residual = 0.1
  [2] interface_residual = 0.01
  [3] interface_residual = 0.001
converged: interface_residual <= 0.001 reached at iteration 3
performed 3 iteration(s)
interface_residual history: 0.1, 0.01, 0.001
```

Pass four never runs: the loop stops the moment the threshold is met.

### Transient marching — omit `[loops.until]`

Without `until`, the loop runs exactly `max_iterations` times and tests no convergence:

```toml
[[loops]]
id = "transient"
nodes = ["solve", "post"]
max_iterations = 1000
counter = "solve.step"
```

`counter` is how the time step reaches each program's input deck: on every pass CFDLab sets
that parameter to the pass number, so `{solve.step}` in a command or template always holds
the current step.

### Why a loop needs no cycle in the graph

The nodes inside a loop still form a normal DAG (fluid to transfer to solid). What repeats
is the **whole chain**, which is the loop's business and not the graph's. A cycle in
`depends_on` therefore **remains an error** — it is almost always a typo rather than an
intent to iterate.

### Four outcomes, each reported explicitly

| Outcome | Meaning |
|---------|---------|
| `converged: ... reached at iteration N` | The threshold held; stopped at pass N |
| `NOT converged: reached max_iterations=N` | The cap ran out first — a diverging case, and you are **told**, rather than handed a result that reads as finished |
| `NOT converged: iteration N failed` | A pass failed; iterating on a failed solve is meaningless |
| `NOT converged: cannot read '<metric>'` | The number could not be read; a threshold that never sees a value would silently burn every remaining iteration |

The second row is the one that matters: `max_iterations` is a **fuse**, not a target.
Reaching it means the case did not converge, and CFDLab says so instead of returning
something that looks like a good result.

Every pass **really re-runs** its nodes even though the parameters did not change. The
skip-what-is-done mechanism behind `run`/`resume` is switched off inside a loop; otherwise
pass two would be skipped and the loop would spin without advancing the solution while
still reporting success.

