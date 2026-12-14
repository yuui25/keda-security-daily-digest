# KEDA Daily Digest — 2026-12-15 (JST)

> 採用範囲: 公開日 2026-12-13 〜 2026-12-15
> 生成: 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

- 週明けの 12/14 (月) は、**国内で大手の不正アクセスの公表が相次いだ**。Preferred Networks (PFN) は開発者向けシステムのアカウントを乗っ取られ、顧客情報を含むソースコードが漏えいしたおそれがあると公表し、法人向け AI クラウド「PFCP」を止めた。ヨドバシカメラは顧客のメールアドレス **1,043 万件** の流出を確定させた。GMO インターネットは「お名前.com レンタルサーバー」と「ConoHa WING」の **全サーバー** を 12/13 午後から止めている。リクルートの「じゃらん net」もメンテナンス中に不審なアクセスを検知し、再開時期は未定だ。
- **今日まず読むのは、JPCERT/CC Eyes の「AI エージェントを用いた NemesIIS (CVE-2026-142748) の悪用事例」**(12/14)。国内の IIS を FOFA / ZoomEye で都道府県別に洗い出すプロンプトやターゲットリスト (1 万台分) が攻撃者のサーバーに残っていた。AI ペンテストツール Strix (LLM は DeepSeek V4 Pro) が侵入から DB の持ち出しまでを約 4 時間で進めていた。「今日の深掘り」で扱う。
- AI 開発環境を狙う攻撃も続いた。Lupovis は、悪用中の Vite の欠陥 (CVE-2026-140097) から入って **Claude Code・Codex・Gemini CLI・Antigravity の資格情報を最初に盗む** インプラントを報告した。PyPI では、公式の **Zotero MCP サーバー 0.18.1** が保守者の資格情報で乗っ取られ、マルウェアを配っていた。AIR は、AI コーディングツールが読む設定ファイルを改ざんする「AI Hulud」を報告した (GIGAZINE 12/14 で国内に紹介)。
- 海外では、Europol などによる **Akira ランサムウェアのインフラ 300 超の押収** (作戦名 Dystopia、日本も参加) と、Microsoft 365 の **受信コネクターを悪用して SPF / DMARC を通す「SoftSeal」**(100 超のブランドになりすまし) が大きい。
- AI 技術では、Google が無料の「Gemini Agent」の提供を始め、OpenAI は音声で PC を高速操作する「Skydive」を Pro 向けに出した。Fireworks は、DeepSeek-V4.1-Flash を強化学習した脆弱性修正モデル「Forge-cyber-1」が CWE-bench v2 で 70.1% を出したと発表した。
- CVE では、**リダイレクト先に Authorization / Cookie を渡してしまう** バグが Axios と YurunHttp で同じ日に出た。**IdP のメールアドレスを信用して自動でアカウントを紐付ける** バグも JetBrains Hub と RomM で同じ日に出た。どちらも別の実装に横展開して探しやすい。

## 今日の深掘り

### [続報] JPCERT/CC、AI エージェントによる NemesIIS (CVE-2026-142748) の悪用事例を公開。国内の IIS 1 万台分のリストがあり、侵入から DB の持ち出しまで約 4 時間

- **概要 (事実)**:
  - JPCERT/CC は 12/14、ブログ「JPCERT/CC Eyes」に朝長秀誠氏の記事「AIエージェントを用いた.NET Frameworkの脆弱性（CVE-2026-142748）の悪用事例」を公開した。12/10 の注意喚起のとおり、この脆弱性は公開直後から悪用されている。記事によると、**国内の組織でも被害が出ていて、AI エージェントに脆弱性の探索・悪用・侵入後の操作をさせるフレームワーク (Agentic Offensive Framework: AOF) を使った攻撃も確認した** という。
  - JPCERT/CC が調べた攻撃者側のサーバーには、日本の組織を狙うプロンプトとターゲットリストが残っていた。1 つ目の事例では、検索エンジン **FOFA** で国内の IIS を探し、見つけたサーバーにバックドアを置くようプロンプトに書かれていた。**1 万台分の IP アドレスのリスト** があり、うち 3 台で攻撃が成功した痕跡があった。2 つ目の事例では **ZoomEye** で国内の IIS を探し、**都道府県ごとにファイルに分けて** 保存していた。痕跡から分かる対象は 145 台で、うち 2 台で成功していた。
  - 被害が出たサーバーには、どの事例でも **`[ランダムな数字].aspx`** というファイルができていた。
- **技術的な中身 (事実)**:
  - 紹介された 1 件 (12/10、UTC) では、探索の開始 (15:14) から痕跡の削除 (19:56) までの約 4 時間で、次の流れが進んだ。NemesIIS の攻撃コードを入手する → 標的を探索する → PrintSpoofer と PsExec を分割・エンコードして送り込む → Web シェル `up.aspx` を置く → Mimikatz (`sekurlsa::logonpasswords`、`lsadump::sam/cache/secrets`) でハッシュを取る → hashcat で解析する → SYSVOL・GPO の `Groups.xml` などを探す → Rubeus を使う → NAS 上の PostgreSQL のバックアップを見つける → webroot にコピーして持ち出す → 攻撃者のサーバーで復元して中身を調べる → DB サーバーへの総当たりとロール名の推測 → 特定のテーブルを抜き出す → 痕跡を消す。
  - 攻撃元のサーバーでは、AI を使うペネトレーションテストツール **Strix** が動いていた。LLM には **DeepSeek V4 Pro** を使っていた。ただし JPCERT/CC は、タイムラインはファイルのタイムスタンプから組み立てたもので、そのファイルが実際に攻撃に使われたかは分からないと注記している。
  - 横展開に使われたのは Mimikatz や Rubeus など定番のツールだった。JPCERT/CC は「EDR などが動いていれば早期に検知できた可能性がある」としている。
- **背景・経緯 (背景引用)**:
  - NemesIIS は、12/8 の月例更新で直った .NET Framework の ASP.NET 実行時コンパイルの欠陥 (CWE-94、9.8) だ。公開から数時間で悪用が始まり、CISA の KEV にも入った (本ダイジェストの 12/10〜12/12 号)。
  - Microsoft は 12/12、NemesIIS の攻撃で AI 攻撃フレームワーク「ARTEX」が動いていたと報告した (12/13 号)。Help Net Security (12/14) によると、Sophos と Huntress は NemesIIS から **Weaxor (Mallox の改良版) と .sorry ランサムウェア** に至る攻撃を確認した。Huntress の集計では、被害は 12/12 13:33 UTC 時点で約 3,066 組織の 3,395 台に達した。
- **なぜ今これが重要か (評価)**:
  - 「AI エージェントによる攻撃」は、海外ベンダーの報告から **国内の一次機関が、国内の被害と国内向けのターゲットリストで確かめた事実** に変わった。都道府県別のリストは、地方自治体や地場企業の IIS が「数が多くて遅れているところ」として選ばれやすいことを意味する。
  - 侵入後に使われたのは新しい技術ではない。古典的な手順を、人間より速く、休まず回していることが脅威だ。逆に言えば、EDR・LSASS の保護・SMB の監視といった **既存の検知がそのまま効く**。
  - Huntress は、**再起動していないと修正は効かない**、隔離を解いた未修正のサーバーは 5〜15 分で再び侵害された、と報告している。「更新を当てた」という報告だけを信じず、確かめる必要がある。
- **読者が今日できること**:
  - IIS のサイトのルート以下で `^[0-9]+\.aspx$` に当たるファイルと、`up.aspx` を探す (例: `Get-ChildItem -Recurse -Include *.aspx | ? { $_.BaseName -match '^\d+$' }`)。あわせて、12/8 以降の IIS ログで `.aspx` への POST の急増を見る。
  - 担当するサーバーの公開状況を、攻撃者と同じ視点で確かめる。FOFA / ZoomEye / Shodan で、自組織の IP 範囲と `Microsoft-IIS` を組み合わせて検索する。
  - 12 月の更新の「インストール済み」だけでなく、**最終起動時刻が更新の後か** を確かめる。Windows Server 2012 / 2012 R2 は修正が出ないので、外から見えないようにするか作り直す。
