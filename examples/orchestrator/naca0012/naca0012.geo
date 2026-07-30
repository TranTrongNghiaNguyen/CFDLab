// NACA 4-digit airfoil in a circular farfield, meshed entirely by Gmsh.
//
// This file is case data, not orchestrator code: CFDLab never draws or meshes.
// Every value below is a DefineConstant, so the orchestrator can override it on
// the command line with -setnumber <name> <value> without editing this file.

DefineConstant[ chord = 1.0 ];
DefineConstant[ thickness = 0.12 ];
DefineConstant[ farfield_radius = 20.0 ];
DefineConstant[ size_airfoil = 0.01 ];
DefineConstant[ size_farfield = 2.0 ];
DefineConstant[ points = 80 ];

SetFactory("Built-in");

n = points;

// Cosine spacing clusters points at the leading and trailing edge, where the
// curvature is highest. The -0.1036 quartic coefficient is the closed-trailing
// edge variant, so upper and lower surfaces meet exactly at x = chord.
upper[] = {};
For i In {0:n}
  xi = 0.5 * (1 - Cos(Pi * i / n));
  yt = 5 * thickness * (0.2969 * Sqrt(xi) - 0.1260 * xi - 0.3516 * xi * xi + 0.2843 * xi * xi * xi - 0.1036 * xi * xi * xi * xi);
  upper[] += newp;
  Point(newp) = {xi * chord, yt * chord, 0, size_airfoil};
EndFor

// The lower surface reuses the shared leading and trailing edge points so the
// loop closes without duplicate geometry.
lower[] = {};
For i In {1:n-1}
  xi = 0.5 * (1 - Cos(Pi * i / n));
  yt = 5 * thickness * (0.2969 * Sqrt(xi) - 0.1260 * xi - 0.3516 * xi * xi + 0.2843 * xi * xi * xi - 0.1036 * xi * xi * xi * xi);
  lower[] += newp;
  Point(newp) = {xi * chord, -yt * chord, 0, size_airfoil};
EndFor

leading_edge = upper[0];
trailing_edge = upper[n];

Spline(1) = upper[];
Spline(2) = {trailing_edge, lower[{n-2:0:-1}], leading_edge};

// Circular farfield centred on the quarter chord.
centre = newp; Point(centre) = {0.25 * chord, 0, 0, size_farfield};
fp1 = newp; Point(fp1) = {0.25 * chord + farfield_radius, 0, 0, size_farfield};
fp2 = newp; Point(fp2) = {0.25 * chord, farfield_radius, 0, size_farfield};
fp3 = newp; Point(fp3) = {0.25 * chord - farfield_radius, 0, 0, size_farfield};
fp4 = newp; Point(fp4) = {0.25 * chord, -farfield_radius, 0, size_farfield};

Circle(3) = {fp1, centre, fp2};
Circle(4) = {fp2, centre, fp3};
Circle(5) = {fp3, centre, fp4};
Circle(6) = {fp4, centre, fp1};

Curve Loop(1) = {1, 2};
Curve Loop(2) = {3, 4, 5, 6};
Plane Surface(1) = {2, 1};

Physical Curve("airfoil") = {1, 2};
Physical Curve("farfield") = {3, 4, 5, 6};
Physical Surface("fluid") = {1};

Mesh.Algorithm = 6;
