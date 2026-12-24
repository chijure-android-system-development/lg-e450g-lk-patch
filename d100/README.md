# LG L20 (D100, codename luv20ss, sibling luv50ss family) — MT6572

**Status:** verified on hardware — stock Android boots unmodified, an unsigned
RECOVERY image boots too.

## Result

One 4-byte patch, file offset `0x1f2e0`:

```
30 B5 87 B0   (wrapper call, stock)
00 20 70 47   (movs r0, #0; bx lr — patched)
```

```bash
python3 validate_and_patch_uboot.py lk/lk-stock-D100.bin lk-patched-D100.bin
# expected SHA256:
# lk-stock-D100.bin   5fdf7edad181793692a8ea27060690b877a3ca62b4388dd9a9ce7295530b2b59
# lk-patched-D100.bin f83d5188ccf683c8fbcb8de3337c4164a14a1850c7d1e00bb33f417db9dea584
```

## How it was found

Documented in full, including the two dead ends, on the project blog:
[purpledrake-lg-l20](https://chijure.github.io/es/blog/purpledrake-lg-l20/) (root)
and [lk-d100-hipotesis-refutada](https://chijure.github.io/es/blog/lk-d100-hipotesis-refutada/)
(LK reverse-engineering, three passes: radare2 static trace, a hardware test
that disproved the first conclusion, and a final Ghidra decompile that found
the real call site, `FUN_8003f0e0`, and the exact 4 bytes above).

## Flash

Same procedure as the [D213 kit](../d213/README.md), substituting the D100
hashes/files. See the companion XDA root guide for the full adb transcript.

## Partition

```
/proc/dumchar_info: uboot  0x80000 size, same layout family as D213
```
