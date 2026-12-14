import json
import re
import sqlite3
from dataclasses import asdict, dataclass, fields
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "sections.json"


@dataclass(frozen=True)
class Section:
    act_code: str
    act_name: str
    number: str
    title: str
    text: str
    source_url: str
    as_on: str


class SectionRepository:
    def __init__(self, sections: list[Section]):
        self._sections = {(s.act_code.upper(), s.number.upper()): s for s in sections}
        self._index = sqlite3.connect(":memory:", check_same_thread=False)
        self._index.execute(
            "CREATE VIRTUAL TABLE sections USING fts5("
            "act_code UNINDEXED, number UNINDEXED, title, text, tokenize='porter unicode61')"
        )
        self._index.executemany(
            "INSERT INTO sections VALUES (?, ?, ?, ?)",
            [(code, number, s.title, s.text) for (code, number), s in self._sections.items()],
        )

    @classmethod
    def from_file(cls, path: Path = DATA_FILE) -> "SectionRepository":
        records = json.loads(path.read_text(encoding="utf-8"))
        names = {f.name for f in fields(Section)}
        return cls([Section(**{k: v for k, v in r.items() if k in names}) for r in records])

    def acts(self) -> list[dict]:
        summary: dict[str, dict] = {}
        for section in self._sections.values():
            entry = summary.setdefault(
                section.act_code,
                {"act_code": section.act_code, "act_name": section.act_name,
                 "as_on": section.as_on, "sections": 0},
            )
            entry["sections"] += 1
        return list(summary.values())

    def get(self, act_code: str, number: str) -> dict | None:
        section = self._sections.get((act_code.strip().upper(), number.strip().upper()))
        return asdict(section) if section else None

    def search(self, query: str, act_code: str | None = None, limit: int = 5) -> list[dict]:
        terms = re.findall(r"\w+", query)
        if not terms:
            return []
        match = " OR ".join(f'"{term}"' for term in terms)
        sql = "SELECT act_code, number FROM sections WHERE sections MATCH ?"
        params: list = [match]
        if act_code:
            sql += " AND act_code = ?"
            params.append(act_code.strip().upper())
        sql += " ORDER BY bm25(sections, 0, 0, 5.0, 1.0) LIMIT ?"
        params.append(max(1, min(limit, 20)))
        return [asdict(self._sections[key]) for key in self._index.execute(sql, params)]
