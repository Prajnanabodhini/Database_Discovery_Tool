# Verify this immutable pack before execution

Extract the ZIP into a clean private directory. Check the manifest path inventory and all checksums. Do not edit the extracted immutable source pack; keep a separate working implementation/evidence area. Every file is UTF-8/LF. If importing into Git, use .gitattributes for this pack's byte-level line endings. Keep original packs unchanged.

## Linux/macOS
From the extracted pack root:
```sh
sha256sum -c PACK_CHECKSUMS.sha256
```

## Windows / cross-platform (Python 3.11+)
Run from the extracted pack root:
```python
from pathlib import Path
import hashlib, json
root = Path(".")
manifest = json.loads((root / "PACK_MANIFEST.json").read_text(encoding="utf-8"))
actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
assert actual == set(manifest["inventory"]), "pack inventory mismatch"
seen = set()
for line in (root / "PACK_CHECKSUMS.sha256").read_text(encoding="utf-8").splitlines():
    digest, name = line.split("  ", 1)
    assert name not in seen and name in actual, name
    seen.add(name)
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
assert seen == actual - {"PACK_CHECKSUMS.sha256"}
criteria = json.loads((root / "ACCEPTANCE_MATRIX.json").read_text(encoding="utf-8"))
assert len(criteria) == manifest["acceptance_count"]
assert len({item["id"] for item in criteria}) == len(criteria)
assert all(item["initial_status"] == "NOT_RUN" for item in criteria)
print("PASS: inventory, checksum, acceptance identity and initial status")
```

A mismatch means stop and recover the original pack. Do not regenerate hashes to make altered source appear authentic. The pack verifies integrity, not authenticity of the original repository findings or completion of implementation.
