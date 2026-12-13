"""Threads のキーワード検索で伸びている投稿を集め research/ に保存する。

使い方: python src/research.py "AI 副業" "在宅ワーク"
※ threads_keyword_search の審査が通るまでは、ブラウザで検索して
  research/*.md に手動でメモする運用（README参照）。
"""
import json
import sys
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from threads_client import ThreadsClient

load_dotenv()


def main(keywords):
    client = ThreadsClient()
    out = []
    for kw in keywords:
        for p in client.keyword_search(kw, search_type="TOP"):
            p["keyword"] = kw
            out.append(p)
    path = Path("research") / f"{date.today()}.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"{len(out)}件を {path} に保存")


if __name__ == "__main__":
    main(sys.argv[1:] or ["AI 副業", "在宅ワーク"])
