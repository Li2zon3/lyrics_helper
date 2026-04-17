import unittest
import sys
import ast
import hashlib

class TestGenerateSign(unittest.TestCase):
    def setUp(self):
        # Read the source code
        with open('歌词.py', 'r', encoding='utf-8') as f:
            source = f.read()

        # Parse the AST
        tree = ast.parse(source)

        # Find the generate_sign function
        func_def = None
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'generate_sign':
                func_def = node
                break

        if func_def is None:
            raise ValueError("Could not find generate_sign function in 歌词.py")

        # Create a module with just this function
        module = ast.Module(body=[
            ast.Import(names=[ast.alias(name='hashlib', asname=None)]),
            func_def
        ], type_ignores=[])
        ast.fix_missing_locations(module)

        # Compile and execute in a namespace
        code = compile(module, filename="<ast>", mode="exec")
        namespace = {}
        exec(code, namespace)

        self.generate_sign_func = namespace['generate_sign']

    def test_generate_sign_basic(self):
        appid = "2015063000000001"
        q = "apple"
        salt = "1435660288"
        key = "12345678"

        # This is a Baidu Translate API example
        expected_str = appid + q + salt + key
        expected_sign = hashlib.md5(expected_str.encode("utf-8")).hexdigest()

        result = self.generate_sign_func(appid, q, salt, key)
        self.assertEqual(result, expected_sign)
        self.assertEqual(result, "f89f9594663708c1605f3d736d01d2d4")

    def test_generate_sign_empty_string(self):
        result = self.generate_sign_func("", "", "", "")
        expected = hashlib.md5("".encode("utf-8")).hexdigest()
        self.assertEqual(result, expected)

    def test_generate_sign_special_chars(self):
        appid = "test_app_id"
        q = "测试 test !@# 🎵"
        salt = "999"
        key = "secret_key"

        expected_str = appid + q + salt + key
        expected_sign = hashlib.md5(expected_str.encode("utf-8")).hexdigest()

        result = self.generate_sign_func(appid, q, salt, key)
        self.assertEqual(result, expected_sign)

if __name__ == '__main__':
    unittest.main()
