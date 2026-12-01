"""One bounded offline synthetic suite with process-local HOME/TEMP."""

import os
from pathlib import Path
import socket
import sys
import tempfile
import unittest
from unittest.mock import patch

root = Path(__file__).resolve().parent
os.chdir(root)
for name, folder in [("HOME", ".local-home"), ("USERPROFILE", ".local-home"),
                     ("TEMP", ".local-temp"), ("TMP", ".local-temp")]:
    (root / folder).mkdir(exist_ok=True)
    os.environ[name] = str(root / folder)
tempfile.tempdir = str(root / ".local-temp")
os.environ["PIP_NO_INDEX"] = "1"
os.environ["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
sys.dont_write_bytecode = True


def deny_network(*args, **kwargs):
    raise AssertionError("Network is outside this offline test contract")


with patch.object(socket.socket, "connect", deny_network), patch.object(socket, "create_connection", deny_network):
    suite = unittest.defaultTestLoader.discover(str(root), pattern="test_stable_export.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(not result.wasSuccessful())
