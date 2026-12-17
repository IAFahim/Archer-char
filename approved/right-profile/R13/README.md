# Kadamtala · Right-facing R13

![Kadamtala right-facing walk loop](media/Kadamtala-Walk.gif)

The loop uses 24 frames over one second. The [locked first-frame SVG](walk/Walk_01.svg) and [original PNG](png/Walk_01.png) are preserved separately from the [editable first frame](Layered/walk/Kadamtala_01.svg).

- [Rig source](source/), [SVG parts](parts/), [wardrobe and face layers](wardrobe/), and [expressions and swaps](swaps/).
- [Motion data](motion.json), [pose pivots](poses/pivots.json), and [example acting pose](Layered/acting/Kadamtala_06.svg).
- The complete archive contains 24 layered walk frames, six layered acting poses, timing and pose data, and editable character artwork. Eyes, brows, lips, hair, facial hair, shirt, scarf, lungi, and sandals can be edited or swapped independently.

## Restore the complete archive

From this directory on Linux or macOS:

```sh
cat archive/Kadamtala-Right-Profile-R13.zip.part-?? > Kadamtala-Right-Profile-R13.zip
shasum -a 256 Kadamtala-Right-Profile-R13.zip
```

On Windows PowerShell:

```powershell
$out = [System.IO.File]::Create((Join-Path (Get-Location) "Kadamtala-Right-Profile-R13.zip"))
try {
  Get-ChildItem archive/Kadamtala-Right-Profile-R13.zip.part-* | Sort-Object Name | ForEach-Object {
    $in = $_.OpenRead()
    try { $in.CopyTo($out) } finally { $in.Dispose() }
  }
} finally { $out.Dispose() }
Get-FileHash Kadamtala-Right-Profile-R13.zip -Algorithm SHA256
```

Exact archive: 19,407,227 bytes. SHA-256: `95f1d0349f09e79a9554917fc09d283c50eb559ff7ede4cdcf564b9451a49dbb`.
