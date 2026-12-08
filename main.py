"""GPS joke bot, revised.

The scene is a car with a driver who is completely lost and a GPS
unit that refuses to admit it. The line is built as one sentence in
three moves: the confident instruction, the turnaround that gives the
game away, and the confession delivered with the same confidence as
the instruction. That is the whole joke: the machine is lost too, but
it says so like it is still in charge, and the calm navigation voice
never breaks. The line is handed to the gate before anything is
written.

This revision restructures the builder: the line is now a small
:class:`GpsLine` assembled from a format template, the gate collects
every violation instead of stopping at the first, the output sweep
walks the directory with :func:`os.scandir`, and the writer uses
:class:`pathlib.Path`. The gate mirrors the bounty exactly: the file
must be UTF-8 text of 1 to 200 characters, not only white space, and
the line itself is checked single-line, non-blank, within the limit
and closed with a full stop before anything is written. Behaviour
and output are identical to the builder version: same 131-character
line, same ``entry.txt``, same mode 0644, and the output directory
itself is never deleted.
"""

from __future__ import annotations

import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

MAX_CHARS = 200

TEMPLATE = "{instruction} {confession}"


@dataclass(frozen=True)
class GpsLine:
    """The three moves of the lost GPS, as one sentence."""

    instruction: str = (
        "In 200 metres, turn left, then turn around, then left again."
    )
    confession: str = (
        "I have no idea where we are either, "
        "but I say it with such confidence."
    )

    def render(self) -> str:
        """Fill the template, collapsing any doubled whitespace."""
        text = TEMPLATE.format(
            instruction=self.instruction, confession=self.confession
        )
        return " ".join(text.split())


def gate_problems(line: str) -> list[str]:
    """Return every bounty gate *line* violates, or an empty list."""
    problems: list[str] = []
    if not line.strip():
        problems.append("line is empty")
    if "\n" in line or "\r" in line:
        problems.append("line must be a single line")
    if len(line) > MAX_CHARS:
        problems.append(
            "line is %d characters, over the %d limit" % (len(line), MAX_CHARS)
        )
    if not line.endswith("."):
        problems.append("line must end with a full stop")
    return problems


def clear_contents(folder: Path) -> None:
    """Empty *folder* in place; the folder itself is never removed."""
    folder.mkdir(parents=True, exist_ok=True)
    for entry in os.scandir(folder):
        if entry.is_dir(follow_symlinks=False):
            shutil.rmtree(entry.path)
        else:
            os.unlink(entry.path)


def write_entry(folder: Path, line: str) -> Path:
    """Write *line* plus a newline to ``entry.txt`` in *folder*."""
    destination = folder / "entry.txt"
    destination.write_text(line + "\n", encoding="utf-8")
    os.chmod(destination, 0o644)
    return destination


def main(argv: list[str]) -> int:
    out_dir = Path(argv[1]) if len(argv) > 1 else Path("/output")
    line = GpsLine().render()
    problems = gate_problems(line)
    if problems:
        raise ValueError("; ".join(problems))
    clear_contents(out_dir)
    destination = write_entry(out_dir, line)
    print("wrote %d characters to %s" % (len(line), destination))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
