"""Keep generated WS overrides usable before and after the multi-port upgrade."""
import ast
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


def templates():
    source = ast.parse((ROOT / 'deploy/public/install.py').read_text())
    public = next(
        call.args[0].value for call in ast.walk(source)
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
        and call.func.attr == 'write_text' and call.args
        and isinstance(call.args[0], ast.Constant)
        and isinstance(call.args[0].value, str)
        and 'http.host = ' in call.args[0].value
    )
    script = (ROOT / 'deploy/lila/configure.sh').read_text()
    development = script.split('cat > "$task_root/config/ws.conf" <<EOF\n', 1)[1].split('\nEOF', 1)[0]
    return [('public', public, 29664), ('development', development, 19664)]


class WebSocketConfigCompatibilityTests(unittest.TestCase):
    def test_serving_release_keeps_its_private_port_after_rollback(self):
        for name, config, expected in templates():
            with self.subTest(template=name):
                scalar = re.search(r'^http\.port\s*=\s*(\d+)\s*$', config, re.M)
                # The serving 5089b84b reader uses this key, with bundled default 9664.
                self.assertEqual(int(scalar[1]) if scalar else 9664, expected)

    def test_multi_port_release_keeps_the_same_private_listener(self):
        for name, config, expected in templates():
            with self.subTest(template=name):
                ports = re.search(r'^http\.ports\s*=\s*(\[[^\n]*\])\s*$', config, re.M)
                self.assertEqual(ast.literal_eval(ports[1]) if ports else [9664], [expected])
                self.assertRegex(config, r'(?m)^http\.host\s*=\s*"127\.0\.0\.1"\s*$')


if __name__ == '__main__':
    unittest.main()
