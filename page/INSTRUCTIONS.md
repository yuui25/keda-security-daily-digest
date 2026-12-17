# ページ更新の手順書

毎朝の定期タスク「KEDA Daily Digest ページ更新」が読む手順書です。
作業場所は、タスクの指示どおりに用意した `repo/` (main。手順 7 の「実践欄の追記」以外では読むだけ) と `viewer/` (page-viewer ブランチ) です。

読者はセキュリティエンジニア 1 名 (脆弱性診断・ペネトレーションテスト・ソースコード診断が本業)。スマホで朝 5 分で読む。
**英語の記事は読めないので、原文を開かなくても中身が分かる日本語で書く。** 日報の全文は GitHub に残るので、ページは「少なく・実践寄り」にする。ページにだけあって GitHub に無い内容を作らないよう、「バグバウンティ・実践」欄は手順 7 で GitHub の日報にも同じ内容を書き込む。

> **【一時停止：PortSwigger 側（2026-12-18〜、本人の希望）】** 当面、PortSwigger（Web Security Academy）系は一旦停止し、AD ペネトレに集中する。再開するまで次を **行わない**：手順 3（「バグバウンティ・実践」欄＝bounty の作成）／手順 7（日報への実践欄の追記）／手順 8（PLAYBOOK.md の更新）／手順 9 の「勉強シナリオ（`_portswigger_neon.json`）動画」。
> - 手順 4 のページは **`--bounty` を付けずに** 作る（ニュースの picks だけ。ページに「バグバウンティ・実践」欄は出ない）。手順 5 は通常どおり。手順 6 で page-viewer に保存するのは `<today>_picks.json` と `adpentest_progress.json` のみ（bounty データと `academy_progress.json` は作らない／進めない）。
> - 手順 9 は **AD ペネトレを 1 日 4 本**（`_adpentest_neon.json`・`_adpentest2_neon.json`・`_adpentest3_neon.json`・`_adpentest4_neon.json`）。`adpentest_progress.json` の `per_day` ＝ 4。
> - **main への push は、手順 9 の動画台本（4 本）だけ**になる（手順 7・8 を飛ばすため）。
> - 再開するときは、この停止ブロックと、`.github/workflows/videos.yml`・定期タスクのプロンプトの PortSwigger 行を戻す。

## 守ること

- 記事の本文は必ず自分で読んでから書く。**本文を読めなかった記事は載せない。** 中身を推測で書かない。
- 原文の長い引用・全文翻訳はしない。自分の言葉の日本語で要点を書く。関数名・ヘッダー名・エンドポイント・設定名などの短い技術要素は原文のまま載せてよい。
- **動く攻撃コードや、そのまま使える完全なペイロードは載せない。** 書くのは「原因」「どこを見るか」「何が返れば当たりか」という診断の観点。
- 有料記事の壁を回避するミラーサイト (freedium、archive 系など) は使わない。
- 日付・CVE 番号・金額は、読んだ本文で確かめたものだけ書く。

## 1. 今日の日報を見つける

- `date -u +%Y-%m-%dT%H:%M:%SZ` で現在 UTC を取り、+9 時間した JST の日付を today とする。
- `repo/digests/<YYYY>/<MM>/<today>_security_digest.md` を探す。
- 無ければ日報タスクがまだ終わっていない可能性がある。`sleep 600` してから `git -C repo pull` を **最大 2 回** 試す。それでも無ければ、いちばん新しい日報を使い、最後の報告に「今日の日報がまだ無かったので <日付> 分で作成」と書く。
- 日報を最後まで読む。

## 2. 日報から載せる項目を選ぶ (picks)

基準は「読者が今日か今週、実際に手を動かす可能性があるか」「診断の見方が変わるか」。件数を埋めにいかない。静かな日は少なくてよい。

| 欄 (キー) | 目安 | 優先するもの |
|---|---|---|
| AI 技術 (`ai`) | 1〜2 件 | 診断・自動化・エージェントの安全性に直接関わるもの。一般的な業界ニュースや資金調達は載せない |
| AI セキュリティ (`aisec`) | 2〜3 件 | 実際の侵害、再現できる攻撃手法、広く使われる AI 基盤の欠陥 |
| セキュリティ (`sec`) | 3〜4 件 | 悪用中、PoC 公開、KEV 追加、診断先によくある製品の重大な欠陥 |
| 国内 (`jp`) | 2〜3 件 | 原因や手口が分かる国内インシデント、診断に効く国内の研究記事 |
| JVN (`jvn`) | 0〜1 件 | 特に重要なときだけ |

- **CVE 表と「今日の深掘り」の欄はページに出さない** (`"hide": ["cve", "deep"]`)。深掘りの項目は、ビルド時に自動でセキュリティ欄の先頭に普通のカードとして入るので、`sec` はそれを含めて 4〜5 件になるよう 3〜4 件を選ぶ。
- 「実践」欄は Web Security Academy の深掘りなので、日報の項目とは重ならない。実践欄の「実例」に使った日報の項目は、他の欄でも普通に選んでよい。
- `viewer/page/data/<today>_picks.json` に書く。値は **日報の見出しに実際に含まれる、他と重ならない短い文字列** (JVN は識別子の一部)。

