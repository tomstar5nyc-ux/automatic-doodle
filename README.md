# automatic-doodle — Threads 自動投稿パイプライン

AI副業・在宅ワーク系で伸びている投稿を調べ → 切り口だけ借りてオリジナルに書き直し → **承認したものだけ** Threads に投稿する。

```
research（調査） → rewrite（下書き生成） → 人が確認して approved に → post（投稿）
```

## セットアップ
```
pip install -r requirements.txt
cp .env.example .env   # THREADS_USER_ID / THREADS_ACCESS_TOKEN を記入
ant auth login         # または ANTHROPIC_API_KEY を設定（rewrite 用）
```
Threads のトークンは Meta for Developers でアプリを作成し、`threads_basic` と `threads_content_publish` を付けて取得します。

## 使い方
1. **調査**: `python src/research.py "AI 副業" "在宅ワーク"`
   公開投稿の検索には `threads_keyword_search` 権限の審査が必要です。通るまではブラウザで検索し `research/*.md` にメモ（例: `research/2026-12-13_trends.md`）。
2. **下書き**: `python src/rewrite.py research/<日付>.json` → `drafts/<日付>.json`
   元投稿との類似度が 0.35 を超えたものは自動で除外します。
3. **確認**: 下書きの `status` を `"approved"` に書き換え、`[ ]` は自分の実体験で埋める。
4. **投稿**: `python src/post.py drafts/<日付>.json`（dry-run）→ `--go` で承認済みを1本投稿。

## 方針
- 文章のコピーはしない。切り口・構成だけ参考にする（盗用・プラットフォーム規約対策）
- 体験談は捏造しない。数字や経験は本人が埋める
- X（旧Twitter）は API が有料で、スクレイピングは規約違反のため対象外
