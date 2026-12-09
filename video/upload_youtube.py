# -*- coding: utf-8 -*-
"""MP4 を YouTube に「非公開(private)」でアップロードし、任意で再生リストに入れる。

認証は OAuth のリフレッシュトークン(環境変数)を使う。対話は不要。
必要な環境変数(GitHub Secrets):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
すべて揃っていなければ、何もせず終了コード 0 で抜ける(動画は artifact に残る)。

使い方:
  python upload_youtube.py <title> <description> <mp4path> [playlist_title]

[playlist_title] を渡すと、その名前の再生リストに動画を追加する。
再生リストが無ければ(非公開で)自動作成する。
※ 再生リスト操作には https://www.googleapis.com/auth/youtube 権限が必要。
   古いアップロード専用トークンだと 403 になるが、その場合も
   アップロード自体は成功済みなので、警告だけ出して正常終了する。
"""
import os, sys, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload


# YouTube 側の一時的エラー (混雑・一時停止) は数回リトライする。
# 例: HttpError 409 "The operation was aborted." / SERVICE_UNAVAILABLE、
#     429 rateLimitExceeded、500/502/503。権限不足 (403) 等は一時的でないので即あきらめる。
_TRANSIENT_STATUS = {409, 429, 500, 502, 503}
_TRANSIENT_HINTS = ("SERVICE_UNAVAILABLE", "operation was aborted",
                    "backendError", "internalError", "transient")


def _is_transient(e):
    status = getattr(getattr(e, "resp", None), "status", None)
    if status in _TRANSIENT_STATUS:
        return True
    s = str(e)
    return any(h in s for h in _TRANSIENT_HINTS)


def _run_with_retry(fn, what, tries=4, base_delay=3):
    """fn() を実行し、一時的エラーなら指数バックオフで最大 tries 回まで再試行する。"""
    for i in range(1, tries + 1):
        try:
            return fn()
        except HttpError as e:
            if _is_transient(e) and i < tries:
                delay = base_delay * (2 ** (i - 1))
                print(f"[upload] {what} が一時エラー ({i}/{tries})、{delay}s 後に再試行: {e}")
                time.sleep(delay)
                continue
            raise


def find_or_create_playlist(yt, title):
    """title に一致する(自分の)再生リストを探し、無ければ非公開で作る。id を返す。"""
    page_token = None
    while True:
        resp = yt.playlists().list(
            part="snippet", mine=True, maxResults=50, pageToken=page_token
        ).execute()
        for it in resp.get("items", []):
            if it["snippet"]["title"] == title:
                return it["id"]
        page_token = resp.get("nextPageToken")
        if not page_token:
            break
    created = yt.playlists().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title},
            "status": {"privacyStatus": "private"},
        },
    ).execute()
    print(f"[upload] 再生リストを新規作成: {title}")
    return created["id"]


def add_to_playlist(yt, playlist_title, video_id):
    try:
        pid = _run_with_retry(
            lambda: find_or_create_playlist(yt, playlist_title),
            "再生リストの取得/作成")

        def _insert():
            return yt.playlistItems().insert(
                part="snippet",
                body={
                    "snippet": {
                        "playlistId": pid,
                        "resourceId": {"kind": "youtube#video", "videoId": video_id},
                    }
                },
            ).execute()

        _run_with_retry(_insert, "再生リストへの追加")
        print(f"[upload] 再生リストに追加: {playlist_title}")
    except HttpError as e:
        print(f"[upload] 警告: 再生リスト追加に失敗(アップロードは成功済み): {e}")
        print("[upload] → 一時エラーが続いたか、トークンの権限不足の可能性。"
              "動画自体は非公開でアップ済みなので、手動で再生リストに追加できます。"
              "権限不足なら YT_REFRESH_TOKEN を youtube スコープで取り直してください。")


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
    playlist_title = sys.argv[4] if len(sys.argv) > 4 else ""

    # scopes はあえて指定しない。指定するとトークンの保有権限と食い違ったとき
    # 更新が invalid_scope で失敗する。未指定なら、そのトークンが実際に持つ権限
    # (upload 専用 or youtube 全体) がそのまま使われる。
    creds = Credentials(
        token=None, refresh_token=rtok, client_id=cid, client_secret=csec,
        token_uri="https://oauth2.googleapis.com/token",
    )
    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {"title": title, "description": desc, "categoryId": "27"},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False},
    }
    media = MediaFileUpload(path, chunksize=-1, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    try:
        resp = None
        while resp is None:
            _, resp = req.next_chunk()
    except HttpError as e:
        # YouTube の「1日のアップロード本数上限」等は、致命扱いにせず警告で流す
        # (動画は artifact に残り、翌日の実行で再アップされる)。
        reason = ""
        try:
            reason = e.error_details[0].get("reason", "") if e.error_details else ""
        except Exception:
            pass
        if "uploadLimitExceeded" in str(e) or reason == "uploadLimitExceeded":
            print("[upload] 警告: 本日のアップロード上限に達したためスキップ"
                  "(動画は artifact に保存。翌日の実行で再アップされます)。")
            return 0
        raise
    vid = resp["id"]
    print(f"[upload] done: https://youtu.be/{vid}  (private)")

    if playlist_title:
        add_to_playlist(yt, playlist_title, vid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
