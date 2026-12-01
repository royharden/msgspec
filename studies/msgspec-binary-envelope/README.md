# Typed MessagePack envelope with msgspec

This local study encodes a synthetic event as MessagePack, decodes it through a
typed msgspec Struct, and verifies that the result follows the same contract.
An event has exactly two fields. The ID is 1–20 ASCII bytes and the count is a
Python integer from 0 through 1000. Unknown or missing fields, boolean counts,
and rejected encodings return the fixed result {"error":"INVALID_PAYLOAD"}.

The eight checks cover a fixed binary fixture, deterministic round trips,
boundary values, strict types, unknown or missing fields, and truncated
encodings. A negative control confirms that the suite detects removal of the
pre-encode integer type check.

## Run on Windows

Use Python 3.11 and run the following PowerShell commands from this directory in
a checkout of the study branch. Download and distribution verification contact
PyPI during setup.

```
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check download --no-deps --only-binary=:all: --index-url https://pypi.org/simple --dest .artifacts msgspec==0.22.0
.\.venv\Scripts\python.exe -B verify_distribution.py
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --no-index --no-deps --find-links .artifacts -r requirements.txt
.\.venv\Scripts\python.exe -B check_offline.py
.\.venv\Scripts\python.exe -B envelope.py
```

The demo prints {"id":"a","count":2}. The checker isolates its Python runtime
directories and prevents socket and DNS use in the test process.

## Source and license

The study uses msgspec 0.22.0 from
[6d3443f](https://github.com/msgspec/msgspec/commit/6d3443f2dae8413a1a56640290c09a6f486f30c2).
The setup verifier checks the release wheel's published digest and compares
overlapping Python source and stub files with that pinned Git tree. The
compiled wheel binary is taken from the published release without rebuilding.

The study is contributed under the fork's [BSD-3-Clause license](../../LICENSE).
The dependency is installed separately. All fixtures are synthetic.
