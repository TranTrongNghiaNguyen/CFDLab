ô# Hướng dẫn nối phần mềm thương mại vào CFDLab Orchestrator

> Tài liệu này viết riêng cho bộ phần mềm bạn đang có:
> **NX, SOLIDWORKS, ANSYS (Fluent/CFX/Mechanical), ICEM CFD, Pointwise, Tecplot.**
>
> Mục tiêu: sau khi đọc xong bạn biết chính xác từng bước để "cắm" từng phần mềm vào
> hệ thống và chạy được pipeline CAD → Mesh → Solve → Post.

---

## 0. Trả lời thẳng: có dùng được với phần mềm thương mại không?

Có. Điều kiện duy nhất là phần mềm đó phải có **chế độ chạy dòng lệnh (batch / headless
/ scripting)**. Cả 6 phần mềm bạn liệt kê đều có. Cụ thể:

| Phần mềm | Vai trò | Có batch/CLI? | Cơ chế truyền tham số |
|----------|---------|---------------|------------------------|
| NX | CAD | Có (`run_journal`) | Journal `.py` / `.vb` |
| SOLIDWORKS | CAD | Có (qua macro/script) | Macro `.swp`/`.py`, hoặc script trung gian |
| ANSYS ICEM CFD | Mesh | Có (`-batch -script`) | Replay/Tcl script `.rpl`/`.tcl` |
| Pointwise | Mesh | Có (`-b`) | Glyph script `.glf` |
| ANSYS Fluent | Solve | Có (`-g -i`) | Journal `.jou` |
| ANSYS CFX | Solve | Có (`cfx5solve`) | `.def` + `.ccl` |
| ANSYS Mechanical | Solve | Có (`runwb2 -B`) | Script Python/`.wbjn` |
| Tecplot | Post | Có (`-b -p`) | Macro `.mcr` / layout `.lay` |

**Nguyên lý cần nhớ:** CFDLab KHÔNG điều khiển GUI. Nó gọi phần mềm ở chế độ batch,
đợi chạy xong, đọc kết quả. Tham số của bạn được truyền vào bằng cách CFDLab chèn giá
trị vào **file script trung gian** (journal/macro/glyph) rồi bảo phần mềm chạy file đó.

Có 2 điểm khác biệt so với đồ mã nguồn mở (Gmsh/SU2):

1. **License**: mỗi phần mềm cần license server. Nếu hết license → phần mềm báo lỗi →
   CFDLab hiện `failed (code)`.
2. **Executable không nằm sẵn trong PATH**: bản thương mại cài ở thư mục riêng (ví dụ
   `C:\Program Files\...` hoặc `/opt/ansys_inc/...`). Bạn sẽ dùng **đường dẫn tuyệt đối**.

---

## 1. Khái niệm mấu chốt: "script trung gian có tham số"

Phần mềm thương mại hiếm khi nhận tham số qua cờ dòng lệnh kiểu `--length 1.0`. Thay vào
đó chúng chạy một **file script**. Vậy làm sao truyền tham số động?

Có 2 cách. Bạn chọn 1 trong 2:

### Cách A (khuyên dùng): CFDLab truyền tham số vào script qua dòng lệnh / biến môi trường

Bạn viết script (journal/macro) sao cho nó **đọc tham số từ đối số dòng lệnh** hoặc
**biến môi trường**. CFDLab chỉ cần chèn giá trị vào lệnh gọi.

Ví dụ NX journal đọc từ biến môi trường:

```python
# make_geometry.py  (NX journal)
import os
import NXOpen

length = float(os.environ["CFD_LENGTH"])
height = float(os.environ["CFD_HEIGHT"])
# ... dựng hình theo length, height, rồi export STEP ...
```

Trong CFDLab:

```toml
[backends.nx]
command = ["run_journal", "make_geometry.py"]
environment = { CFD_LENGTH = "{geometry.length}", CFD_HEIGHT = "{geometry.height}" }
```

Khi bạn `set geometry.length 2.0`, CFDLab đặt biến `CFD_LENGTH=2.0` rồi gọi NX.

### Cách B: dùng một script "sinh file" trung gian

Nếu script phần mềm không đọc được đối số, bạn viết một script Python nhỏ (wrapper) để
sinh ra journal/macro với giá trị đã điền, rồi gọi phần mềm. CFDLab gọi wrapper đó.

```toml
[backends.nx]
command = ["python3", "gen_and_run_nx.py", "--length", "{geometry.length}"]
```

