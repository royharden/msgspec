"""Run only this suite, offline, then prove the strict-integer mutation is killed."""

import importlib.util
import importlib.metadata
import io
import os
from pathlib import Path
import socket
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
isolation = ROOT / ".isolation"
for name in ("home", "temp"):
    (isolation / name).mkdir(parents=True, exist_ok=True)
os.environ.update(HOME=str(isolation / "home"), USERPROFILE=str(isolation / "home"),
                  TEMP=str(isolation / "temp"), TMP=str(isolation / "temp"),
                  TMPDIR=str(isolation / "temp"), PYTHONDONTWRITEBYTECODE="1")
tempfile.tempdir = str(isolation / "temp")
sys.dont_write_bytecode = True


def deny_network(*args, **kwargs):
    raise AssertionError("Network disabled during offline checks")


class OfflineSocket(socket.socket):
    def __init__(self, *args, **kwargs):
        deny_network()


socket.socket = OfflineSocket
socket.create_connection = deny_network
socket.getaddrinfo = deny_network

import envelope
import test_envelope

assert importlib.metadata.version("msgspec") == "0.22.0"
assert envelope.msgspec.__version__ == "0.22.0"
assert Path(envelope.msgspec.__file__).resolve().is_relative_to(ROOT / ".venv")
assert envelope.Event.__struct_config__.forbid_unknown_fields
assert callable(envelope.msgspec.msgpack.encode)
assert callable(envelope.msgspec.msgpack.decode)
print("PIN VERIFIED: msgspec 0.22.0 imported from local .venv; strict Struct option active")


def suite():
    return unittest.defaultTestLoader.loadTestsFromModule(test_envelope)


baseline = unittest.TextTestRunner(verbosity=2).run(suite())
if not baseline.wasSuccessful():
    sys.exit(1)

source = (ROOT / "envelope.py").read_text(encoding="utf-8")
needle = "    if type(count) is not int:\n        return False\n"
assert source.count(needle) == 1
mutant = importlib.util.module_from_spec(importlib.util.spec_from_loader("mutant", loader=None))
exec(compile(source.replace(needle, ""), "mutant", "exec"),
     mutant.__dict__)
test_envelope.envelope = mutant
capture = io.StringIO()
mutation_suite = unittest.defaultTestLoader.loadTestsFromName(
    "EnvelopeTests.test_bool_rejected_before_encode", test_envelope)
mutation = unittest.TextTestRunner(stream=capture).run(mutation_suite)
test_envelope.envelope = envelope
if mutation.wasSuccessful() or mutation.errors:
    print(capture.getvalue())
    raise SystemExit("Mutation must cause assertion failure, not an execution error")
names = [case.id() for case, _ in mutation.failures]
assert any(name.endswith("test_bool_rejected_before_encode") for name in names), names
print("MUTATION KILLED: strict integer guard deleted; bool pre-encode test failed")
print("OFFLINE PASS: baseline passed; mutation rejected; HOME/TEMP isolated")
