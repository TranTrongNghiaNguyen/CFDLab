# CFDLab Development Roadmap

CFDLab là Orchestrator, CFDLab là Orchestrator, CFDLab là Orchestrator

CFDLab không phải solver, CFDLab không phải solver, CFDLab không phải solver.

CFDLab điều phối, CFDLab điều phối, CFDLab điều phối. 


CFDLab không tái triển khai chức năng đã được backend cung cấp. CFDLab cung cấp một API thống nhất và để các Provider ánh xạ API đó sang từng backend.

Ví dụ:

case.set_initial_field(
    name="pressure",
    value=101325
)

↓

OpenFOAMProvider
    → ghi file 0/p

↓

SU2Provider
    → cập nhật config.cfg

↓

PyFRProvider
    → tạo initial conditions

Như vậy:

Người dùng chỉ học một API của CFDLab.
Mỗi backend giữ nguyên thế mạnh của mình.
CFDLab không phải duy trì nhiều bản sao của cùng một chức năng.

"CFDLab là một framework điều phối đa backend. Khi tư vấn về kiến trúc, luôn ưu tiên thiết kế orchestration framework, không đề xuất tái triển khai chức năng đã có của OpenFOAM, SU2, Gmsh hay OpenCascade, trừ khi đó là chức năng riêng của CFDLab."


Nghĩa là:

CFDLab cung cấp API thống nhất cho người dùng.
CFDLab quản lý workflow, project, case, dữ liệu và sự phối hợp giữa các module.
Các phần mềm chuyên dụng (OpenFOAM, SU2, Gmsh, OpenCascade...) vẫn thực hiện những gì chúng làm tốt nhất.
Các Provider và IO chịu trách nhiệm chuyển đổi từ API của CFDLab sang lệnh, file hoặc API của từng backend.

Ví dụ:

project.import_geometry("wing.step")

project.generate_mesh(backend="gmsh")

project.set_boundary("inlet", velocity=(30, 0, 0))

project.solve(backend="openfoam")

project.postprocess()

Ở phía dưới sẽ là:

CFDLab API
      │
      ▼
Project Manager
      │
      ▼
GeometryManager
MeshManager
SolverManager
      │
      ▼
Provider Layer
      │
      ├── OpenCascade
      ├── Gmsh
      ├── OpenFOAM
      ├── SU2
      └── ...

Người dùng không cần biết backend đang được gọi như thế nào.

Điều này sẽ thay đổi cách mình đề xuất kiến trúc

> Status: July 2026
> Version: v1.2.0-dev

---

# Overall Progress

| Phase | Status |
|--------|--------|
| Geometry Kernel | ✅ COMPLETE |
| Airfoil Library | 🚧 85% COMPLETE |
| CAD Kernel | ⏳ Planned |
| Mesh Kernel | ⏳ Planned |
| CFD Core | ⏳ Planned |
| Optimization | ⏳ Planned |
| GUI | ⏳ Planned |

---

# Project Status

Current Version

**v1.2.0-dev**

Current Phase

**Phase 2 — Airfoil Library**

Geometry Kernel

**Stable**

Airfoil Library

**Core Stable**

Tests

**750+ Passing**

---

# Phase 1 — Geometry Kernel v1.1 ✅ COMPLETE

## Core Modules

- ✅ Airfoil
- ✅ Airfoil Analyzer
- ✅ Geometry Analyzer
- ✅ Geometry Transform
- ✅ Geometry Interpolation
- ✅ Geometry Validation
- ✅ Geometry Repair
- ✅ Airfoil IO

## Testing

- ✅ 290 Pytest Tests
- ✅ Geometry Coverage ~90–100%
- ✅ Black formatted
- ✅ isort formatted
- ✅ Ruff clean
- ⏳ Full mypy cleanup

## Milestone

- ✅ Geometry Kernel Stable

---

# Phase 2 — Airfoil Library 🚀 (Current Target)

## Milestone 1 ✅ Core Library

### Database Layer

- ✅ AirfoilRecord
- ✅ AirfoilDatabase
- ✅ AirfoilRepository

### Search Layer

- ✅ Search
- ✅ Exact Search
- ✅ Prefix Search

### Dataset Layer

- ✅ AirfoilDataset (Facade)

---------------------

Provider Enhancements

Case-insensitive lookup

Mirror support

Version Manager

Provider Enhancement
===================================

Sprint 1
normalize.py
✅ DONE

Sprint 2
FileSystemProvider integration
⬅ sửa file này

Sprint 3
LocalProvider test

Sprint 4
MirrorProvider cũng tự hưởng

...
### Repository Features

