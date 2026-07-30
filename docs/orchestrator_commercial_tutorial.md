# Tutorial cầm tay: nối và dùng NX + ICEM + Fluent + Tecplot với CFDLab

> Tài liệu này viết cho người MỚI, đi từng bước nhỏ nhất, không bỏ qua bước nào.
> Bạn chỉ cần làm đúng theo thứ tự từ trên xuống dưới.
>
> Ví dụ xuyên suốt: dựng một khối hộp bằng **NX**, chia lưới bằng **ICEM CFD**,
> giải bằng **ANSYS Fluent**, xuất ảnh kết quả bằng **Tecplot**.

---

## PHẦN A — HIỂU MÔ HÌNH TRƯỚC KHI LÀM (đọc 3 phút)

### A.1. CFDLab làm gì và KHÔNG làm gì?

CFDLab giống một "người quản lý" ngồi ở terminal. Nó KHÔNG biết vẽ CAD, KHÔNG biết chia
lưới, KHÔNG biết giải. Việc nó làm chỉ là:

1. Đọc tham số bạn nhập (ví dụ `length = 1.0`).
2. Gọi phần mềm thật (NX, ICEM, Fluent, Tecplot) bằng đúng câu lệnh terminal.
3. Truyền tham số cho phần mềm đó.
4. Đợi phần mềm chạy xong, báo kết quả.

Hãy tưởng tượng bạn có 4 người thợ:
- Thợ NX chỉ biết dựng hình.
- Thợ ICEM chỉ biết chia lưới.
- Thợ Fluent chỉ biết giải.
- Thợ Tecplot chỉ biết vẽ kết quả.

CFDLab là quản đốc: đưa giấy ghi thông số cho từng thợ, theo đúng thứ tự.

### A.2. Vấn đề khó nhất và cách giải quyết

Phần mềm thương mại KHÔNG nhận lệnh kiểu `nx --length 1.0`. Chúng chỉ biết chạy một
**file kịch bản** (gọi là journal / script / macro). Ví dụ NX chạy file `nx_geometry.py`.

Vậy làm sao đưa số `length = 1.0` vào file kịch bản đó?

Câu trả lời trong tutorial này: **dùng biến môi trường**. Nghĩa là:

- CFDLab đặt một biến tên `CFD_LENGTH = 1.0` trước khi gọi phần mềm.
- File kịch bản đọc biến `CFD_LENGTH` để biết chiều dài cần dựng.

Đây là "sợi dây" nối giữa tham số của CFDLab và phần mềm thật. Hãy nhớ hình này:

```
Bạn gõ: set geometry.length 2.0
        │
        ▼
CFDLab đặt biến môi trường: CFD_LENGTH=2.0
        │
        ▼
CFDLab gọi: run_journal nx_geometry.py
        │
        ▼
nx_geometry.py đọc CFD_LENGTH=2.0 và dựng khối dài 2.0
```

Nếu bạn hiểu hình trên thì phần còn lại chỉ là lặp lại cho từng phần mềm.

---

## PHẦN B — CHUẨN BỊ MỘT LẦN (làm theo thứ tự)

### Bước B.1. Tạo thư mục dự án

Mở terminal, gõ từng dòng:

```bash
mkdir -p ~/cae_case1
cd ~/cae_case1
```

Từ giờ mọi file bạn tạo đều nằm trong `~/cae_case1`.

### Bước B.2. Tìm đường dẫn CHÍNH XÁC của từng phần mềm

Đây là bước quan trọng nhất. Bạn phải biết file chạy của từng phần mềm nằm ở đâu.

Gõ từng lệnh sau, và ghi lại kết quả ra giấy hoặc file text:

```bash
# Tìm NX run_journal
find / -name "run_journal*" 2>/dev/null

# Tìm ICEM CFD
find / -name "icemcfd" 2>/dev/null

# Tìm Fluent
find / -name "fluent" -type f 2>/dev/null

# Tìm Tecplot
find / -name "tec360*" 2>/dev/null
```

Ví dụ kết quả có thể là:

```
/usr/siemens/nx2306/NXBIN/run_journal
/opt/ansys_inc/v242/icemcfd/linux64_amd/bin/icemcfd
/opt/ansys_inc/v242/fluent/bin/fluent
/usr/local/tecplot360/bin/tec360
```

Ghi lại 4 đường dẫn này. Bạn sẽ dán chúng vào file cấu hình ở Bước D.

> Nếu `find` không ra gì: phần mềm có thể chưa cài, hoặc cài ở ổ khác. Trên Windows
> hãy tìm trong `C:\Program Files\...` bằng File Explorer.

### Bước B.3. Kiểm tra CFDLab chạy được

Vẫn trong terminal:

```bash
cd /home/nghia/Research/CFDLab
PYTHONPATH=src python3 -m cfdlab.orchestrator examples/orchestrator/project.toml --run
```

Nếu thấy 4 dòng `[cad] ok`, `[mesh] ok`, `[solve] ok`, `[post] ok` thì CFDLab hoạt động
tốt. Đây là bản demo dùng `echo`, chưa gọi phần mềm thật.

---

## PHẦN C — VIẾT FILE KỊCH BẢN CHO TỪNG PHẦN MỀM

Mỗi phần mềm cần MỘT file kịch bản. Ta viết lần lượt. Tất cả đặt trong `~/cae_case1`.

> LƯU Ý: các kịch bản dưới đây là KHUNG mẫu. Phần "dựng hình", "chia lưới" cụ thể phụ
> thuộc mô hình của bạn — bạn điền logic riêng vào chỗ có ghi chú `# TODO`. Điểm mấu chốt
> tutorial muốn dạy là: **cách đọc tham số qua biến môi trường** và **cách thoát tự động**.

### Bước C.1. Kịch bản NX: `nx_geometry.py`

Tạo file `~/cae_case1/nx_geometry.py` với nội dung:

```python
# nx_geometry.py — NX journal, chạy bằng run_journal
import os
import NXOpen

# 1) ĐỌC THAM SỐ TỪ BIẾN MÔI TRƯỜNG (do CFDLab đặt)
length = float(os.environ.get("CFD_LENGTH", "1.0"))
height = float(os.environ.get("CFD_HEIGHT", "0.2"))
out    = os.environ.get("CFD_OUT", "model.step")

session = NXOpen.Session.GetSession()

# 2) TODO: dựng khối hộp kích thước length x height ở đây
#    (dùng NXOpen API theo mô hình của bạn)

# 3) TODO: export ra file STEP có đường dẫn `out`

# 4) Kết thúc — NX tự thoát khi journal chạy xong qua run_journal
```

Điểm cần nhớ: 3 dòng đầu đọc `CFD_LENGTH`, `CFD_HEIGHT`, `CFD_OUT`. Đó là cách CFDLab
"đưa giấy thông số" cho NX.

### Bước C.2. Kịch bản ICEM: `mesh.rpl`

Tạo file `~/cae_case1/mesh.rpl`:

```tcl
# mesh.rpl — ICEM CFD script (ngôn ngữ Tcl)

# 1) ĐỌC THAM SỐ TỪ BIẾN MÔI TRƯỜNG
set cad   $env(CFD_CAD)
set msize $env(CFD_MESH_SIZE)
set out   $env(CFD_MESH_OUT)

# 2) Nạp hình học CAD
ic_load_tetin $cad

# 3) Đặt kích thước lưới
ic_set_global_mesh_size $msize

# 4) TODO: sinh lưới theo mô hình của bạn

# 5) Lưu lưới ra file
ic_save_unstruct $out

# 6) Thoát tự động
exit
```

3 dòng `set ... $env(...)` chính là chỗ nhận tham số từ CFDLab.

### Bước C.3. Kịch bản Fluent: `solve.jou`

Fluent journal viết bằng ngôn ngữ TUI (text). Tạo file `~/cae_case1/solve.jou`:

```scheme
; solve.jou — Fluent journal
; Đọc lưới, khởi tạo, chạy, xuất kết quả

/file/read-case mesh.msh
/solve/initialize/initialize-flow
/solve/iterate 500
/file/write-data result.dat
/file/export/cgns result.cgns full-domain yes
/exit yes
```

