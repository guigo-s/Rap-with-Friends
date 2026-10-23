"""Regression: embedded Python does not automatically add the script directory."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class BootstrapTests(unittest.TestCase):
    def test_main_finds_its_package_with_isolated_import_paths(self):
        root = Path(__file__).resolve().parents[1]
        script = r'''
import pathlib, runpy, sys, types
root = pathlib.Path(sys.argv[1]).resolve()
sys.path = [p for p in sys.path if pathlib.Path(p).resolve() != root]
# Only import the entry point: the graphics library is outside this test's scope.
pygame = types.ModuleType('pygame')
for i, key in enumerate(('K_LEFT', 'K_a', 'K_DOWN', 'K_s', 'K_UP', 'K_w', 'K_RIGHT', 'K_d',
                         'K_ESCAPE', 'K_RETURN', 'K_KP_ENTER', 'K_BACKSPACE', 'K_F11', 'K_c', 'K_m', 'K_p')):
    setattr(pygame, key, i)
sys.modules['pygame'] = pygame
namespace = runpy.run_path(str(root / 'main.py'), run_name='_import_regression')
assert namespace['ROOT'] == root
assert pathlib.Path(sys.modules['rapfriends'].__file__).resolve().is_relative_to(root)
'''
        with tempfile.TemporaryDirectory() as working:
            result = subprocess.run(
                [sys.executable, "-I", "-c", script, str(root)],
                cwd=working, capture_output=True, text=True, timeout=20,
            )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
