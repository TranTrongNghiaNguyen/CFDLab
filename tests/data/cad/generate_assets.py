from build123d import *
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent

with BuildPart() as box:
    Box(10, 10, 10)

export_step(box.part, OUTPUT_DIR / "box.step")

print("✓ Generated box.step")