Dòng `/exit yes` ở cuối RẤT quan trọng: nó bảo Fluent thoát tự động, nếu không CFDLab
sẽ đợi mãi.

> Muốn số vòng lặp (500) thay đổi theo tham số? Xem PHẦN F (nâng cao) ở cuối.

### Bước C.4. Kịch bản Tecplot: `post.mcr`

Tạo file `~/cae_case1/post.mcr`:

```
#!MC 1410
$!ReadDataSet '"|$ENV(CFD_RESULT)|"'
$!ExportSetup ExportFormat = PNG
$!ExportSetup ExportFName = '|$ENV(CFD_IMG)|'
$!Export
$!Quit
```

`|$ENV(CFD_RESULT)|` là cách Tecplot đọc biến môi trường. `$!Quit` để thoát tự động.

---

## PHẦN D — VIẾT FILE ĐIỀU KHIỂN `project.toml`

Đây là file trung tâm nối tất cả lại. Tạo file `~/cae_case1/project.toml`.

Tôi sẽ giải thích TỪNG KHỐI. Bạn ghép tất cả các khối lại thành một file.

### Khối 1 — Tham số (những gì bạn sẽ chỉnh)

```toml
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
```

Giải thích: mỗi nhóm là một "tờ giấy thông số". Nhóm `geometry` cho NX, `mesh` cho ICEM,
`solve` cho Fluent, `post` cho Tecplot.

### Khối 2 — Workflow (giai đoạn nào giao cho ai)

```toml
[workflow]
cad = "nx"
mesh = "icem"
solve = "fluent"
post = "tecplot"
```

Giải thích: `cad = "nx"` nghĩa là giai đoạn CAD do backend tên `nx` làm. Tên `nx`,
`icem`, `fluent`, `tecplot` phải trùng với tên khai báo ở Khối 3.

### Khối 3 — Backends (câu lệnh thật + đường dẫn + biến môi trường)

Dán đúng đường dẫn bạn tìm được ở Bước B.2 vào đây.

```toml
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

Giải thích chi tiết một dòng, ví dụ backend `nx`:

- `command` = câu lệnh thật. Phần tử đầu là đường dẫn `run_journal`, phần tử sau là tên
  file kịch bản `nx_geometry.py`.
- `environment` = các biến môi trường CFDLab sẽ đặt trước khi gọi lệnh.
  - `CFD_LENGTH = "{geometry.length}"` nghĩa là: đặt biến `CFD_LENGTH` bằng giá trị của
    tham số `geometry.length` (tức 1.0). Đây chính là "sợi dây" trong hình ở Phần A.2.

Với Fluent, `-t{solve.cores}` sẽ được CFDLab biến thành `-t8` (vì `cores = 8`).

### File `project.toml` hoàn chỉnh

Ghép cả 3 khối lại, file đầy đủ của bạn trông như sau:

```toml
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

[workflow]
cad = "nx"
mesh = "icem"
solve = "fluent"
post = "tecplot"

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

Đến đây thư mục `~/cae_case1` của bạn có 5 file:

```
~/cae_case1/
├── project.toml       (file điều khiển)
├── nx_geometry.py     (kịch bản NX)
├── mesh.rpl           (kịch bản ICEM)
├── solve.jou          (kịch bản Fluent)
└── post.mcr           (kịch bản Tecplot)
```

---

## PHẦN E — CHẠY VÀ DÙNG (từng bước, kèm điều bạn sẽ thấy)

### Bước E.1. Kiểm tra CFDLab tìm thấy 4 phần mềm chưa

```bash
cd /home/nghia/Research/CFDLab
PYTHONPATH=src python3 -m cfdlab.orchestrator ~/cae_case1/project.toml --doctor
```

Bạn sẽ thấy 4 dòng, mỗi dòng cho một phần mềm. Ý nghĩa:

- Thấy `ok` + đường dẫn → CFDLab tìm được phần mềm đó. TỐT.
- Thấy `missing` → đường dẫn trong `command` sai. Quay lại Bước B.2, sửa lại phần tử
  đầu tiên của `command` trong `project.toml`.

