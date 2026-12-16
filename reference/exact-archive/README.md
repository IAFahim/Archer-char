# Exact original walk archive

The original approved ZIP is stored as 21 ordered binary parts so it can be recovered byte-for-byte. The browsable walk manifest and smaller editable source archive are one directory up. These are the original reference, not the work-in-progress turnaround.

From this directory on Linux or macOS:

```sh
cat archive.part-* > Kadamtala-Cutout-Walk-SVG.zip
shasum -a 256 Kadamtala-Cutout-Walk-SVG.zip
```

Expected SHA-256: `90bbf91731c989b1daefbd53984f1e5b5d4fec4ed8068a0106a8bd576d7df79a` (14916340 bytes).
