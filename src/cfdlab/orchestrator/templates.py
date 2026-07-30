"""Input-deck templating for delegated CAE backends.

Templates are plain text files with dotted placeholders. Rendering only prepares
files for external tools; it does not perform CAD, meshing, solving, or physics.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from string import Formatter
from typing import Any

from .backend import BackendConfigurationError
from .workspace import RunContext


class TemplateError(ValueError):
    pass


def _lookup(scope: Mapping[str, Any], path: str) -> Any:
    value: Any = scope
    for part in path.split("."):
        if not isinstance(value, Mapping):
            raise TemplateError(f"No value supplied for '{{{path}}}'.")
        if part not in value:
            if "dir" in value:
                value = str(Path(value["dir"]) / part)
                continue
            raise TemplateError(f"No value supplied for '{{{path}}}'.")
        value = value[part]
    return value


def render_text(template: str, scope: Mapping[str, Any]) -> str:
    rendered: list[str] = []
    for literal, field_name, format_spec, conversion in Formatter().parse(template):
        rendered.append(literal)
        if field_name is None:
            continue
        if not field_name or any(token in field_name for token in "[]"):
            raise TemplateError("Only dotted placeholder names are supported.")
        value = _lookup(scope, field_name)
        if conversion == "r":
            value = repr(value)
        elif conversion == "s":
            value = str(value)
        elif conversion is not None:
            raise BackendConfigurationError(f"Unsupported conversion '!{conversion}'.")
        rendered.append(format(value, format_spec))
    return "".join(rendered)


@dataclass(frozen=True, slots=True)
class InputDeck:
    """Render one template file into a case input file."""

    template: Path
    output: str | Path

    def render(self, context: RunContext) -> Path:
        target = Path(self.output)
        if not target.is_absolute():
            target = context.inputs_dir / target
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_text(self.template.read_text(encoding="utf-8"), context.template_scope()), encoding="utf-8")
        return target


    def render_into(self, directory: Path, parameters: Mapping[str, Any]) -> Path:
        """Render straight into a backend's working directory.

        Most physics a researcher wants to sweep lives inside the external
        program's own input deck, not on its command line: SU2 keeps angle of
        attack and Mach number in its ``.cfg``, Gmsh keeps sizing in its
        ``.geo``. Rendering next to the working directory puts the file exactly
        where the command already expects it.
        """

        target = Path(self.output)
        if not target.is_absolute():
            target = directory / target
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_text(self.template.read_text(encoding="utf-8"), parameters), encoding="utf-8")
        return target


def render_decks(decks: list[InputDeck], context: RunContext) -> list[Path]:
    return [deck.render(context) for deck in decks]
