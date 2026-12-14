from mcp.server.fastmcp import FastMCP

from family_law_mcp.repository import SectionRepository

mcp = FastMCP("indian-family-law")
repository = SectionRepository.from_file()


@mcp.tool()
def list_acts() -> list[dict]:
    """List the loaded Acts, their codes, section counts and 'as on' dates."""
    return repository.acts()


@mcp.tool()
def get_section(act_code: str, number: str) -> dict:
    """Return the exact text of one section or article, for example act_code 'HMA', number '13B'."""
    section = repository.get(act_code, number)
    return section or {"error": f"Section {number} of {act_code} is not in the database."}


@mcp.tool()
def search(query: str, act_code: str | None = None, limit: int = 5) -> list[dict]:
    """Keyword search (BM25) across sections. Optionally restrict to one act_code."""
    return repository.search(query, act_code, limit)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
