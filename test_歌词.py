import unittest
import json
import sys
from unittest.mock import MagicMock

# Mock dependencies before importing 歌词
sys.modules['bs4'] = MagicMock()
sys.modules['requests'] = MagicMock()
sys.modules['pygtrans'] = MagicMock()

# Avoid the interactive input prompt by mocking builtins.input
# and mock 'open' and 'print' to avoid executing top-level scripts actions that fail or block.
# Actually, wait, since parse_content is now at top level, we can just import the module.
# To cleanly import the module we will patch sys.exit if it gets called, input, and open.
# Better yet, since memory says:
# "automated testing requires mocking builtins.input and handling immediate execution upon import or via exec() in a controlled namespace"
# Let's use `exec` but without regex this time, we just compile the file and test it properly.
# But `parse_content` is now a normal function. So we can just use unittest.mock.patch to make the import successful.

# Actually, the simplest way to test parse_content without running the whole script is to just
# mock input and open.

class MockedOpen:
    def __init__(self, *args, **kwargs):
        pass
    def __enter__(self):
        return self
    def __exit__(self, *args, **kwargs):
        pass
    def write(self, *args, **kwargs):
        pass
    def close(self, *args, **kwargs):
        pass

with unittest.mock.patch('builtins.input', return_value=''), unittest.mock.patch('builtins.open', return_value=MockedOpen()):
    try:
        import 歌词
    except Exception as e:
        pass # Ignore any other runtime error during top level execution, module is already in sys.modules

class TestParseContent(unittest.TestCase):
    def test_parse_content_success(self):
        json_str = json.dumps({"from": "en", "to": "zh", "trans_result": [{"src": "Hello", "dst": "你好"}]})
        self.assertEqual(歌词.parse_content(json_str), "你好")

    def test_parse_content_invalid_json(self):
        json_str = '{"from": "en", "to": "zh", "trans_result": [{"src": "Hello", "dst": "你好"}'  # Missing closing brace
        with self.assertRaises(json.decoder.JSONDecodeError):
            歌词.parse_content(json_str)

    def test_parse_content_missing_trans_result(self):
        json_str = json.dumps({"from": "en", "to": "zh"})
        with self.assertRaises(KeyError):
            歌词.parse_content(json_str)

    def test_parse_content_empty_trans_result(self):
        json_str = json.dumps({"from": "en", "to": "zh", "trans_result": []})
        with self.assertRaises(IndexError):
            歌词.parse_content(json_str)

    def test_parse_content_missing_dst(self):
        json_str = json.dumps({"from": "en", "to": "zh", "trans_result": [{"src": "Hello"}]})
        with self.assertRaises(KeyError):
            歌词.parse_content(json_str)

if __name__ == '__main__':
    unittest.main()
