"""Startet pytest mit den Paketen aus .venv/pkgs (das eingebettete Python hat kein venv-Modul).
Aufruf: D:\\Programme\\python312\\python.exe pytest_lauf.py [pytest-Argumente]"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, ".venv", "pkgs"))
sys.path.insert(0, HIER)
import pytest  # noqa: E402

# Temp-Dateien auf D: (nichts auf C:), kein Cache-Ordner
basis = ["-p", "no:cacheprovider", "--basetemp", os.path.join(HIER, "daten", "pytest-tmp")]
sys.exit(pytest.main(basis + (sys.argv[1:] or ["-q", os.path.join(HIER, "tests")])))