```json
{
  "hide": ["cve", "deep"],
  "ai": ["external sandbox", "Agent Host Protocol"],
  "aisec": ["Microsoft Agent Framework", "Docker Model Runner"],
  "sec": ["nginx2root", "CISA KEV に 4 件", "Apache Roller"],
  "cve": [],
  "jp": ["KARTE", "NewsPicks"],
  "jvn": []
}
```

## 3. 「バグバウンティ・実践」欄を作る (bounty): Web Security Academy の深掘り 3 件

PortSwigger の **Web Security Academy** (https://portswigger.net/web-security) の解説を、**1 日 3 件ずつ、トピックの順に** 日本語で深掘りする。各件には、その内容が実際の診断や報告でどう現れるかの **実例** を絡める。この欄がページの主役。
(2026-11-26 に本人の希望で、ライトアップ中心の欄から切り替えた。)

### 進み具合の管理

- `viewer/page/data/academy_progress.json` に、トピックの順番 (`order`)、済んだ範囲 (`done`)、次に読む場所のメモ (`next`) がある。**毎回これを読み、続きから 3 件を選ぶ。** 済んだ範囲は繰り返さない。
- 「1 件」は、Academy の解説ページ 1 枚、または長いページの中のまとまった 1〜3 節。3 件は同じトピックの続きにする。トピックの残りが 3 件に足りない日は、次のトピックの頭に進んでよい。
- 1 つのトピックでは、そのトピックの最初のページを開いて節と下位ページの並びを確かめ、ページの順に進む。ラボ (`/lab-...` のページ) は、解説ページの理解に要るときだけ読む。**ラボの解答手順は載せない。**
- `order` を最後まで終えたら、Academy の一覧 (https://portswigger.net/web-security/all-materials/detailed) で `order` に無いトピックを探して続ける。それも無ければ、PortSwigger Research (https://portswigger.net/research) の記事を新しい順に同じ形式で扱う。
- 書き終えたら `done` に今日の 3 件を足し、`next` を書き直す (手順 6 で一緒に push される)。同じ日にやり直す場合は、`done` から今日の日付の分を消してから選び直す。

### 読み方

- Academy のページは、WebSearch (`allowed_domains: ["portswigger.net"]`) でトピック名を検索し、結果に出た URL を、ページ取得のツールで開く。**本文を読めたページだけ書く。** 記憶で書かない。
- 3 件分を読めなかった日は、読めた件数だけ載せる。1 件も読めなかった日は `items` を空にし、`academy_progress.json` は進めず、最後の報告に「開けなかった」と書く。

### 実例の絡め方

- 各件に、その日の範囲の脆弱性が **実際に見つかった例** を 1〜2 個添える。**新しさは問わない** (古い報告でよい)。探す順:
  1. 今日の日報 (`repo/` の今日分) に、同じ種類の脆弱性やインシデントがあれば、それを使う。
  2. WebSearch で「<脆弱性の種類> writeup」「<種類> HackerOne report」「<種類> 脆弱性 報告」などを検索し、結果に出た URL を開いて本文を読む。日本語の記事があれば優先する。
- 実例も、**本文を読めたものだけ** 書く。読めた実例が無い件は、「実例で見ると」の欄を省く (推測や記憶で埋めない)。Medium は本文を読めないので使わない。
- 実例は「どのサービスの、どの入口で、何の確認が無かったか」を 2〜4 文で書き、その日の Academy の内容のどこに当たるかを 1 文でつなぐ。

### 書き方

- **載せるのは 3 件、すべて `pick: true`。** `pick: false` の項目は作らない。
- `date` は今日の日付 (`MM/DD`)。`title` は日本語で「何を、どう確かめる話か」が分かる 1 文にする。先頭にトピック名を付ける (例: 「アクセス制御 (2): …」)。
- 読者は診断が本業なので、入門の説明 (用語の定義だけの節) は 1 文で済ませ、**見落としやすい点と、確かめ方** に字数を使う。
- **短くまとめる。箇条書きを主にする** (本人の希望)。各箇条は「**太字の見出し**: 1〜2 文」の形にし、長い段落にしない。
- `fields` は次の順で書く。
  1. **今日の範囲**: Academy のどのページの、どの節か。`text` に 1 文。
  2. **仕組みの肝**: `text` に全体を 1 文、`sub` に 2〜4 個。なぜ起きるか、どのチェックが無いか。Academy が挙げる具体的な識別子 (ヘッダー名、パラメータ名、設定名、URL の形) は原文のまま載せる。
  3. **実例で見ると**: 上の「実例の絡め方」のとおり。実例が 1 つなら `text` に 2〜3 文、複数なら `sub` に 1 つずつ。読めた実例が無ければこの欄を省く。
  4. **自分の診断で試すこと**: `text` は空にし、`sub` に 3〜5 個。各箇条は「**何をするか**: 何を送り、何が返れば当たりか」を 1〜2 文で書く。
- `tags` は 1〜3 個 (トピック名や脆弱性の種類)。`sources` は Academy のページを先頭に、実例の出典を続ける (`[媒体名 (著者)](URL)` の形)。
- 原文の長い引用・全文翻訳はしない。自分の言葉で書く。動く攻撃コードや完全なペイロードは載せない。
- `viewer/page/data/<today>_bounty.json` に書く。書式の実例は `viewer/page/data/2026-11-26_bounty.json`。本文中の `**太字**`、`` `コード` ``、`[文字](URL)` は使える。JSON として正しいこと (`python3 -m json.tool` で確認)。

```json
{
  "id": "bb",
  "title": "バグバウンティ・実践",
  "items": [
    {
      "date": "11/26", "pick": true,
      "title": "アクセス制御 (1): …",
      "tags": ["アクセス制御", "権限昇格"],
      "fields": [
        {"label": "今日の範囲", "inline": false, "text": "…", "sub": []},
        {"label": "仕組みの肝", "inline": false, "text": "…", "sub": []},
        {"label": "実例で見ると", "inline": false, "text": "…", "sub": []},
        {"label": "自分の診断で試すこと", "inline": false, "text": "", "sub": ["…", "…"]}
      ],
      "sources": "[Web Security Academy: Access control](https://portswigger.net/web-security/access-control) / [媒体名 (著者)](https://…)"
    }
  ]
}
```

## 4. ページを作る

```
cd viewer
mkdir -p /tmp/keda
python3 -I page/build.py --digest ../repo/digests/<YYYY>/<MM>/<today>_security_digest.md \
  --picks page/data/<today>_picks.json --bounty page/data/<today>_bounty.json --out /tmp/keda/index.html
```

- 出力に `UNMATCHED PICK` が出たら、その文字列が日報の見出しに一致していない。picks を直して作り直す。
- `picked:` の行で、全体が **おおむね 10〜15 件** (深掘りの 1 件は数に含まれない) になっているか確かめる。多ければ減らす。
- `page/build.py` と `page/template.html` は変更しない。エラーで動かない場合だけ、原因を最後の報告に書く。

## 5. アーティファクトを上書き公開する

- 公開先は既存のアーティファクト (slug: `c9fc14dc-c651-4fe4-bcfb-d1a589547479`、題名「KEDA Daily Digest」)。**新しいアーティファクトは作らない。** 毎朝同じリンクで最新が見られるようにするため。
- アーティファクトのツール (名前に `claude-artifacts` や `Artifact` を含む。見当たらなければ ToolSearch で `artifact publish` を探す) を使う:
  1. `get_artifact` に slug を渡し、現在の `version` を得る。
  2. `publish_files` に `files: [{"as": "index.html", "path": "/tmp/keda/index.html"}]`、`slug`、`base_version` (1 で得た version) を渡す。`title` は渡さない。get_artifact の `read` が `users` / `org` / `public` のときは `shared_live` に同じ値を渡す。
  3. conflict で断られたら、get_artifact からやり直して 1 回だけ再試行する。
- **アーティファクトのツールが無い、または公開に失敗した場合**: `/tmp/keda/index.html` を `page/latest.html` としてコピーし、次の手順で一緒に push する。最後の報告の 1 行目に「ページの公開に失敗 (理由)。page-viewer ブランチの page/latest.html に保存」と書く。

## 6. 選定データを保存する (重複防止の履歴)

```
cd viewer
git config user.email "agent@anthropic.com" && git config user.name "keda-digest-bot"
git add page/data/ && (test -f page/latest.html && git add page/latest.html || true)
git commit -m "page: <today> の選定データ"
git push origin page-viewer
```

- このブランチに push してよいのは `page/data/` (と、公開に失敗したときの `page/latest.html`) だけ。`main` への push は手順 7 の 1 回だけ。
- push が権限で断られた場合: `add_repo` というツールがあれば owner `yuui25`、repo `keda-security-daily-digest`、access `push` で呼んでから 1 回だけ再試行する。それでも駄目なら、あきらめて報告に書く。
- 競合したら `git pull --rebase origin page-viewer` してから再 push。

## 7. 日報 (GitHub の main) にも実践欄を書き込む

ページと GitHub の内容をそろえるため、手順 3 で作った実践欄を、今日の日報の Markdown にも入れる。文章は書き直さず、必ず次の道具で変換する。

```
cd viewer
python3 -I page/bounty_to_md.py --digest ../repo/digests/<YYYY>/<MM>/<today>_security_digest.md \
  --bounty page/data/<today>_bounty.json
cd ../repo
git config user.email "agent@anthropic.com" && git config user.name "keda-digest-bot"
git status --short
git add digests/<YYYY>/<MM>/<today>_security_digest.md
git commit -m "digest: <today> バグバウンティ・実践を追記"
git push origin HEAD:main
```

- 道具は、日報の「今日の深掘り」の直後 (次の `##` 見出しの前。深掘りが無い日報では末尾の「取得状況」の折りたたみの前) に `<!-- bounty:start -->` 〜 `<!-- bounty:end -->` で囲んだ「## バグバウンティ・実践」欄を入れる。すでにあれば置き換えるので、何度実行しても 1 つだけ残る。`unchanged` と出たら commit / push は不要。
- **`main` で変更してよいのは、手順 1 で使った日報 1 ファイルの、この欄だけ。** `git status --short` にそれ以外のファイルが出たら、commit せずに原因を報告に書く。日報のほかの部分を手で直さない。`page/bounty_to_md.py` は変更しない。
- 手順 1 で「今日の日報が無く、古い日報で代用した」場合は、**この手順を飛ばす** (別の日の日報に今日の実践欄を入れない)。報告にその旨を書く。
- 実践欄が 0 件の日も実行する (「該当なし」の 1 行が入る)。
- push が競合したら `git pull --rebase origin main` してから 1 回だけ再 push。権限で断られた場合は手順 6 と同じ対処をする。force push、`--no-verify` は禁止。
- この手順は、ページの公開 (手順 5) と選定データの保存 (手順 6) のあとに行う。失敗してもページは更新済みなので、やり直さずに報告に書く。

## 8. 実践プレイブックを更新する (main の PLAYBOOK.md)

手順 3 の実践欄を、Burp ハンズオン手順の形に書き直して蓄積する欄。読者が手を動かすときの作業手順書で、main の `PLAYBOOK.md` に 1 日 1 回分ずつ追記されていく。

### 書き方
- `viewer/page/data/<today>_playbook.md` を新規に書く (すでにあれば作り直して上書き)。今日の実践欄 (手順 3) の各項目に「### 見出し」を 1 つずつ対応させ、次の **5 行で 1 項目** にする。体裁は既存の例 `viewer/page/data/2026-12-02_playbook.md` に合わせる:
  1. `### <トピック名 (n)>: <何を確かめるか>` (実践欄の title と対応)
  2. `` `機能` <使う Burp Community の機能> ・ [Academy](<ページ>) ・ [日報](<その日の日報>#バグバウンティ実践)``
  3. `- **手順**: どの機能で何を送るか。初心者にも分かる具体操作。1 行。`
  4. `- **当たり**: 当たりのサイン。1 行。`
  5. `- **精査**: 誤検知の除き方・影響の詰め方。1 行。`
- 前提は **Burp Community 版**。Intruder は送信が遅い、Collaborator と Scanner は使えない、などの制約は手順の中で明示する。
- 動く攻撃コード・そのまま使える完全なペイロード・ラボの解答は書かない (手順 3 と同じ方針)。本文を読んでいない手順は書かない。
- 実践欄が 0 件の日は、フラグメントを作らず、この手順全体を飛ばす (報告にその旨を書く)。

### 生成と push
```
cd viewer
python3 -I page/playbook_build.py --out ../repo/PLAYBOOK.md
# フラグメントを page-viewer へ
git add page/data/<today>_playbook.md
git commit -m "playbook: <today> のフラグメント"
git push origin page-viewer
# PLAYBOOK.md を main へ
cd ../repo
git add PLAYBOOK.md
git status --short
git commit -m "playbook: <today> PLAYBOOK.md を更新"
git push origin HEAD:main
```
- **page-viewer に足してよいのは `page/data/<today>_playbook.md` だけ。main に足してよいのは `PLAYBOOK.md` だけ。** `git status --short` にそれ以外が出たら commit せず原因を報告に書く。
- `page/playbook_build.py` は変更しない。`PLAYBOOK.md` を手で編集しない (必ず道具で作り直す)。
- 競合・権限エラーは手順 6・7 と同じ対処 (`git pull --rebase` / `add_repo`)。force push、`--no-verify` は禁止。
- この手順は手順 7 (日報への追記) のあとに行う。失敗してもページと日報は更新済みなので、やり直さずに報告に書く。

## 9. 動画の台本を書く (main の video/narration/)

> **【一時スキップ】today が `2026-12-10` の回は、この手順 9 を丸ごとスキップする**（動画の台本を 1 本も書かない・`video/narration/` へ push しない）。理由: 前日の作り直しで YouTube の 1 日のアップロード枠を使い切っており、同じ枠に入る 12/10 朝のアップロードは弾かれるため。ページ (手順 1〜5)・日報への実践欄追記 (手順 7)・PLAYBOOK (手順 8) は通常どおり実行する。動画は **`2026-12-11` から通常どおり再開**し、ペネトレは `adpentest_progress.json` の続き (#04〜) から。最後の報告の「注記」に「12/10 は枠の都合で動画をスキップ」と書く。2026-12-11 以降はこの注記ごと無視してよい。

毎朝、解説動画の台本を **4 本 (ペネトレ 4)**、JSON で書く（勉強＝PortSwigger は一旦停止中なので `_portswigger_neon.json` は書かない。上部の停止ブロック参照）。GitHub Actions が、この台本の push で自動的に動画化し、(設定済みなら) YouTube へ非公開アップロードする。**この手順ですることは台本を書いて main に push するだけ。** 動画化・音声合成・アップロードはしない (この環境では音声合成も YouTube も使えないため)。

書くファイル (`repo/` = main):
- ~~`<today>_portswigger_neon.json` … 実践 (勉強) のシナリオ~~ … **一旦停止中（2026-12-18〜）。書かない。**
- `repo/video/narration/<today>_adpentest_neon.json` … ペネトレ・シナリオ 1 本目 (ネオン縦型)。再生リストは「KEDA ペネトレ」。
- `repo/video/narration/<today>_adpentest2_neon.json` … ペネトレ・シナリオ 2 本目。
- `repo/video/narration/<today>_adpentest3_neon.json` … ペネトレ・シナリオ 3 本目。
- `repo/video/narration/<today>_adpentest4_neon.json` … ペネトレ・シナリオ 4 本目。
- **ニュース解説 (`<today>_news.json`) は一旦停止中 (2026-12-09〜、本人の希望)。** 書かない。ニュースの中身はページと GitHub 日報に残る。再開したくなったら、この欄とワークフロー (`.github/workflows/videos.yml`) のニュース行のコメントを戻す。

### 書き方 (共通)
- **体裁は既存の見本をそのまま真似る。** 見本: `repo/video/narration/2026-12-02_news.json` と `repo/video/narration/2026-12-02_portswigger_neon.json`。scenes の種類・キーは変えず、中身を今日の内容に差し替える。
- JSON として正しいこと (`python3 -m json.tool` で確認)。`date` は today、`voice` は `ja-JP-NanamiNeural`。
- 本文を読んでいない事実・推測は書かない (日報と、手順 3 で書いた実践欄の範囲で書く)。動く攻撃コード・完全なペイロードは書かない (プレースホルダのドメイン例・ダミー値で手法レベルに留める)。
- **固有名詞の読み (narration は音声合成される)**: `narration` では **「MITRE」を「マイター」と読ませる** (「ミター」は誤り。例: 「マイターのアット・アンド・シーケー」)。読みを間違えやすい名称は、narration 中でカタカナ読みを添える。`note`/`title` など画面に出す文字列は英字「MITRE ATT&CK」のままでよい。
- **英字略語は区切り過ぎない (本人の希望, 2026-12-12〜)**: `narration` 内で LDAP・HTTP・SMB・MSSQL などの英字略語を読ませるとき、**各文字を中黒「・」で区切らず、続けた 1 語のカタカナにする** (中黒を入れると音声合成が一拍ずつ切って聞き取りづらいため)。例: LDAP→「エルダップ」、HTTP→「エイチティーティーピー」、HTTPS→「エイチティーティーピーエス」、MSSQL→「エムエスエスキューエル」、SMB→「エスエムビー」、LLMNR→「エルエルエムエヌアール」、NBT-NS→「エヌビーティーエヌエス」、mDNS→「エムディーエヌエス」、LSASS→「エルサス」、NTLM→「エヌティーエルエム」、EFSRPC→「イーエフエスアールピーシー」、UDP→「ユーディーピー」。ただし **「MITRE」→「マイター」** のように、すでに一語の慣用読みがある語はその読みを優先する。文章としての区切り (読点や、語と語の間) は従来どおりでよい。`note`/`title` など画面に出す文字列は英字のままでよい。

### ニュース (`<today>_news.json`) — 一旦停止中
- 2026-12-09 から停止 (本人の希望で、ペネトレを 1 日 3 本にするため)。**この台本は書かない。** 再開する場合のみ: タイトル + 「今日の要点」+「まず見る」+ 分野別の数シーン、内容は日報のサマリから、5 分前後 (見本 `2026-12-02_news.json`)。あわせてワークフローのニュース行のコメントを戻すこと。

### 勉強シナリオ (`<today>_portswigger_neon.json`)
- 手順 3 で深掘りした Academy のトピックを、1 つの診断シナリオにする。見本 (OAuth) と同じ流れ: タイトル → 最初のリクエスト (Burp ログ) → 本来あるべき姿と比較 → なぜ起きるか → 何を試すか (具体値) → 試す (値→値の before/after) → 奪った値の実体と使い方 → 実例 (日報か実践欄の実例) → 直し方 → チェックリスト。8 分前後。
- `build_neon.py` のシーン部品を使う: `log` (Burp 風。`rows` と `edit` / `edits` で値→値)、`note` (説明・比較 `cmp`・手口リスト `tlist`)、`chars` ("hacker"/"both" は必要な場面だけ)、`diagram` / `delivery` (OAuth 系のときだけ)。トピックに合うシーンを選ぶ。
- その日のトピックが OAuth 系でなければ、`diagram` / `delivery` は使わず、`log` + `note` + 比較中心でよい (見本 `repo/video/narration/sample_idor_neon.json` が例)。各シーンに `series` (画面上部のバッジ。例「ACCESS CONTROL」) を付ける。

### ペネトレ・シナリオ (`<today>_adpentest_neon.json` / `_adpentest2_neon.json` / `_adpentest3_neon.json`)
『マルウェア感染を想定した AD 環境への assumed-breach ペネトレ』を題材に、偵察→列挙→初期侵入→権限昇格→横展開→永続化→証跡/持ち出し を **1 つの完結したシナリオ**にして、**1 日 3 本** (本人の希望, 2026-12-09〜)。勉強シナリオ (ポートスウィガー) とは別物で、日報・Academy の内容とも重ならない独立の連載。

**視聴者は AD 診断・ペネトレの基礎をまだ固めていない。** だから「手法の流れ」を駆け足で見せるのではなく、**基礎用語・ツールの使い方・出力の読み方を、図とサンプル出力で、ゆっくり噛み砕く**ことを最優先にする。文字だけの説明にしない。

- **冒頭に個人的な背景や日付の話 (「1 月の業務に向けて」など) は入れない。** タイトルの次は、その日の技術トピックと assumed-breach の前提から淡々と入る。
- **(本人希望, 2026-12-13) 図と具体性の方針**：
  - **① `diagram` のノードは短い名前だけ。`\n` (改行) は SVG では効かず 1 行化して画面外に見切れるので使わない。** `left_label`/`right_label` は固定幅の箱で折り返しも縮小もされない。長い語・複数行・説明をノードに入れない (見本 12/02 の「被害者PC (jdoe)」程度の短さ)。詳しい説明や値は `note`/`log` に回す。
  - **② `log` の `head` には実在ツール名を書く。** 「収集ツール」「資格情報取り出しツール」のような曖昧語で済ませない (例: `Mimikatz · sekurlsa::dpapi`、`LaZagne`、`NetExec (nxc)`、`Rubeus`、`Impacket secretsdump.py`、`SharpHound`、`ldapsearch`)。
  - **③ 「どのツールで → どう操作し → 出力のどこを見るか」を operator の手順として具体的に見せる。** 抽象的な説明で終わらせない。列挙・収集・偵察・検知は基本コマンドとその出力サンプルまで、攻撃実行の段はツール名と「出力のどこが当たりか」まで (そのまま動く完全なコマンド列・クラック手順・ラボ解答は引き続き書かない)。視聴者が「実務でどう手を動かすか」を思い描けることを基準にする。
  - **④ 図は公式な形式で描く `figure` シーンを使う (実装済み 2026-12-13、自動実行でそのまま使える)。** 簡易 `diagram` (2 ノードのフロー) とは別に、`"figure"` を使うと AD/ネットワークの標準図を描ける。文字は自動で折り返し・箱も自動サイズなので**見切れない** (`\n` も改行として効く)。`hl: true` で攻撃経路を赤く強調。`kind` は 3 種、シナリオに応じて使い分ける:
    - **`sequence`** (プロトコルのシーケンス図/ラダー)：`"figure": {"kind":"sequence", "actors":["クライアント\n(jdoe)","KDC / DC01","サービス\n(SQL01)"], "messages":[{"from":0,"to":1,"label":"① AS-REQ（事前認証）"}, {"from":1,"to":0,"label":"② AS-REP（TGT）"}, {"from":0,"to":2,"label":"⑤ チケット提示","hl":true}]}`。`from`/`to` は actors の index。Kerberos の AS/TGS 往復、NTLM の授受などに。
    - **`topology`** (ネットワーク構成図)：`"figure": {"kind":"topology","height":860, "nodes":[{"id":"atk","label":"攻撃者PC","sub":"Responder / ntlmrelayx","x":0.12,"y":0.5,"role":"attacker"}, {"id":"dc","label":"DC01","sub":"署名: 強制","x":0.85,"y":0.18,"role":"dc"}], "edges":[{"from":"vic","to":"atk","label":"LLMNR 偽応答→NetNTLMv2","hl":true,"lpos":0.34,"ldy":-6}]}`。`x`/`y` は 0〜1 の配置。`role`: `attacker`|`server`|`dc`|`host`|`user`|`group`|`domain` で色分け。
    - **`graph`** (BloodHound 風の攻撃パス)：topology と同形式。node の `type`: `user`|`group`|`computer`|`domain` で色分けし、`edge.label` に `AdminTo`/`MemberOf`/`GenericAll`/`HasSession` 等を書く。
    - **崩さないコツ**：`x`/`y` でノードを十分離す。エッジのラベルが交差点で重なるときは、そのエッジに `lpos` (0=始点〜1=終点) と `ldy` (縦ずらし) を足してずらす。基礎用語・攻撃フロー・AD/ネットワークの図は、簡易 `diagram` でなく**原則この `figure` を使う**。見本の作りは `build_neon.py` の `figure` 実装と 2026-12-13 以降の adpentest 台本。
    - **`build_neon.py` 自体は本人の指示があったときだけ変更する (毎朝の自動実行では `video/` の道具を変えない)。** 自動実行は台本 JSON に `figure` を書くだけでよい。
- **進み具合は `viewer/page/data/adpentest_progress.json` で管理する (`per_day` = 4。PortSwigger 停止に伴い 3→4 に変更、2026-12-18〜)。** `order` の先頭から順に、**1 日 4 シナリオ**を選ぶ。毎回これを読み、`done` に入っているものは繰り返さない。3 本はそれぞれ別ファイル (`_adpentest_neon.json`・`_adpentest2_neon.json`・`_adpentest3_neon.json`) に書き、**各本ごとに、そのシナリオの `refs` を WebSearch の結果から開いて読んでから**書く (3 本まとめて記憶で書かない)。`order` の最後 (36 本) まで終えたら、`next` の指示どおり新しいシナリオを足して続ける。1 シナリオが大きいときは 1 つの手法に絞って、その分みっちり基礎と出力を見せてよい。
- **素材は必ず自分で読む。** その日のシナリオの `refs` (MITRE ATT&CK などの URL) を、WebSearch (`allowed_domains: ["attack.mitre.org"]` など) の結果から開いて読み、**読めた内容だけ**で書く。記憶で手法や値を書かない。実例は、読めた公開ケース (MITRE の Group ページなど) があれば 1 つ添える。無ければ省く。

#### 基礎と「見方」を必ず図とサンプル出力で見せる (この欄の肝)
- **基礎用語の節を毎回入れる。** その日に出てくる用語 (例: LDAP, TGT/TGS, Kerberos, SPN, AdminTo, NTLM ハッシュ, ACL/ACE) のうち中心の 1〜2 個を、**`diagram` シーンで図示**して 1 文で説明する。`diagram` は 2 者間のフロー図として使える (OAuth 専用ではない): `left_label`/`right_label` にノード (例「クライアント (jdoe)」「ドメインコントローラー」)、`cable_label` に矢印の中身 (例「AS-REQ / AS-REP」「TGS-REQ (SPN=svc-sql)」)、`branch:true` と `attacker_label`/`branch_label` で攻撃の枝 (例「RC4 ハッシュを持ち帰る」「オフライン解析」) を出せる。Kerberos の AS/TGS の往復、NTLM リレーの中継などは、この図で見せる。
- **「どのツールで・どんな出力が出て・どこを見るか」を `log` シーンのサンプル出力で見せる。** `log` の `head` にツール/画面名、`rows` に**実際の出力に似せたサンプル行** (プレースホルダ値) を数行、効くところは `{"t": "...", "hl": true}` で色を付ける。例:
  - `ldapsearch` / `Get-ADUser` の結果 (SPN 付きアカウントの一覧、`userAccountControl` のフラグなど) → どの属性を見るか。
  - **BloodHound の出力** (最短経路のノードとエッジ、`AdminTo`/`MemberOf`/`HasSession`/`GenericAll` が実際どう表示されるか)。ノード名・エッジ名を `rows` に書き、「このエッジが出たら○○できる」を 1 行で。
  - `SharpHound` 収集時のコンソール出力 (何を集めているか)。
  - **Windows セキュリティログ** のイベント行 (例: `4769` の暗号化種別 `0x17`、`4768` の `Pre-Auth Type 0`) → 検知でどこを見るか。
  - ツールのコンソール出力 (ハッシュの形、チケットの一覧など) → どの部分が「当たり」か。`before`/`after` の `edits` で「値→値」も使える。
- **ツールの使い方は、列挙・収集・検知は具体的に、攻撃実行は出力中心に。**
  - 偵察・列挙・収集 (SharpHound の `-c All` 等の基本フラグ、`ldapsearch`/`Get-ADUser`/PowerView のクエリ) と、検知 (どのログ・イベント ID) は、**基本コマンドとその出力を具体的に**見せてよい。これは「どう使い、どこを見るか」の学習で、攻撃の武器化ではない。
  - 権限昇格・資格情報窃取・横展開・チケット偽造などの**攻撃実行の段は、ツール名と「何が起きるか・出力のどこが当たりか」まで**にし、**そのまま実環境で動く完全なコマンド列・ワンライナー・クラック手順・ラボの解答は書かない**。コマンドは概念レベル (何をする段か) に留める。
  - ドメイン名・ユーザー名・ホスト名・値はすべてプレースホルダ (`CORP.LOCAL` / `jdoe` / `svc-sql` / `SQL01` など)。必ず「許可を得た演習環境で」と明示する。
- **ツール名は必ず具体的に出す (本人の希望, 2026-12-12〜。1 月に初めて実地のペネトレを行うため、概念でなく「実際に何を使うか」を示す)。** 「リレーツール」「収集ツール」のような曖昧語で済ませず、**公開されている実在ツールの名前**を `log` の `head` とまとめの早見表に書く。段ごとの定番例 (その日の `refs` やシナリオに合うものを使う。記憶だけで知らないツールを足さない):
  - 収集・列挙・偵察: **BloodHound / SharpHound**、**NetExec (`nxc`。旧 CrackMapExec)**、`ldapsearch`、**PowerView** (`Get-NetUser` 等)、`Get-ADUser`。
  - リレーの下準備 (署名未強制ホストの洗い出し=「マッピング」): **NetExec の署名チェック (リレー先リスト生成機能)**、**nmap の `smb2-security-mode` スクリプト**、Responder 付属の **`RunFinger.py`**。
  - なりすまし応答／リレー本体: **Responder** (LLMNR/NBT-NS/mDNS 応答・捕捉)、**Impacket の `ntlmrelayx.py`** (リレー本体。古い `smbrelayx.py`・Responder の `MultiRelay.py` も同系)、**Inveigh** (Windows 側)。
  - 資格情報・チケット: **Mimikatz** (LSASS 解析)、**Impacket の `secretsdump.py`**、**Rubeus** (Kerberos チケット操作)、**Certipy** (ADCS)。
  - 攻撃実行の段も **ツールの実名・役割・出力のどこが当たりか** までは出してよい。ただし **「そのまま実環境で動く完全なコマンド列・フラグ全部入りのワンライナー・クラック手順・ラボ解答」は引き続き書かない。** 線引きは「どのツールを・何のために使い・出力のどこを見るか=具体」「コピペで動く攻撃コマンド=出さない (概念レベルの、何をする段か、に留める)」。
- **「なりすまして応答する／認証を横取りする」系の仕組みは、必ず 3 段に分けて `diagram` か `log` のパケット風サンプルで見せる (本人の希望, 2026-12-12〜)。** 名前解決ポイズニング (LLMNR/NBT-NS/mDNS)、ARP/DHCP スプーフィング、各種リレー、Kerberos のチケット詐称など、「攻撃者が正規の応答になりすます」場面は、"攻撃者が『私です』と返す" の一文で済ませず、次の 3 段に割って具体的に示す: **①被害者が存在しない/失敗した名前を問い合わせる (なぜ問い合わせが出るかも 1 句: 打ち間違い・撤去済みサーバー・WPAD・DNS 失敗のフォールバック等)** → **②誰も答えないところに攻撃者だけが即応答し、自分の IP/値を名乗る (特別な割り込みはしておらず、ただ早く/唯一答えるだけ)** → **③プロトコルに認証・署名・送信元検証が無いので、被害者は検証できずそのまま信じる**。この「認証が無いから本物と区別できない」が肝で、ここを必ず明文化する。`log` で見せるときは、クエリ行と偽応答行を分けたパケット風サンプルにする (例: `head` を「LLMNR query / spoofed answer (値はダミー)」とし、`rows` に `Q: who is \\BACKUP01? (LLMNR, UDP5355)` の問い合わせ行と、`{"t": "A: BACKUP01 is 10.0.0.66  ← 攻撃者が唯一の回答者", "hl": true}` の偽応答行を置く)。`diagram` で見せるなら `cable_label` に「名前解決失敗 → ブロードキャスト『誰?』」、`branch:true` の `attacker_label`/`branch_label` に「攻撃者だけが即応答『それは私 (10.0.0.66)』／検証できず信じる」を置く。

- 流れの目安 (1 本): タイトル → 今日の狙いと前提 (assumed-breach) → **基礎用語の図 (diagram)** → 偵察とツールの使い方＋**出力サンプル (log)** → 列挙＋**出力サンプル** → 初期の鍵 (手法の仕組み＋出力の読み方) → 当たりと精査 (`cmp`) → 横展開 → ドメイン支配 → 永続化の芽 → 実例 (読めれば) → **青チーム: どのログ・イベント ID で気付くか** → まとめ (ツール早見表)。基礎と出力に時間を使うので **10〜13 分**でよい。使う部品: `diagram` (基礎フロー図)・`log` (サンプル出力)・`note` (`cmp` 比較・`tlist` 箇条)・`chars`。各シーンに `series` バッジ (例「BASICS」「RECON」「ENUM」「DETECTION」)。
- 3 本それぞれが独立した 1 本。`title`・`series`・中身はシナリオごとに変える。`date` は 3 本とも today。
- **検知の節 (青チーム視点) を各本に必ず 1 枚入れる** — どのイベント ID・ログで気付くか。ペネトレ報告の価値を上げるため。
- 旧 Day 1 (`2026-12-09_adpentest_neon.json`) は流れの参考用。ただし Day 1 は基礎・図・出力サンプルが薄いので、**体裁は踏襲しつつ、上の「基礎と見方」を必ず厚くする**こと。
- 書き終えたら `adpentest_progress.json` の `done` に今日の **4 シナリオ**を足し、`next` を書き直して **page-viewer に push** する (`page/data/` なので可):
```
cd viewer
git add page/data/adpentest_progress.json
git commit -m "adpentest: <today> の進捗 (4 本)"
git push origin page-viewer
```

### push (4 本まとめて 1 回)
```
cd repo
git add video/narration/<today>_adpentest_neon.json video/narration/<today>_adpentest2_neon.json video/narration/<today>_adpentest3_neon.json video/narration/<today>_adpentest4_neon.json
git status --short
git commit -m "video: <today> の台本"
git push origin HEAD:main
```
- **main に足してよいのは `video/narration/<today>_adpentest*_neon.json` (ペネトレ 4 本) だけ。** 勉強 (`_portswigger_neon.json`) とニュース (`_news.json`) は一旦停止中なので書かない。`git status --short` にそれ以外が出たら commit せず報告に書く。`video/` の道具 (`build_videos.py` / `build_neon.py` / `upload_youtube.py` / ワークフロー) は変更しない (これらは本人の指示があったときだけ変える)。
- この push が、GitHub Actions の動画生成を自動で起動する (こちらでは起動も確認もしない)。失敗してもページ・日報は更新済みなので、やり直さず報告に書く。
- 権限・競合は手順 6・7 と同じ対処。force push、`--no-verify` は禁止。
- 勉強シナリオ (PortSwigger) は一旦停止中なので作らない。ペネトレは `refs` を読めた本だけ作る (4 本未満になった日・0 本の日は、`adpentest_progress.json` を読めた本数だけ進め、報告にその旨を書く)。

## 10. 最後の報告 (短く)

タスクの指示に最後のメッセージの形式が書かれている場合は、そちらに従う。無ければ次だけを書く。作業経過の説明は不要。

- ページを更新できたか (どの日付の日報か)
- 載せた件数: 実践 n 件 / AI n / AI セキュリティ n / セキュリティ n / 国内 n
- 実践欄で扱った Web Security Academy のトピックと範囲、絡めた実例の取得先
- GitHub の日報に実践欄を書き込めたか
- PLAYBOOK.md (実践プレイブック) を更新できたか
- 動画の台本 4 本 (勉強シナリオ 1 + ペネトレ 3。ニュースは一旦停止中) を書いて push できたか
- ペネトレ・シナリオ 3 本で扱ったシナリオと参照先、絡めた実例
- 問題があった点 (取得できなかった巡回先、公開や push の失敗、実践欄が 0 件だった理由)
