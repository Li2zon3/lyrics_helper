import sys
import unittest
from unittest.mock import MagicMock, patch, mock_open

with open('歌词.py', 'r', encoding='utf-8') as f:
    CODE = f.read()

class TestBaiduTranslationError(unittest.TestCase):

    @patch.dict('sys.modules', {'requests': MagicMock(), 'bs4': MagicMock(), 'pygtrans': MagicMock()})
    @patch('builtins.input')
    @patch('builtins.open', new_callable=mock_open)
    @patch('requests.get')
    def test_baidu_translation_request_failure(self, mock_get, mock_open_func, mock_input):
        inputs = ['.', 'test_title', '', '', 'hello', '', '1', 'test_appid', 'test_key']

        def mock_input_side_effect(*args, **kwargs):
            if inputs:
                return inputs.pop(0)
            return '' # default if exhausted

        mock_input.side_effect = mock_input_side_effect

        # Simulate network error when requesting Baidu
        mock_get.side_effect = Exception("Network error")

        # Execute the script's top-level code in a clean namespace
        namespace = {}
        try:
            exec(CODE, namespace)
        except StopIteration:
            pass
        except SystemExit:
            pass

        # Check writes. print('', file=file) translates to write('') and write('\n')
        # We look for empty string write calls on the file handle
        file_handle = mock_open_func.return_value
        writes = [call.args[0] for call in file_handle.write.mock_calls]
        self.assertIn('', writes)

if __name__ == '__main__':
    unittest.main()
