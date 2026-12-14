import argparse
import json
import re
from pathlib import Path

from pypdf import PdfReader

from family_law_mcp.repository import DATA_FILE, Section
from family_law_mcp.storage import save_merged

HEADING = re.compile(
    r"^[ \t]*(?:\d{1,2}\[)?(?P<number>\d{1,3}[A-Z]{0,2})\.[ \t]+"
    r"(?P<title>[A-Z\[\"“][^—–―]{2,200}?)\.?\]?\s*[—–―]",
    re.MULTILINE,
)


def extract_text(pdf_path: Path) -> str:
    return "\n".join(page.extract_text() or "" for page in PdfReader(pdf_path).pages)


def split_sections(text: str) -> dict[str, tuple[str, str]]:
    matches = list(HEADING.finditer(text))
    sections: dict[str, tuple[str, str]] = {}
    for current, following in zip(matches, matches[1:] + [None]):
        end = following.start() if following else len(text)
        number = current["number"]
        title = " ".join(current["title"].split())
        body = text[current.start():end].strip()
        if len(body) > len(sections.get(number, ("", ""))[1]):
            sections[number] = (title, body)
    return sections


def missing_numbers(numbers: list[str]) -> list[int]:
    found = {int(re.match(r"\d+", n)[0]) for n in numbers}
    return sorted(set(range(1, max(found, default=0) + 1)) - found)


def ingest(manifest_path: Path, output: Path = DATA_FILE) -> None:
    records: list[Section] = []
    for act in json.loads(manifest_path.read_text(encoding="utf-8")):
        sections = split_sections(extract_text(manifest_path.parent / act["file"]))
        if not sections:
            raise ValueError(f"No sections found in {act['file']}. Check the PDF layout.")
        records.extend(
            Section(act["code"], act["name"], number, title, body, act["source_url"], act["as_on"])
            for number, (title, body) in sections.items()
        )
        print(f"{act['code']}: {len(sections)} sections, check gaps: {missing_numbers(list(sections))}")
    save_merged(records, output)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build sections.json from official Act PDFs.")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, default=DATA_FILE)
    args = parser.parse_args()
    ingest(args.manifest, args.output)


if __name__ == "__main__":
    main()