Trong `gen_and_run_nx.py`: bạn đọc `--length`, ghi ra `journal.py`, rồi `subprocess`
gọi `run_journal journal.py`.

> Trong tài liệu này tôi ưu tiên **Cách A** vì đơn giản và không cần wrapper.

---

## 2. Chuẩn bị chung (làm 1 lần)

### Bước 2.1 — Tìm đường dẫn executable của từng phần mềm

Mở terminal và xác định đường dẫn thật. Ví dụ trên Linux:

```bash
# NX
find / -name "run_journal*" 2>/dev/null

# ANSYS (Fluent, ICEM, runwb2, cfx5solve)
ls /opt/ansys_inc/v242/       # đổi v242 theo phiên bản bạn cài
find /opt/ansys_inc -name "fluent" 2>/dev/null
find /opt/ansys_inc -name "icemcfd" 2>/dev/null
find /opt/ansys_inc -name "runwb2" 2>/dev/null
find /opt/ansys_inc -name "cfx5solve" 2>/dev/null

# Pointwise
find / -name "pointwise" 2>/dev/null

# Tecplot
find / -name "tec360*" 2>/dev/null
```

Trên Windows, đường dẫn thường dạng:

```
C:\Program Files\Siemens\NX2306\NXBIN\run_journal.exe
C:\Program Files\ANSYS Inc\v242\fluent\ntbin\win64\fluent.exe
C:\Program Files\ANSYS Inc\v242\icemcfd\win64_amd\bin\icemcfd.bat
C:\Program Files\ANSYS Inc\v242\Framework\bin\Win64\runwb2.exe
C:\Program Files\ANSYS Inc\v242\CFX\bin\cfx5solve.exe
C:\Program Files\Pointwise\PointwiseV18.6\win64\bin\pointwise.exe
C:\Program Files\Tecplot\Tecplot 360 EX 2023 R1\bin\tec360.exe
```

Ghi lại các đường dẫn này — bạn sẽ dán vào phần đầu tiên của `command`.

### Bước 2.2 — Kiểm tra license đã hoạt động

Trước khi nối, hãy mở từng phần mềm 1 lần bằng GUI để chắc license OK. Nếu license nằm
trên server, ghi lại chuỗi license để truyền qua `environment` nếu cần, ví dụ:

```toml
environment = { ANSYSLMD_LICENSE_FILE = "1055@license-server" }
```

### Bước 2.3 — Copy template dự án

```bash
cp examples/orchestrator/project.template.toml myproject.toml
```

Bạn sẽ sửa `myproject.toml` theo các mục dưới đây.

---

## 3. NX (CAD)

**Executable dùng để chạy batch:** `run_journal` (chạy journal không mở GUI).

### 3.1 — Viết journal có tham số

Tạo file `nx_geometry.py` (journal NX), cho nó đọc tham số từ biến môi trường và export
ra STEP:

```python
# nx_geometry.py
import os
import math
import NXOpen

length = float(os.environ.get("CFD_LENGTH", "1.0"))
height = float(os.environ.get("CFD_HEIGHT", "0.2"))
out = os.environ.get("CFD_OUT", "model.step")

session = NXOpen.Session.GetSession()
# ... dựng khối theo length/height (tùy mô hình của bạn) ...
# ... sau khi dựng xong, export STEP tới đường dẫn `out` ...
```

### 3.2 — Khai báo trong CFDLab

```toml
[parameters.geometry]
length = 1.0
height = 0.2
output = "model.step"

[workflow]
cad = "nx"

[backends.nx]
command = ["/usr/siemens/nx2306/NXBIN/run_journal", "nx_geometry.py"]
environment = { CFD_LENGTH = "{geometry.length}", CFD_HEIGHT = "{geometry.height}", CFD_OUT = "{geometry.output}" }
```

Trên Windows đổi phần đầu `command` thành đường dẫn `run_journal.exe`.

Khi chạy, CFDLab đặt 3 biến môi trường rồi gọi `run_journal nx_geometry.py`. NX dựng
hình và xuất `model.step`.

---

## 4. SOLIDWORKS (CAD — thay thế NX nếu muốn)

SOLIDWORKS chỉ chạy trên Windows và điều khiển qua COM API (macro). Cách ổn định nhất là
viết một script Python dùng `pywin32` gọi SOLIDWORKS, rồi CFDLab gọi script đó.

### 4.1 — Script điều khiển `sw_geometry.py`

