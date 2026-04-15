import sys
import os
import unittest
import io
from unittest.mock import patch, MagicMock

class TestBaiduTranslation(unittest.TestCase):
    @patch.dict('sys.modules', {
        'requests': MagicMock(),
        'pygtrans': MagicMock(),
        'bs4': MagicMock()
    })
    @patch('builtins.input')
    @patch('sys.stdout', new_callable=io.StringIO)
    def test_get_res_from_baidu(self, mock_stdout, mock_input):
        import requests
        # Setup inputs
        inputs = [
            '/tmp', # path
            'test title', # title
            '', # lyric retrieval
            '', # formatted lyrics
            'hello world', # original lyrics
            '', # translated lyrics
            '1', # translation engine (1 for Baidu)
            '123456', # appid
            'secret_key', # key
        ]
        mock_input.side_effect = inputs

        # Setup mock response
        mock_response = MagicMock()
        mock_response.text = '{"trans_result": [{"dst": "你好，世界"}]}'
        requests.get.return_value = mock_response

        # Execute script
        with open('歌词.py', 'r', encoding='utf-8') as f:
            code = f.read()

        namespace = {}

        try:
            exec(code, namespace)
        except Exception as e:
            self.fail(f"Script execution failed: {e}")

        # Assertions
        requests.get.assert_called_once()
        args, kwargs = requests.get.call_args
        self.assertEqual(args[0], 'http://api.fanyi.baidu.com/api/trans/vip/translate')
        params = kwargs.get('params')
        self.assertIsNotNone(params)
        self.assertEqual(params['q'], 'hello world')
        self.assertEqual(params['appid'], 123456)
        self.assertEqual(params['key'], 'secret_key')
        self.assertEqual(params['from'], 'auto')
        self.assertEqual(params['to'], 'zh')
        self.assertIn('salt', params)
        self.assertIn('sign', params)

        # Verify sign calculation
        import hashlib
        salt = params['salt']
        expected_sign = hashlib.md5(f"123456hello world{salt}secret_key".encode("utf-8")).hexdigest()
        self.assertEqual(params['sign'], expected_sign)

        # Verify that raise_for_status was called on the response object
        mock_response.raise_for_status.assert_called_once()

    @patch.dict('sys.modules', {
        'requests': MagicMock(),
        'pygtrans': MagicMock(),
        'bs4': MagicMock()
    })
    @patch('builtins.input')
    @patch('sys.stdout', new_callable=io.StringIO)
    def test_get_res_from_baidu_http_error(self, mock_stdout, mock_input):
        import requests
        # Setup inputs
        inputs = [
            '/tmp', # path
            'test title', # title
            '', # lyric retrieval
            '', # formatted lyrics
            'hello world', # original lyrics
            '', # translated lyrics
            '1', # translation engine (1 for Baidu)
            '123456', # appid
            'secret_key', # key
        ]
        mock_input.side_effect = inputs

        # Setup mock response that raises an exception when raise_for_status is called
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = Exception("HTTP Error")
        requests.get.return_value = mock_response

        # Execute script
        with open('歌词.py', 'r', encoding='utf-8') as f:
            code = f.read()

        namespace = {}

        try:
            exec(code, namespace)
        except Exception as e:
            self.fail(f"Script execution failed: {e}")

        # The script catches exceptions from raise_for_status in the "except:" block around get_res_from_baidu()
        mock_response.raise_for_status.assert_called_once()

if __name__ == '__main__':
    unittest.main()
