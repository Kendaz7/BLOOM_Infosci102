"""Save session flowers and redraw them in the garden."""
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from uuid import UUID

from flower import build_flower_svg, get_preset


class GardenStore:
    """A small JSON store for a garden on this computer."""

    def __init__(self, path):
        """Remember where the garden JSON file is stored."""
        self.path = Path(path)

    def load(self):
        """Read saved flowers, or return an empty list if the file is missing."""
        if not self.path.exists():
            return []
        with self.path.open(encoding="utf-8") as file:
            entries = json.load(file)
        if not isinstance(entries, list):
            raise ValueError("Garden data must be a list.")
        return entries

    def add(self, session_id, technique):
        """Save one flower per session; return False if it was already saved."""
        # Validate both values before saving. The technique also selects the flower.
        session_id = str(UUID(session_id))
        get_preset(technique)
        entries = self.load()
        if any(entry["id"] == session_id for entry in entries):
            return False
        entries.append({"id": session_id, "technique": technique,
                        "completed_at": datetime.now().astimezone().isoformat(timespec="seconds")})
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Write to a temporary file first so a failed write does not replace the garden.
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent,
                                             delete=False) as file:
                temporary = file.name
                json.dump(entries, file, indent=2)
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
        return True

    def flowers(self):
        """Return newest flowers first, with their SVG and readable labels."""
        flowers = []
        for entry in reversed(self.load()):
            # Use the saved session ID to keep each flower's placement consistent.
            seed = UUID(entry["id"]).int
            flowers.append(dict(
                entry, label=get_preset(entry["technique"])["label"],
                svg=build_flower_svg(entry["technique"]),
                date=datetime.fromisoformat(entry["completed_at"]).strftime("%b %d, %Y"),
                offset=seed % 76, angle=(seed >> 8) % 25 - 12,
                size=96 + (seed >> 16) % 25,
            ))
        return flowers
