"""Cover the language grammar, nested structures, constants, and errors."""

import unittest

from configlang.parser import ConfigError, parse_config


class ParserTests(unittest.TestCase):
    """Check each construct required by variant 3."""

    def test_signed_numbers_and_nested_dictionaries(self):
        source = "dict(node=dict(port=8080, offset=-2), enabled=+1)"
        self.assertEqual(
            parse_config(source),
            {"node": {"port": 8080, "offset": -2}, "enabled": 1},
        )

    def test_multiline_comments_and_constant_substitution(self):
        source = """
        /* comment can span
           several lines */
        base <- 7000;
        service <- dict(port=#[base], limits=dict(max=5));
        dict(api=#[service], copy=#[base])
        """
        self.assertEqual(
            parse_config(source),
            {"api": {"port": 7000, "limits": {"max": 5}}, "copy": 7000},
        )

    def test_rejects_undefined_constant(self):
        with self.assertRaises(ConfigError):
            parse_config("dict(port=#[missing])")

    def test_rejects_duplicate_key(self):
        with self.assertRaises(ConfigError):
            parse_config("dict(port=80, port=81)")

    def test_rejects_malformed_syntax(self):
        with self.assertRaises(ConfigError):
            parse_config("dict(port=80")


if __name__ == "__main__":
    unittest.main()
