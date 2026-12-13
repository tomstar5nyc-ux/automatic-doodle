"""status が "approved" の下書きだけを Threads に投稿する。

使い方:
  python src/post.py drafts/2026-12-13.json          # 確認のみ（dry-run）
  python src/post.py drafts/2026-12-13.json --go     # 承認済み1本を実際に投稿
"""
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def main(path, go=False, max_posts=1):
    p = Path(path)
    drafts = json.loads(p.read_text())
    queue = [d for d in drafts if d.get("status") == "approved"][:max_posts]
    if not queue:
        print("承認済み(approved)の下書きがありません")
        return
    for d in queue:
        print("---\n" + d["text"])
        if "[" in d["text"]:
            print("※ [ ] の穴埋めが残っているためスキップ")
            continue
        if not go:
            print("(dry-run: --go で投稿)")
            continue
        from threads_client import ThreadsClient
        d["post_id"] = ThreadsClient().post_text(d["text"], d.get("topic_tag"))
        d["status"] = "posted"
        print(f"投稿しました: {d['post_id']}")
    p.write_text(json.dumps(drafts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv[1], go="--go" in sys.argv)
