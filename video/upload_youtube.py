# -*- coding: utf-8 -*-
"""MP4 を YouTube に「非公開(private)」でアップロードする。

認証は OAuth のリフレッシュトークン(環境変数)を使う。対話は不要。
必要な環境変数(GitHub Secrets):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
すべて揃っていなければ、何もせず終了コード 0 で抜ける(動画は artifact に残る)。
"""
import os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def main():
    cid = os.environ.get("YT_CLIENT_ID")
    csec = os.environ.get("YT_CLIENT_SECRET")
    rtok = os.environ.get("YT_REFRESH_TOKEN")
    if not (cid and csec and rtok):
        print("[upload] YouTube の Secrets が未設定のためアップロードをスキップ(動画は artifact に保存)。")
        return 0
    title = sys.argv[1]
    desc = sys.argv[2] if len(sys.argv) > 2 else ""
    path = sys.argv[3]

    creds = Credentials(
        token=None, refresh_token=rtok, client_id=cid, client_secret=csec,
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {"title": title, "description": desc, "categoryId": "27"},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False},
    }
    media = MediaFileUpload(path, chunksize=-1, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    print(f"[upload] done: https://youtu.be/{resp['id']}  (private)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
