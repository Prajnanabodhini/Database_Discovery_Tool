# Verify the remediation pack (before use)

No repository or database is needed. Extract the ZIP preserving its single top-level directory. This integrity check proves only the pack bytes and inventory, not implementation or safety results. The SHA-256 checksum file intentionally does not list its own digest; PACK_MANIFEST.json is included in the checksum file. Original source audit is included unmodified.

On Linux/macOS with sha256sum available, from the extracted pack directory:

```bash
sha256sum -c PACK_CHECKSUMS.sha256
```

On Windows PowerShell, from the extracted pack directory:

```powershell
$ErrorActionPreference = 'Stop'
$records = Get-Content -LiteralPath 'PACK_CHECKSUMS.sha256'
foreach ($line in $records) {
  if ($line -notmatch '^([a-fA-F0-9]{64})  ([A-Za-z0-9_.-]+)$') {
    throw 'Malformed checksum entry'
  }
  $expected = $Matches[1]
  $name = $Matches[2]
  if ($name -in @('.', '..', 'PACK_CHECKSUMS.sha256')) {
    throw "Invalid entry $name"
  }
  $actual = (Get-FileHash -LiteralPath $name -Algorithm SHA256).Hash
  if ($actual.ToLowerInvariant() -ne $expected.ToLowerInvariant()) {
    throw "Hash mismatch: $name"
  }
  Write-Output "OK: $name"
}
$manifest = Get-Content -Raw -LiteralPath 'PACK_MANIFEST.json' | ConvertFrom-Json
$expectedNames = @($manifest.files | ForEach-Object { $_.name }) + @('PACK_MANIFEST.json', 'PACK_CHECKSUMS.sha256')
$actualNames = @(Get-ChildItem -File -Force | ForEach-Object { $_.Name })
if (Compare-Object ($expectedNames | Sort-Object) ($actualNames | Sort-Object)) {
  throw 'Pack inventory mismatch'
}
if ($actualNames.Count -ne $manifest.total_files -or $records.Count -ne ($manifest.total_files - 1)) {
  throw 'Pack count mismatch'
}
Write-Output "Pack inventory and checksums verified: $($actualNames.Count) files"
```

Use the manifest's prompt sequence (00–17) and acceptance matrix (156 unique mandatory IDs). The JSON and Markdown acceptance matrix are equivalent; the original files stay immutable. If a checksum, count, or filename fails, stop and obtain a verified original pack instead of rewriting checksums. Track the pack in the repository only if separately authorized. A pack checksum proves byte integrity relative to the supplied digest list; it does not authenticate code or a future live validation.
