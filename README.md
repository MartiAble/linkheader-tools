# linkheader-tools

Tiny dependency-free helpers for parsing and building HTTP `Link` headers in Python.

`linkheader-tools` is aimed at the boring-but-useful case: API clients that need to read pagination headers such as GitHub-style `rel="next"` / `rel="last"` links without pulling in a heavier HTTP framework.

## Why

Many APIs expose pagination and related metadata through the HTTP `Link` header. This package gives you a small, framework-agnostic way to:

- parse a raw `Link` header into structured objects
- group links by `rel`
- fetch the first link for a given `rel`
- build a valid `Link` header back from Python data

## Installation

```bash
pip install linkheader-tools
```

## Quick start

```python
from linkheader_tools import find_link, links_by_rel, parse_link_header

header = (
    '<https://api.example.com/items?page=2>; rel="next", '
    '<https://api.example.com/items?page=5>; rel="last"'
)

links = parse_link_header(header)
print(links[0].url)
# https://api.example.com/items?page=2

next_link = find_link(header, "next")
print(next_link.url if next_link else None)
# https://api.example.com/items?page=2

grouped = links_by_rel(header)
print(grouped["last"][0].url)
# https://api.example.com/items?page=5
```

## API

### `LinkValue`

A dataclass representing one parsed link-value.

```python
from linkheader_tools import LinkValue

link = LinkValue(
    url="https://api.example.com/items?page=2",
    params={"rel": "next", "title": "Next page"},
)
```

Attributes:

- `url: str`
- `params: dict[str, str]`
- `rel: str | None` — convenience property for `params.get("rel")`

### `parse_link_header(header_value)`

Returns a list of `LinkValue` objects.

```python
from linkheader_tools import parse_link_header

links = parse_link_header('<https://example.com>; rel="alternate"; title="Docs"')
```

### `links_by_rel(header_value)`

Returns a dictionary of `rel -> list[LinkValue]`.

If a link contains multiple relation names (for example `rel="next collection"`), the same link appears under each rel key.

### `find_link(header_value, rel)`

Returns the first `LinkValue` for a given relation name, or `None`.

### `build_link_header(values)`

Builds a `Link` header string from:

- `LinkValue` instances
- mappings like `{"url": "...", "params": {"rel": "next"}}`

```python
from linkheader_tools import LinkValue, build_link_header

header = build_link_header([
    LinkValue(url="https://example.com?page=2", params={"rel": "next"}),
    {"url": "https://example.com?page=5", "params": {"rel": "last"}},
])
```

## Design notes

### DX goals

- tiny public API
- no runtime dependencies
- works with any HTTP client
- pleasant enough for scripts, robust enough for production helpers

### README structure

The package is intentionally documented around real API-client usage instead of RFC deep-dives.

### Architecture

- `src/linkheader_tools/core.py` — parser, grouping helpers, builder
- `src/linkheader_tools/__init__.py` — small public export surface
- `tests/test_linkheader_tools.py` — standard-library unit tests

## Release checklist

- [x] choose a narrow MVP
- [x] define public API and module layout
- [x] implement parser and builder helpers
- [x] add tests for normal and edge cases
- [x] write an English README
- [x] add GitHub Actions CI (prepared locally; may be omitted from pushed repo if token scope blocks workflow upload)
- [ ] publish to PyPI

## Limitations

Current scope is intentionally small:

- parser targets common production `Link` header shapes rather than every obscure RFC edge case
- parameters are normalized into strings only
- builder always renders parameter values as quoted strings
- package has been verified with unit tests, but not yet against a large corpus of real-world headers
- GitHub Actions workflow may be omitted from the pushed repository when the available token lacks `workflow` scope

## License

MIT