Đừng chạy tiếp cho tới khi cả 4 dòng đều `ok`.

### Bước E.2. Chạy thử toàn bộ pipeline một lần

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator ~/cae_case1/project.toml --run
```

CFDLab sẽ chạy lần lượt:

```
[cad]   -> gọi NX dựng hình  -> xuất model.step
[mesh]  -> gọi ICEM chia lưới -> xuất mesh.msh
[solve] -> gọi Fluent giải    -> xuất result.cgns
[post]  -> gọi Tecplot vẽ ảnh  -> xuất contour.png
```

Nếu một bước báo `failed`, CFDLab dừng và in thông báo lỗi của phần mềm đó. Đọc thông
báo để biết lý do (thường là: license, sai đường dẫn file, hoặc kịch bản thiếu lệnh
thoát). Xem bảng lỗi ở PHẦN G.

### Bước E.3. Vào chế độ tương tác để đổi tham số (giống Workbench)

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator ~/cae_case1/project.toml
```

Bạn thấy dấu nhắc:

```
CFDLab CAE Orchestrator. Type 'help' for commands.
cfdlab>
```

Bây giờ thử các lệnh (gõ từng dòng, Enter sau mỗi dòng):

1. Xem tất cả tham số hiện tại:

```
cfdlab> show
```

2. Chạy toàn bộ lần đầu:

```
cfdlab> run
```

3. Đổi cỡ lưới rồi để hệ thống tự chạy lại:

```
cfdlab> set mesh.size 0.005
```

Khi gõ dòng này, CFDLab hiểu bạn đổi tham số nhóm `mesh`, nên nó tự chạy lại **mesh →
solve → post**, KHÔNG chạy lại NX (vì hình không đổi). Đây đúng là hành vi Workbench.

4. Đổi số lõi giải:

```
cfdlab> set solve.cores 16
```

Lần này chỉ **solve → post** chạy lại.

5. Lưu tham số mới vào file:

```
cfdlab> save
```

6. Thoát:

```
cfdlab> exit
```

### Bước E.4. Hot-reload: sửa file, hệ thống tự chạy lại

Vẫn trong REPL, gõ:

```
cfdlab> watch
```

Màn hình báo đang theo dõi file. Giờ mở `~/cae_case1/project.toml` bằng editor khác,
sửa dòng:

```toml
size = 0.002
```

rồi Lưu (Ctrl+S). Quay lại terminal, bạn sẽ thấy CFDLab tự phát hiện thay đổi, nạp lại
và chạy lại mesh/solve/post. Nhấn `Ctrl+C` để dừng theo dõi, quay về dấu nhắc.

---

## PHẦN F — NÂNG CAO: truyền tham số vào Fluent journal

Ở Bước C.3, số vòng lặp `500` đang bị ghi cứng trong `solve.jou`. Muốn đổi nó theo
tham số CFDLab, có 2 cách:

### Cách F.1 — Fluent đọc biến môi trường bằng Scheme

Trong `solve.jou`, thay dòng iterate bằng cách đọc biến qua Scheme (Fluent hỗ trợ
`(getenv ...)`):

```scheme
/solve/iterate (string->number (getenv "CFD_ITER"))
```

Rồi trong `project.toml`:

```toml
[parameters.solve]
journal = "solve.jou"
cores = 8
iterations = 500

[backends.fluent]
command = ["/opt/ansys_inc/v242/fluent/bin/fluent", "3ddp", "-g", "-t{solve.cores}", "-i", "{solve.journal}"]
environment = { CFD_ITER = "{solve.iterations}", ANSYSLMD_LICENSE_FILE = "1055@license-server" }
```

Giờ `set solve.iterations 1000` sẽ đổi số vòng lặp mà không cần sửa journal.

### Cách F.2 — Dùng script trung gian sinh journal

Nếu phần mềm không đọc được biến môi trường, viết một script Python nhỏ sinh journal rồi
gọi phần mềm. Ví dụ `run_fluent.py`:

```python
import os, subprocess, sys

iterations = sys.argv[sys.argv.index("--iter") + 1]
with open("solve.jou", "w") as f:
    f.write("/file/read-case mesh.msh\n")
    f.write("/solve/initialize/initialize-flow\n")
    f.write(f"/solve/iterate {iterations}\n")
    f.write("/file/export/cgns result.cgns full-domain yes\n")
    f.write("/exit yes\n")

subprocess.run(["/opt/ansys_inc/v242/fluent/bin/fluent", "3ddp", "-g", "-i", "solve.jou"], check=True)
```

Trong `project.toml`:

```toml
[backends.fluent]
command = ["python3", "run_fluent.py", "--iter", "{solve.iterations}"]
```

CFDLab gọi `run_fluent.py`, script này tự sinh journal đúng số vòng lặp rồi gọi Fluent.

---

## PHẦN G — BẢNG LỖI THƯỜNG GẶP

| Bạn thấy | Nghĩa là | Làm gì |
|---------|----------|--------|
| `doctor` in `missing` | Sai đường dẫn phần mềm | Sửa phần tử đầu của `command`; dùng `find` tìm lại đúng đường dẫn |
| Stage `failed`, log nhắc "license" | Không lấy được license | Kiểm tra license server; đặt biến license trong `environment` |
| Fluent bật cửa sổ đồ họa | Thiếu cờ `-g` | Thêm `-g` vào `command` của Fluent |
| Chạy rồi treo mãi không xong | Kịch bản thiếu lệnh thoát | Thêm `exit` / `/exit yes` / `$!Quit` ở cuối kịch bản |
| Kịch bản không thấy tham số | Chưa đọc biến môi trường | Kiểm tra script có `os.environ` / `$env(...)` / `getenv` đúng tên biến |
| Đổi tham số nhưng không chạy lại | Sai nhóm tham số | Nhóm phải là geometry/mesh/solve/post đúng với stage |
| `No value supplied for '{...}'` | Dùng `{x.y}` nhưng thiếu tham số | Khai báo tham số đó trong `[parameters]` |

---

## PHẦN H — TÓM TẮT 1 TRANG

```
CHUẨN BỊ
  1. mkdir ~/cae_case1 && cd ~/cae_case1
  2. Dùng `find` tìm đường dẫn run_journal, icemcfd, fluent, tec360.

VIẾT KỊCH BẢN (mỗi phần mềm 1 file, đọc tham số qua biến môi trường)
  3. nx_geometry.py   (NX)      -> đọc CFD_LENGTH, CFD_HEIGHT, CFD_OUT
  4. mesh.rpl         (ICEM)    -> đọc CFD_CAD, CFD_MESH_SIZE, CFD_MESH_OUT
  5. solve.jou        (Fluent)  -> có /exit yes ở cuối
  6. post.mcr         (Tecplot) -> có $!Quit ở cuối

VIẾT ĐIỀU KHIỂN
  7. project.toml: [parameters] + [workflow] + [backends]
     - dán đúng đường dẫn phần mềm vào command
     - nối tham số vào environment bằng {nhóm.tên}

CHẠY
  8. --doctor  -> tới khi cả 4 phần mềm 'ok'
  9. --run     -> chạy thử toàn bộ
  10. (không cờ) -> vào REPL: set / run / save / watch
```

Làm xong 10 bước này là bạn đã có một Workbench mini trên terminal, điều phối NX → ICEM
→ Fluent → Tecplot chỉ bằng việc gõ tham số.

---

## PHẦN I — TUTORIAL SIÊU CHI TIẾT: NỐI MỘT PHẦN MỀM MỚI VÀO ORCHESTRATOR

Phần này là quy trình chuẩn để nối **bất kỳ** phần mềm CAD/Mesh/Solver/Post nào. Ví dụ dùng
NX → ICEM/Gmsh → Fluent/SU2 → Tecplot/ParaView, nhưng nguyên tắc giống nhau cho mọi phần mềm.

### I.1. Nguyên tắc vàng

CFDLab chỉ cần biết 4 thứ:

1. File tham số người dùng nhập nằm trong `[parameters]`.
2. Stage nào dùng backend nào nằm trong `[workflow]` hoặc `[[nodes]]`.
3. Backend đó được gọi bằng dòng lệnh nào nằm trong `[backends.<name>]`.
4. File nào là input/output để quyết định khi nào cần chạy lại.

CFDLab **không cần hiểu nội dung CAD, mesh hay solver**. Nội dung thật nằm trong script/journal/template của phần mềm ngoài.

### I.2. Checklist kết nối một backend

```text
BƯỚC 1  Mở terminal và tìm command chạy batch của phần mềm.
BƯỚC 2  Chạy command đó bằng tay một lần, chưa qua CFDLab.
BƯỚC 3  Viết script/journal/template cho phần mềm đó.
BƯỚC 4  Đưa tham số vào script bằng CLI args, biến môi trường hoặc template file.
BƯỚC 5  Khai báo [backends.<name>] trong project.toml.
BƯỚC 6  Khai báo stage/node dùng backend đó.
BƯỚC 7  Chạy --doctor để kiểm tra executable.
BƯỚC 8  Chạy --run một lần.
BƯỚC 9  Vào terminal REPL, dùng set ... để đổi tham số.
BƯỚC 10 Dùng watch để hot-reload khi sửa/lưu file project.toml hoặc template.
```

### I.3. Ba cách truyền tham số

#### Cách A — Truyền trực tiếp trên command line

Dùng khi phần mềm/script hỗ trợ argument:

```toml
[parameters.geometry]
length = 1.0
height = 0.2

[backends.freecad]
command = ["FreeCADCmd", "make_geometry.py", "--length", "{geometry.length}", "--height", "{geometry.height}", "--out", "model.step"]
```

#### Cách B — Truyền qua biến môi trường

Dùng tốt cho NX journal, ICEM replay, Tecplot macro, các commercial tool khó truyền CLI:

```toml
[backends.nx]
command = ["/usr/siemens/nx2306/NXBIN/run_journal", "nx_geometry.py"]
environment = {
  CFD_LENGTH = "{geometry.length}",
  CFD_HEIGHT = "{geometry.height}",
  CFD_OUT = "model.step"
}
```

Trong Python journal đọc:

```python
import os
length = float(os.environ["CFD_LENGTH"])
height = float(os.environ["CFD_HEIGHT"])
out = os.environ["CFD_OUT"]
```

#### Cách C — Render input deck/template trước rồi gọi phần mềm

Dùng tốt nhất cho SU2 `.cfg`, Fluent `.jou`, OpenFOAM dictionaries, ICEM `.rpl`:

Template `case.cfg.in`:

```text
MACH_NUMBER= {solve.mach}
AOA= {geometry.aoa}
EXT_ITER= {solve.iterations}
MESH_FILENAME= {artifacts.mesh}
```

Sau khi render thành `case.cfg`, backend gọi:

```toml
[backends.su2]
command = ["SU2_CFD", "case.cfg"]
```

Trong code Python tham chiếu có `InputDeck` để render template:

```python
from pathlib import Path
from cfdlab.orchestrator import CaseWorkspace, InputDeck

workspace = CaseWorkspace(Path("my_project"), run_id="run001", case_id="aoa_2")
context = workspace.context(
    parameters={"geometry": {"aoa": 2.0}, "solve": {"mach": 0.3, "iterations": 500}},
    artifacts={"mesh": "mesh.su2"},
)
InputDeck(Path("case.cfg.in"), "case.cfg").render(context)
```

### I.4. Kết nối FreeCAD CAD

1. Tạo `freecad_model.py`:

```python
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--length", type=float, required=True)
parser.add_argument("--height", type=float, required=True)
parser.add_argument("--out", required=True)
args = parser.parse_args()

# Trong case thật: import FreeCAD, Part và dựng geometry tại đây.
# Ở đây chỉ minh họa output contract.
Path(args.out).write_text(f"STEP placeholder length={args.length} height={args.height}\n")
```

2. Khai báo backend:

```toml
[parameters.geometry]
length = 1.0
height = 0.2
cad_file = "model.step"

[workflow]
cad = "freecad"

[backends.freecad]
command = ["FreeCADCmd", "freecad_model.py", "--length", "{geometry.length}", "--height", "{geometry.height}", "--out", "{geometry.cad_file}"]
```

3. Chạy:

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --doctor
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml --run
```

### I.5. Kết nối Gmsh meshing

```toml
[parameters.mesh]
size = 0.01
mesh_file = "mesh.su2"

[workflow]
mesh = "gmsh"

[backends.gmsh]
command = ["gmsh", "{geometry.cad_file}", "-3", "-clmax", "{mesh.size}", "-format", "su2", "-o", "{mesh.mesh_file}"]
```

Nếu dùng `.geo` template, tạo `mesh.geo.in`:

```text
Merge "{geometry.cad_file}";
Mesh.CharacteristicLengthMax = {mesh.size};
Mesh 3;
Save "{mesh.mesh_file}";
```

Rồi backend:

```toml
[backends.gmsh_geo]
command = ["gmsh", "mesh.geo", "-3"]
```

### I.6. Kết nối SU2 solver

1. Tạo `case.cfg.in`:

```text
SOLVER= EULER
MACH_NUMBER= {solve.mach}
AOA= {geometry.aoa}
EXT_ITER= {solve.iterations}
MESH_FILENAME= {mesh.mesh_file}
CONV_FILENAME= history
```

2. Render template thành `case.cfg` bằng script nhỏ `render_inputs.py` hoặc bằng API `InputDeck`.

3. Backend:

```toml
[parameters.solve]
mach = 0.3
iterations = 500

[backends.su2]
command = ["SU2_CFD", "case.cfg"]
```

MPI:

```toml
[parameters.resources]
ranks = 8

[backends.su2_mpi]
command = ["mpirun", "-np", "{resources.ranks}", "SU2_CFD", "case.cfg"]
```

### I.7. Kết nối OpenFOAM

OpenFOAM thường cần chạy nhiều lệnh trong một case directory. Cách thực tế là tạo script `run_openfoam.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
blockMesh
decomposePar -force
mpirun -np "${CFD_RANKS}" simpleFoam -parallel
reconstructPar
```

Backend:

```toml
[parameters.resources]
ranks = 8

[backends.openfoam]
cwd = "foam_case"
command = ["bash", "run_openfoam.sh"]
environment = { CFD_RANKS = "{resources.ranks}" }
```

### I.8. Kết nối ANSYS Fluent

1. Tạo journal `solve.jou` hoặc `solve.jou.in`:

```text
/file/read-case mesh.cas
/solve/initialize/hyb-initialization
/solve/iterate {solve.iterations}
/report/forces/force-vector yes wall () 1 0 0
/file/write-case-data result.cas.h5
/exit yes
```

2. Backend batch không GUI:

```toml
[parameters.solve]
iterations = 500

[parameters.resources]
ranks = 8