```python
# sw_geometry.py  (chạy bằng Python có pywin32 trên Windows)
import sys, win32com.client

length = float(sys.argv[sys.argv.index("--length") + 1])
out = sys.argv[sys.argv.index("--out") + 1]

sw = win32com.client.Dispatch("SldWorks.Application")
sw.Visible = False
# ... mở template, set dimension = length, rebuild ...
# ... SaveAs `out` dưới dạng STEP ...
sw.ExitApp()
```

### 4.2 — Khai báo trong CFDLab

```toml
[parameters.geometry]
length = 1.0
output = "model.step"

[workflow]
cad = "solidworks"

[backends.solidworks]
command = ["python", "sw_geometry.py", "--length", "{geometry.length}", "--out", "{geometry.output}"]
```

> Lưu ý: SOLIDWORKS phải đang được cài và license sẵn sàng trên máy Windows đó.

---

## 5. ANSYS ICEM CFD (Mesh)

**Executable batch:** `icemcfd -batch -script <file.rpl/tcl>`.

ICEM điều khiển bằng **replay script** (`.rpl`) hoặc **Tcl**. Bạn cho script đọc tham số
qua biến môi trường Tcl (`$env(...)`).

### 5.1 — Script `mesh.rpl` (Tcl) đọc tham số

```tcl
# mesh.rpl
set cad   $env(CFD_CAD)
set msize $env(CFD_MESH_SIZE)
set out   $env(CFD_MESH_OUT)

ic_load_tetin $cad
ic_set_global_mesh_size $msize
# ... sinh lưới ...
ic_save_unstruct $out
```

### 5.2 — Khai báo trong CFDLab

```toml
[parameters.mesh]
input = "model.step"
size = 0.01
output = "mesh.uns"

[workflow]
mesh = "icem"

[backends.icem]
command = ["/opt/ansys_inc/v242/icemcfd/linux64_amd/bin/icemcfd", "-batch", "-script", "mesh.rpl"]
environment = { CFD_CAD = "{mesh.input}", CFD_MESH_SIZE = "{mesh.size}", CFD_MESH_OUT = "{mesh.output}" }
```

---

## 6. Pointwise (Mesh — thay thế ICEM nếu muốn)

**Executable batch:** `pointwise -b <file.glf>`.

Pointwise điều khiển bằng **Glyph script** (`.glf`, ngôn ngữ Tcl). Cho script đọc tham số
qua biến môi trường.

### 6.1 — Script `mesh.glf`

```tcl
# mesh.glf
package require PWI_Glyph
set cad   $env(CFD_CAD)
set msize $env(CFD_MESH_SIZE)
set out   $env(CFD_MESH_OUT)

pw::Database import $cad
# ... đặt spacing theo $msize, sinh lưới ...
set exp [pw::Application begin CaeExport]
# ... export ra $out ...
```

### 6.2 — Khai báo trong CFDLab

```toml
[parameters.mesh]
input = "model.step"
size = 0.01
output = "mesh.cgns"

[workflow]
mesh = "pointwise"

[backends.pointwise]
command = ["/opt/pointwise/PointwiseV18.6/pointwise", "-b", "mesh.glf"]
environment = { CFD_CAD = "{mesh.input}", CFD_MESH_SIZE = "{mesh.size}", CFD_MESH_OUT = "{mesh.output}" }
```

---

## 7. ANSYS Fluent (Solve)

**Executable batch:** `fluent 3ddp -g -i <journal.jou>`
- `3ddp` = 3D double precision (đổi theo bài toán: `2ddp`, `3d`...).
- `-g` = không GUI.
- `-i journal.jou` = chạy journal.
- `-t<N>` = số lõi song song, ví dụ `-t8`.

### 7.1 — Journal `solve.jou`

Fluent journal đọc biến qua Scheme. Cách đơn giản: cho journal `read-case` mesh, set số
vòng lặp, rồi `solve`. Để truyền tham số động, dùng biến môi trường trong tên/đường dẫn
hoặc sinh journal bằng wrapper (Cách B). Ví dụ journal cố định:

```scheme
; solve.jou
/file/read-case mesh.msh
/solve/initialize/initialize-flow
/solve/iterate 500
/file/write-data result.dat
/file/export/cgns result.cgns full-domain yes
/exit yes
```

Nếu muốn số vòng lặp động, dùng Cách B (wrapper sinh `solve.jou` với `iterations` đã điền).

### 7.2 — Khai báo trong CFDLab

```toml
[parameters.solve]
journal = "solve.jou"
cores = 8

[workflow]
solve = "fluent"

[backends.fluent]
command = ["/opt/ansys_inc/v242/fluent/bin/fluent", "3ddp", "-g", "-t{solve.cores}", "-i", "{solve.journal}"]
environment = { ANSYSLMD_LICENSE_FILE = "1055@license-server" }
```

