import unittest
from navigation import destination


class TestNavigation(unittest.TestCase):
    def test_address(self):
        self.assertEqual(destination(' example.org '), 'https://example.org')
        self.assertEqual(destination('http://localhost:8000'), 'http://localhost:8000')

    def test_search(self):
        self.assertEqual(destination('Α & Β'), 'https://duckduckgo.com/?q=%CE%91+%26+%CE%92')

    def test_blank(self):
        self.assertIsNone(destination(' '))

    def test_invalid(self):
        for value in ('javascript:alert(1)', 'file:///etc', 'https://', 'https://host:99999'):
            with self.assertRaises(ValueError):
                destination(value)
