# World's Worst Guard Dog: The Snack Heist

[![make.fun](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![rank](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/Hasanrdp/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/rank.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![reward](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/Hasanrdp/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/reward.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)

A wordless sight gag for the make.fun bounty: the world's worst guard
dog, cap crooked and tail thumping, waves encouragement with one paw
and holds out a catching-tray with the other while a tiny masked
raccoon — cheeks stuffed, loot sack overflowing — raids the cookie
jar on the kitchen counter. Hearts included; guarding not included.

## How it works

`main.py` is pure Python standard library: a small rasterizer
(ellipses, capsules, polygons, arcs) paints the scene into a pixel
buffer and a hand-rolled PNG encoder writes the frame. No Pillow, no
network, fully deterministic — the program pins the expected byte
count and SHA-256 of its output and refuses to ship a changed frame.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or a path of your choice
```

Output: one 1024x1024 PNG, 33,776 bytes, no text anywhere in the
picture.
