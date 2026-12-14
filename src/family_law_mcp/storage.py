import json
from dataclasses import asdict
from pathlib import Path

from family_law_mcp.repository import Section


def save_merged(records: list[Section], output: Path) -> None:
    existing = json.loads(output.read_text(encoding="utf-8")) if output.exists() else []
    replaced = {record.act_code for record in records}
    merged = [item for item in existing if item["act_code"] not in replaced]
    merged += [asdict(record) for record in records]
    output.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