Chú ý `-t{solve.cores}` → CFDLab render thành `-t8`.

---

## 8. ANSYS CFX (Solve — tuỳ chọn)

**Executable:** `cfx5solve -def <file.def> -par-local -partition <N>`.

```toml
[parameters.solve]
definition = "case.def"
partitions = 8

[workflow]
solve = "cfx"

[backends.cfx]
command = ["/opt/ansys_inc/v242/CFX/bin/cfx5solve", "-def", "{solve.definition}", "-par-local", "-partition", "{solve.partitions}"]
```

---

## 9. ANSYS Mechanical / Workbench (Solve — tuỳ chọn kết cấu)

**Executable batch:** `runwb2 -B -R <script.wbjn>` hoặc `-R script.py`.

```toml
[parameters.solve]
script = "solve.wbjn"

[workflow]
solve = "workbench"

[backends.workbench]
command = ["/opt/ansys_inc/v242/Framework/bin/Linux64/runwb2", "-B", "-R", "{solve.script}"]
```

---

## 10. Tecplot 360 (Post-processing)

**Executable batch:** `tec360 -b -p <macro.mcr>`
- `-b` = batch (không GUI).
- `-p macro.mcr` = chạy macro.

Tecplot macro đọc tham số qua biến môi trường bằng lệnh `|$ENV(...)|`.

### 10.1 — Macro `post.mcr`

```
#!MC 1410
$!ReadDataSet '"|$ENV(CFD_RESULT)|"'
$!ExportSetup ExportFormat = PNG
$!ExportSetup ExportFName = '|$ENV(CFD_IMG)|'
$!Export
```

### 10.2 — Khai báo trong CFDLab

```toml
[parameters.post]
result = "result.cgns"
image = "contour.png"

[workflow]
post = "tecplot"

[backends.tecplot]
command = ["/usr/local/tecplot360/bin/tec360", "-b", "-p", "post.mcr"]
environment = { CFD_RESULT = "{post.result}", CFD_IMG = "{post.image}" }
```

---

## 11. File dự án hoàn chỉnh — NX → ICEM → Fluent → Tecplot

Đây là ví dụ ghép đầy đủ cho đúng bộ phần mềm của bạn. Sửa lại đường dẫn executable và
license cho đúng máy bạn.

```toml
# ============================================================
# parameters
# ============================================================
[parameters.geometry]
length = 1.0
height = 0.2
output = "model.step"

[parameters.mesh]
input = "model.step"
size = 0.01
output = "mesh.msh"

[parameters.solve]
journal = "solve.jou"
cores = 8

[parameters.post]
result = "result.cgns"
image = "contour.png"

# ============================================================
# workflow: gán stage -> backend
# ============================================================
[workflow]
cad = "nx"
mesh = "icem"
solve = "fluent"
post = "tecplot"

# ============================================================
# backends: lệnh thật của từng phần mềm
# ============================================================
[backends.nx]
command = ["/usr/siemens/nx2306/NXBIN/run_journal", "nx_geometry.py"]
environment = { CFD_LENGTH = "{geometry.length}", CFD_HEIGHT = "{geometry.height}", CFD_OUT = "{geometry.output}" }

[backends.icem]
command = ["/opt/ansys_inc/v242/icemcfd/linux64_amd/bin/icemcfd", "-batch", "-script", "mesh.rpl"]
environment = { CFD_CAD = "{mesh.input}", CFD_MESH_SIZE = "{mesh.size}", CFD_MESH_OUT = "{mesh.output}" }

[backends.fluent]
command = ["/opt/ansys_inc/v242/fluent/bin/fluent", "3ddp", "-g", "-t{solve.cores}", "-i", "{solve.journal}"]
environment = { ANSYSLMD_LICENSE_FILE = "1055@license-server" }

[backends.tecplot]
command = ["/usr/local/tecplot360/bin/tec360", "-b", "-p", "post.mcr"]
environment = { CFD_RESULT = "{post.result}", CFD_IMG = "{post.image}" }
```

---

## 12. Chạy và kiểm tra — từng bước

### Bước 12.1 — Kiểm tra CFDLab tìm thấy từng phần mềm

```bash
cd /home/nghia/Research/CFDLab
PYTHONPATH=src python3 -m cfdlab.orchestrator myproject.toml --doctor
```

Kết quả mong muốn: mỗi stage hiện `ok` kèm đường dẫn thật.

