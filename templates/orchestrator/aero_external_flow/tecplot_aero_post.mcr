#!MC 1410
# Tecplot macro template for external aerodynamic post-processing.
# CFDLab passes CFD_RESULT and CFD_IMAGE as environment variables.

$!ReadDataSet '"|$ENV(CFD_RESULT)|"'
$!GlobalThreeD RotateOrigin{X = 0 Y = 0 Z = 0}
$!FieldMap [1]  Surfaces{SurfacesToPlot = BoundaryFaces}
$!Contour 1 Var = 4
$!GlobalContour 1 Legend{Show = Yes}
$!ExportSetup ExportFormat = PNG
$!ExportSetup ImageWidth = 1600
$!ExportSetup ExportFName = '|$ENV(CFD_IMAGE)|'
$!Export
$!Quit
