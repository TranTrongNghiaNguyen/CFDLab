from enum import StrEnum


class MeshCapability(StrEnum):
    """Capabilities supported by mesh providers."""

    GENERATE = "generate"

    IMPORT = "import"

    EXPORT = "export"

    CONVERT = "convert"

    REFINE = "refine"

    PARTITION = "partition"