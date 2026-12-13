"""Threads Graph API の薄いクライアント。"""
import os
import time

import requests

BASE = "https://graph.threads.com/v1.0"


class ThreadsClient:
    def __init__(self, user_id=None, token=None):
        self.user_id = user_id or os.environ["THREADS_USER_ID"]
        self.token = token or os.environ["THREADS_ACCESS_TOKEN"]

    def _req(self, method, path, **params):
        params["access_token"] = self.token
        r = requests.request(method, f"{BASE}/{path}", params=params, timeout=30)
        r.raise_for_status()
        return r.json()

    def keyword_search(self, q, search_type="TOP", limit=25):
        """公開投稿のキーワード検索。threads_keyword_search 権限の審査通過が必要。
        未承認だと自分の投稿しか返らない。"""
        return self._req(
            "GET", "keyword_search", q=q, search_type=search_type, limit=limit,
            fields="id,text,permalink,timestamp,username,has_replies",
        ).get("data", [])

    def post_text(self, text, topic_tag=None):
        """テキスト投稿: コンテナ作成 → 公開 の2段階。"""
        params = {"media_type": "TEXT", "text": text}
        if topic_tag:
            params["topic_tag"] = topic_tag
        container = self._req("POST", f"{self.user_id}/threads", **params)["id"]
        time.sleep(5)  # コンテナ処理待ち
        return self._req("POST", f"{self.user_id}/threads_publish", creation_id=container)["id"]
