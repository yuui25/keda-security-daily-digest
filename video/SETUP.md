# KEDA 解説動画（自動生成）セットアップ

毎朝、台本（`video/narration/<日付>_news.json` と `_portswigger.json`）から、日本語ナレーション付きの「動く」解説動画を 2 本つくり、YouTube に **非公開** でアップします。生成は GitHub Actions（無料）が行います。あなたの日々の操作はゼロです。

---

## ステップ 0：まず声と映像を確認する（YouTube 設定なしでOK）

1. GitHub のこのリポジトリ → 上部 **Actions** タブ。
2. 左の **「KEDA 解説動画」** → 右の **Run workflow** → `date` は空のまま **Run**。
3. 数分待つと実行が緑になり、下の **Artifacts** に `keda-videos-<日付>` ができます。ダウンロードして 2 本の MP4 を再生 → **声・映像・長さを確認**。
   - この段階では YouTube には上がりません（まだ設定していないため）。確認用です。

> ここで声の種類を変えたい場合は、台本 JSON の `"voice"` を変更します。
> 女性: `ja-JP-NanamiNeural` / 男性: `ja-JP-KeitaNeural`

---

## ステップ 1：YouTube に自動アップロードできるようにする（最初の 1 回だけ・約10分）

### 1-1. API を有効化し OAuth クライアントを作る
1. https://console.cloud.google.com/ でプロジェクトを作成（名前は何でも可）。
2. 検索窓で **YouTube Data API v3** を開いて **有効化**（請求先アカウント不要・無料。1 本のアップロード ≈ 1600 単位／既定 10,000 単位/日）。
3. 「Google Auth Platform」→ **対象者を「外部」** で構成し、**「対象」→ テストユーザー**に **自分の Google アカウント** を追加（公開申請は不要）。
4. 「クライアント」→「クライアントを作成」→ 種類 **ウェブ アプリケーション**（※ OAuth Playground を使うのでデスクトップではなく **ウェブ**）。
   - **承認済みのリダイレクト URI** に `https://developers.google.com/oauthplayground` を**完全一致**（末尾スラッシュ無し）で追加。
5. 表示される **クライアント ID** と **クライアント シークレット** を控える（この Web クライアントの値を 1-2・1-3 の両方で使う）。

### 1-2. リフレッシュトークンを取得する
1. https://developers.google.com/oauthplayground/ を開く。
2. 右上の歯車 ⚙ →「**Use your own OAuth credentials**」にチェック → 1-1 の ID／シークレットを入力。あわせて **Access type = Offline** にする（リフレッシュトークンが出る）。
3. 左の入力欄に次のスコープを貼って **Authorize APIs**：
   `https://www.googleapis.com/auth/youtube`
   （※ アップロードに加えて「再生リストへの自動振り分け」も行うため、`youtube.upload` ではなく、より広い `youtube` を使います。すでに `youtube.upload` だけで取得済みの場合は、このスコープで取り直して `YT_REFRESH_TOKEN` を更新してください。）
4. 自分の Google でログイン・許可 → 「**Exchange authorization code for tokens**」を押す。
5. 表示された **Refresh token** を控える。

### 1-3. GitHub に Secrets を登録
リポジトリ → **Settings** → **Secrets and variables** → **Actions** → **New repository secret** で 3 つ登録：
- `YT_CLIENT_ID` … 1-1 のクライアント ID
- `YT_CLIENT_SECRET` … 1-1 のクライアント シークレット
- `YT_REFRESH_TOKEN` … 1-2 のリフレッシュトークン

これ以降、ステップ 0 の Run workflow（または毎朝の自動実行）で **非公開アップロード** まで自動化されます。

---

## 毎日の自動化について
- ワークフローは毎朝 cron（UTC 21:40 ≒ JST 翌 6:40）でも動きます。
- ただし動画化には **その日付の台本 JSON** が必要です。台本を毎朝自動で用意する部分は、別途、日報を作る定期タスク側に組み込みます（この先の作業）。それまでは、台本がある日だけ生成されます。

## 困ったとき
- 実行ログは Actions の各 Run で確認できます。`edge-tts` や `ffmpeg` の行でエラーが出ていれば、その内容を教えてください。
- YouTube の割り当て（1 日のアップロード数）は十分ありますが、短時間に何度も実行すると制限に当たることがあります。