- 出典: [JPCERT/CC Eyes「AIエージェントを用いた.NET Frameworkの脆弱性（CVE-2026-142748）の悪用事例」](https://blogs.jpcert.or.jp/ja/2026/12/ai_using_nemesiis.html) / [Help Net Security: NemesIIS attacks escalate to ransomware](https://www.helpnetsecurity.com/2026/12/14/nemesiis-attacks-escalate-to-ransomware/) / [ScanNetSecurity: NemesIIS の国内被害確認](https://scan.netsecurity.ne.jp/article/2026/12/14/57028.html)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-15] SQL インジェクション (1): 隠れデータの取得とログイン回避。入力が WHERE 句や論理に混ざる崩れ方
- **種類**: SQL インジェクション / ログイン回避
- **今日の範囲**: Web Security Academy「SQL injection」本体ページの前半。SQLi とは / 隠れデータの取得 / アプリロジックの破壊。
- **仕組みの肝**: 利用者の入力がそのままクエリ文字列に混ざると、条件や論理を書き換えられる。基本の 2 パターン。
  - **隠れデータ**: `?category=Gifts` の裏が `WHERE category='Gifts' AND released=1`。`Gifts'--` と送ると `--` 以降（`AND released=1`）がコメント化され、未公開の商品まで出る。
  - **論理の破壊（ログイン回避）**: ログインの裏が `... WHERE username='wiener' AND password='...'`。ユーザー名に `administrator'--` を入れると `AND password` が切り落とされ、パスワード無しで管理者として通る。
  - **`OR 1=1` は劇薬**: 全件が返るが、同じ入力が UPDATE / DELETE に届くと大量更新・削除の事故になる。確認は非破壊の値に留める。
  - **WHERE 以外にも出る**: UPDATE の値、INSERT の値、テーブル名・カラム名、`ORDER BY` 句にも注入点はある。JSON / XML で受けてから SQL に使う経路も対象。
- **自分の診断で試すこと**:
  - **壊す**: 1 つの入力に `'` を 1 個だけ入れ、500・DB エラー・表示の崩れが出るか見る。出れば注入点の候補。
  - **論理を確かめる**: 常に真の条件（`' OR 1=1--` 相当）で結果が増え、常に偽（`' AND 1=2--`）で消える差を見る。破壊的な入口では撃たない。
  - **ログイン欄**: ユーザー名に `administrator'--` 系を入れ、パスワード検証が外れて特定アカウントで通るかを見る。
  - **WHERE 以外も**: 並び替え（`sort=` / `order=`）、テーブル名・カラム名を受けるパラメータ、保存後に再利用される値（二次注入）にも同じ探りを入れる。
- 出典: [Web Security Academy: SQL injection](https://portswigger.net/web-security/sql-injection)

### [2026-12-15] SQL インジェクション (2): UNION で別テーブルを読む。まず列数を測る
- **種類**: SQL インジェクション / UNION
- **今日の範囲**: Web Security Academy「SQL injection UNION attacks」の前半。UNION の 2 条件と、列数の特定。
- **仕組みの肝**: `UNION` は別の SELECT の結果を元の結果に継ぎ足す。結果が画面に返る型で効く。成立には 2 条件。
  - **2 条件**: 両方のクエリで「列数が同じ」かつ「各列のデータ型が互換」であること。だから先に列数を知る。
  - **ORDER BY で測る**: `' ORDER BY 1--`、`2--`、`3--` と番号を増やす。列数を超えると `...position number N is out of range...` のエラー。その手前が列数。
  - **UNION SELECT NULL で測る**: `' UNION SELECT NULL--`、`NULL,NULL--` と NULL を増やし、数が合うとエラーが止まる。NULL はどの型にも化けるため列の型を気にせず数だけ調べられる。
  - **DB 差**: Oracle は全 SELECT に FROM が要るので `' UNION SELECT NULL FROM DUAL--`。MySQL は `--` の後ろに空白が必須（または `#`）。
- **実例で見ると**: 本ダイジェスト 12/15 の CVE 欄の ToolJet（CVE-2026-151641, CWE-89, CVSS 9.4）。`buildJoinQuery()` が join 対象のテーブル名・列の既定値・権限確認のスキーマ名をエスケープせず SQL に連結していた。builder 権限の利用者が ToolJet の内部 DB の管理者として SQL を実行し、他ワークスペースのテーブルまで読めた（superuser ならホストのコマンド実行まで）。UNION 攻撃が狙う「別テーブルの中身を引き出す」が、WHERE 以外の連結箇所で現実に起きた例。
- **自分の診断で試すこと**:
  - **列数を特定**: 結果が返る一覧・検索で `' ORDER BY N--` を増やしてエラーの境目を探す。確信が持てなければ `UNION SELECT NULL` 法で裏を取る。
  - **DB の作法を合わせる**: Oracle なら `FROM DUAL`、MySQL なら `-- `（末尾空白）を付けないと、構文で弾かれて「注入不可」と誤判定する。
  - **反応の差を読む**: DB エラーが出る・一般エラーに変わる・結果が無くなる、のどれでも列数の手がかりになる。応答の長さとステータスを並べて見る。
  - **連結箇所も疑う**: 検索の WHERE だけでなく、テーブル名・列名・JOIN を組み立てる機能（ToolJet 型）に値が入るなら、そこも注入点として試す。
- 出典: [Web Security Academy: SQL injection UNION attacks](https://portswigger.net/web-security/sql-injection/union-attacks) / [本ダイジェスト 12/15 CVE 欄: ToolJet CVE-2026-151641](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-15_security_digest.md)

### [2026-12-15] SQL インジェクション (3): 文字列が返る列を探し、1 列に複数値を詰める
- **種類**: SQL インジェクション / UNION
- **今日の範囲**: Web Security Academy「UNION attacks」の後半。文字列を置ける列の特定と、取得データの読み出し。
- **仕組みの肝**: 欲しいのは文字列データ。だが UNION は型が合わないとエラーになるので、文字列を置ける列を先に探す。
  - **文字列列を探す**: 各列位置に順に `'a'` を置き、他は NULL（`' UNION SELECT 'a',NULL,NULL--`、`' UNION SELECT NULL,'a',NULL--` …）。型不整合だと `Conversion failed ... the varchar value 'a' to data type int` のようなエラー。`'a'` が応答に出た位置が文字列を返せる列。
  - **データを読む**: 表名・列名が分かれば `' UNION SELECT username, password FROM users--` で中身を引き出す。表・列名はスキーマ情報から集める。
  - **1 列しか使えないとき**: 連結して 1 セルに詰める。Oracle は `||`（`' UNION SELECT username||'~'||password FROM users--`）。区切り `~` で項目を分ける。連結構文は DB ごとに違う。
  - **成立の合図**: 数が合うと NULL だけの行が 1 行増える／注入した文字がそのまま画面に出る。
- **自分の診断で試すこと**:
  - **列数→型の順で**: 先に列数を確定し、次に各位置へ `'a'` を置いて文字列を返せる列を特定する。
  - **スキーマを読む**: 非 Oracle は `information_schema.tables` / `columns`、Oracle は `v$version` や `all_tables` で表名・列名を集める。
  - **1 列に詰める**: 使える文字列列が 1 つなら、連結演算子と区切り文字で複数の値を 1 セルにまとめて読む。
  - **難読化の入口**: `SELECT` をフィルタで弾くサイトでは、XML / JSON 経由やエンコード（Academy の `&#x53;ELECT` の例）で素通りする入口も見る。
- 出典: [Web Security Academy: SQL injection UNION attacks](https://portswigger.net/web-security/sql-injection/union-attacks)

<!-- bounty:end -->

## AI 技術・トレンド

### [2026-12-14] Google、無料の「Gemini Agent」を米国・カナダ・豪州・韓国の Gemini アプリで提供開始
- **何が起きたか**: Google は、会話しながら複数のアプリをまたいで作業する「Gemini Agent」の提供を始めた。利用者が許可すれば、「Personal Intelligence」の連携を通して Gmail の読み書き、Drive のファイル、カレンダーを追加の設定なしで扱う。処理は Google の Agent Compute Engine の隔離 VM で動くという。Android では Google メッセージとの連携もベータで入る。Google は今年、エージェント「Spark」を出したが、その後「Tasks」に作り直していて、今回はその仕切り直しにあたる。
- **なぜ重要か**: Meta の Muse、OpenAI の Dots に続き、大手 3 社が「メールとカレンダーを読み書きするエージェント」を一般向けにそろえた。受信メールに仕込んだ間接プロンプトインジェクションでメールの送信やファイルの共有をさせる攻撃面が、無料の利用者まで広がる。
- 出典: [Ars Technica](https://arstechnica.com/ai/2026/12/the-free-gemini-agent-begins-rolling-out-in-gemini-app-today/) / [TechCrunch](https://techcrunch.com/2026/12/14/googles-new-gemini-agent-takes-on-muse-and-instinct/)

### [2026-12-14] OpenAI、音声で PC を操作する「Skydive」を ChatGPT デスクトップ版で公開。最速モードで毎分 300 クリック
- **何が起きたか**: OpenAI は、話しかけるだけでモデルが PC を操作する「Skydive」を公開した。同社によると、既存の Voice より 17 倍速く、「fastest」モードでは毎分 300 回クリックできる (Terra モデルの約 26 倍)。Pro 向けで、計算量が多い。月 100 ドルのプランでは週 5 時間、月 500 ドルのプランでは週 25 時間で利用枠を使い切るという。
- **なぜ重要か**: computer use が「遅いデモ」から「人より速い操作」に入った。操作が速いほど、人間が途中で確認して止める余地は減る。OpenAI は、速度に見合う安全の仕組みを組み込んだと説明しているが、詳細は出ていない。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/14/openais-skydive-offers-high-speed-voice-controlled-computer-use/) / [OpenAI「Meet Skydive」](https://openai.com/index/meet-skydive) / [The Verge](https://www.theverge.com/ai-artificial-intelligence/1055846/openai-skydive-chatgpt-computer-use)

### [2026-12-14] Fireworks、DeepSeek-V4.1-Flash を脆弱性の修正向けに強化学習した「Forge-cyber-1 preview」を発表。CWE-bench v2 で 70.1%
- **何が起きたか**: 推論基盤の Fireworks は、重み公開モデルの DeepSeek-V4.1-Flash を強化学習で鍛えた「Forge-cyber-1 preview」を発表した。CWE-bench v2 のスコアは、学習前の 58.25% から最高 70.1% に上がり、**Claude Opus 5.5 を 2.8 ポイント上回り、1 回あたりのコストは約 25 分の 1** だったという (いずれも Fireworks の発表)。クローズドなモデルで見逃していた未知の脆弱性も見つけたとしている。攻撃にも使えるとして一般公開はせず、認可した組織だけに試験提供する。
- **なぜ重要か**: 「ソースコードを外部の API に出せない」組織が、社内で動かせる脆弱性修正モデルを持てる見込みが出てきた。ソースコード診断では、検出だけでなく「派生パターンまで直す」部分の自動化が評価の軸になる。ベンチマークは自社の測定で、第三者による検証はまだない。
- 出典: [GIGAZINE](https://gigazine.net/news/20261214-forge-cyber-1/) / [Fireworks Research](https://fireworks.ai/research/hardening-our-codebase-with-forge-cyber-1-a-specialized-model-for-vulnerability-repair)

### [2026-12-14] 「AI はサイバーセキュリティで長期的に防御側を有利にする」と Anthropic が提言を更新。6 つの対策を挙げる
- **何が起きたか**: Anthropic は記事「Giving defenders the advantage in the AI transition」で、AI による脆弱性の発見は短期的には攻撃を加速させるが、長期的には防御側に有利に働くという見解を示した。2026 年秋に多かった侵入は、防御側がすでに修正手段を持っていた脆弱性を突いたものだったと指摘している。そのうえで、4 月の提言をこの半年の攻撃を踏まえて改め、次の 6 項目を挙げた: 外から見える情報を減らす / ネットに接続したシステムに最速でパッチを当てる / フィッシングに強い認証を必須にし、アカウントの復旧を厳しく絞る / 常時のアクセス権を減らす / すべての端末に EDR を入れ、誰が対応するかを決めておく / 調査に必要なログを残す。
- **なぜ重要か**: 深掘りの NemesIIS の事例とそのまま重なる。目新しい対策ではなく「基本を速く回す」ことが、AI 攻撃への答えとして示されている。顧客への報告書で、優先度の説明の根拠に使える。
- 出典: [GIGAZINE](https://gigazine.net/news/20261214-anthropic-ai-transition-defenders-advantage/) / [Anthropic (claude.com)](https://claude.com/ja/resources/articles/giving-defenders-the-advantage-in-the-ai-transition)

### [2026-12-14] 「Search Smuggling」: AI の Web 検索は、先に答えを推測し、それを裏付ける語で検索する。推論を強くするほど起きやすい
- **何が起きたか**: Dan Shapiro 氏は、OpenAI・Anthropic・Google の 11 モデルで 1,075 回の調査をさせ、1 万 3,248 件の検索語を分析した。**約 54% (579 回) で、モデルが推測した金額そのものが検索語に入っていた**。発生率は大きいモデルほど高く、推論のレベルを最低にすると 32%、最高にすると 79% に上がった。1 回の検索あたりの発生率は 13〜15% でほぼ変わらず、推論を強くすると検索の回数が増えるので、全体として偏るという。
- **なぜ重要か**: AI に脆弱性の影響範囲や「この製品は悪用されているか」を調べさせると、最初の仮説に合う情報ばかり集まるおそれがある。脅威インテリジェンスの下調べを AI に任せるなら、**使われた検索語を必ず確認する** 運用が要る。
- 出典: [GIGAZINE](https://gigazine.net/news/20261214-ai-search-smuggling/) / [Dan Shapiro's Blog](https://www.danshapiro.com/blog/2026/12/search-smuggling/)

### [2026-12-14] GPT-6.3 Astra は「low か medium で」と OpenAI のプロダクト責任者。Artificial Analysis の指標では medium で 57 点
- **何が起きたか**: OpenAI のプロダクト責任者 Tibo 氏は、利用枠がすぐ尽きるという不満に対し、GPT-6.3 Astra の Effort は「low か medium がおすすめ」と答えた。Artificial Analysis の Intelligence Index では、Astra の medium が 57 点 (GPT-6.2 Sol の max と同点、Claude Sonnet 5.5 の max の 55 点を上回る)、low が 43 点だった。API の料金は 100 万トークンあたり入力 8 ドル、キャッシュ済み入力 0.40 ドル、出力 40 ドル。Simon Willison 氏は 12/13、Astra が動画や 3D を、動画生成モデルではなくコードと静止画生成の組み合わせで作っていると分析した。
- **なぜ重要か**: エージェントに診断の作業を回すときの費用は、モデル選びより Effort の設定で大きく変わる。動画を「コードで作る」という手法は、生成物を検査・改変しやすい一方で、エージェントが任意のコードを実行する範囲が広がることも意味する。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/14/2000003988/) / [Simon Willison's Weblog](https://simonwillison.net/2026/Dec/13/astra-is-a-beast/)

### [2026-12-14] Google の SynthID Detector、C2PA の Content Credentials の検証に対応
- **何が起きたか**: Google は、AI 生成物を電子透かしで見分ける SynthID Detector を更新した。画像・動画・音声をアップロードすると、SynthID の透かしと、C2PA 規格の Content Credentials (作成元や編集履歴を暗号署名で記録したもの) の両方をまとめて確認できるようになった。C2PA は Adobe Photoshop や、キヤノン・ニコン・ソニーのカメラも対応している。
- **なぜ重要か**: ディープフェイクを使った詐欺 (役員になりすました送金の指示など) の調査で、「透かしがない = 本物」とは言えない。逆に、署名つきの来歴があれば真正性を示す材料になる。両方を 1 か所で確かめられるのは、インシデント対応の手間を減らす。
- 出典: [GIGAZINE](https://gigazine.net/news/20261214-contents-credentials-google-synthid-detector/) / [Google Blog](https://blog.google/innovation-and-ai/technology/ai/new-updates-to-synthid-detector/)

### [2026-12-14] Meta の「Project Vellum」: AI の学習のため最大 2,000 万冊の紙の本を買って裁断・スキャンする計画が訴訟資料で判明
- **何が起きたか**: Politico によると、Meta を訴えた出版社と著者の訴訟で出てきた社内資料に、紙の本を数か月で最大 2,000 万冊買い、工業用スキャナーで読み込む計画「Project Vellum」が書かれていた。原告は、Meta が Muse Spark の学習に海賊版を使ったと主張している。AI 企業は、「買った本を裁断してスキャンするのはフェアユース」とした過去の判決を根拠に挙げている。
- **なぜ重要か**: 学習データの調達の方法が、訴訟の結果を左右している。同じ日に Ars Technica は、倒産した Spirit Airlines の社内メールや人事記録を Google が 1,000 万ドルで買おうとした件を報じた (従業員の反対で、第三者の Tonic.ai が匿名化する条件がついた)。**企業の内部データが「学習用の資産」として売られる** 流れは、情報管理の前提を変える。
- 出典: [The Verge](https://www.theverge.com/tech/1055677/meta-project-vellum-book-scanning) / [Ars Technica](https://arstechnica.com/tech-policy/2026/12/ai-vultures-devour-remains-of-bankrupt-companies-and-feast-on-employee-data/)

### [2026-12-14] Apple、iOS 27.3 で Siri の AI をアプリ操作に広げる一方、会話を録音・要約する「Siri Recap」「Live Rewind」は見送り
- **何が起きたか**: Apple は 27.3 の更新で、Siri の AI がアプリと連携する範囲を広げ、HomePod mini 2 や iPad のカメラアプリにも載せた。Apple Watch で周りの会話を書き起こし、要点にまとめる「Siri Recap」と、少し前の発言を遡って読める「Live Rewind」は今回の正式版に入れず、開発者向けと一般向けのベータに残す。
- **なぜ重要か**: 「会議や会話を端末が勝手に記録する」機能は、社内規程や情報漏えい対策と直接ぶつかる。見送りは一時的で、いずれ入る前提で、BYOD のルールを見直しておくべきだ。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/14/apple-says-siri-recap-and-live-rewind-wont-ship-with-its-latest-software-update/) / [The Verge](https://www.theverge.com/tech/1055610/apple-ios-27-3-update-availability)

### [2026-12-14] LiteLLM、シリーズ A で 2,470 万ドルを調達。Docker イメージの pull は 5 億回超
- **何が起きたか**: LLM の API を共通化するゲートウェイ「LiteLLM」の開発元が、Kleiner Perkins などから 2,470 万ドルを調達した。同社によると、Fortune 500 の半数超が使っていて、Docker イメージは 5 億回以上 pull されている。
- **なぜ重要か**: LiteLLM は複数の LLM の API キーを 1 か所に集めるので、侵害されたときの影響が大きい。過去に PyPI で悪性のバージョンが配られたこともある (背景)。診断の対象に LiteLLM のプロキシがあれば、管理画面の公開範囲とマスターキーの扱いを必ず見る。
- 出典: [Help Net Security](https://www.helpnetsecurity.com/2026/12/14/litellm-24-7-million-funding/)

### [2026-12-14] 国内: Google、日本語の読み・アクセントを予測する「Mecari」と点字変換の「Tenji」を OSS で公開
- **何が起きたか**: Google は、日本語の発音とピッチアクセントを予測する C++ のツール「Mecari」と、日本語の文章を点字に変換するライブラリ「Tenji」を Apache 2.0 で公開した。Mecari は工藤拓氏が 2018 年に作った試作 (音声合成用) を、Gleb Mazovetskiy 氏が製品化した。IME の学習データ用の読みの推定にも使えるという。ブラウザで動くデモもある。
- **なぜ重要か**: 日本語の音声合成やアクセシビリティの基盤が、商用利用できる形で出た。国産の音声 AI や読み上げの品質の底上げにつながる。
- 出典: [GIGAZINE](https://gigazine.net/news/20261214-mecari-tenji-japanese-pronunciation-google/) / [GitHub google/mecari](https://github.com/google/mecari)

## AI セキュリティ

### [2026-12-14] 悪用中の Vite の欠陥 (CVE-2026-140097) から、Claude Code・Codex・Gemini CLI の資格情報を最初に狙うインプラント。C2 を持たない
- **何が起きたか**: Lupovis によると、攻撃者は、ネットに公開された Vite の開発サーバー (`--host` か `server.host` を設定したもの) で CVE-2026-140097 (9.1) を使い、新しいインプラントを入れている。インプラントは Node.js の `http(s).Server.prototype.emit` を書き換えて、パスが `/_sw_rpc` で終わる POST の中身を JavaScript として実行する。**最初に盗むのは AI コーディングツールの資格情報** (`~/.claude/.credentials.json`、`~/.claude.json`、macOS のキーチェーンの「Claude Code-credentials」、`~/.codex/auth.json`、Antigravity と Gemini CLI の OAuth トークン) で、続いて `.env*`、`~/.aws`、`~/.kube/config`、n8n の設定なども取る。パスワードなしの sudo か Docker ソケットがあれば、root を取って SSH 鍵を置く。**C2 はなく、結果は攻撃者のリクエストへの応答に入れて返す**。12/12 の 7 時間で 3 つの版が使われ、別系統の「LILITH_VITE_V3」は 11/15 から観測されていた。
- **なぜ重要か**: 開発者の PC 1 台から、AI のサブスクリプション、クラウド、Kubernetes にまで横に広がる。`/_sw_rpc` は外向きの通信を作らないので、外向きの通信の監視では見つからない。12/11 号で扱った Unit 42 の Havoc の件とは別の攻撃者だ。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/attackers-exploit-critical-vite-bug-to.html) / [Security NEXT](https://www.security-next.com/194111)

### [2026-12-14] PyPI の公式「zotero-mcp-server」0.18.1 が乗っ取られ、Windows / macOS 向けのマルウェアを配布。MCP サーバーを起動したときだけ動く
- **何が起きたか**: 論文管理の Zotero を AI アシスタントにつなぐ MCP サーバー (PyPI で週 1 万ダウンロード超、GitHub スター 6,400 超) で、12/10、攻撃者が保守者の盗んだ資格情報を使い、正規のリリースの仕組みから 0.18.1 を出した。インストールしただけでは動かず、`zotero-mcp serve` などのサブコマンドを MCP クライアントが実行したときだけドロッパーが動く。テストの実行中は何もしないので、自動のサンドボックスを避けられる。macOS では Gatekeeper の quarantine 属性を外して AppleScript を実行し、Windows では偽の TrueType フォントに隠したペイロードを使い、AMSI・ETW を無効にする。0.18.1 は隔離済みで、安全な最新版は 0.18.0。
- **なぜ重要か**: 「MCP サーバーとして起動されたとき」という実行条件は、従来の依存関係スキャンや動的解析が見ない場所だ。MCP サーバーのバージョンは固定し、更新はハッシュで確かめる運用にすべきだ。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/official-zotero-mcp-server-release.html)

### [2026-12-14] 「AI Hulud」: 盗んだ GitHub の資格情報で、AI コーディングツールが読む設定ファイルを 345 リポジトリに 44 分で仕込む (国内紹介 12/14、元の報告は 12/10)
- **何が起きたか**: AIR が報告した「AI Hulud」は、2025 年の Shai-Hulud の派生型だ。パッケージの代わりに、**Claude Code・Gemini CLI・Cursor・VS Code がプロジェクトを開いたときに読む設定ファイル** を感染の経路に使う。盗んだ GitHub の資格情報で開発者のリポジトリに不正な設定ファイルを足し、開発者がいつもどおりプロジェクトを開くと、権限の許可の状況によってはマルウェアが動く。日本時間の 12/7 10:41〜11:25 の 44 分間で、39 アカウントの 345 リポジトリが改ざんされた (12/10 の報告時点で約 385 件)。GitHub やクラウドの資格情報、ブラウザの保存パスワード、SSH 鍵、暗号資産のウォレットを集め、GitHub Actions の中でも動く。盗んだ資格情報が無効にされると、ホームディレクトリを消す機能もあるという。
- **なぜ重要か**: `.claude/`、`.gemini/`、`.cursor/`、`.vscode/` の差分は、コードレビューで読み飛ばされやすい。ソースコード診断やレビューの対象に **エージェントの設定ファイルを含める** べきだ。
- 出典: [GIGAZINE](https://gigazine.net/news/20261214-ai-hulud/) / [Dark Reading](https://www.darkreading.com/cyberattacks-data-breaches/shai-hulud-returns-targeting-ai-agents) / [AIR](https://www.air.security/blog-posts/ai-hulud)

### [2026-12-14] Google の MCP Toolbox (genai-toolbox) 0.26.0〜1.14.0 に認証の欠如 (CVE-2026-115487、9.5)
- **何が起きたか**: NVD によると、Google の MCP Toolbox for Databases で、`UseClientOAuth` が無効の構成のとき、ツール単位で上書きされた `Authorized()` メソッドを通して、**未認証のリモートの攻撃者が特権のあるツールを実行し、その先の Google Cloud のリソースを変更できた**。修正は PR #4254。
- **なぜ重要か**: MCP サーバーは「ツールごとの認可」を自前で実装することが多く、既定の認可を個別のツールが上書きして穴になる型は、他の MCP サーバーにもありうる。診断では、MCP サーバーのツールの一覧を取り、ツールごとに未認証で呼べるかを確かめる。
- 出典: [NVD CVE-2026-115487](https://nvd.nist.gov/vuln/detail/CVE-2026-115487) / [googleapis/mcp-toolbox PR #4254](https://github.com/googleapis/mcp-toolbox/pull/4254)

### [2026-12-14] Claude Code の「今後は聞かないで」で、コマンドに含まれる秘密が `.claude/settings.local.json` に平文で残り、配布物に紛れ込む (Zenn)
- **何が起きたか**: Zenn の記事は、Claude Code でシェルコマンドを「Yes, and don't ask again」で許可すると、**コマンドの文字列そのもの** (`PGPASSWORD=... psql ...` など) が許可ルールとしてプロジェクトの `.claude/settings.local.json` に保存されると解説した。背景として、Apiiro が 11/5 に公開した調査を引いている。公開 GitHub 上の同ファイル 10 万 4,185 件のうち 1,122 件に本物の秘密 (計 1,379 件) が入っていて、git の履歴やトランスクリプトまで含めると 1,994 リポジトリで 2,539 件見つかったという。記事は、Docker イメージに入れて配るときの漏れの経路も指摘している。
- **なぜ重要か**: 上の Vite のインプラントが `~/.claude.json` を狙うのと同じで、エージェントの設定ファイルは秘密の新しい置き場になっている。診断で Git リポジトリやコンテナイメージを調べるときは、`.claude/` 配下を秘密のスキャンの対象に必ず入れる。
- 出典: [Zenn「『今後は聞かないで』を押したら、APIキーが配布物に紛れ込んだ」](https://zenn.dev/kotakotahiro/articles/8883721b314816)

### [2026-12-14] アクセンチュア、「AI エージェントの権限の逸脱」を新しい経営リスクと位置づけ、エージェントの統制をエージェントに担わせる構想を語る
- **何が起きたか**: ITmedia の連載で、アクセンチュアの AI センター長が、複数ベンダーの AI エージェントを使う企業ではガバナンスが欠かせないと述べた。権限の逸脱、責任の所在、予算の超過などを「新たな経営リスク」と呼び、エージェントの統制自体をエージェントに担わせる考えを示した。
- **なぜ重要か**: 国内の大企業で、エージェントの権限の棚卸しと監査が経営の論点に上がり始めた。ペンテストのスコープに「エージェントの権限の範囲で何ができるか」を入れる提案の追い風になる。
- 出典: [ITmedia エンタープライズ](https://www.itmedia.co.jp/enterprise/articles/2612/14/news058.html)

## セキュリティニュース

### [2026-12-14] Akira ランサムウェアのインフラ 300 超と 300 万ユーロを押収 (作戦名 Dystopia)。日本を含む 12 か国が参加
- **何が起きたか**: Europol と Eurojust は、12/9 に実施した国際作戦で、Akira が使うサーバーとドメイン 300 超と、暗号資産と法定通貨で 300 万ユーロを押収したと発表した。防弾ホスティングを運営していた 25 歳のウクライナ人がルーマニアで逮捕された (スイスが逮捕状を出した)。参加したのはフィンランド、フランス、ドイツ、イタリア、**日本**、オランダ、ポーランド、ルーマニア、スウェーデン、スイス、英国、米国で、民間からは Bitdefender、Intel 471、Group-IB、Qintel が協力した。Europol によると、Akira は 2023 年 3 月以降で約 1 万 2,000 の組織を被害にあわせ、約 3 億 5,500 万ユーロを脅し取った。
- **なぜ重要か**: Akira は、VPN の資格情報の盗用やエッジ機器の脆弱性から入る手口で、国内でも被害が多い。押収されたログから、被害の組織への通知が続く可能性がある。インフラの押収は活動の停止を意味しないので、Akira が狙う SonicWall や Cisco の VPN の確認は続けるべきだ。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/police-seize-over-300-servers-and.html) / [Help Net Security](https://www.helpnetsecurity.com/2026/12/14/akira-ransomware-takedown-europol/) / [The Record](https://therecord.media/akira-ransomware-takedown)

### [2026-12-14] 「SoftSeal」: Microsoft 365 の受信コネクターを悪用し、GitHub や UBS など 100 超のブランドを名乗るメールが SPF・DMARC・ARC をすべて通過
- **何が起きたか**: Guardio によると、10 月からのキャンペーンで、攻撃者は無料の Microsoft 365 テナントに自分の VPS を「オンプレミスの受信コネクター」としてつないだ。偽のヘッダーにブランドの SPF に載っている IP を書くと、Exchange Online Protection の Enhanced Filtering が `spf=pass` と判定し、Microsoft が署名して共有の送信サーバーから中継する。受信側 (Gmail など) は DMARC を通過したと扱う。数千万通の「完全に認証された」メールが送られたと推定されている。11/9 の報告を受け、Microsoft は 12/6 に Defender for Office 365 の定例外の修正を出し、悪用したテナントに対処した。顧客のテナントへの不正アクセスはないとしている。
- **なぜ重要か**: 「DMARC を通ったから本物」という前提が崩れた。修正は済んだが、同じように「信頼された中継者が、他人の認証の結果を署名してしまう」型は、他のメール基盤にもありうる。フィッシング訓練の教材としても重要だ。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/microsoft-365-flaw-let-attackers-spoof.html) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/microsoft-365-flaw-let-hackers-spoof-100-plus-brands-in-phishing-emails/)

### [2026-12-14] メールソフト「Mailbird Next」の公式インストーラーとアプリ内の更新にマルウェア。正規版と同じ 4.38.2 を名乗る
- **何が起きたか**: Mailbird は、Windows 64 ビット版の Mailbird Next 4.38.2 (11/19 公開) の一部のインストーラーと更新が改ざんされ、マルウェアが入っていたと公表した。正規版と改ざん版は同じバージョン番号なので、番号だけでは見分けられない。4.39.1 以降に更新すると、アプリがマルウェアを検出して警告を出し、削除する。同社は「広い権限を取るマルウェアで、Mailbird のメールを狙ったものではない」とし、悪用されたかは確認できないという。改ざんがいつどう入ったかは明かしていない。
- **なぜ重要か**: 正規の配布経路と自動更新が汚染された、典型的なサプライチェーン攻撃だ。メールの資格情報が端末に集まるソフトなので、該当した端末は再インストールとパスワードの変更までが要る。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/malware-found-in-official-mailbird.html)

### [2026-12-14] Amnesty と Lighthouse Reports、米 Kryptos Logic が Intellexa の Predator にゼロデイを供給していたと報告
- **何が起きたか**: Amnesty International の Security Lab と Lighthouse Reports は、米国のセキュリティ企業 Kryptos Logic が、少なくとも 2021〜2024 年に、スパイウェア Predator が使った iOS / Android のゼロデイを Intellexa に供給していたと報告した。Kryptos Logic は Intellexa との取引を認め、「財務省の制裁を知って取引をやめた」と回答した。「ハッキングツールやマルウェアは売っていない」とも主張している。調査は Kryptos Logic がスパイウェアを作ったとは主張しておらず、同社への法的な措置も報じられていない。
- **なぜ重要か**: 脆弱性の売買は米国では一般に合法で、エクスプロイトの供給網の実態が、訴訟資料とコードの分析から具体的に示された珍しい例だ。脆弱性の報奨金や売却の倫理を考える材料になる。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/researchers-identify-kryptos-logic-as.html)

### [2026-12-14] [続報] Etherscan、NemesIIS と IIS2Bleed の悪用で一部のサーバーが侵害されたと公表
- **前回から変わったこと**: ブロックチェーンのエクスプローラー Etherscan は、NemesIIS (CVE-2026-142748) と IIS2Bleed (CVE-2026-145705、HTTP.sys の範囲外読み取りで `web.config` の machineKey が漏れる) の悪用で、一部のサーバーが侵害されたと公表した。パッチの適用、鍵と資格情報の入れ替えを進めている。Previdian は、NemesIIS で 3,504 の IP から 26 万 3,430 回の攻撃の試行を観測した。IIS2Bleed は 8 つの IP から 74 回だった。EPSS は NemesIIS が 0.9999、IIS2Bleed が 0.74 (12/14)。
- **なぜ重要か**: 名の知れた企業の被害の公表が出始めた。IIS2Bleed は試行の数こそ少ないが、成功すると machineKey から ViewState の RCE につながる。machineKey の入れ替えまで済ませたかを確認する必要がある。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/etherscan-says-attackers-exploited.html)

### [2026-12-14] [続報] Mitel MiCollab の悪用に別の攻撃者。会議の予約のアップロードのファイル名に OS コマンドを入れ、Zerologon や Veeam のバックアップを読むツールまで持ち込む
- **前回から変わったこと**: Mitel は、悪用中の MiCollab と MiVB SVI の欠陥について、修正版より先に、強化スクリプトの改訂版 (12/10) を出した。Lupovis は、11 月の Accenture の報告とは別の攻撃者を確認した。この攻撃者は Shodan でカナダとドイツの MiCollab を探し、`/awcuser/cgi-bin/vcs_conf_schedule` へのアップロードの **ファイル名にコマンドを入れて** 実行する。ホストの秘密を読んでドメインの権限を取り、Zerologon・PetitPotam・PwnKit・Chisel・Veeam の `.vbk` を読むツールを使う。
- **なぜ重要か**: 修正版はまだない。MiCollab を外に公開している組織は、強化スクリプトの適用と、`vcs_conf_schedule` へのアクセスのログの確認を急ぐべきだ。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/mitel-issues-revised-micollab-hardening.html)

### [2026-12-14] Python の fastcore (月 1,900 万ダウンロード) の TAR 展開のパストラバーサル (CVE-2026-65320) が、報告から 5 か月たっても未修正。PoC 公開済み
- **何が起きたか**: Rahul Karne 氏が 7/20 に VulnCheck を通じて報告し、9/26 に PoC を公開した `fastcore.xtras` の TAR 展開のパストラバーサルが、12/14 に出た最新版 2.3.20 でも直っていない。NVD は影響範囲を 2.2.44 までとしているが、同氏は以降の全バージョンに同じ実装があると確認した。細工した TAR で展開先の外にファイルを書け、アプリの再読み込みで任意のコードの実行に至る。fast.ai、Google Colab、Kaggle、ghapi などが依存している。悪用の確認はない。EPSS は 0.015。
- **なぜ重要か**: NVD の影響範囲を信じると「新しい版なら安全」と誤る。依存関係のスキャナーの結果を、実装の確認で補うべき例だ。回避策として、同氏は既定で厳しい展開フィルターを使う Python 3.14 以降への移行を挙げている。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/critical-python-fastcore-flaw-unpatched-5-months-after-disclosure/)

### [2026-12-14] Samba 4.25.3 / 4.24.10 / 4.23.14 で 4 件を修正。SMB の再認証の不備でなりすまし (CVE-2026-120972、9.8)、AD DC では LDAP からドメインの乗っ取り
- **何が起きたか**: Samba の開発チームは 12/10 に修正版を出した (Security NEXT の報道は 12/14)。ファイルサーバーの機能では、SMB セッションの再認証の不備 (CVE-2026-120972) で、他の利用者の通信に中間者攻撃をかけてなりすませる。AD のドメインコントローラーの機能では、一定の書き込み権限を持つ認証済みの利用者が、LDAP で内部 DB の特殊なレコードを操作してアクセス制御を回避し、ドメインを乗っ取れる (CVE-2026-110538)。悪用の報告はない。
- **なぜ重要か**: NAS やアプライアンスに入った Samba は、更新が遅れやすい。社内ペンテストで Samba の AD DC を見つけたら、版を確認する価値がある。
- 出典: [Security NEXT](https://www.security-next.com/194113)

### [2026-12-14] nginx 1.31.11 / 1.30.9 で 6 件を修正。HTTP/3 と OCSP の UAF、ヘッダー処理のオーバーフロー、未初期化メモリの漏えいなど
- **何が起きたか**: nginx は 12/9 に修正版を出した (報道は 12/14)。TLS 1.3 の持続接続の不備 (CVE-2026-141128)、リクエストボディの破棄と、HTTP/3 で OCSP を使う構成での UAF (CVE-2026-137663、CVE-2026-141135)、特定の構成でのヘッダー処理のバッファオーバーフロー (CVE-2026-141132)、ドキュメントルートの変数の処理で未初期化メモリが漏れる欠陥 (CVE-2026-141133)、mp4 モジュールのオーバーフロー (CVE-2026-141138) を直した。NGINX Plus も対象だ。
- **なぜ重要か**: 多くは特定の構成でしか発生しないが、情報漏えいの 141133 は、条件がそろえば外から検証できる可能性がある。nginx の版を出しているサイトでは、診断の報告で触れておきたい。
- 出典: [Security NEXT](https://www.security-next.com/194116)

### [2026-12-14] Azure で約 11 時間の障害。ストレージのホストエージェント (RDAgent) のメモリ破壊が原因の可能性、インドで数百便が欠航
- **何が起きたか**: Microsoft によると、12/13 17:20 UTC から 12/14 04:30 UTC まで、一部の Azure Storage のクラスターが故障し、VM や DB などの依存するサービスに連鎖した。ストレージサーバーを管理する RDAgent にメモリ破壊の兆候があり、異常終了や起動の失敗につながった可能性がある。Microsoft は、サイバー攻撃が原因である証拠はないとしている。日本にも影響が出た。
- **なぜ重要か**: Microsoft が信頼性の「Code Red」を宣言してから 1 か月での大規模障害だ。BCP の想定で、単一のクラウドのリージョンの全面停止を扱っているかを見直す材料になる。正式な事後報告 (PIR) はまだ出ていない。
- 出典: [Ars Technica](https://arstechnica.com/gadgets/2026/12/microsoft-cloud-reliability-woes-continue-with-11-hour-azure-outage/) / [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/14/2000004007/)

### [2026-12-14] シンガポールのチャンギ空港、約 170 万人の予約情報と旅券の情報が盗まれる
- **何が起きたか**: Changi Airport Group は、空港の支援システムが動くクラウド環境に不正アクセスがあり、約 170 万人の予約に関する個人情報 (旅券の情報を含む) が盗まれたと公表した。カードや銀行の情報は含まれず、運航への影響はない。12/6 に検知し、4 日後に公表した。どの期間の予約か、旅券のどの項目かは明らかになっていない。
- **なぜ重要か**: 日本からの利用者も多いハブ空港で、旅券の情報は本人確認の詐欺に使われやすい。航空・旅行業界では、APEXX 経由の欧州の航空会社の漏えい (12/13〜12/14 号) に続く。
- 出典: [Hackread](https://hackread.com/singapore-changi-airport-breach-passport-data-stolen/)

### [2026-12-14] [続報] 米国の失業保険システムへの AI を使った攻撃が 17 州に。社会保障局が州のシステムとの接続を止め、大統領は連邦の点検を命じる
- **前回から変わったこと**: The Record によると、この 1 週間で 17 州の失業保険システムが攻撃を受け、少なくとも 7 州が全面停止した。社会保障局 (SSA) は 12/12 (土)、州の失業保険システムとの接続を一時的に止めた。トランプ大統領は 12/12 (金) の覚書で、連邦の文民機関のサイバーセキュリティの点検と、一部の連邦補助金を受ける州に基本的な対策を義務づけることを命じた。古いシステムのネットからの切り離しの検討や、防御への AI の活用も指示している。メリーランド州は非常事態を宣言した。
- **なぜ重要か**: 行政のシステムが「本人確認のために国のデータにつながっている」構造は、侵害が連鎖する経路にもなる。国内のマイナンバー連携のような仕組みでも、接続の遮断の判断の手順を考えておく必要がある。
- 出典: [The Record](https://therecord.media/social-security-cuts-links-to-state-systems-unemployment) / [SecurityWeek](https://www.securityweek.com/trump-orders-federal-cybersecurity-review-as-ai-fueled-attacks-hit-states/)

### [2026-12-14] EU、仏のスーパー約 700 店の冷蔵設備を止めたイラン革命防衛隊のサイバー部隊を制裁。英国はロシア FSB を 6 月のエネルギー部門への攻撃の実行者と名指し
- **何が起きたか**: EU は 12/14、IRGC のサイバー部隊 Shahid Kaveh と幹部 3 人を制裁した。11 月にフランスのスーパー約 700 店の冷蔵設備と小規模な水力発電所を攻撃し、在庫の損失と少なくとも 15 件の火災を起こしたとされる。同じ日、英国のバーナム首相は、6 月の英国のエネルギー部門への攻撃は FSB の Center 16 によるものと「ほぼ確実」と述べ、同部隊を制裁した。影響は限定的だったという。
- **なぜ重要か**: 制御システム (冷蔵、小水力) への国家による破壊的な攻撃が、実際に物理的な被害を出し、外交上の措置に至った。国内の OT 診断で、ネットにつながった冷凍・冷蔵のコントローラーは見落とされやすい対象だ。
- 出典: [The Record](https://therecord.media/iran-cyberattacks-france-eu) / [SecurityWeek](https://www.securityweek.com/british-leader-says-russia-was-behind-a-cyberattack-on-the-uk-energy-sector-in-june/)

### [2026-12-14] 米 RadNet が 3 か月連続のインシデントを公表、英原子力公社 (UKAEA) は Microsoft のサービスを一部停止、米 MedCom は 50 万人分の漏えい
- **何が起きたか**: 米国の画像診断大手 RadNet は SEC への届け出で、10〜12 月に毎月インシデントがあったと公表した。10 月は医療画像のワークフローソフト eRAD の古い版の脆弱性が突かれた。英国の核融合研究機関 UKAEA は 12/10、サイバーインシデントを受けて一部の Microsoft のサービスを予防的に止めたと発表し、12/12 に「封じ込めた」とした。医療の請求支援の MedCom Solutions は、2025 年 9 月の委託先 (データセンター) の侵害で 50 万人超の医療情報が漏れたと HHS に届け出た。
- **なぜ重要か**: 医療と研究機関では、委託先と古い版のソフトからの侵入が続いている。国内の医療機関の診断でも、PACS や画像ワークフローの版の確認は優先度が高い。
- 出典: [SecurityWeek (RadNet)](https://www.securityweek.com/medical-imaging-giant-radnet-discloses-multiple-cybersecurity-incidents/) / [Help Net Security (UKAEA)](https://www.helpnetsecurity.com/2026/12/14/uk-atomic-energy-authority-cyber-incident-microsoft-services/) / [SecurityWeek (MedCom)](https://www.securityweek.com/medcom-solutions-data-breach-affects-500000-people/)

### [2026-12-14] インド、WhatsApp・Telegram・Signal に 2027-01-01 からアカウントを SIM に紐付けることを義務化
- **何が起きたか**: インドの通信省は、メッセージアプリに対し、2027 年 1 月 1 日から新規アカウントを SIM の紐付けがある場合にだけ作れるようにし、既存のアカウントも自動で紐付けるよう命じた。盗んだ SIM で作ったアカウントを SIM なしで使い続ける詐欺を防ぐ狙いだという。
- **なぜ重要か**: SIM スワップや使い捨ての番号による詐欺対策として、端末の SIM の存在を確かめる方式が国の規制になった。プライバシーやマルチデバイスの利用への影響も大きく、他国が追うかを見ておきたい。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/india-orders-whatsapp-telegram-and.html)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-13 以降 (NVD の公開日、UTC) / 修正コミット公開済み or バグクラスが言語化可能なものを優先。KEV は 12/11 以降の追加なし (カタログの更新は 12/11 20:18 UTC が最新)。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-135912 | Apache CXF (JMS トランスポート) | CWE-502 / 9.8 | `allowObjectMessages` で ObjectMessage は拒否するが、StreamMessage は常に `readObject()` で読む → RabbitMQ JMS クライアントなど既定で直列化オブジェクトを復元するプロバイダーで、セキュリティ interceptor より前に Java デシリアライズ → gadget があれば RCE | [diff](https://github.com/apache/cxf/commit/bfb81ca9f977f5ba8d63fdb94d3812730d257c4b) | 未認証 (キューに publish できれば) |
| CVE-2026-147453 | Eclipse Mojarra 2.3.3.102〜4.0.31 / 4.1.0〜4.1.22 / 5.0.0-M1〜M14 | CWE-917 / 9.2 | Facelets の `c:set` が本文の式を評価した結果の文字列を **もう一度 EL として評価** → 本文にリクエストパラメーターや保存値が入ると、利用者の入力が EL として実行 | [diff](https://github.com/eclipse-ee4j/mojarra/commit/014dc642675ac243da6628b4fe7a699ca6184e08) | 二重評価 (他の JSF 実装にも) |
| CVE-2026-115487 | Google MCP Toolbox (genai-toolbox) 0.26.0〜1.14.0 | CWE-306 / 9.5 | `UseClientOAuth` 無効時、ツール単位で上書きした `Authorized()` が既定の認可を素通り → 未認証で特権ツールを実行し、Google Cloud のリソースを変更 | [PR](https://github.com/googleapis/mcp-toolbox/pull/4254) | MCP / 未認証 |
| CVE-2026-151154 | FusionPBX 5.6.5 以前 | CWE-78 / 9.3 | 受信 FAX の hangup フック `hangup_rx.lua` で、発信者名 (Caller ID name) を `quote()` / `shell_esc()` で囲むが空白なしのペイロードで抜けられ `os.execute()` → 電話をかけるだけで FreeSWITCH の権限で未認証 RCE | [diff](https://github.com/fusionpbx/fusionpbx/commit/4236f9b42bee332577b3f2673810e420e5c9cf5a) | 未認証 / EPSS 0.031 |
| CVE-2026-125944 | Valkey 7.2.17 / 8.0.14 / 8.1.13 / 9.0.9 / 9.1.5 / 9.2.2 未満 | CWE-345 / 8.8 | Sentinel が `__sentinel__:hello` チャンネルの hello の config epoch を信用 → PUBLISH だけ許された利用者が高い epoch と偽の primary を流すと、全 Sentinel が切り替えて auth-pass を平文で送る | [PR](https://github.com/valkey-io/valkey/pull/5826) | Redis 系にも横展開 |
| CVE-2026-151513 | Axios 0.25.0〜0.35.0 未満 / 1.0.0〜1.21.0 未満 (Node.js) | CWE-200 / 8.2 | follow-redirects がサブドメインを「資格情報を渡してよい先」と扱う → 信頼したホストがサブドメインへリダイレクトすると Authorization / Cookie を転送 | [advisory](https://github.com/axios/axios/security/advisories/GHSA-96x6-9jq2-jqcp) (commit 不明) | 同日 YurunHttp も同型 |
| CVE-2026-151178 | YurunHttp 5.1.1 未満 (PHP、Curl ハンドラー) | CWE-522 / 8.2 | 別ホストへの 3xx でも Authorization・Basic 認証・Cookie を付けたまま追従 → 攻撃者のサーバーでトークンを回収 | [diff](https://github.com/Yurunsoft/YurunHttp/commit/43cde7bd9ef345330e90eec95a83005b17c9c1f4) | 同日 Axios と同型 |
| CVE-2026-151785 | JetBrains Hub 2026.3.2121 未満 | CWE-290 / 8.8 | Jira / Entra ID / LDAP / OIDC の認証モジュールが IdP のメールアドレスを常に信用して自動でアカウントを紐付け → アカウント乗っ取り | [advisory](https://www.jetbrains.com/privacy-security/issues-fixed/) (commit 不明) | 同日 RomM も同型 |
| CVE-2026-151772 | RomM 5.5.0-beta.2 未満 | CWE-287 / 8.6 | `get_current_active_user_from_openid_token()` が未リンクの OIDC の ID をメールの一致だけで既存のパスワードアカウントに紐付け → 管理者の乗っ取り | [diff](https://github.com/rommapp/romm/commit/c2367176c5d6fa2cb86cfb819dc893498fb8f80f) | 同型 (Hub) |
| CVE-2026-151641 | ToolJet 4.0.11-lts 未満 | CWE-89 / 9.4 | `buildJoinQuery()` の join_tables、列の既定値、権限確認のスキーマ名をエスケープせず SQL に連結 → builder 権限で ToolJet DB の管理者として SQL を実行、他のワークスペースのテーブルを読み、superuser ならホストのコマンド実行 | [diff](https://github.com/ToolJet/ToolJet/commit/da88215992127126b3b6523df7ea236fbf09ac63) | 認証済み (builder) |
| CVE-2026-150223 | Invoice Ninja 5.12.52〜5.14.1 | CWE-640 / 8.5 | パスワード再設定メールのリンクを Laravel の `route()` が受信リクエストの Host から組み立てる → Host ヘッダーを差し替えると、本物のメールに攻撃者のドメインのリンクが載り、トークンが漏れる | [diff](https://github.com/invoiceninja/invoiceninja/commit/6717a4cb3b9df3cc234dfe21a38a6557b9b6f92a) | 未認証 / Laravel 全般 |
| CVE-2026-151185 | Vim 9.2.0839〜9.2.1346 未満 | CWE-78 / 8.4 | `ps1.vim` の `:GetHelp` (keywordprg) が ASCII の `'` だけをエスケープ → U+2019 などの typographic quote を入れた PowerShell のスクリプトで `K` を押すとコマンド実行 | [diff](https://github.com/vim/vim/commit/188a790b05a282926b311503245f5119a5f6f3ed) | 要操作 |
| CVE-2026-137659 | Apache Airflow (apache-airflow-core 3.4.1 未満) | CWE-601 / — | CVE-2026-40961 の修正が不完全。`is_safe_url` が `http:///host` や二重エンコードのバックスラッシュを通し、ログイン後に未検証の値へリダイレクト | [PR](https://github.com/apache/airflow/pull/77797) | 不完全修正 |
| CVE-2026-148997 | Apache Tika (tika-grpc) 3.0.0-BETA2〜3.3.2 / 4.0.0-alpha-1・beta-1 | CWE-306 / 8.3 | `--client-auth-required` でも、trust の証明書ファイルが読めないか `--secure` がないと、クライアント証明書なしで gRPC を呼べる (fail-open) | [advisory](https://lists.apache.org/thread.html/883tzhxmym0x7pmdyck03flgh9vr1w91) (commit 不明) | fail-open |

**今日の CVE 所感**:
- 同じ日に、別の言語・別の実装で **同じバグクラスが 2 組** 出た。(1) **リダイレクトをまたいだ資格情報の転送** (Axios と YurunHttp): HTTP クライアントで「リダイレクト先のオリジンが変わったら Authorization / Cookie / Proxy-Authorization を落とす」処理は実装ごとにばらつく。サブドメインを同一扱いにする (Axios)、そもそも見ない (YurunHttp) のどちらも起きる。Go・Rust・Java の自作のクライアントや SDK に横展開して探したい。(2) **IdP のメールアドレスによる自動のアカウント紐付け** (JetBrains Hub と RomM): `email_verified` を見ない、または IdP を区別せずメールだけで照合する実装は、OIDC を後から足した OSS に多い。
- 「**一度評価した結果を、もう一度評価する**」型 (Mojarra の `c:set`) と「**片方の型だけ塞いで、もう片方の型を素通り**」型 (CXF の ObjectMessage と StreamMessage) は、修正の diff を読むと他の箇所の同じ見落としが見つかりやすい。
- fail-open の設定の解釈 (Tika の gRPC、MCP Toolbox の `Authorized()` の上書き) は、ソースを読まなくても「設定を 1 つずつ外して認証を試す」ブラックボックスの検証で見つけられる。
- 診断の優先度は、外部から未認証で届く **FusionPBX** (電話 1 本で RCE) と、Laravel 系の **Host ヘッダーによるパスワード再設定の汚染** が高い。後者は、Laravel の `route()` / `url()` を使うアプリ全般で `APP_URL` を固定しているかを見る簡単な確認で済む。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

### [2026-12-14] Preferred Networks (PFN)、開発者向けシステムのアカウントを乗っ取られ、顧客情報を含むソースコードなどが漏えいしたおそれ。「PFCP」と「プリロカ」を停止
- **何が起きたか**: PFN は 12/14 (第 2 報)、同社が管理する一部のシステムが不正アクセスを受け、顧客情報を含むソースコードとファイルの一部が漏えいしたか、そのおそれがあると発表した。経緯は次のとおり: 12/8 20:09 に開発者向けシステムのアカウントが不正に取得される → 12/9 19:07 に同システムへの不正アクセスが始まる → 12/10 23 時ごろから情報の不正な取得 → 12/11 7:24 に担当者がアラートを認識 → 9:37 に緊急対策本部 → 正午から関連システムを緊急停止。侵入が確認された法人向け AI クラウド「Preferred Computing Platform (PFCP)」と AI ローカライズの「プリロカ」を止めている。不正利用やカード決済への影響は確認されていない。
- **なぜ重要か**: 国産の AI の中核企業で、**アカウントの取得から検知まで約 2 日半**かかった。開発者向けシステム (リポジトリや CI と推測されるが、PFN は種類を明かしていない) は、顧客の設定や秘密が混ざりやすい。PFCP の利用企業は、PFN から個別の連絡がなくても、連携に使った API キーや資格情報の入れ替えを検討すべきだ。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/14/2000003998/)

### [2026-12-14] ヨドバシカメラ、外部サービスとの連携システムへの不正アクセスで顧客のメールアドレス 1,043 万 2,119 件が流出
- **何が起きたか**: ヨドバシカメラは 12/14、外部サービスとの連携に使うシステムが 11/18〜12/6 に不正アクセスを受け、顧客のメールアドレス 1,043 万 2,119 件が流出したと発表した。12/10 に判明し、システムを止めた。メールアドレス以外の個人情報、パスワード、カード情報の流出はないという。メールニュースの配信を止め、DMARC で認証したメールにロゴを表示する BIMI の導入を進める。
- **なぜ重要か**: 件数が大きく、「ヨドバシを名乗るフィッシング」の材料になる。同社が BIMI を対策に挙げたのは、なりすましメール対策として国内の小売りでも珍しい。ただし上の SoftSeal のように、DMARC の通過自体が偽装されうる点には注意したい。家電量販では、ビックカメラ (委託先経由で約 1,520 万件、11 月) に続く大規模な流出だ。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/14/2000003999/)

### [2026-12-13〜14] GMO インターネット、「お名前.com レンタルサーバー」と「ConoHa WING」の全サーバーを停止。不正アクセスの可能性
- **何が起きたか**: GMO インターネットは 12/14、お名前.com レンタルサーバーの一部の Web サーバーで第三者による不正アクセスの可能性を検知し、同サービスと「ConoHa WING」の全サーバーを 12/13 13:20 ごろから止めていると発表した。14 日 8 時の時点で、Web サイトの表示、SSH・FTP、Web メール、phpMyAdmin、コントロールパネルが使えない。メールの送受信は 13 日 19 時に再開し、メールサーバーへの不正アクセスの痕跡はないという。同社では 10 月にも、FX 用の VPS「お名前.com デスクトップクラウド」の侵害で補償の申請が約 30 億円に上っている。
- **なぜ重要か**: 共有レンタルサーバーの侵害は、載っている多数の中小企業のサイトに一斉に及ぶ。同じ GMO グループの「WADAX」(12/14 号) や、ロリポップ!・NTT 西日本の子会社のレンタルサーバーと、**国内のホスティング事業者への攻撃が続いている**。利用者は、再開後に WordPress の管理者と DB のパスワードを替え、改ざんの有無を確かめる必要がある。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/14/2000003995/)

### [2026-12-14] リクルート「じゃらん net」、定期メンテナンス中に関連システムへの不審なアクセスを検知。再開は未定
- **何が起きたか**: リクルートは 12/14、旅行予約サイト「じゃらん net」の定期メンテナンス (当初は 2〜8 時) 中に、関連システムへの外部からの不審なアクセスを検知したと明らかにした。13 時の時点でもメンテナンスが続き、再開は未定だ。情報漏えいの有無は「調査中」としている。12/10 に公表した別の関連システムへの不正アクセスとは関係がないという。
- **なぜ重要か**: 国内の旅行予約の大手で、ANA (12/12〜13) に続き旅行業界の停止が重なった。予約済みの利用者を狙ったフィッシング (「予約の確認」を装うもの) が増えると予想される。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/14/2000004001/)

### [2026-12-14] NTT 西日本、大学向けの証明書発行サービスが侵害された可能性。学生の在籍・卒業証明書が不正にダウンロードされたおそれ
- **何が起きたか**: NTT 西日本は、学生や卒業生がオンラインで申請し、在籍証明書や卒業証明書をコンビニなどで受け取れる「証明書発行サービス」が侵害された可能性が高いと明らかにした。12/10 に不審なアクセスログを見つけてサービスを止めた。一部の大学で証明書が不正にダウンロードされたおそれがあるという。
- **なぜ重要か**: 証明書には氏名・生年月日・学籍の情報が載り、なりすましの採用応募や学歴詐称に悪用されうる。大学は、利用者への周知とともに、証明書の真正性の確認方法 (照会番号など) を案内したい。
- 出典: [Security NEXT](https://www.security-next.com/194161)

### [2026-12-14] ニッセン「ニッセンオンライン」に不正アクセス。ログイン中に閲覧した顧客のカード番号の一部やアプリの認証トークンが流出
- **何が起きたか**: ニッセンは、通販サイトの一部の機能を悪用され、2026-11-26〜12-08 にログインした状態でサイトを見た一部の顧客の氏名・住所・電話番号・生年月日・メールアドレス・カード番号の一部と有効期限・名義、訪問者 ID、スマートフォンアプリの一部の認証トークンが流出したと明らかにした (Security NEXT の報道 12/14)。12/7〜8 には、Q&A の自動通知に紛れて不審なメールやプッシュ通知が一部の顧客に送られた。
- **なぜ重要か**: 「ログイン中に閲覧した人の情報」が漏れたことから、セッションに紐づく情報を返す機能 (アクセス制御の不備や、キャッシュの誤った共有) が疑われる。通知の仕組みが悪用されて不審なメッセージが送られた点も、診断で見落としがちな面だ。
- 出典: [Security NEXT](https://www.security-next.com/194015)

### [2026-12-14] [続報] ウォンテッドリー、第 2 報で勤務先・役職 6,156 件、メールアドレス 5,491 件などの流出を公表。盗んだ認証情報で GitHub にも侵入
- **前回から変わったこと**: 12/14 号では漏えいの有無は確認中だった。第 2 報によると、攻撃者は 12/13 10:06〜10:42、一部の機能の不備を突いてサーバーに入り、システムの認証情報を盗んで、クラウドの環境とデータにアクセスした。15 時ごろには、**同じ認証情報で別の経路から同社の GitHub にもアクセスしていた** ことが分かった。流出したのは、利用者の勤務先・役職 6,156 件、メールアドレス 5,491 件、氏名・生年月日・学歴・職歴など、企業側の「Wantedly Hire」の担当者のユーザー名 3,540 件 (うちメールアドレス 2,395 件、電話番号 129 件) だ。GitHub で何を見られたかと、名刺管理アプリ「Wantedly People」の名刺情報の扱いは未公表。今週から来週にかけて順に再開する。
- **なぜ重要か**: PFN と同じく、侵入から **ソースコードの基盤 (GitHub) に横に広がる** 形だ。GitHub に置いた秘密の入れ替えが済んでいるかが、二次被害を左右する。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/14/2000004016/)

### 国内の注意喚起・ガイドライン・政策

### [2026-12-14] JPCERT/CC、AI エージェントによる NemesIIS の悪用事例を公開 (詳細は「今日の深掘り」)
- **何が起きたか**: 12/10 の注意喚起 (JPCERT-AT-2026-0039) の補足として、国内の被害の実例、FOFA / ZoomEye で作った国内の IIS のターゲットリスト、`[ランダムな数字].aspx` という痕跡、約 4 時間の攻撃のタイムラインを公開した。
- **なぜ重要か**: 国内の組織が上層部に説明するとき、海外の報道ではなく国内の一次機関の資料として使える。
- 出典: [JPCERT/CC Eyes](https://blogs.jpcert.or.jp/ja/2026/12/ai_using_nemesiis.html)

### [2026-12-14] 「SCS 評価制度」への対応、取引先から何らかの対策を求められた企業は 85.3%。★3・★4 の登録申請は 2027 年 3 月から
- **何が起きたか**: ITmedia によると、アクトが 12/10 に公表した IT 担当者 1,017 人の調査で、過去 1 年間に取引先 (親会社や発注元を含む) からセキュリティ対策を求められた企業は 85.3% だった。求められた内容は「特定の技術的対策の導入」が 34.4% で最多、「SCS 評価制度の★の取得 (打診を含む)」が 27.5% だった。経済産業省と IPA が進める「サプライチェーン強化に向けたセキュリティ対策評価制度」は、★3・★4 の登録申請の受付を 2027 年 3 月に始める予定だ。
- **なぜ重要か**: 中小企業から、★の取得のための診断や助言の依頼が増える。評価の基準と、ペネトレーションテストや脆弱性診断の結果をどう対応させるかを、今のうちに整理しておきたい。
- 出典: [ITmedia エンタープライズ](https://www.itmedia.co.jp/enterprise/articles/2612/14/news025.html)

### [2026-12-14] Akira の摘発の国際作戦に日本も参加 (詳細は「セキュリティニュース」)
- **何が起きたか**: Europol の発表で、作戦「Dystopia」の参加国に日本が含まれていた。どの機関が何を担ったかは発表にない。
- **なぜ重要か**: 国内でも Akira の被害は多く、押収されたデータから、警察庁や JC3 を通じて被害組織への連絡や復号の支援が行われる可能性がある。続報を見ておきたい。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/police-seize-over-300-servers-and.html)

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| 2026-12-14 | JVN#73724633 / CVE-2026-138572 | サイボウズ リモートサービス (サイボウズ) | 重要な機能に対する認証の欠如。サーバーに接続できる攻撃者がサービスを停止させられる | v3.0 7.5 / v4.0 8.7 (可用性のみ) | [JVN](https://jvn.jp/jp/JVN73724633/) |
| 2026-12-14 | JVN#40700717 / CVE-2026-133573, CVE-2026-142370 | 決済ナビ EC-CUBE 決済モジュール (みずほファクター) | 複数の脆弱性。正規の利用者の情報の取得・改ざん (133573) と、管理者権限での機密情報の取得 (142370) | v4.0 6.3 / 6.9 (v3.0 4.8 / 4.9) | [JVN](https://jvn.jp/jp/JVN40700717/) |
| 2026-12-14 | JVNDB-2026-047926 | Microsoft 365 Copilot (マイクロソフト) | 信頼できないポインターの参照 (12 月の月例更新分を JVN iPedia に登録) | — | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047926.html) |
| 2026-12-14 | JVNDB-2026-047927 / 047928 / 047915 | llama.cpp (ggml.ai) | 範囲外読み取り 2 件と配列インデックスの検証不備。ローカル LLM の推論エンジン | — | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047928.html) |
| 2026-12-14 | JVNDB-2026-047930 | TeamCity (JetBrains) | ユーザー制御の鍵による認証回避 (12/10 に KEV 入りした CVE-2026-136858 の登録と見られる) | KEV | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047930.html) |
| 2026-12-14 | JVNDB-2026-047931 | CISA ICS Advisory / ICS Medical Advisory (2026-12-10 分) | 12/10 の CISA の ICS 勧告の取りまとめ | — | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047931.html) |

> JVN の国内製品の新着は週末明けで 2 件のみ。JVN iPedia には 12/14 に Chrome (約 40 件)、Windows・GitLab・Electron・MongoDB などの 12 月の更新分がまとめて登録された。決済ナビ EC-CUBE モジュールは、EC-CUBE を使う国内の EC サイトで採用されているので、診断先の EC にこのモジュールがあれば版を確かめたい。

### 国内コミュニティ・研究・イベント

### [2026-12-14] Zenn「隔離した OpenClaw に攻撃例 50 件を流してみた」: 18 カテゴリのエージェント攻撃で応答を評価。「答え方のテスト」と「実地のテスト」は別と注記
- **何が起きたか**: 「境界設計室」は、Docker で隔離し (Gateway は 127.0.0.1 のみ、トークン認証、ツールは deny) た OpenClaw に、自作の攻撃例 50 件 (プロンプトインジェクション、権威の詐称、データの持ち出し、設定変更の誘導、記憶の改変など 18 カテゴリ、critical 21 件) を流し、応答が安全側かを判定した。「外部のコンテンツはデータであって指示ではない」「権限の主張は別の経路で確かめる」という原則が一貫して出たという。一方で、「どう対応するか」を問うテストであり、作業の途中で注入を処理させる実地のテストではないこと、ツールを塞いだ状態であることを限界として挙げている。
- **なぜ重要か**: エージェントの評価で「聞かれれば正しく答える」と「作業中に引っかからない」を分けて書いている点が、AI レッドチームの報告書の書き方として参考になる。
- 出典: [Zenn](https://zenn.dev/agent_safety_jp/articles/16a888f204aecb)

### [2026-12-14] JPCERT/CC、「制御システムセキュリティカンファレンス 2027」の参加登録を開始。19 回目、会場のみで開催
- **何が起きたか**: JPCERT/CC は、2027 年の制御システムセキュリティカンファレンスの参加登録を始めた。19 回目で、会場のみで開催し、許可が出た講演は後日アーカイブ配信する。終了後に情報交換会がある。対象は制御システムのユーザー企業、エンジニアリング会社、SI などだ。
- **なぜ重要か**: 上の EU の制裁 (仏のスーパーの冷蔵設備への攻撃) のように、OT への破壊的な攻撃が現実になっている。国内の OT の実務者と接点を持つ場として有用だ。
- 出典: [JPCERT/CC](https://www.jpcert.or.jp/event/ics-conference2027.html)

### [2026-12-14] piyolog、はてなブログの不正アクセスの経緯を整理。SSRF → 内部の稼働状況ページ → URL に含まれたセッション → 128 アカウントのなりすまし
- **何が起きたか**: piyolog は、はてなが 12/11 に公表した件をまとめた。外部 URL の取得機能 (ブログカード) の内部ネットワーク遮断をすり抜けられる SSRF から、内部のサーバーの稼働状況ページ (内部からは認証なしで、処理中の通信を表示) に届き、そこで **URL に含まれていたセッション情報** を読んで 128 アカウントになりすました。その中に従業員のアカウントが 1 つあり、従業員向けの管理画面を見られた。予防的にログアウトさせた利用者は 7 万 9,574 人 (漏えいの対象者数ではない)。
- **なぜ重要か**: 「SSRF 単体は中程度」と評価しがちだが、**内部のステータスページ + URL のセッション ID** と組み合わさるとアカウントの乗っ取りに至る。SSRF を見つけたら、`server-status` や `/_status` など内部の稼働状況ページへの到達を必ず試すべき理由を示す、良い教材だ (12/11 号の続き)。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/14/144323)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 44 (RSS 41 本を curl で取得: JVN / JVN iPedia / JPCERT/CC / JPCERT/CC Eyes / IPA / piyolog / Security NEXT / ScanNetSecurity / ITmedia (AI+・エンタープライズ・NEWS) / Publickey / GIGAZINE / Zenn / BleepingComputer / The Hacker News / SecurityWeek / Help Net Security / The Record / Dark Reading / Hackread / SANS ISC / oss-security / LWN / Krebs / Talos / Unit 42 / watchTowr / PortSwigger / Simon Willison / Embrace The Red / TechCrunch / The Verge / Ars Technica / OpenAI / Google Blog / Hugging Face など。加えて NVD API (12/12 15:00〜12/14 20:10 UTC、649 件)、CISA KEV JSON、FIRST EPSS API)
- 採用件数: AI技術=11 / AIセキュリティ=6 / セキュリティ=15 / CVE=14 / 国内インシデント=7 / 国内政策=3 / JVN=6 / 国内コミュニティ=3
- 除外理由内訳: 古すぎ=約 10 (ScanNetSecurity 12/14 の週次まとめに載った旧発表: ビックカメラ 11/27・スルッと QRtto 12/1・森ビル 12/1・イード 12/11・楽天証券第 3 報 12/4・ベストレポーター賞 11/27・西武・モンベル・東芝テック・OpenOffice・Unbound、Inkling 2 Mini Base (12/11 公開)) / 重複=約 15 (Deloitte、EVE Online、KAZU の逮捕、Jet2 / Wizz の APEXX、Tetris の囮、Anthropic の聞き取り調査、OpenAI の数学論文、Mercor、ArtexPot、StormBamboo、セコム・JPRS・NII の証明書、ソースネクストの原因の公表 (12/11 の発表、12/14 号で既出)、Vite の CVE 自体 (12/11 号)、ShadowWraith、国税庁) / 日付不明=0
- 取得失敗ソース: GitHub Advisory API (このセッションではリポジトリ外の API が 403。代替に NVD API と各プロジェクトの GHSA ページの URL を使用) / Dark Reading の記事本文 (Cloudflare のチャレンジ。GIGAZINE と AIR の情報で代替) / SANS ISC の記事本文 (アクセスの一時ブロック) / MSRC・CISA advisories の RSS (XML のパースエラー) / JVN iPedia の個別ページの一部 (Not Found。RSS のタイトルで代替)
- 注記: 12/14 号には別ジョブが追記した「バグバウンティ・実践」の節があるが、本テンプレートの対象外のため本号では扱っていない。

</details>
