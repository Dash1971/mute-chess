import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('analysis_assets', Path(__file__).with_name('analysis-assets.py'))
assets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assets)

class AnalysisAssetTests(unittest.TestCase):
    def test_exact_build_and_tamper_rejection(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, built = Path(temporary) / 'source', Path(temporary) / 'built'
            source.mkdir(); built.mkdir(); (built / 'models').mkdir()
            model, wasm = b'verified model', b'verified runtime'
            digest = lambda value: hashlib.sha256(value).hexdigest()
            config = {'models': {'5m': {'id': '5m', 'sha256': digest(model)}},
                      'runtime': {'assets': {'wasm': {'url': '/assets/nosweat/analysis/ort-wasm-simd-threaded.wasm', 'sha256': digest(wasm)}}}}
            (source / 'config.json').write_text(json.dumps(config))
            (source / 'worker.js').write_text('postMessage("ready")')
            for path in source.iterdir(): (built / path.name).write_bytes(path.read_bytes())
            (built / 'models/5m.onnx').write_bytes(model)
            (built / 'ort-wasm-simd-threaded.wasm').write_bytes(wasm)
            self.assertEqual(len(assets.verify(source, built)), 4)
            (built / 'models/5m.onnx').write_bytes(b'other model')
            with self.assertRaisesRegex(ValueError, 'differs'): assets.verify(source, built)
            (built / 'models/5m.onnx').write_bytes(model)
            (built / 'worker.js').write_text('unexpected script')
            with self.assertRaisesRegex(ValueError, 'differs'): assets.verify(source, built)
            (built / 'worker.js').write_bytes((source / 'worker.js').read_bytes())
            (built / 'extra.js').write_text('extra')
            with self.assertRaisesRegex(ValueError, 'extra'): assets.verify(source, built)

    def test_all_configured_runtimes_are_required_and_hash_checked(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, built = Path(temporary) / 'source', Path(temporary) / 'built'
            source.mkdir(); built.mkdir()
            runtimes = {'ort-wasm-simd-threaded.wasm': b'CPU runtime',
                        'ort-wasm-simd-threaded.asyncify.wasm': b'WebGPU runtime'}
            config = {'models': {}, 'runtime': {'assets': {
                kind: {'url': '/assets/nosweat/analysis/' + name,
                       'sha256': hashlib.sha256(value).hexdigest()}
                for kind, (name, value) in zip(('wasm', 'webgpu'), runtimes.items())}}}
            (source / 'config.json').write_text(json.dumps(config))
            (built / 'config.json').write_bytes((source / 'config.json').read_bytes())
            for name, value in runtimes.items(): (built / name).write_bytes(value)
            self.assertEqual(len(assets.verify(source, built)), 3)
            for name, value in runtimes.items():
                with self.subTest(runtime=name):
                    (built / name).unlink()
                    with self.assertRaisesRegex(ValueError, 'missing or extra'): assets.verify(source, built)
                    (built / name).write_bytes(b'altered runtime')
                    with self.assertRaisesRegex(ValueError, 'differs'): assets.verify(source, built)
                    (built / name).write_bytes(value)
            (built / 'unknown.wasm').write_bytes(b'unconfigured runtime')
            with self.assertRaisesRegex(ValueError, 'missing or extra'): assets.verify(source, built)

if __name__ == '__main__': unittest.main()
