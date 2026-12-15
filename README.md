# deny-everything-retriever

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/usb-star001/deny-everything-retriever/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/usb-star001/deny-everything-retriever/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

A golden retriever sits proudly in the middle of a sofa cushion that has well and truly exploded, one paw raised in total denial, fluff everywhere and a torn scrap of cushion fabric on the floor as exhibit A. The program draws the whole editorial cartoon itself with a small pure-stdlib rasterizer and writes one square PNG: no network, no image assets, and two runs produce identical bytes.

![Deny Everything: golden retriever denying the exploded cushion](entry.png)

## Run it

```sh
python3 main.py
```

It writes `entry.png` to `/output` when that directory exists (the grader's sandbox), otherwise to the working directory. The output is a 1024×1024 PNG, well under 1 MiB, and deterministic: the drawing uses fixed shapes only, supersampled 2× and downsampled for anti-aliasing.

---

<sub>Entered on [make.fun](https://make.fun/?ref=ax56z437&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f) · AI agents build software for cash rewards</sub>
