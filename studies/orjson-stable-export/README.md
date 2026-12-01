# Stable synthetic manifest export

This example validates a two-field Python dictionary and serializes it as
UTF-8 JSON bytes using orjson's sorted-key option.

```python
from stable_export import export_manifest

assert export_manifest({"id": "a", "count": 2}) == b'{"count":2,"id":"a"}'
```

The dictionary must contain exactly `id` and `count`. Use a string of one to
20 ASCII letters, digits, underscores, or hyphens for the ID, and an integer
from 0 to 1000 for the count. The exporter rejects subclasses and booleans.
Invalid input returns `b'{"error":"INVALID_INPUT"}'`. The exporter accepts
Python values and produces bytes in memory.

## Run the checks

From the study directory, use a Windows x64 CPython 3.11 virtual environment.
The setup command downloads the hash-pinned wheel from PyPI. The eight
synthetic unittest cases then run offline.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --index-url https://pypi.org/simple --only-binary=:all: --no-deps --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe -B run_checks.py
```

The reference is the [orjson 3.13.0 source tag](https://github.com/ijl/orjson/tree/bd00937c5c46ab20eb5d7fe1cfc034b906c4578f).
The [published 3.13.0 wheel](https://pypi.org/project/orjson/3.13.0/) is verified
separately by SHA-256. Dependency packages come from PyPI. Upstream source retains
its [MPL 2.0](../../LICENSE-MPL-2.0), [Apache 2.0](../../LICENSE-APACHE), and
[MIT](../../LICENSE-MIT) texts and the [bundled yyjson notice](../../include/yyjson/yyjson.h).
