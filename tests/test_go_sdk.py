"""Check explicit SDK selection without starting a compiler."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from engine.runner import LANGS, extra_runtime

class GoSDK(unittest.TestCase):
    def test_explicit_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            for name in ('bin','src/runtime','pkg/tool'):
                (root/name).mkdir(parents=True)
            (root/'bin/go').touch()
            with patch.dict(LANGS,go=str(root/'bin/go')),patch.dict(os.environ,GOROOT=''):
                self.assertIsNone(extra_runtime('go'))
                os.environ['GOROOT']=str(root.parent)
                self.assertIsNone(extra_runtime('go'))
                os.environ['GOROOT']=str(root)
                self.assertEqual(extra_runtime('go'),dict(go_root='/go-sdk',go_sdk=str(root)))
                (root/'pkg/tool').rmdir()
                self.assertIsNone(extra_runtime('go'))
