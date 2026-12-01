"""Offline synthetic contract checks, including a sorted-option mutation."""

import contextlib
import io
import unittest
from unittest.mock import patch

import orjson

from stable_export import INVALID_INPUT, export_manifest


class StringSubclass(str):
    pass


class IntegerSubclass(int):
    pass


class DictSubclass(dict):
    pass


class StableExportTests(unittest.TestCase):
    def test_pinned_version_and_api(self):
        self.assertEqual(orjson.__version__, "3.13.0")
        self.assertEqual(
            orjson.dumps({"id": "a", "count": 2}, option=orjson.OPT_SORT_KEYS),
            b'{"count":2,"id":"a"}',
        )

    def test_exact_bytes_and_reverse_insertion(self):
        first = {"id": "a", "count": 2}
        reverse = {"count": 2, "id": "a"}
        expected = b'{"count":2,"id":"a"}'
        self.assertEqual(export_manifest(first), expected)
        self.assertEqual(export_manifest(reverse), expected)
        self.assertEqual(list(first), ["id", "count"])

    def test_valid_boundaries(self):
        for identifier in ["a", "A0_-", "x" * 20]:
            for count in [0, 2, 1000]:
                with self.subTest(identifier=identifier, count=count):
                    expected = ('{"count":%d,"id":"%s"}' % (count, identifier)).encode()
                    self.assertEqual(export_manifest({"id": identifier, "count": count}), expected)

    def test_invalid_ids(self):
        for identifier in ["", "x" * 21, " ", "a b", " a", "a\n", "a\t", "é", "Ａ", "a.b", "a/", "\x00", "\ud800", None, 1, True, [], {}, StringSubclass("a")]:
            with self.subTest(identifier=repr(identifier)):
                self.assertEqual(export_manifest({"id": identifier, "count": 2}), INVALID_INPUT)

    def test_invalid_counts(self):
        for count in [-1, 1001, 10**100, True, False, 2.0, float("nan"), float("inf"), "2", None, [], {}, IntegerSubclass(2)]:
            with self.subTest(count=repr(count)):
                self.assertEqual(export_manifest({"id": "a", "count": count}), INVALID_INPUT)

    def test_malformed_shapes_and_keys(self):
        for value in [None, True, [], (), b'{"id":"a","count":2}', '{bad json', {}, {"id": "a"}, {"count": 2}, {"id": "a", "count": 2, "extra": 1}, {1: "a", "count": 2}, {StringSubclass("id"): "a", "count": 2}, DictSubclass(id="a", count=2)]:
            with self.subTest(value=repr(value)):
                self.assertEqual(export_manifest(value), INVALID_INPUT)

    def test_redaction_and_serializer_failure(self):
        output, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            self.assertEqual(export_manifest({"id": "private synthetic value", "count": True}), INVALID_INPUT)
            with patch("stable_export.orjson.dumps", side_effect=ValueError("synthetic diagnostic")):
                self.assertEqual(export_manifest({"id": "a", "count": 2}), INVALID_INPUT)
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(errors.getvalue(), "")

    def test_removing_sort_option_is_detected(self):
        dumps = orjson.dumps
        def unsorted(value, *, option):
            return dumps(value)  # Deliberately remove the sorting option.
        with patch("stable_export.orjson.dumps", side_effect=unsorted):
            forward = export_manifest({"id": "a", "count": 2})
            reverse = export_manifest({"count": 2, "id": "a"})
            with self.assertRaises(AssertionError):
                self.assertEqual(forward, reverse)
            self.assertNotEqual(forward, b'{"count":2,"id":"a"}')


if __name__ == "__main__":
    unittest.main()
