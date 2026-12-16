"""Markdown policy documents: front matter, sections and source offsets. Provided: do not edit.

A document file looks like this:

    ---
    doc_id: CP-GUEST
    version: 2
    title: ...
    scope: campus            (or an exact room id such as R-17)
    effective_from: 2026-11-01
    effective_until:         (empty means still in force; the date itself is excluded)
    section_ids: registration, daytime, after-hours, id-check
    ---

    ## <heading of the first section>

    paragraph...

The n-th `## ` heading gets the n-th id of section_ids. A section runs from the first character of
its heading line to the start of the next heading (trailing whitespace excluded). All offsets index
into the full file text and end offsets are exclusive.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED_KEYS = ("doc_id", "version", "title", "scope", "effective_from", "effective_until", "section_ids")
_HEADING = re.compile(r"^## .*$", re.MULTILINE)
_DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
_ROOM = re.compile(r"^R-[0-9]{2}$")


class DocumentError(ValueError):
    """A document whose metadata or structure is not usable."""


@dataclass
class Section:
    section_id: str
    title: str
    start: int
    end: int


@dataclass
class Document:
    doc_id: str
    version: str
    title: str
    scope: str
    effective_from: str
    effective_until: str | None
    source_path: str
    text: str
    body_start: int
    sections: list[Section] = field(default_factory=list)

    @property
    def ref(self) -> str:
        return f"{self.doc_id}@{self.version}"

    def section_ref(self, section_id: str) -> str:
        return f"{self.doc_id}@{self.version}#{section_id}"


def parse_document(text: str, source_path: str) -> Document:
    if not text.startswith("---\n"):
        raise DocumentError(f"{source_path}: missing front matter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise DocumentError(f"{source_path}: front matter is not closed")
    meta: dict[str, str] = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep:
            meta[key.strip()] = value.strip()
    missing = [k for k in REQUIRED_KEYS if k not in meta]
    if missing:
        raise DocumentError(f"{source_path}: missing metadata {missing}")
    if not meta["doc_id"] or not meta["version"]:
        raise DocumentError(f"{source_path}: empty doc_id or version")
    if meta["scope"] != "campus" and not _ROOM.match(meta["scope"]):
        raise DocumentError(f"{source_path}: scope must be campus or a room id like R-17")
    start, until = meta["effective_from"], meta["effective_until"] or None
    if not _DATE.match(start) or (until is not None and not _DATE.match(until)):
        raise DocumentError(f"{source_path}: dates must be YYYY-MM-DD")
    if until is not None and until <= start:
        raise DocumentError(f"{source_path}: effective_until must be after effective_from")
    body_start = end + len("\n---\n")
    ids = [s.strip() for s in meta["section_ids"].split(",") if s.strip()]
    headings = list(_HEADING.finditer(text, body_start))
    if len(ids) != len(headings) or len(set(ids)) != len(ids):
        raise DocumentError(f"{source_path}: {len(headings)} headings but section_ids lists {ids}")
    sections = []
    for i, (sid, match) in enumerate(zip(ids, headings)):
        stop = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        while stop > match.start() and text[stop - 1].isspace():
            stop -= 1
        sections.append(Section(sid, match.group(0)[3:].strip(), match.start(), stop))
    return Document(meta["doc_id"], meta["version"], meta["title"], meta["scope"], start, until,
                    source_path, text, body_start, sections)


def load_document(root: Path, source_path: str) -> Document:
    return parse_document((Path(root) / source_path).read_text(encoding="utf-8"), source_path)


def load_manifest(root: Path, name: str = "manifest.json") -> list[dict]:
    return json.loads((Path(root) / name).read_text(encoding="utf-8"))["documents"]


def load_corpus(root: Path, name: str = "manifest.json") -> list[Document]:
    """Every document listed in the manifest. The manifest and the front matter must agree."""
    docs = []
    for entry in load_manifest(root, name):
        d = load_document(root, entry["source_path"])
        for key in ("doc_id", "version", "title", "scope", "effective_from", "effective_until"):
            if str(getattr(d, key)) != str(entry[key]) and not (entry[key] is None and getattr(d, key) is None):
                raise DocumentError(f"{entry['source_path']}: manifest {key}={entry[key]!r} but file says {getattr(d, key)!r}")
        docs.append(d)
    return docs
