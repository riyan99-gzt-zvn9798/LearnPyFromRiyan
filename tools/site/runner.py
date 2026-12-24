"""The harness of the site, for use by the scripts here.

Learners' code runs in a browser, where paths look as they do on Linux. On a
Windows PC, paths are shown the same way here, so outputs can be compared.
"""
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "site"))
import harness  # noqa: E402,F401

if os.name == "nt":
    _text = pathlib.PurePath.__str__
    pathlib.WindowsPath.__str__ = lambda path: _text(path).replace("\\", "/")
    pathlib.WindowsPath.__repr__ = lambda path: f"PosixPath({str(path)!r})"