[backends.fluent]
command = ["/opt/ansys_inc/v242/fluent/bin/fluent", "3ddp", "-g", "-t", "{resources.ranks}", "-i", "solve.jou"]
```

3. Nếu license nằm ở server:

```toml
[backends.fluent]
command = ["/opt/ansys_inc/v242/fluent/bin/fluent", "3ddp", "-g", "-t", "{resources.ranks}", "-i", "solve.jou"]
environment = { ANSYSLMD_LICENSE_FILE = "1055@license-server" }
```

### I.9. Kết nối Siemens NX

NX batch thường chạy bằng `run_journal`:

```toml
[backends.nx]
command = ["/usr/siemens/nx2306/NXBIN/run_journal", "nx_geometry.py"]
environment = {
  CFD_LENGTH = "{geometry.length}",
  CFD_HEIGHT = "{geometry.height}",
  CFD_OUT = "model.prt"
}
```

Trong `nx_geometry.py`, đọc environment rồi dùng NXOpen API để dựng geometry. CFDLab không gọi NXOpen trực tiếp.

### I.10. Kết nối ANSYS ICEM CFD

```toml
[backends.icem]
command = ["/opt/ansys_inc/v242/icemcfd/linux64_amd/bin/icemcfd", "-batch", "-script", "mesh.rpl"]
environment = {
  CFD_CAD = "model.step",
  CFD_MESH_SIZE = "{mesh.size}",
  CFD_MESH_OUT = "mesh.cas"
}
```

Trong `mesh.rpl`, đọc biến môi trường theo cú pháp Tcl/ICEM phù hợp rồi export mesh.

### I.11. Kết nối ParaView hoặc Tecplot post-processing

ParaView batch:

```toml
[backends.paraview]
command = ["pvpython", "post.py", "--input", "result.vtk", "--image", "contour.png"]
```

Tecplot batch:

```toml
[backends.tecplot]
command = ["/usr/local/tecplot360/bin/tec360", "-b", "-p", "post.mcr"]
environment = { CFD_RESULT = "result.plt", CFD_IMAGE = "contour.png" }
```

Luôn nhớ thêm lệnh thoát cuối macro/journal để chương trình không treo.

### I.12. Hot-reload giống Workbench

Chạy tương tác:

```bash
PYTHONPATH=src python3 -m cfdlab.orchestrator project.toml
```

Trong prompt `cfdlab>`:

```text
run
set geometry.aoa 4.0     # chạy lại CAD/Mesh/Solve/Post nếu geometry ảnh hưởng
set mesh.size 0.005      # chạy lại Mesh/Solve/Post
set solve.iterations 100 # chạy lại Solve/Post
save
watch                   # theo dõi file, sửa/lưu project.toml là tự reload
```

Với graph mode, dùng `watches` trong từng `[[nodes]]` để nói rõ node nào phụ thuộc tham số nào:

```toml
[[nodes]]
id = "solve"
stage = "solve"
backend = "su2"
depends_on = ["mesh"]
watches = ["solve", "physics", "geometry.aoa"]
```

### I.13. Code Python tham chiếu cho người dùng nâng cao

```python
from pathlib import Path
from cfdlab.orchestrator import (
    AerodynamicSweep,
    CaseWorkspace,
    CommandBackend,
    InputDeck,
    extract_metrics,
    polar_metrics,
)

root = Path("research_project")
workspace = CaseWorkspace(root, run_id="polar", case_id="aoa_2")
context = workspace.context(
    parameters={
        "geometry": {"aoa": 2.0, "airfoil": "NACA0012"},
        "mesh": {"size": 0.01},
        "solve": {"mach": 0.3, "iterations": 500},
        "resources": {"ranks": 4},
    },
    artifacts={"mesh": "mesh.su2", "solution": "solution.dat"},
)

# 1) Render solver input deck.
InputDeck(Path("case.cfg.in"), "case.cfg").render(context)

# 2) Call external solver. Replace echo with SU2_CFD/fluent/openfoam script.
backend = CommandBackend("solver", ("python", "-c", "print('CL = 0.5\\nCD = 0.03\\nResidual = 1e-6')"))
result = backend.execute(context.template_scope(), stdout_path=context.logs_dir / "solver.out")

# 3) Extract metrics from a log produced by the external tool.
metrics = extract_metrics(context.logs_dir / "solver.out", polar_metrics())
print(metrics)

# 4) Generate aero polar cases.
sweep = AerodynamicSweep(angles=(-4, -2, 0, 2, 4, 6), mach=(0.3,), reynolds=(1e6,))
for override in sweep.overrides():
    print(override)
```

### I.14. File tham chiếu có sẵn trong repo

- `examples/orchestrator/aero_research_reference.toml`: case nghiên cứu khí động học dummy, chạy được không cần CAE.
- `examples/orchestrator/backend_connection_snippets.toml`: snippet copy/paste cho FreeCAD, Gmsh, SU2, OpenFOAM, NX, ICEM, Fluent, Tecplot.
- `docs/orchestrator_aerospace_research.md`: tổng quan core nghiên cứu/production.

Chạy thử reference dummy:

```bash
cd /home/nghia/Research/CFDLab
PYTHONPATH=src python3 -m cfdlab.orchestrator examples/orchestrator/aero_research_reference.toml --run
```
