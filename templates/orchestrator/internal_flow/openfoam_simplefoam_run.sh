#!/usr/bin/env bash
# OpenFOAM internal-flow run adapter.
set -euo pipefail

: "${CFD_RANKS:=4}"
: "${CFD_SOLVER:=simpleFoam}"

blockMesh
surfaceFeatureExtract || true
snappyHexMesh -overwrite || true
checkMesh

decomposePar -force
mpirun -np "${CFD_RANKS}" "${CFD_SOLVER}" -parallel
reconstructPar
postProcess -func "patchAverage(name=outlet,p)" -latestTime || true
