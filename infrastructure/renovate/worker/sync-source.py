"""Synchronize the released Renovate source with the worker's Docker base."""

import hashlib
import re
import urllib.request
from pathlib import Path

dockerfile = Path("infrastructure/renovate/worker/Dockerfile")
text = dockerfile.read_text()
base = re.match(r"FROM ghcr.io/renovatebot/renovate:(\d+\.\d+\.\d+)@sha256:[a-f0-9]{64}\n", text)
if not base:
    raise ValueError("Expected a digest-pinned Renovate release")
version = base[1]
url = f"https://api.github.com/repos/renovatebot/renovate/tarball/{version}"
with urllib.request.urlopen(url, timeout=60) as response:
    checksum = hashlib.file_digest(response, "sha256").hexdigest()
text, archives = re.subn(
    r"(?m)^ADD --checksum=sha256:[a-f0-9]{64} https://api\.github\.com/repos/renovatebot/renovate/tarball/\S+ ",
    f"ADD --checksum=sha256:{checksum} {url} ",
    text,
)
text, checks = re.subn(
    r"""(require\("/usr/local/renovate/package\.json"\)\.version'\)" = )\d+\.\d+\.\d+""",
    rf"\g<1>{version}",
    text,
)
if archives != 1 or checks != 1:
    raise ValueError("Expected exactly one source pin and runtime version check")
dockerfile.write_text(text)
