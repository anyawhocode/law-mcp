import argparse
import json
from pathlib import Path

from family_law_mcp.repository import DATA_FILE, Section
from family_law_mcp.storage import save_merged

BUNDLED_DIR = Path(__file__).resolve().parents[2] / "upstream" / "indian-legal-mcp"
UPSTREAM_URL = "https://github.com/anyawhocode/law-mcp/blob/main/upstream/indian-legal-mcp/data/raw"
AS_ON = "Unverified: bundled dataset snapshot of 2026-10-19"
ACTS = {
    "HMA": ("Hindu Marriage Act, 1955", "hindu_marriage_act_1955.json"),
    "HSA": ("Hindu Succession Act, 1956", "hindu_succession_act_1956.json"),
    "HAMA": ("Hindu Adoptions and Maintenance Act, 1956", "hindu_adoptions_and_maintenance_act_1956.json"),
    "SMA": ("Special Marriage Act, 1954", "special_marriage_act_1954.json"),
    "GWA": ("Guardians and Wards Act, 1890", "guardians_and_wards_act_1890.json"),
}
CONSTITUTION_FILE = "constitution_of_india_articles.jsonl"


def act_sections(raw_dir: Path) -> list[Section]:
    records = []
    for code, (name, file_name) in ACTS.items():
        payload = json.loads((raw_dir / file_name).read_text(encoding="utf-8"))
        items = payload["sections"]
        for item in items.values() if isinstance(items, dict) else items:
            records.append(Section(code, name, item["section_number"], item["section_title"].strip(),
                                   item["text"], f"{UPSTREAM_URL}/{file_name}", AS_ON))
    return records


def constitution_articles(raw_dir: Path) -> list[Section]:
    lines = (raw_dir / CONSTITUTION_FILE).read_text(encoding="utf-8").splitlines()
    return [
        Section("COI", "Constitution of India", item["article_number"], item["article_title"],
                item["text"], f"{UPSTREAM_URL}/{CONSTITUTION_FILE}",
                "1 May 2026, per bundled dataset (unverified)")
        for item in map(json.loads, filter(str.strip, lines))
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Import family law text from the bundled dataset in upstream/indian-legal-mcp.")
    parser.add_argument("repository", type=Path, nargs="?", default=BUNDLED_DIR)
    parser.add_argument("--output", type=Path, default=DATA_FILE)
    args = parser.parse_args()
    raw_dir = args.repository / "data" / "raw"
    save_merged(act_sections(raw_dir) + constitution_articles(raw_dir), args.output)


if __name__ == "__main__":
    main()
