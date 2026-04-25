from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Optional


@dataclass(frozen=True)
class LinkValue:
    """A parsed HTTP Link header value."""

    url: str
    params: Dict[str, str]

    @property
    def rel(self) -> Optional[str]:
        return self.params.get("rel")

    def to_header_part(self) -> str:
        pieces = [f"<{self.url}>"]
        for key, value in self.params.items():
            pieces.append(f'{key}="{_escape_quotes(value)}"')
        return "; ".join(pieces)


def parse_link_header(header_value: Optional[str]) -> List[LinkValue]:
    """Parse a raw Link header string into structured values.

    The parser is designed for common production Link headers and handles:
    - multiple comma-separated link-values
    - quoted parameter values that may contain commas/semicolons
    - valueless parameters (stored as an empty string)
    """
    if not header_value:
        return []

    entries = _split_link_values(header_value)
    parsed: List[LinkValue] = []
    for entry in entries:
        entry = entry.strip()
        if not entry:
            continue
        if not entry.startswith("<"):
            raise ValueError(f"Invalid Link entry: {entry!r}")
        end = entry.find(">")
        if end == -1:
            raise ValueError(f"Missing closing '>' in Link entry: {entry!r}")

        url = entry[1:end].strip()
        params_text = entry[end + 1 :]
        params = _parse_params(params_text)
        parsed.append(LinkValue(url=url, params=params))
    return parsed


def links_by_rel(header_value: Optional[str]) -> Dict[str, List[LinkValue]]:
    grouped: Dict[str, List[LinkValue]] = {}
    for link in parse_link_header(header_value):
        rel = link.rel
        if not rel:
            continue
        for rel_name in rel.split():
            grouped.setdefault(rel_name, []).append(link)
    return grouped


def find_link(header_value: Optional[str], rel: str) -> Optional[LinkValue]:
    grouped = links_by_rel(header_value)
    matches = grouped.get(rel, [])
    return matches[0] if matches else None


def build_link_header(values: Iterable[LinkValue | Mapping[str, object]]) -> str:
    rendered: List[str] = []
    for value in values:
        if isinstance(value, LinkValue):
            rendered.append(value.to_header_part())
            continue

        raw_url = value.get("url")
        if not isinstance(raw_url, str) or not raw_url:
            raise ValueError("Each link value must include a non-empty string 'url'.")

        raw_params = value.get("params", {})
        if raw_params is None:
            raw_params = {}
        if not isinstance(raw_params, Mapping):
            raise ValueError("'params' must be a mapping when provided.")

        params = {str(k): str(v) for k, v in raw_params.items()}
        rendered.append(LinkValue(url=raw_url, params=params).to_header_part())

    return ", ".join(rendered)


def _parse_params(params_text: str) -> Dict[str, str]:
    params: Dict[str, str] = {}
    current = []
    in_quotes = False
    escape = False
    chunks: List[str] = []

    for char in params_text:
        if escape:
            current.append(char)
            escape = False
            continue
        if char == "\\" and in_quotes:
            current.append(char)
            escape = True
            continue
        if char == '"':
            in_quotes = not in_quotes
            current.append(char)
            continue
        if char == ";" and not in_quotes:
            chunk = "".join(current).strip()
            if chunk:
                chunks.append(chunk)
            current = []
            continue
        current.append(char)

    tail = "".join(current).strip()
    if tail:
        chunks.append(tail)

    for chunk in chunks:
        if chunk.startswith(";"):
            chunk = chunk[1:].strip()
        if not chunk:
            continue
        if "=" in chunk:
            key, value = chunk.split("=", 1)
            key = key.strip()
            value = value.strip()
            if value.startswith('"') and value.endswith('"') and len(value) >= 2:
                value = _unescape_quotes(value[1:-1])
            params[key] = value
        else:
            params[chunk.strip()] = ""
    return params


def _split_link_values(header_value: str) -> List[str]:
    items: List[str] = []
    current = []
    in_quotes = False
    escape = False

    for char in header_value:
        if escape:
            current.append(char)
            escape = False
            continue
        if char == "\\" and in_quotes:
            current.append(char)
            escape = True
            continue
        if char == '"':
            in_quotes = not in_quotes
            current.append(char)
            continue
        if char == "," and not in_quotes:
            items.append("".join(current).strip())
            current = []
            continue
        current.append(char)

    tail = "".join(current).strip()
    if tail:
        items.append(tail)
    return items


def _escape_quotes(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _unescape_quotes(value: str) -> str:
    return value.replace('\\"', '"').replace("\\\\", "\\")
