# Internal Flow Adapter/Journal Pack

Bài toán: dòng chảy trong ống/duct/nozzle/manifold.

Pipeline mẫu:

```text
CAD:     build123d/FreeCAD/NX -> duct.step
Mesh:    Gmsh/ICEM/Fluent Meshing -> duct mesh
Solve:   Fluent/OpenFOAM/SU2 incompressible/compressible internal flow
Post:    pressure drop, mass flow, wall shear, contour
```

Tham số chính: chiều dài duct, đường kính inlet/outlet, bend radius, mesh size, Reynolds, inlet velocity, outlet pressure, turbulence model.
