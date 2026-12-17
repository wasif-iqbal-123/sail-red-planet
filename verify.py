from pathlib import Path
import hashlib,sys,subprocess
root=Path(__file__).resolve().parent
for line in (root/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    with (root/name).open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
            raise SystemExit('Checksum failed for '+name)
print('Verified masters, audio inputs and render files.')
