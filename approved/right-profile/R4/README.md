# Kadamtala · Right profile R4

**Approved for the right-facing view only.** Five independent reviews found no defects on this exact revision. The original approved contact drawing is unchanged in both SVG and PNG.

[Walk keys](sheets/01-gait.svg) · [Acting poses](sheets/02-acting.svg) · [Parts and swaps](sheets/03-parts.svg) · [Editable first frame](source/Walk_01.svg)

<img alt="Kadamtala's approved right-facing contact pose" src="png/Walk_01.png" width="280">

The walk carries the head with the weight transfer and bends the arm through the elbow. Each hand remains one drawing, with proportioned silhouettes for resting, pointing, and other gestures.

## Use the source

The [15 layers](parts/), [swaps](swaps/), [pose pivots](poses/pivots.json), [motion tracks](motion.json), [generator](source/), and three SVG sheets are exact copies from the reviewed package. The base art, five face swaps, and four arm swaps give 30 combinations.

From this directory, with Python 3.12:

```sh
python -B source/pose.py head-alert arm-point look-there.svg
```

Play frames 01–24 once per second with no duplicate frame between loops. For a tracking shot, move the character right by 835 SVG units per loop or scroll the ground left by 835 units, not both.

## Restore the full 114-file package

The [27 ordered ZIP parts](archive/) restore the exact archive. The browser player, 24-frame SVG and transparent PNG sequences, six individual acting poses, QA checks, and checksum manifest are in that archive. Keep all files together after extracting, then open `Kadamtala-Right-Profile/Review.html`.

From this directory on Linux or macOS:

```sh
cat archive/Kadamtala-Right-Profile-R4.zip.part-?? > Kadamtala-Right-Profile-R4.zip
shasum -a 256 Kadamtala-Right-Profile-R4.zip
```

On Windows in PowerShell:

```powershell
$zip = [System.IO.File]::Create((Join-Path $PWD 'Kadamtala-Right-Profile-R4.zip'))
try {
  1..27 | ForEach-Object {
    $part = Get-Item ('archive/Kadamtala-Right-Profile-R4.zip.part-{0:D2}' -f $_)
    $stream = $part.OpenRead()
    try { $stream.CopyTo($zip) } finally { $stream.Dispose() }
  }
} finally { $zip.Dispose() }
Get-FileHash -Algorithm SHA256 .\Kadamtala-Right-Profile-R4.zip
```

Check **18,788,640 bytes** and SHA-256 `0fffb86e54591f6bf6f2523e8052154ff6a1bf4060ee366fffb300a1c7ae9a8c` before extracting.
