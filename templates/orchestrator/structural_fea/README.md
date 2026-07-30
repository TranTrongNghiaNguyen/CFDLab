# Structural FEA Adapter/Journal Pack

Bài toán: phân tích kết cấu tĩnh tuyến tính cho bracket/wing rib/panel.

Pipeline mẫu:

```text
CAD:      build123d/FreeCAD/NX -> part.step
Mesh/FEA: Abaqus / CalculiX / Nastran
Post:     Abaqus Python / ParaView / custom parser -> max stress/displacement
```

Các template dưới đây dùng input deck dạng text để CFDLab render tham số rồi gọi solver ngoài.