- `ok`      → CFDLab tìm được executable, cắm thành công.
- `missing` → sai đường dẫn trong `command`. Sửa lại phần tử đầu của `command`.

### Bước 12.2 — Chạy toàn bộ pipeline 1 lần

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator myproject.toml --run
```

CFDLab chạy tuần tự NX → ICEM → Fluent → Tecplot. Nếu một bước lỗi, nó dừng và in
stdout/stderr của phần mềm để bạn đọc nguyên nhân (thường là license hoặc script sai).

### Bước 12.3 — Chế độ tương tác + đổi tham số

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator myproject.toml
```

Tại dấu nhắc `cfdlab>`:

```text
doctor                     # kiểm tra lần nữa
run                        # chạy các bước cần chạy
set mesh.size 0.005        # đổi cỡ lưới -> tự chạy lại mesh, solve, post (NX được giữ nguyên)
set solve.cores 16         # đổi số lõi -> tự chạy lại solve, post
save                       # lưu tham số vào myproject.toml
```

Đây chính là hành vi giống Workbench: đổi tham số nào thì chỉ các bước phía sau nó chạy
lại, không phải làm lại từ đầu.

### Bước 12.4 — Hot-reload theo file

```text
cfdlab> watch
```

Rồi mở `myproject.toml` bằng editor, sửa `size = 0.002`, lưu. CFDLab tự phát hiện, nạp
lại và chạy lại phần bị ảnh hưởng. Nhấn `Ctrl+C` để về dấu nhắc.

---

## 13. Bảng tra nhanh lệnh batch của từng phần mềm

| Phần mềm | Lệnh batch điển hình |
|----------|----------------------|
| NX | `run_journal journal.py` |
| SOLIDWORKS | `python sw_macro.py` (qua pywin32/COM) |
| ICEM CFD | `icemcfd -batch -script mesh.rpl` |
| Pointwise | `pointwise -b mesh.glf` |
| Fluent | `fluent 3ddp -g -tN -i solve.jou` |
| CFX | `cfx5solve -def case.def -par-local -partition N` |
| Mechanical/WB | `runwb2 -B -R script.wbjn` |
| Tecplot | `tec360 -b -p post.mcr` |

---

## 14. Xử lý sự cố thường gặp với phần mềm thương mại

| Hiện tượng | Nguyên nhân | Cách xử lý |
|-----------|-------------|-----------|
| `doctor` báo `missing` | Sai đường dẫn executable | Dùng `find` tìm lại, dán đường dẫn tuyệt đối vào `command[0]` |
| Stage `failed`, log nói về license | Không checkout được license | Đặt biến license qua `environment`, kiểm tra license server đang chạy |
| Fluent mở GUI thay vì chạy nền | Thiếu `-g` | Thêm `-g` vào `command` |
| Script không thấy tham số | Script không đọc `env`/argv | Sửa journal/macro để đọc `os.environ`/`$env(...)`/`argv`, hoặc dùng wrapper (Cách B) |
| Chạy quá chậm/treo, cần nhập bàn phím | Phần mềm chờ input tương tác | Đảm bảo journal có lệnh `exit`/`/exit yes` ở cuối để thoát tự động |
| Kết quả không cập nhật khi đổi tham số | Tham số nằm trong nhóm không gắn stage | Đặt tham số đúng nhóm: `geometry`→cad, `mesh`→mesh, `solve`→solve, `post`→post |

---

## 15. Tóm tắt quy trình cho bạn (checklist)

```text
[ ] 1. Tìm đường dẫn executable batch của từng phần mềm (mục 2.1).
[ ] 2. Viết journal/macro/glyph cho từng phần mềm, cho nó đọc tham số qua env/argv.
[ ] 3. Copy project.template.toml -> myproject.toml.
[ ] 4. Điền [parameters] cho bài toán của bạn.
[ ] 5. Gán [workflow]: cad=nx, mesh=icem/pointwise, solve=fluent/cfx, post=tecplot.
[ ] 6. Điền [backends] với đường dẫn thật + environment (tham số + license).
[ ] 7. Chạy --doctor cho tới khi mọi stage 'ok'.
[ ] 8. Chạy --run để chạy thử toàn bộ.
[ ] 9. Vào REPL, dùng 'set' để đổi tham số và xem hệ thống chạy lại đúng phần.
```

Khi cả 9 bước xong, bạn đã có một "Workbench thu nhỏ" trên terminal điều phối NX,
ICEM/Pointwise, Fluent/CFX và Tecplot theo tham số bạn nhập.
