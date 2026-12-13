"""Store Bloom reflections in a local JSON file."""
import json
import os
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from uuid import UUID

from breathing import MIN_STRESS, MAX_STRESS
from flower import build_flower_svg, get_preset

MAX_JOURNAL_LENGTH = 4000


@dataclass
class JournalEntry:
    """A session ID, technique, two stress ratings, and an optional note."""
    session_id: str
    technique: str
    before: int
    after: int
    note: str = ""

    def __post_init__(self):
        """Check the session ID, technique, ratings, and note when an entry is made."""
        try:
            self.session_id = str(UUID(self.session_id))
        except (TypeError, ValueError, AttributeError):
            raise ValueError("The session could not be found. Please start a new check-in.") from None
        get_preset(self.technique)
        for value in (self.before, self.after):
            if type(value) is not int or not MIN_STRESS <= value <= MAX_STRESS:
                raise ValueError(f"Stress ratings must be whole numbers from {MIN_STRESS} to {MAX_STRESS}.")
        if not isinstance(self.note, str) or len(self.note) > MAX_JOURNAL_LENGTH:
            raise ValueError(f"Your note must be at most {MAX_JOURNAL_LENGTH} characters.")
        self.note = self.note.strip()


class JournalStore:
    """Save and load reflections in a local JSON file."""

    def __init__(self, path):
        """Remember where the journal JSON file is stored."""
        self.path = Path(path)

    def load(self):
        """Read entries oldest first, or return an empty list if the file is missing."""
        if not self.path.exists():
            return []
        with self.path.open(encoding="utf-8") as file:
            entries = json.load(file)
        if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
            raise ValueError("Journal data must be a list of entries.")
        try:
            for entry in entries:
                JournalEntry(entry["session_id"], entry["technique"], entry["before"], entry["after"], entry["note"])
                datetime.fromisoformat(entry["saved_at"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("Journal contains an invalid entry.") from None
        return entries

    def save(self, entry):
        """Save one entry per session; resubmitting updates that entry."""
        entries = self.load()
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        record = {"session_id": entry.session_id, "technique": entry.technique,
                  "before": entry.before, "after": entry.after, "note": entry.note,
                  "saved_at": now}
        for index, old in enumerate(entries):
            if old.get("session_id") == entry.session_id:
                entries[index] = record
                break
        else:
            entries.append(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            # Replace the journal only after the new file is completely written.
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False) as file:
                temporary = file.name
                json.dump(entries, file, indent=2, ensure_ascii=False)
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)

    def history(self):
        """Prepare entries for display, with the most recent first."""
        return [dict(entry, label=get_preset(entry["technique"])["label"],
                     flower_svg=build_flower_svg(entry["technique"]),
                     date=datetime.fromisoformat(entry["saved_at"]).strftime("%b %d, %Y · %I:%M %p"))
                for entry in reversed(self.load())]
