Fonts used to build the images
==============================

These fonts are only needed to generate the images with `toolkit.py`; the
generated SVG files don't depend on them. All of them use the SIL Open Font
License (see the `OFL-*.txt` files).

| File | Font | Source |
|---|---|---|
| `Inter[opsz,wght].ttf` | Inter (variable) | https://github.com/google/fonts/tree/main/ofl/inter |
| `JetBrainsMono[wght].ttf` | JetBrains Mono (variable) | https://github.com/google/fonts/tree/main/ofl/jetbrainsmono |
| `NotoSansDevanagari-Medium-subset.ttf` | Noto Sans Devanagari Medium, only the characters `नमस्ते◌` | https://github.com/google/fonts/tree/main/ofl/notosansdevanagari |

Adding a Font for Another Script
--------------------------------

Don't commit a complete font for a few words. Download the variable font,
create a static instance and keep only the characters that the image needs
(the layout tables are kept, so the text is still shaped correctly):

```
pip install fonttools

fonttools varLib.instancer "NotoSansDevanagari[wdth,wght].ttf" wdth=100 wght=500 -o static.ttf

pyftsubset static.ttf --text="नमस्ते◌" --layout-features='*' --no-hinting \
    --output-file=_images/sources/fonts/NotoSansDevanagari-Medium-subset.ttf
```

Include `◌` (U+25CC) in the text if the image shows combining marks alone.
Then register the font in the image script with
`add_font('devanagari', 'NotoSansDevanagari-Medium-subset.ttf')` and add its
license file to this folder.
