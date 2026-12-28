#!/usr/bin/env python3
"""公開してはいけない情報がリポジトリに混ざっていないかを調べる。

    python3 scripts/check_private.py            # 管理対象と未追加のファイルをすべて調べる
    python3 scripts/check_private.py --staged   # コミットする内容だけを調べる（pre-commit 用）

形で分かるもの（電話番号、メール、住所、鍵、手元のパス）は下の PATTERNS で調べる。
人名や取引先名は形では分からないので、1行に1語ずつ、手元のファイルに書いておく:
    ~/.config/tomopu-skills/private-terms.txt   （リポジトリには入れない）
一覧に無い人名は見つけられない。push の前に、差分を読んで確かめること。
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TERMS = Path(os.environ.get("TOMOPU_SKILLS_TERMS", Path.home() / ".config/tomopu-skills/private-terms.txt"))
PATTERNS = {
    "電話番号": r"(?<![\d.-])(?:\+81[-\s]?\d{1,4}|0\d{1,4})[-\s(]\d{1,4}[-\s)]\d{3,4}(?![\d-])|(?<!\d)0[789]0\d{8}(?!\d)",
    "郵便番号": r"〒\s*\d{3}-?\d{4}",
    "住所": r"(?:東京都|北海道|(?:京都|大阪)府|[一-龥]{2,3}県)[一-龥ぁ-んァ-ヶ]{1,8}[市区町村郡]",
    "番地": r"\d+丁目|\d+番地",
    "メールアドレス": r"[\w.+-]+@(?!users\.noreply\.github\.com|noreply\.|example\.)[\w-]+\.[\w.-]+",
    "手元のパス": r"/(?:Users|home)/(?!you\b|user\b)[\w.-]+",
    "鍵": r"sk-[\w-]{20,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY",
}


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout


def targets(staged):
    if staged:
        names = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    else:
        names = git("ls-files", "--cached", "--others", "--exclude-standard", "-z")
    for name in filter(None, names.decode().split("\0")):
        if staged:
            yield name, git("show", f":{name}")
        elif (ROOT / name).is_file():
            yield name, (ROOT / name).read_bytes()


def main():
    terms = []
    if TERMS.exists():
        lines = TERMS.read_text(encoding="utf-8").splitlines()
        terms = [t.strip() for t in lines if t.strip() and not t.startswith("#")]
    found = count = 0
    for name, data in targets("--staged" in sys.argv):
        count += 1
        if b"\0" in data:
            print(f"目で確認: {name}（文字のファイルではない）")
            continue
        for no, line in enumerate([name, *data.decode("utf-8", "replace").splitlines()]):
            hits = [kind for kind, rx in PATTERNS.items() if re.search(rx, line)]
            if any(t.casefold() in line.casefold() for t in terms):
                hits.append("手元の一覧にある語")
            for kind in hits:
                found += 1
                print(f"{name}:{no}: {kind}")  # 中身は表示しない（ログに残さないため）
    if not terms:
        print(f"注意: {TERMS} が無いか空なので、人名と取引先名は調べていない")
    print(f"{count} ファイルを調べ、{found} 件見つかった")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
