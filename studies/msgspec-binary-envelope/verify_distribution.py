"""Setup-only PyPI provenance check; does not import the downloaded package."""

import hashlib
import json
from email.parser import Parser
from pathlib import Path
from subprocess import check_output
from urllib.request import urlopen
from zipfile import ZipFile


root = Path(__file__).resolve().parent
upstream = root.parents[1]
pin = "6d3443f2dae8413a1a56640290c09a6f486f30c2"
observed = check_output(["git", "-C", str(upstream), "rev-parse", "HEAD^"], text=True).strip()
if observed != pin:
    raise SystemExit(f"Check out the study branch rooted at {pin}.")
wheel, = (root / ".artifacts").glob("msgspec-0.22.0-*.whl")
with urlopen("https://pypi.org/pypi/msgspec/0.22.0/json", timeout=30) as response:
    metadata = json.load(response)
entry, = [item for item in metadata["urls"] if item["filename"] == wheel.name]
digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
assert digest == entry["digests"]["sha256"]
assert entry["url"].startswith("https://files.pythonhosted.org/")
assert metadata["info"]["version"] == "0.22.0"
with ZipFile(wheel) as archive:
    package_metadata = Parser().parsestr(archive.read("msgspec-0.22.0.dist-info/METADATA").decode())
    assert package_metadata["Name"] == "msgspec"
    assert package_metadata["Version"] == "0.22.0"
    matched = []
    for path in (upstream / "src" / "msgspec").iterdir():
        member = "msgspec/" + path.name
        if path.suffix in (".py", ".pyi") and member in archive.namelist():
            assert archive.read(member).decode().splitlines() == path.read_text(encoding="utf-8").splitlines(), path.name
            matched.append(path.name)
    assert "msgpack.pyi" in matched and "__init__.pyi" in matched
receipt = {"distribution": "msgspec", "version": "0.22.0", "wheel": wheel.name,
           "sha256": digest, "url": entry["url"],
           "source_sha": pin,
           "matching_source_files": sorted(matched),
           "limit": "Release wheel; compiled C binary is not independently rebuilt."}
(root / "PROVENANCE.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps(receipt, indent=2))