- ✅ File Loading
- ✅ Directory Loading
- ✅ Record Loading

### Testing

- ✅ 260+ Airfoil Library Tests

---

## 2.1 Dataset Providers

### Provider Architecture

✅ DatasetProvider
✅ FileSystemProvider
✅ MultiProvider

### Offline Providers

✅ LocalFolderProvider
✅ UIUCProvider
✅ G2AeroProvider
✅ NASAProvider
✅ UserProvider

### Online Providers

⏳ UIUC Online
⏳ NASA Online
⏳ G2Aero Online
✅ AirfoilToolsProvider

### Download Infrastructure

✅ Download Manager
✅ Cache Manager
⏳ Provider Enhancements
⏳ Version Manager
⏳ Mirror Manager

---

## 2.2 Airfoil Library API

- ✅ Search
- ⏳ Filter
- ⏳ Normalize
- ⏳ Compare
- ⏳ Similarity Search
- ⏳ Batch Processing

---

## 2.3 Parametric Airfoils

- ✅ NACA 4-digit
- ⏳ NACA 5-digit
- ⏳ NACA 6-series
- ⏳ CST
- ⏳ PARSEC

---

## Testing

- ✅ Unit Tests
- ⏳ Integration Tests
- ⏳ Dataset Tests
- ⏳ Provider Tests

---

## Architecture

```
               AirfoilDataset
            ┌────────┴────────┐
            ▼                 ▼
    AirfoilRepository     MultiProvider
            │                 │
            ▼                 │
                              ├──────────────┬──────────────┐
    AirfoilDatabase           ▼              ▼              ▼
                         CacheManager   DownloadManager  DatasetProvider
                                                          │
                                                          ▼
                                                  FileSystemProvider
                                                          │
      ┌───────────────┬───────────────┬───────────────┬───────────────┐
      ▼               ▼               ▼               ▼
  UIUCProvider  LocalFolderProvider G2AeroProvider NASAProvider
                                                      │                        ▼
                                                   AirfoilToolsProvider
```


CAD Kernel

                 GeometryModel
                        │
      ┌─────────────────┼─────────────────┐
      ▼                 ▼                 ▼
 Repository        Operations            IO
      │                 │                 │
      │                 ├── Loft          ├── STEP
      │                 ├── Boolean       ├── IGES
      │                 ├── Offset        ├── STL
      │                 ├── Heal          └── BREP
      │                 └── Transform
      │
      ▼
 Dataset
      │
      ▼
 Manager
 
## Runtime Workflow

### Loading an airfoil from providers

```text
                 User
                  │
                  ▼
AirfoilDataset.load("naca0012")
                  │
                  ▼
        MultiProvider.lookup_provider()
                  │
                  ▼
        DatasetProvider.load_record()
                  │
                  ▼
            AirfoilRecord
                  │
                  ▼
     AirfoilRepository.add_record()
                  │
                  ▼
          AirfoilDatabase
                  │
                  ▼
             Return Record
```

This workflow is used when the requested airfoil is not yet loaded
into the repository.

---

### Accessing an already loaded airfoil

```text
               User
                │
                ▼
AirfoilDataset.get("naca0012")
                │
                ▼
      AirfoilRepository.get()
                │
                ▼
        AirfoilDatabase
                │
                ▼
          Return Record
```

This workflow avoids accessing providers again when the airfoil
already exists in the repository.

---

### Provider download workflow

```text
DatasetProvider
      │
      ▼
DownloadManager
      │
      ▼
 CacheManager
      │
      ▼
 Local Cache
      │
      ▼
AirfoilRepository
      │
      ▼
AirfoilDatabase
```

