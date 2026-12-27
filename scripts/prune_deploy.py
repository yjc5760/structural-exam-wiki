#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GitHub Pages 部署前瘦身：只在 CI 的 checkout 副本裡刪「網站用不到」的檔，repo 本身不動。

用法：
  python scripts/prune_deploy.py            # 試算（dry run）：列出會排除的類別與大小，不刪檔
  python scripts/prune_deploy.py --apply    # 真的刪（.github/workflows/deploy-pages.yml 在上傳前執行；非 CI 環境會拒絕，需另加 --force）

排除規則（2026-12-20 起；理由：部署包約 845 MB，逼近 Pages 1 GB 上限）：
  1. 不對外的工具與原始碼資料夾：scripts/、skills/、audit-tools/、各科 scripts/、各科 study/figs-src/、exports/
  2. 所有 .py（圖解腳本、驗算腳本；網站不載入）
  3. 各科 raw/solutions/ 底下沒有被任何 .html／.js／.md／.json／.css 以檔名引用的
     .png／.jpg／.svg／.pptx（多為給影片與簡報管線用的 2× PNG）
  4. 各科 study/practice/ 底下沒有任何頁面連到的 .html（2026-12-23 起；練習卷 PDF 的中間檔，內嵌掃描圖，頁面只連 PDF）
  題解 .md、題目正本、考卷 PDF、講義 PDF、archive/、wiki/ 都保留（儀表板閱讀器與講義會連到）。
"""
import os, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUBJ = ["SS", "RC", "SA", "SD", "SM", "MM"]
DIRS = ["scripts", "skills", "audit-tools", "exports"] + [f"{s}/scripts" for s in SUBJ] + [f"{s}/study/figs-src" for s in SUBJ]
TEXT = (".html", ".js", ".md", ".json", ".css")
ASSET = (".png", ".jpg", ".jpeg", ".svg", ".pptx")
SKIP = {".git", ".github", ".work", "_archive", "解題過程影片"}  # 後三者是本機未追蹤資料夾，CI 沒有；排除讓本機試算數字貼近 CI


def walk():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            yield Path(dp) / f


def size(p):
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.is_dir() else p.stat().st_size


def main(apply):
    gone, total = {}, 0
    for d in DIRS:
        p = ROOT / d
        if p.is_dir():
            gone.setdefault("工具／原始碼資料夾", []).append(p)
    dropped = {p for v in gone.values() for p in v}

    def inside(p):
        return any(q in p.parents for q in dropped)

    files = [p for p in walk() if not inside(p)]
    names, linked = set(), set()
    for p in files:
        if p.suffix.lower() in TEXT:
            t = p.read_text(encoding="utf-8", errors="ignore")
            names.update(re.findall(r"(?<![^\s\"'()<>/\\=#?])[^\s\"'()<>/\\=#?]+\.(?:png|jpe?g|svg|pptx)", t, re.I))
            linked.update(re.findall(r"practice/([^\s\"'()<>/\\=#?]+\.html)", t, re.I))
    names = {n.lower() for n in names}
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        if p.suffix == ".py":
            gone.setdefault(".py 腳本", []).append(p)
        elif "/raw/solutions/" in f"/{rel}" and p.suffix.lower() in ASSET and p.name.lower() not in names:
            gone.setdefault("raw/solutions 未被引用的圖檔與簡報", []).append(p)
        elif re.fullmatch(r"[A-Z]{2}/study/practice/[^/]+\.html", rel) and p.name not in linked:
            gone.setdefault("study/practice 沒有頁面連到的 HTML（PDF 保留）", []).append(p)
    for k, v in gone.items():
        s = sum(size(p) for p in v)
        total += s
        print(f"{k}：{len(v)} 項，{s / 1e6:,.1f} MB")
        if apply:
            for p in v:
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    left = sum(f.stat().st_size for f in walk() if f.is_file())
    print(f"{'已排除' if apply else '可排除'} {total / 1e6:,.1f} MB；部署包{'剩' if apply else '目前'} {left / 1e6:,.1f} MB"
          + ("" if apply else f"（排除後約 {(left - total) / 1e6:,.1f} MB）"))


if __name__ == "__main__":
    args = sys.argv[1:]
    apply = "--apply" in args
    if apply and os.environ.get("GITHUB_ACTIONS") != "true" and "--force" not in args:
        # 防呆：--apply 會真的刪 scripts/、skills/ 與所有 .py，只該在 CI 的 checkout 副本裡跑
        sys.exit("拒絕執行：--apply 只在 GitHub Actions 裡執行（本機試算請不加參數；確定要在本機刪請加 --force）")
    main(apply)
