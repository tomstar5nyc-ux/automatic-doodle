"""調査メモ/JSONから「切り口だけ借りた」オリジナル下書きを作る。

使い方: python src/rewrite.py research/2026-12-13.json  → drafts/<日付>.json
元投稿との文字列類似度が高すぎる下書きは自動で除外する。
"""
import difflib
import json
import sys
from datetime import date
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()

SYSTEM = """あなたはThreadsの日本語SNS運用者です。
参考投稿の「切り口・構成・感情の動き」だけを参考に、完全に新しい文章を書きます。
ルール:
- 参考投稿の文章・言い回し・固有の数字や体験をそのまま使わない（盗用禁止）
- 投稿者本人の実体験を捏造しない。体験談の形にする場合は [ ] で本人が埋める穴を残す
- 「誰でも簡単に月○万」など誇大な収益表現は使わない
- 500文字以内、改行多め、最後は読者が答えやすい問いかけで締める
- 出力はJSON配列のみ: [{"angle": "借りた切り口", "text": "本文", "topic_tag": "タグ1つ"}]"""

MAX_SIMILARITY = 0.35


def similarity(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()


def main(src):
    refs = json.loads(Path(src).read_text())
    ref_texts = [r["text"] for r in refs if r.get("text")]
    client = anthropic.Anthropic()
    resp = client.beta.messages.create(
        model="claude-opus-5-5",
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "medium"},
        system=SYSTEM,
        messages=[{"role": "user", "content":
                   "参考投稿:\n" + "\n---\n".join(ref_texts) + "\n\n下書きを5本作ってください。"}],
    )
    if resp.stop_reason == "refusal":
        sys.exit("生成が拒否されました")
    text = "".join(b.text for b in resp.content if b.type == "text")
    drafts = json.loads(text[text.index("["): text.rindex("]") + 1])
    kept = []
    for d in drafts:
        score = max((similarity(d["text"], r) for r in ref_texts), default=0)
        if score > MAX_SIMILARITY:
            print(f"類似度{score:.2f}のため除外: {d['text'][:30]}…")
            continue
        d.update(status="pending", similarity=round(score, 2))
        kept.append(d)
    out = Path("drafts") / f"{date.today()}.json"
    out.write_text(json.dumps(kept, ensure_ascii=False, indent=2))
    print(f"{len(kept)}本を {out} に保存。status を approved にした物だけ投稿されます")


if __name__ == "__main__":
    main(sys.argv[1])
