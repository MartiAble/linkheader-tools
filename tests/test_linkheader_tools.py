import unittest

from linkheader_tools import LinkValue, build_link_header, find_link, links_by_rel, parse_link_header


class ParseLinkHeaderTests(unittest.TestCase):
    def test_parses_common_pagination_header(self):
        header = (
            '<https://api.example.com/items?page=2>; rel="next", '
            '<https://api.example.com/items?page=5>; rel="last"'
        )

        links = parse_link_header(header)

        self.assertEqual(2, len(links))
        self.assertEqual("https://api.example.com/items?page=2", links[0].url)
        self.assertEqual("next", links[0].rel)
        self.assertEqual("last", links[1].rel)

    def test_handles_commas_and_semicolons_inside_quotes(self):
        header = '<https://example.com>; rel="alternate"; title="Docs, API; v2"'

        link = parse_link_header(header)[0]

        self.assertEqual("Docs, API; v2", link.params["title"])

    def test_groups_multi_rel_values(self):
        header = '<https://example.com>; rel="next collection"'

        grouped = links_by_rel(header)

        self.assertIn("next", grouped)
        self.assertIn("collection", grouped)
        self.assertEqual("https://example.com", grouped["next"][0].url)

    def test_find_link_returns_first_match(self):
        header = (
            '<https://example.com/1>; rel="item", '
            '<https://example.com/2>; rel="item"'
        )

        link = find_link(header, "item")

        self.assertIsNotNone(link)
        self.assertEqual("https://example.com/1", link.url)

    def test_builds_header_from_dataclass_and_mapping_inputs(self):
        header = build_link_header(
            [
                LinkValue(url="https://example.com?page=2", params={"rel": "next"}),
                {"url": "https://example.com?page=5", "params": {"rel": "last", "title": "Last page"}},
            ]
        )

        self.assertEqual(
            '<https://example.com?page=2>; rel="next", <https://example.com?page=5>; rel="last"; title="Last page"',
            header,
        )

    def test_empty_header_returns_empty_list(self):
        self.assertEqual([], parse_link_header(None))
        self.assertEqual([], parse_link_header(""))

    def test_invalid_entries_raise_value_error(self):
        with self.assertRaises(ValueError):
            parse_link_header('https://example.com; rel="next"')

        with self.assertRaises(ValueError):
            parse_link_header('<https://example.com; rel="next"')


if __name__ == "__main__":
    unittest.main()
