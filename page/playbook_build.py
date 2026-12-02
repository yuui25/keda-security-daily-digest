#!/usr/bin/env python3
"""page/data/<date>_playbook.md を日付順に結合して PLAYBOOK.md を作る。

- 入力: page/data/*_playbook.md (ファイル名の先頭 YYYY-MM-DD で並べる)
- 出力: --out で指定したパス (既定 ../repo/PLAYBOOK.md)
- 冪等。毎回すべてのフラグメントから作り直すので、重複は出ない。
- フラグメントの中身 (見出し・手順など) はそのまま。前置きは付けない。
"""
import argparse
import glob
import os
import re
import sys

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})_playbook\.md$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "repo", "PLAYBOOK.md"))
    ap.add_argument("--data", default=DATA_DIR)
    args = ap.parse_args()

    files = []
    for p in glob.glob(os.path.join(args.data, "*_playbook.md")):
        m = DATE_RE.search(os.path.basename(p))
        if m:
            files.append((m.group(1), p))
    files.sort()  # 日付の昇順 (古い順)

    if not files:
        print("no playbook fragments found in", args.data, file=sys.stderr)
        sys.exit(1)

    parts = []
    for _, p in files:
        with open(p, encoding="utf-8") as f:
            parts.append(f.read().strip())

    out = "\n\n".join(parts) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(out)

    n_items = sum(part.count("\n### ") + (1 if part.startswith("### ") else 0) for part in parts)
    print("built:", os.path.abspath(args.out), "| days", len(files), "| items", n_items)


if __name__ == "__main__":
    main()
