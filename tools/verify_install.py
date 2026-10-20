"""Validate the staged app without relying on Windows shell quote escaping."""
from pathlib import Path
import sys
import unittest

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root / ".packages"), str(root)]
import pygame

print("Pygame OK:", pygame.version.ver)
suite = unittest.defaultTestLoader.discover(str(root / "tests"))
if suite.countTestCases() == 0:
    raise SystemExit("O pacote não contém os testes de instalação.")
result = unittest.TextTestRunner(verbosity=1).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
