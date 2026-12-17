import gzip
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parent
expected = {name: digest for digest, name in (line.split(maxsplit=1) for line in (root / 'SHA256SUMS').read_text().splitlines())}
files = [('editable-art', 'Kadamtala-Right-Profile-R22-Editable-Art.zip', False), ('studio', 'Kadamtala-Right-Profile-R22-Studio.html', True), ('walk-sheet', 'Kadamtala-Right-Profile-R22-Walk-Sheet.svg', True)]
for prefix, name, compressed in files:
    chunks = sorted((root / 'parts').glob(prefix + '.part-*'))
    if not chunks or any(p.name != f'{prefix}.part-{i:03}' for i, p in enumerate(chunks)):
        raise SystemExit(f'Missing parts for {name}')
    data = b''.join(chunk.read_bytes() for chunk in chunks)
    if compressed:
        data = gzip.decompress(data)
    if hashlib.sha256(data).hexdigest() != expected[name]:
        raise SystemExit(f'Checksum mismatch: {name}')
    path = root / name
    if path.exists() and path.read_bytes() != data:
        raise SystemExit(f'Will not overwrite differing file: {name}')
    path.write_bytes(data)
    print(f'Verified {name}')