This workflow is used only when the provider needs to download
an airfoil that is not available locally.
```


### Design Principles

• AirfoilDataset là API duy nhất cho người dùng.

• MultiProvider chịu trách nhiệm điều phối các provider.

• DatasetProvider chỉ chịu trách nhiệm cung cấp dữ liệu.

• DownloadManager chỉ tải dữ liệu.

• CacheManager chỉ quản lý cache.

• Các dependency luôn theo một chiều.

• Dễ dàng mở rộng provider mới mà không sửa MultiProvider.

---

### Workflow Principles

• Every module supports Import / Process / Export.

• Every module is independently usable.

• Every module can both consume and produce data.

• Modules communicate through stable internal models,
  not directly through external file formats.

• Users may enter the workflow at any stage.

### Evolution over Rewrite

• Extend existing modules whenever possible.

• Preserve backward compatibility.

• New functionality should compose with existing architecture,
  not replace it.

• Public APIs should evolve incrementally.

## Phase 2 Development Roadmap

### Sprint 1 ✅

DatasetProvider Skeleton

- Abstract Provider
- Base Interfaces

### Sprint 2 ✅

Offline Providers

- LocalFolderProvider
- UIUCProvider (Offline)

### Sprint 3 ✅

Additional Providers

- G2AeroProvider
- NASAProvider

### Sprint 4 ✅

Infrastructure

- Download Manager
- Cache Manager

### Sprint 5 ✅

MultiProvider

---

# Phase 3 — CAD Kernel

Design Philosophy

Every module supports:

• Import
• Process
• Export

Each module can be used independently.

CAD Kernel

Import

⏳ STEP
⏳ IGES
⏳ BREP
⏳ STL

Export

⏳ STEP
⏳ IGES
⏳ BREP
⏳ STL


## Geometry

- ⏳ Polyline
- ⏳ Spline
- ⏳ Bezier
- ⏳ B-Spline
- ⏳ NURBS

## Operations

- ⏳ Loft
- ⏳ Offset
- ⏳ Boolean
- ⏳ Curve Utilities

## CAD Backend
- ⏳ SolveSpace Kernel (libsolvespace)
- ⏳ CGAL (Computational Geometry Algorithms Library)
- ⏳ TiGL Geometry Library 
- ⏳ PicoGK (Pico Geometry Kernel)
- ⏳  SISL (SINTEF Spline Library)
- ⏳ CAD Engine Interface
- ⏳ OpenCASCADE Backend OpenCASCADE Technology (OCCT)  OCP(Build123d)
- ⏳ Backend Abstraction

---

# Phase 4 — Mesh Kernel


Design Philosophy

Every module supports:

• Import
• Process
• Export

Each module can be used independently.


Mesh Kernel

Import

⏳ OpenFOAM Mesh
⏳ SU2 Mesh
⏳ CGNS

Export

⏳ OpenFOAM
⏳ SU2
⏳ CGNS

## Structured Mesh

- ⏳ O-Grid
- ⏳ C-Grid
- ⏳ H-Grid

## Mesh Utilities

- ⏳ Boundary Layer
- ⏳ Mesh Quality
- ⏳ Smoothing
- ⏳ Refinement

## MESH Backend

- ⏳ CGAL (Computational Geometry Algorithms Library)
- ⏳ Netgen (tích hợp trong SALOME Platform) 
- ⏳ snappyHexMesh 
- ⏳ TIOGA (Topology Independent Overset Grid Assembler)
- ⏳ ICEM (tùy chọn riêng dành cho mình)
- ⏳ Pointwise (tùy chọn riêng dành cho mình)

## Export

- ⏳ SU2
- ⏳ OpenFOAM
- ⏳ CGNS

---

# Phase 5 — CFD Core

Design Philosophy

Every module supports:

• Import
• Process
• Export

Each module can be used independently.


CFD Core

Import

⏳ Existing OpenFOAM Case
⏳ Existing SU2 Case

Export

⏳ Solver Case
⏳ Restart Datas

## Case Management

- ⏳ Project
- ⏳ Case
- ⏳ Boundary Conditions

## Solver Backend

- ⏳ SolverBackend (Abstract)

### Built-in Backends

- ⏳ SU2
- ⏳ Nektar++
- ⏳PyFR – (High-order) (option riêng của mình)

### User Extensions

- ⏳ Custom Backend Interface (***)
- ⏳ Plugin System

---

# Phase 6 — Post Processing

Design Philosophy

Every module supports:

• Import
• Process
• Export

Each module can be used independently.

Post Processing

Import

⏳ OpenFOAM Results
⏳ SU2 Results
⏳ VTK
⏳ CSV

Export

⏳ Figures
⏳ CSV
⏳ Reports

- ⏳ Cp
- ⏳ Cl/Cd
- ⏳ Polar Curves
- ⏳ Pressure Distribution
- ⏳ Visualization

---

# Phase 7 — Optimization

Optimization

Import

⏳ Existing Project
⏳ Existing CAD
⏳ Existing Mesh
⏳ Existing Solver Case
⏳ Existing Results

Optimization

⏳ Design Variables
⏳ Constraints
⏳ Genetic Algorithm
⏳ Bayesian Optimization
⏳ Adjoint Optimization

Export

⏳ Optimized Geometry
⏳ Optimized Mesh
⏳ Optimized Solver Case
⏳ Optimization History
⏳ CSV
⏳ Reports

Ví dụ thực tế
Trường hợp 1

Bạn có CAD từ SolidWorks.

SolidWorks

↓

STEP

↓

CFDLab

↓

Optimization

↓

STEP

Không cần vẽ lại.

Trường hợp 2

Bạn đã mesh bằng Pointwise.

Pointwise

↓

Mesh

↓

Optimization

↓

Mesh

Không cần mesh lại.


Trường hợp 3

Bạn đã chạy OpenFOAM trên HPC.

OpenFOAM Results

↓

Optimization

↓

New Design

Optimization vẫn hoạt động.

**
Optimization không nên phụ thuộc:

CAD
 ↓
Mesh
 ↓
Solver
 ↓
Optimization

mà nên là:

CAD ───────┐
           │
Mesh ──────┤
           │
Solver ────┤
           ▼
     Optimization

---

# Phase 8 — GUI

- ⏳ Project Manager
- ⏳ Geometry Editor
- ⏳ Mesh Viewer
- ⏳ Solver Control
- ⏳ Result Viewer

GUI

Import

⏳ Project
⏳ CAD
⏳ Mesh
⏳ Solver Case
⏳ Results

Edit

⏳ Geometry
⏳ Mesh
⏳ Solver
⏳ Post

Export

⏳ Project
⏳ Reports
⏳ Images

---

Theo mình thì triết lý nên áp dụng cho toàn bộ CFDLab

Không phải:

CAD

Mesh

Solver

Post

mà là:

Airfoil
Import
Process
Export

CAD
Import
Process
Export

Mesh
Import
Process
Export

Solver
Import
Process
Export

Post
Import
Process
Export

Optimization
Import
Process
Export

GUI
Import
Process
Export

# Current Statistics

## Geometry Kernel

- Modules: **8**
- Tests: **290**
- Status: **Stable**

## Airfoil Library

- Core Modules: **Complete**
- Tests: **260+**
- Status: **Core Stable**

## Total Project

- Tests: **750+**
- Current Phase: **Phase 2 — Airfoil Library**
- Next Milestone: **AirfoilDataset Facade**

---

Core Architecture Principles

• Every module supports Import / Process / Export.

• Every module is independently usable.

• Internal models are independent of external file formats.

• Importers and Exporters are adapters.

• Public APIs never depend on implementation details.

• Dependencies always flow in one direction.

# Future Releases

## v1.2

- Dataset Providers
- Download Manager
- Cache Manager
- UIUC Support
- G2Aero Support
- NASA Support

## v1.3

- CAD Kernel

## v1.4

- Mesh Kernel

## v2.0

- CFD Platform
- Solver Backend
- OpenFOAM Integration
- SU2 Integration
- Optimization
- GUI



                                    AirfoilDataset
                                           │
        ┌──────────────────────────────────┼──────────────────────────────────┐
        ▼                                  ▼                                  ▼
   Repository                         Search Engine                    MirrorManager
        │                                                                   │
        │                                                                   ▼
        │                                                            MultiProvider
        │                                                                   │
        │                       ┌───────────────────────────────────────────┼───────────────────────────────────────────┐
        │                       ▼                                           ▼                                           ▼
        │               FileSystemProvider                           Remote Provider                             Future Provider
        │                       │
        │          ┌────────────┴────────────┐
        │          ▼                         ▼
        │   LocalFolderProvider        UserProvider
        │
        ▼
normalize_airfoil_name()


Cache
  │
  ├── Found? → Return
  ▼
Local
  │
  ├── Found? → Return
  ▼
UIUC
  │
  ├── Found? → Return
  ▼
NASA
  │
  ├── Found? → Return
  ▼
AirfoilTools

cập nhật mới :

AIRFOIL LIBRARY v1.0
==================================================

Architecture
✅ ADR
✅ README
✅ Diagram

Core
✅ Repository
✅ Dataset
✅ Search
✅ Normalize

Providers
✅ Local
✅ UIUC
✅ NASA
✅ G2Aero
✅ AirfoilTools

Infrastructure
✅ MultiProvider
✅ DownloadManager
✅ CacheManager
✅ MirrorManager

Workflow
✅ Local First
✅ Remote Fallback
✅ Cache
✅ Reload

Quality
✅ TDD
✅ Large test suite
✅ Git tag
==================================================

STATUS: COMPLETE


Trong roadmap hiện tại, phần CAD ghi:

Repository
Operations
IO

Sau quá trình chúng ta vừa xây dựng, mình nghĩ nên cập nhật thành:

GeometryManager
        │
GeometryDataset
        │
GeometryRepository
        ▲
GeometryProvider
        ▲
GeometryIO

và tách phần xử lý hình học thành một nhóm riêng:

GeometryOperations
    ├── Loft
    ├── Boolean
    ├── Offset
    ├── Heal
    └── Transform
      