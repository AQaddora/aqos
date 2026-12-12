# SPDX-License-Identifier: Apache-2.0
"""Shared test helpers: load a bin/ tool as a module, and a TestCase with a private $AQOS_HOME."""
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True   # tools are loaded from bin/ without .py; keep the tree clean

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "bin")
sys.path.insert(0, os.path.join(BIN, "lib"))
import aqos_common  # noqa: E402


def tool(name):
    return aqos_common.load_tool(name)


class HomeCase(unittest.TestCase):
    """Each test gets an empty $AQOS_HOME and no other AQOS_* variables."""

    def setUp(self):
        self._env = dict(os.environ)
        for k in list(os.environ):
            if k.startswith("AQOS_"):
                del os.environ[k]
        self.home = tempfile.mkdtemp(prefix="aqos-test-")
        os.environ["AQOS_HOME"] = self.home

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        shutil.rmtree(self.home, ignore_errors=True)
