from __future__ import annotations

import csv
import time
from pathlib import Path

from cfdlab.geometry.primitives import (
    Box,
    Cone,
    Cylinder,
    Sphere,
)
from cfdlab.mesh import MeshGenerator


ALGORITHMS = (
    None,
    1,
    3,
    4,
    7,
    9,
    10,
)


def benchmark_case(name, geometry):

    results = []

    print(f"\n{name}")
    print("-" * 80)
    print(
        f"{'Algorithm':<10}"
        f"{'Status':<8}"
        f"{'Time(s)':<12}"
        f"{'Nodes':<10}"
        f"{'Elements':<10}"
    )

    for algorithm in ALGORITHMS:

        options = {}

        if algorithm is not None:
            options["algorithm3d"] = algorithm

        generator = MeshGenerator()

        start = time.perf_counter()

        try:

            mesh = generator.generate(
                geometry,
                options=options,
            )

            elapsed = time.perf_counter() - start

            print(
                f"{str(algorithm):<10}"
                f"{'PASS':<8}"
                f"{elapsed:<12.3f}"
                f"{mesh.n_nodes:<10}"
                f"{mesh.n_elements:<10}"
            )

            results.append(
                [
                    name,
                    algorithm,
                    "PASS",
                    elapsed,
                    mesh.n_nodes,
                    mesh.n_elements,
                ]
            )

        except Exception as exc:

            elapsed = time.perf_counter() - start

            print(
                f"{str(algorithm):<10}"
                f"{'FAIL':<8}"
                f"{elapsed:<12.3f}"
                f"{'-':<10}"
                f"{'-':<10}"
            )

            print(f"    {type(exc).__name__}: {exc}")

            results.append(
                [
                    name,
                    algorithm,
                    "FAIL",
                    elapsed,
                    "",
                    "",
                ]
            )

    return results


def main():

    rows = []

    rows.extend(
        benchmark_case(
            "Box",
            Box(
                name="box",
                length=1.0,
                width=2.0,
                height=3.0,
            ),
        )
    )

    rows.extend(
        benchmark_case(
            "Cylinder",
            Cylinder(
                name="cylinder",
                radius=1.0,
                height=2.0,
            ),
        )
    )

    rows.extend(
        benchmark_case(
            "Sphere",
            Sphere(
                name="sphere",
                radius=1.0,
            ),
        )
    )

    rows.extend(
        benchmark_case(
            "Cone",
            Cone(
                name="cone",
                bottom_radius=1.0,
                top_radius=0.0,
                height=2.0,
            ),
        )
    )

    output = Path("benchmarks") / "gmsh_algorithm_benchmark.csv"

    with output.open(
        "w",
        newline="",
    ) as f:

        writer = csv.writer(f)

        writer.writerow(
            [
                "Geometry",
                "Algorithm",
                "Status",
                "Time(s)",
                "Nodes",
                "Elements",
            ]
        )

        writer.writerows(rows)

    print(f"\nBenchmark written to {output}")


if __name__ == "__main__":
    main()