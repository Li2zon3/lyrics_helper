import unittest
import sys
import os
from unittest.mock import MagicMock, patch

# Mock external dependencies immediately
sys.modules['requests'] = MagicMock()
sys.modules['bs4'] = MagicMock()
sys.modules['pygtrans'] = MagicMock()

class TestLyricsSecurity(unittest.TestCase):
    def test_path_traversal_prevention(self):
        # Setup inputs
        test_path = '/tmp/test_dir'
        test_title = '../../etc/passwd'

        input_prompts = []
        def mock_input(prompt):
            input_prompts.append(prompt)
            if '存储路径' in prompt: return test_path
            if '歌曲标题' in prompt: return test_title
            if '是否检索歌词' in prompt: return ''
            if '请输入格式调整好的歌词' in prompt: return 'some lyrics'
            if '原歌词' in prompt: return 'lyric'
            if '翻译歌词' in prompt: return ''
            if '翻译引擎' in prompt: return '1'
            if 'appid' in prompt: return '123'
            if 'key' in prompt: return '456'
            return ''

        # Read the file first, so mock doesn't intercept it
        with open('歌词.py', 'r', encoding='utf-8') as f:
            code = f.read()

        open_calls = []
        # Real open to fallback for things like standard library
        real_open = builtins_open = __builtins__['open']

        def mock_open(filename, mode='r', *args, **kwargs):
            open_calls.append((filename, mode))
            # Just return a MagicMock so writes don't crash
            m = MagicMock()
            m.__enter__.return_value = m
            return m

        # Execute in a custom namespace
        namespace = {
            '__name__': '__main__',
            '__builtins__': {
                **__builtins__,
                'input': mock_input,
                'open': mock_open
            }
        }

        with patch('os.makedirs') as mock_makedirs:
            try:
                exec(code, namespace)
            except Exception as e:
                # We expect it might throw since we mock heavily,
                # but we just want to verify what happened until the file open.
                pass

        # Verify our file was opened securely
        expected_path = os.path.abspath(test_path)
        expected_title = os.path.basename(test_title) # 'passwd'
        expected_file = os.path.join(expected_path, f'{expected_title}.txt')

        found = False
        for call_args in open_calls:
            filename, mode = call_args
            if filename == expected_file and mode == 'w':
                found = True
                break

        self.assertTrue(found, f"Expected file '{expected_file}' to be opened, but it was not. Calls: {open_calls}")
        mock_makedirs.assert_called_with(expected_path, exist_ok=True)

if __name__ == '__main__':
    unittest.main()
