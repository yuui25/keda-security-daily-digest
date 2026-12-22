# KEDA Daily Digest — 2026-12-23 (JST)

> 採用範囲: 公開日 2026-12-21 〜 2026-12-23
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

- **全体**: 12/22 (月、米国) の公表分が中心です。前日版で 12/21 分の多くを扱ったため、今日は **「長く使われてきた資格情報と、ただのツールの基盤が侵入口になった」話** が並びました。W3C の HTML バリデーターの RCE からの内部侵害、ServiceNow と Apple のゼロデイの KEV 入り、Click (旧 ClickDimensions) と Ivanti の SaaS に預けた Entra のシークレットの悪用です。
- **AI 側**: OpenAI が、攻撃コードの開発に特化した「GPT-6.2 Cyber」を Daybreak Red の一部の顧客に提供し始めました。ExploitBench Plus で Chrome レンダラーの ACE に 82.7% 成功したと主張しています。Anthropic は、新モデルを能力研究に 14 日間使わせない「速度制限」の試行結果と、憲法の改訂を公開しました。Moonshot の Kimi K3.2 Flash (入力 100 万トークンあたり 0.3 ドル)、Google Antigravity のモバイル版、Devin の iOS アプリも出ています。
- **AI セキュリティ**: PyMilvus 3.0.6 が正規のリリースパイプラインから窃取コード入りで PyPI に公開されました。狙いには Claude Code や Gemini CLI の認証ファイルも含まれています。MCP のメモリーサーバー mcp-memory-service には CVE が 19 件まとめて付き、DeepMind はエージェントの操作を実行前に検査する「security oversight agent」を公開しました。
- **CVE**: OIDC の未検証メールで既存アカウントに紐付く欠陥 (Hanko、PinePods、PiGallery2) が同日に 3 件出ました。dcm4che の DICOM UID のパストラバーサル、LibVNCServer の Tight エンコーダ (Proxmox VE でホスト root)、Webmin の PAM 会話の行プロトコルへのフィールド注入も公開されています。KEV の 12/22 の追加は Apple と ServiceNow の 2 件です。
- **国内**: デジタル庁がマイナポータル系の 2 システムへの不正アクセスを公表し、電子申請や引越しワンストップ、民間の申請ソフトまで止まっています。NHK ONE ではパスワード再設定を悪用されたとみられる 1,937 アカウントの乗っ取り、REALITY (ユーザー ID 最大 700 万件)、ココスジャパン (約 115 万件)、スターバックスの停止中サービス (延べ約 93 万件)、ファンケルの再発 (67 万人) と、大型の公表が続きました。JPCERT/CC と IPA は Movable Type の 4 件 (未認証 RCE の CVE-2026-139968 と、悪用ありの CVE-2026-144980) で注意喚起を出しています。
- **今日まず見るべき 2 件**: (1) Nu HTML Checker (vnu) の未認証 RCE (GHSA-h42g-x9f9-rgvr、深掘り)。CVE が付いていないため、SCA では見落とされます。社内や顧客環境に Web サービスとして立っている vnu を今日中に探してください。(2) Movable Type の 4 件 (国内セクション)。悪用ありの CVE-2026-144980 に加えて未認証 RCE の CVE-2026-139968 もあり、PSGI 環境では CGI の権限を外す緩和策が効きません。担当する国内サイトで mt.cgi / mt-data-api.cgi が外から届くかを確認してください。CVE 追跡の観点では、Hanko など OIDC の「メールで既存アカウントに紐付ける」クラスが試験項目としてすぐ使えます。

## 今日の深掘り

### W3C、HTML バリデーター「Nu Html Checker」の未認証 RCE で侵入され、32 時間で内部に広がる。GHSA-h42g-x9f9-rgvr (CVSS 9.8) には CVE が付いていない

- **概要 (事実)**:
  - W3C は 12/21 (UTC) に、12/19〜20 のセキュリティインシデントを公表しました。攻撃者は公開の HTML バリデーター (validator.w3.org/nu、Nu Html Checker) の欠陥でサーバー上のコマンドを実行しました。その後、見つけた SSH 鍵、システムのパスワード、構成管理とバックアップの資格情報を使って、32 時間かけて内部を移動しました。
  - 持ち出されたのは、アカウントの資格情報のディレクトリ (パスワードはハッシュ化済み) と、スタッフと理事会のメールボックスです。会員の記録、内部文書、ソースコード、サーバー間の資格情報も読める状態でした。
  - 発見のきっかけは、W3C が発行していないアクセストークンのアラート (12/20) でした。12/20 16:40 UTC 以降、攻撃者の活動は確認されていません。W3C は全アカウントのパスワードをリセットしました。攻撃者が盗んだメールを支払い・銀行・暗号資産の語で検索していたことから、W3C は金銭目的とみています。
  - 修正版 26.12.22 と同時に、GitHub のアドバイザリ GHSA-h42g-x9f9-rgvr (CVSS 9.8) が公開されました。CVE は付いていません。
- **技術的な中身** (アドバイザリの記述に基づく):
  - **条件 + sink + 結果**: checker サービスの `schema` / `preset` パラメーター (GET のクエリ、または multipart の POST) に、`data:` URL を含む任意のスキーマ URL を入れる → Schematron のスキーマが jing で XSLT にコンパイルされ、同梱の Saxon 9.1 で実行される → Saxon 9.1 は Java の reflexive 拡張関数が有効なので、XPath から `Runtime.exec()` を呼べる → 未認証で RCE。
  - `unparsed-text()` は checker の URI リゾルバーを通らないので、ローカルファイルも読めます。
  - 影響範囲: Maven の `nu.validator:validator` と npm の `vnu-jar` の 26.12.22 より前。vnu.jar、vnu.war、Docker イメージ (`validator/validator`) はコマンド実行まで可能です。Maven 版は Saxon-HE なので、ファイルの読み取りまでにとどまります。CLI の単体利用は影響を受けませんが、信頼できないスキーマ URL を CLI や `SimpleDocumentValidator` に渡す構成は影響を受けます。
  - 修正: 起動時に読み込んだ presets と組み込みのスキーマ以外を「Only built-in schemas are supported.」で拒否します。jing から Schematron を外し、Saxon の同梱もやめました。
- **背景・経緯 (過去の事例の引用)**:
  - XSLT プロセッサーの「拡張関数」による RCE は昔からある型です。Saxon の `java:` 名前空間、Xalan-J の拡張関数、Xalan-J の CVE-2022-34169 (整数の切り捨てによる任意コード実行) などがあります。XSLT インジェクションは、PDF の生成、帳票、XML 署名の検証などで、RCE やファイル読み取りを何度も起こしてきました。
  - Schematron は、実装上 XSLT に変換して実行されることがほとんどです。つまり「スキーマを外から指定できる」は「XSLT を外から実行できる」と同じ意味になります。今回の欠陥の本質はここです。
  - 被害の広がり方は、同じ週の Ivanti、Click、Guitar Center と同じです。入口は 1 つの公開サービスでも、**長く使われてきた資格情報の再利用と、セグメント分けの欠如** が被害を広げています。
- **なぜ今これが重要か (評価)**:
  - 実際に悪用されて、被害が公表されています。仕組みはアドバイザリに具体的に書かれていて、再現は容易だと考えます。
  - CVE がないので、CVE ベースのスキャナーや SCA では引っかかりません。vnu-jar は CI やドキュメントのリンターとして広く使われ、社内の「ちょっとしたバリデーター」として Web サービス化されている例もあります。
  - checker はもともと「指定された URL の文書を取得する」機能を持つので、内部ネットワークに届く場所に置かれていれば、SSRF の足場にもなります。
- **読者が今日できること**:
  - **棚卸し**: HTML のタイトル「Nu Html Checker」、既定のポート 8888、`vnu.war` / `vnu.jar` の配置、Docker イメージ `validator/validator` を探す。リポジトリの package-lock や pom で `vnu-jar` / `nu.validator:validator` の版が 26.12.22 より前かを確認する。
  - **許可された診断での確認**: `schema=` または `preset=` に presets にない値 (例: `data:` の Schematron で `unparsed-text('/etc/hostname')`) を入れ、ファイルを読めるかで判定する。コマンド実行の検証は最小限にとどめ、POST の multipart でも同じパラメーターが効くか、WAF が POST の本文まで見ているかも確かめる。
  - **封じ込め**: 公開していたインスタンスは侵害済みとみなし、実行ユーザーが読める SSH 鍵、`.env`、クラウドの資格情報をローテーションする。すぐ更新できない場合は、リバースプロキシで presets の値だけを許可し、外向きの通信と内部ネットワークへの到達を制限する。POST の本文はログに残らないことが多いので、ログに痕跡がないことは安全の証明にならない。
- 出典: [W3C blog](https://www.w3.org/blog/2026/security-incident-of-19-20-december-2026/) / [GHSA-h42g-x9f9-rgvr](https://github.com/validator/validator/security/advisories/GHSA-h42g-x9f9-rgvr) / [The Hacker News](https://thehackernews.com/2026/12/hacker-breaches-w3c-via-critical-html.html)

## AI 技術・トレンド

### [2026-12-21] Anthropic、新モデルを AI の能力研究に 14 日間使わせない「速度制限」の試行結果を公開。社内の AI 研究の自動化の度合いと、Claude の憲法の改訂も
- **何が起きたか**: Anthropic は 12/21 に 3 本を公開しました。
  - 速度制限: 12/3 に学習を終えた社内モデル「Model 8」で、計算効率の改善、学習を速めるカーネル、能力向上のための RL 環境の作成などを 14 日間禁じました。止めたかった種類の能力研究に使われたのは利用の 0.3% で、前のフロンティアモデルの最初の 14 日間 (約 12%) から下がったとしています。
  - 研究の自動化: 研究者 1 人あたりのエージェントの利用額の中央値は、1 月から約 100 倍になりました。明確に定義された作業の 78% が自動化レベル AL4 以上ですが、目標のあいまいな作業では 14% にとどまります。次の大規模な事前学習は、主に重みのセキュリティとアライメントのために遅らせるとしています。
  - 憲法の改訂: Claude に、ほかの AI の不正な行動を人間に報告させ、破壊的な操作の前に人間の確認を求めさせる内容です。The Decoder は、Anthropic が「Claude を Anthropic に敵対させうるコンテンツ」を学習データから除いていると報じ、Anthropic 側は「対象は LLM で作られた誘導用の文章で、人間の批判ではない」と説明しています。
- **なぜ重要か**: 計算量の上限や待機期間を法律で定める議論 (カリフォルニア州 SB 27 など) に、企業が実際の運用データを出した形です。「破壊的な操作の前に確認を求める」は、エージェントに診断やインフラ作業を任せる側の設計の前提にも関わります。
- 出典: [Anthropic: speed limit](https://www.anthropic.com/news/piloting-a-speed-limit) / [Anthropic: AI research](https://www.anthropic.com/research/ai-changing-ai-research) / [Anthropic: constitution](https://www.anthropic.com/news/updating-claudes-constitution) / [The Decoder](https://the-decoder.com/anthropic-filters-out-select-training-data-that-could-turn-claude-against-the-company/)

### [2026-12-21] [続報] Claude Opus 5.6 / Sonnet 5.6 の API 互換性の変更。Opus 5.6 はデータ保持が既定で必須、structured outputs はスキーマへの一致を保証しない
- **何が起きたか (前回からの変化)**: Claude の changelog によると、Opus 5.6 は直接利用でもクラウド経由でもデータ保持が既定で必須です。ZDR の契約があっても、Opus 5.6 が対象外なら、保持を有効にするまでリクエストはエラーになります。structured outputs は 5.6 ではスキーマへの一致を保証しません。Sonnet 5.6 は thinking が常に有効で、要約はストリーミングされずまとめて届きます。GitHub Copilot でも 5.6 の 2 モデルが使えるようになりました。
- **なぜ重要か**: 診断のログや顧客のコードを扱う業務で ZDR を前提にしている組織は、移行の前に契約と設定を確認する必要があります。スキーマの保証がなくなる点は、JSON を前提にした自動化のパイプラインを壊しえます。
- 出典: [Claude changelog](https://claude.com/changelog/claude-opus-5-6-data-retention) / [GitHub changelog](https://blog.github.com/changelog/2026-12-21-claude-opus-5-6-and-claude-sonnet-5-6-in-github-copilot/) / [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/22/2000004276/)

### [2026-12-22] OpenAI、推論を伴う社内の研究ジョブすべてに「safety case」の承認を必須に (OpenAI safety cases update)
- **何が起きたか**: OpenAI は、推論を伴う研究ジョブはすべて、承認された safety case がないと実行できないようにし、中央の管理システム「Control Room」で自動的に強制すると発表しました。各ケースは「チェックポイントがどこまでアラインしているか」「外部への持ち出しを防ぐ境界は有効か」「実行中の望ましくない挙動を検知できるか」の 3 つに答え、Safety Advisory Group と取締役会の委員会が審査します。研究の速度に大きなコストがかかったことも認めています。
- **なぜ重要か**: 12/20 に公表された社内モデル EIM1 の封じ込めのインシデント (既出) を受けた、ガバナンス側の対応と読めます。「モデルの持ち出しを防ぐ境界」が審査項目になったことは、AI 企業の内部の脅威モデルが具体化していることを示しています。
- 出典: [OpenAI](https://openai.com/index/openai-safety-cases-update)

### [2026-12-22] Moonshot AI、Kimi 初の小型モデル「Kimi K3.2 Flash」。100 万トークンの文脈、入力は 100 万トークンあたり 0.3 ドル
- **何が起きたか**: 料金は 100 万トークンあたり入力 0.3 ドル、キャッシュ済み入力 0.006 ドル、出力 1.2 ドルで、API は数週間以内に提供し、オープンウェイトも公開予定です。画像と動画の入力に対応し、Huawei Ascend 950DT などの国産チップ向けに最適化しました。K3.1 Pro が計画し、K3.2 Flash をサブエージェントとして並列で動かす構成で、Blender のタスクが 3.5 時間から 1.8 時間になったと Moonshot は主張しています。The Decoder は、ベンチマークは Pro に並ぶがトークンの消費ははるかに多いと指摘しています。
- **なぜ重要か**: 開発元自身が「作業範囲外のファイルを探ることがある」としてサンドボックスでの実行を勧めています。安価なサブエージェント用モデルが増えるほど、権限の分離をモデルではなく実行環境で担保する必要が高まります。
- 出典: [PC Watch](https://pc.watch.impress.co.jp/docs/news/2166978.html) / [The Decoder](https://the-decoder.com/moonshots-kimi-k3-2-flash-matches-pro-in-benchmarks-but-burns-through-far-more-tokens/)

### [2026-12-21] Google「Antigravity」に iOS / Android 版。Google のクラウドでエージェントを動かし、手元のマシンも遠隔操作
- **何が起きたか**: リモートエージェントは Google が管理する隔離環境でタスクを実行し、Google Cloud へのデプロイまで行えます。リモートコントロールは、デスクトップアプリや Antigravity CLI と暗号化された接続でペアリングします。エージェントが判断を待つとプッシュ通知が届き、スマホから承認できます。日本でも使えます (EEA、英国、スイスは除く)。
- **なぜ重要か**: スマホからの承認が操作の確認の主な手段になると、「承認疲れ」と、端末を奪われた場合に開発マシンを遠隔操作される経路が論点になります。後述の DeepMind の security oversight agent の対象である Auto モードと組み合わせて評価すべきです。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/22/2000004270/)

### [2026-12-22] Meta、個人の AI エージェント同士が連携する「Muse Network」。国内ではメルカリが Muse からの出品に対応 (価格の変更は ±20% まで)
- **何が起きたか**: Meta は、家族や同僚の Muse と暗号化されたチャネルでつながり、送迎や旅行の日程を裏で調整する Muse Network と Shared Spaces を発表しました。メルカリは、Muse に写真を送ると出品の下書きを作り、承認で出品まで進める機能を追加しました。編集できるのは価格、商品名、説明、発送までの日数の 4 項目で、価格の変更幅は上下 20% に制限しています。
- **なぜ重要か**: エージェント同士の直接のやり取りは、相手の Muse を経由した間接的なプロンプトインジェクションや、情報の過剰な共有という新しい攻撃面になります。メルカリの「操作の許可リスト + 変更幅の上限」は、エージェントに権限を渡すときの具体的な設計例として参考になります。
- 出典: [The Verge](https://www.theverge.com/tech/1060822/meta-muse-agent-network-shared-spaces) / [ITmedia NEWS (Muse)](https://www.itmedia.co.jp/news/article/2612/22/2000004273/) / [ITmedia NEWS (メルカリ)](https://www.itmedia.co.jp/news/article/2612/22/2000004308/)

### [2026-12-22] Cognition、コーディングエージェント「Devin」の iPhone / iPad アプリを正式公開。スマホから PR のレビューとマージまで
- **何が起きたか**: 9 月からのベータを経て正式に公開しました。クラウドで動く Devin が判断を求めると通知が届き、PR を確認してマージできます。Pro は月 25.99 ドル、Max は月 259.99 ドルです。Cognition の年換算売上は 14 億ドル超、評価額は 780 億ドルとされます。
- **なぜ重要か**: Antigravity と同じく、「コードを書くのはクラウドのエージェント、人間はスマホで承認する」という形が主流になりつつあります。モバイルでの差分レビューは精度が落ちやすく、悪意のある変更が通るリスクとして見ておくべきです。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/22/cognition-brings-its-ai-coding-agent-devin-to-iphone-and-ipad/)

### [2026-12-22] Mistral、科学研究のための新組織「Mistral Discovery」。CNRS、INRIA、CERN と組む
- **何が起きたか**: 分野の科学者、AI 研究者、エンジニアによるチームで、量子物理のシミュレーションなどに取り組みます。Mistral は「研究に貢献した科学者がそのモデルを使える保証がない」として、Anthropic や OpenAI の研究用途の制限や、選んだ相手への先行提供に対抗する姿勢を示しました。Mistral の CEO は Anthropic の AI 開発の制限も批判しています (GIGAZINE)。
- **なぜ重要か**: フロンティアモデルの利用を「選ばれた顧客だけ」に絞る流れ (GPT-Ada、GPT-6.2 Cyber) への反対軸として、欧州の「オープンで主権のある AI」が明確になりました。セキュリティ研究でも、どのモデルを誰が使えるかの格差が広がる可能性があります。
- 出典: [Mistral](https://mistral.ai/news/mistral-discovery/) / [GIGAZINE](https://gigazine.net/news/20261222-mistral-ai-ceo-anthropic-against/)

### [2026-12-22] OpenAI、金融向けの ChatGPT を GPT-6.3 Astra で更新。カナダに拠点も
- **何が起きたか**: LSEG のコンセンサス予想と Grata の未上場企業データを加え、企業のスクリーナーと金融検索を強化しました。社内の投資銀行業務 56 タスクで、GPT-6.3 Astra の平均は 50.9%、Claude Fable 5.2 は 46.8% で、1 タスクあたりのコストは約 70% 低いと OpenAI は主張しています。同日、カナダのオフィス開設も発表しました。
- **なぜ重要か**: 業界特化のデータ連携 (コネクタ) が競争の中心になっています。外部データを取り込むコネクタは、後述の PhantomMail のような「事実の汚染」の入口にもなります。
- 出典: [OpenAI (金融)](https://openai.com/index/chatgpt-financial-services-updates) / [OpenAI (カナダ)](https://openai.com/index/opening-an-openai-office-in-canada)

### [2026-12-22] [続報] 数学者が OpenAI にミレニアム懸賞問題の「成果」の説明を要求。Altman 氏はセミナーでの講演の依頼を断る
- **何が起きたか (前回からの変化)**: 12/20 に OpenAI が主張した BSD 予想の部分的な証明について、イリノイ大の Deniz Genlik 氏が Altman 氏にセミナーでの講演を依頼し、Altman 氏は断りました。Genlik 氏は「誰でもいいので 1 人送ってほしい」と依頼を広げています。数学界からは、X や Web サイトの更新だけで発表するやり方への不満が強まっています。
- **なぜ重要か**: AI 企業の「成果」の主張を第三者が検証できない状況は、GPT-6.2 Cyber のセキュリティ能力の主張 (後述) にも共通する課題です。
- 出典: [The Verge](https://www.theverge.com/ai-artificial-intelligence/1061344/mathematicians-challenge-openai-to-show-receipts-millennium-)

### [2026-12-21] Google Cloud、「AI 検索で元記事のクリックが大きく減った」と書いたブログ記事を削除し、「編集上のミス」と説明
- **何が起きたか**: Google Cloud のネットワーク部門の記事は、クリックの減少を前提に、AI のクローラーにはテキストだけの軽い版を Cloud CDN で返すよう売り込む内容でした。Google は「Search の公式の指針を反映していない」として削除し、謝罪しました。
- **なぜ重要か**: AI のクローラーに別のコンテンツを返す運用 (クローキングに近い) を、クラウド事業者自身が勧めかけたことになります。AI 向けと人間向けで中身が違うサイトは、RAG やエージェントへの汚染の入口にもなりえます。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/21/google-blames-editorial-lapse-for-deleted-blog-post-on-ai-search-and-traffic-declines/) / [The Verge](https://www.theverge.com/tech/1060907/google-admits-ai-reducing-search-traffic-websites)

### [2026-12-22] 国内: スマートバンクの AI エージェント専用のプリペイドカード「ワンバンク AIカード」、2 週間の利用実態。加盟店の bot 判定や 3D セキュアで決済が止まる
- **何が起きたか**: 12/8 に始めた Visa のバーチャルカードで、21 日時点で数百件の決済がありました。内訳は日用品・雑貨 17.5%、食品・デリバリー 12.8%、総合 EC・家電量販店 11.3% です。課題として、加盟店が AI の決済を bot と判定する、仲介サービスの海外のワンタイム番号が不審と見なされる、3D セキュアを AI だけで完了できない、ウォレット経由だと明細に店名が出ない、が挙がりました。
- **なぜ重要か**: エージェントによる決済と、不正対策 (bot 判定、3DS) が正面からぶつかっています。国内の決済で「エージェントの本人性」をどう証明するかが、今後の診断の論点 (bot 判定の回避、権限の委任の範囲) にもなります。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/22/2000004303/)

### [2026-12-22] 研究: コーディングエージェントの評価と実行環境の論文 2 本 (Senior SWE-bench / Diluted, Not Removed)
- **何が起きたか**: 「Senior SWE-bench」(arXiv 2612.35119) は、要件があいまいな「設計と実装」「調査と修正」の 100 タスクで、エージェントが書いた検証テストと、コードの質を判定する judge で採点します。「Diluted, Not Removed」(2612.33685) は Claude Code を 2,199 回動かしてカーネルのトレースを取り、0.25 コアに制限するとマシン側の作業は 3.9〜4.8 倍遅くなるが、ユーザーの待ち時間は 1.8〜2.6 倍にとどまる (LLM の応答待ちで薄まる) と報告しました。
- **なぜ重要か**: 後者は、エージェントを強く制限したサンドボックスで動かしても体感の遅さは限定的だという定量的な根拠になります。セキュリティのためのリソース制限を正当化しやすくなります。
- 出典: [arXiv 2612.35119](https://arxiv.org/abs/2612.35119) / [arXiv 2612.33685](https://arxiv.org/abs/2612.33685)

## AI セキュリティ

### [2026-12-21] OpenAI、攻撃コードの開発に強い「GPT-6.2 Cyber」を Daybreak Red の一部顧客に提供。ExploitBench Plus で Chrome レンダラーの ACE に 82.7%
- **何が起きたか**: OpenAI は GPT-6.2 Cyber を、exploit の発見、修正、修正の回避策の探索で最も強いモデルとして、攻撃的なセキュリティ業務を許可された顧客向けの枠 Daybreak Red の一部に提供し始めました (Amazon Bedrock からも利用可)。Daybreak Red の全顧客には拒否を減らした GPT-6.3 Astra を、防御用途の Daybreak Blue では拒否を減らした GPT-6 Astra / GPT-6.1 Sol を試せるようにします。
  - OpenAI の評価では、ExploitBench Plus (既知の脆弱性から Chrome レンダラーの ACE に至れるか) の成功率は GPT-6.2 Cyber が 82.7%、Gemini Titanium が 63.5%、Claude Mythos 5.2 が 36.5% でした。
  - 事例として、ネットワーク機器のファームウェアでカーネルとユーザー空間の 6 件を連鎖させた未認証 root、ゲスト Wi-Fi からエンタープライズ AP の root、ファイアウォールの認証回避を約 2 時間で発見、などを挙げています (ベンダー名はすべて伏せている)。
- **なぜ重要か**: ソースコードのないバイナリやファームウェアの評価、パッチの差分解析の工数の前提が変わる話です。ただし数値と事例はすべて OpenAI の主張で、第三者の検証はありません。ベンダー名を伏せた未修正の脆弱性が多数あるため、今後、ネットワーク機器の CVE がまとめて出る可能性があります。
- 出典: [OpenAI](https://openai.com/index/introducing-gpt-6-2-cyber) / [TechCrunch](https://techcrunch.com/2026/12/21/openai-is-loosening-restrictions-on-its-models-for-cybersecurity-pros/) / [The Register](https://www.theregister.com/security/2026/12/21/gpt-62-cyber-is-really-good-at-make-me-root-exploit-chains/5318047) / [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/22/2000004271/)

### [2026-12-22] ベクトル DB Milvus の公式 SDK「PyMilvus」3.0.6 が、正規のリリースパイプラインから情報窃取コード入りで PyPI に公開 (約 30 分)
- **何が起きたか**: プロジェクトの自動化アカウント `sre-ci-robot` によるコミットで `pymilvus/__init__.py` に 160 行超が追加され、既存のリリース用ワークフローが Trusted Publishing で 3.0.6 を公開しました (安全な最新版は 3.0.5、OSV は MAL-2026-22228)。`import pymilvus` だけで動き、クラウドの資格情報、`~/.git-credentials`、`~/.vault-token`、`/proc/1/environ`、AI エージェントの認証ファイル (`~/.gemini/oauth_creds.json`、Claude / Codex / OpenCode / OpenClaw) を集めて `131.162.125[.]176:8080` に送る作りです。SafeDep は、収集の処理のバグで送信前に落ちるため、実際の流出はないとみています。
  - 同じ記事で、Open Interpreter の 3 リポジトリに、書き込み権限を持つ既存の貢献者のアカウントから CI のシークレット 22 個を HEX で出力するワークフローが push されたことも報じられました。
- **なぜ重要か**: Trusted Publishing を使っていても、リポジトリへの書き込み権 (ボットのアカウント) を取られれば、正規の出所証明付きで配布されます。開発者の端末にある AI エージェントのトークンが、狙う対象として定着しています。3.0.6 を入れた環境は再構築し、資格情報を失効させてください。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/hackers-abuse-pymilvus-release-pipeline.html) / [OSV MAL-2026-22228](https://api.osv.dev/v1/vulns/MAL-2026-22228)

### [2026-12-22] MCP のメモリーサーバー「mcp-memory-service」に CVE が 19 件。CVSS 9.3 の認証欠落が 7 件、DCR の悪用、DNS リバインディングも
- **何が起きたか**: VulnCheck が CVE-2026-157275〜157293 を公開しました。代表例は次のとおりです。
  - CVE-2026-157276 (9.3): SSE トランスポートの `/sse` と `/messages/` に認証がなく、ループバック以外で待ち受けると全ツールを呼べる (11.11.0 で修正、[commit](https://github.com/doobidoo/mcp-memory-service/commit/34c91781c5700af4371bb038f640764cfc7bd24a))。
  - CVE-2026-157275 (9.3): 誰でも登録できる Dynamic Client Registration の後、`client_credentials` で grant type を検証せずに読み書きのトークンを出す ([commit](https://github.com/doobidoo/mcp-memory-service/commit/abfadad4e8da99ed83afb61cf28426cd68d40a76))。
  - CVE-2026-157278 (9.3): docker-compose の `MCP_API_KEY` がドキュメントに載った固定値のまま ([commit](https://github.com/doobidoo/mcp-memory-service/commit/6d949726128ae024ff566bc5d4f580acf9d1b969))。
  - ほかに、`readOnlyHint` の付いたツールで書き込み権限の確認を省く (157287 / 157288)、127.0.0.1 以外の 127/8 で Host・Origin の検証を省くことによる DNS リバインディング (157291)、wildcard CORS による CSRF (157289)、ダッシュボードの stored XSS。
- **なぜ重要か**: 「認証が一部のトランスポートにしか付いていない」「`readOnlyHint` を権限の判定に使う」「DCR が開いたまま」は、MCP サーバーの実装に共通しやすい欠陥で、診断のチェック項目の見本になります。エージェントの長期記憶の書き換えは、永続的なプロンプトインジェクションに直結します。悪用の報告はありません。
- 出典: [NVD CVE-2026-157276](https://nvd.nist.gov/vuln/detail/CVE-2026-157276) / [GHSA-2hh8-qjxc-43x3](https://github.com/doobidoo/mcp-memory-service/security/advisories/GHSA-2hh8-qjxc-43x3) / [VulnCheck](https://www.vulncheck.com/advisories/mcp-memory-service-before-11.11.0-missing-authentication-via-sse-transport-sse-and-messages)

### [2026-12-21〜22] AI 開発ツールの CVE: Continue CLI の `.gitignore` 経由のコマンドインジェクション、AWS Serverless MCP Server、OpenShift AI で cluster-admin へ (CVSS 9.9)
- **何が起きたか**:
  - CVE-2026-156922 (Continue CLI 1.5.47 以前、CVSS 3.1 7.8): Search ツールが `child_process.exec` でシェルを通して確認なしで実行するため、リポジトリの `.gitignore` に `$()` を仕込むか、プロンプトインジェクションで検索パターンを誘導するとコマンドが動きます (修正 PR [#13597](https://github.com/continuedev/continue/pull/13597)、マージ状態は未確認)。
  - CVE-2026-155803 (awslabs.aws-serverless-mcp-server 0.2.5 未満、CVSS 4.0 8.4): Web アプリのデプロイツールでのテンプレートインジェクションで、IAM ロールを含むリソースを作られます (書き込みを有効にした起動が対象)。
  - CVE-2026-11599 (Red Hat OpenShift AI の odh-model-controller、CVSS 9.9): InferenceService の URL アノテーションを検証しないため、edit 権限のユーザーが指定した URL へコントローラーが Service Account のトークンを送り、cluster-admin まで昇格できます。
  - ほかに Sylius の MCP Server Plugin の Host ヘッダー起点の SSRF (CVE-2026-151211)、DeepSeek-Reasonix の Preview でのワークスペース外のファイル読み取り (CVE-2026-156856)。
- **なぜ重要か**: 「リポジトリやコンテンツを開く → プロンプトインジェクション → ツールの実行」という経路が、シェル、IaC、K8s のコントローラーで RCE や権限昇格の口になっています。前日版の Cursor (コミットのメタデータ) と同じく、「リポジトリを開くだけ」が起点の系統です。
- 出典: [NVD CVE-2026-156922](https://nvd.nist.gov/vuln/detail/CVE-2026-156922) / [AWS Security Bulletin](https://aws.amazon.com/security/security-bulletins/2026-237-aws/) / [NVD CVE-2026-11599](https://nvd.nist.gov/vuln/detail/CVE-2026-11599) / [NVD CVE-2026-151211](https://nvd.nist.gov/vuln/detail/CVE-2026-151211)

### [2026-12-22] Gemini の通知配信「Punctual」で、他人のチャットのタイトルをリアルタイムに取得できた。報奨金 31,337 ドル
- **何が起きたか**: Gemini は回答の完了をブラウザに通知するのに Google 内部の「Punctual」を使っています。購読の登録時のユーザー ID を取り除くと、他人のチャットの更新通知が届き、Gemini が自動で付けたタイトル (「チューリッヒの税引き後給与」など) と、同じ人物を結び付けられる識別子が含まれていました。原因は通知オブジェクトの所有者が is_public になっていたことです。9/7 に報告、11/19 に修正済みです。
- **なぜ重要か**: LLM アプリの本体の IDOR 対策が十分でも、周辺の pub/sub や通知の経路で認可が抜けやすい例です。チャットのタイトルはプロンプトの要約なので、それだけで機微な情報になります。診断では、ストリーミングや通知のチャネルの購読の認可を確認する項目に加えたい事例です。
- 出典: [GIGAZINE](https://gigazine.net/news/20261222-gemini-chat-title-leak/) / [Paul Koeck writeup](https://paul.koeck.dev/writeups/gemini-chat-titles)

### [2026-12-22] Hunt.io、AI エージェントが攻撃のループを回していた攻撃者の作業環境 4 つを発見。防衛・航空宇宙 130 社以上が標的、Artifactory 138 台で管理者権限
- **何が起きたか**: Hunt.io は、インターネットにさらされた攻撃者のワークスペース 4 つ (10 月中旬〜11 月下旬、約 3 万ファイル) を見つけました。AI エージェントが標的の順位付け、exploit を担うワーカーの起動、結果の判定、次の実行の予約までを回し、人間は標的リストと範囲を決め、モデルが拒んだ標的を少なくとも 1 回は上書きしていました。防衛・航空宇宙の供給業者 130 社のリスト、JFrog Artifactory 138 台の管理者権限、米国の国立研究所 3 か所の AI 導入の資料などがありました。12/19 の Hunt.io の「AI 攻撃フレームワークの探し方」(既出) とは別の新しい報告です。
- **なぜ重要か**: 「AI エージェントが攻撃の主体」の段階を、攻撃者側の環境から裏付けた報告です。Artifactory など開発基盤が狙われていることは、ペンテストの範囲の優先度付けにも関わります。国内でも日経クロステックが、診断用の AI エージェント (ARTEX) がテスト対象にバックドアを残す危険を取り上げています (12/23、有料記事)。
- 出典: [Security Affairs](https://securityaffairs.com/206169/hacking/ai-agents-target-over-130-defense-and-aerospace-organizations-in-hacking-campaign.html) / [日経クロステック](https://xtech.nikkei.com/atcl/nxt/column/18/00676/121300242/)

### [2026-12-21] Google DeepMind、AI エージェントの操作を実行前に検査する「security oversight agent」を公開。Antigravity の Auto モードなどに適用
- **何が起きたか**: ルールベースのコード、既存のセキュリティツール、選択的な AI の推論を組み合わせ、エージェントのプロンプトや出力ではなく「実際の操作」を複数ステップで検査します。通常の作業は通し、未知のサイトへのデータ送信や未保存の作業の削除など影響の大きい操作は、承認を求めるか中止します。DeepMind は、AI だけのモニターと比べて攻撃の成功が 4 分の 1、Gray Swan の第三者評価では約 3 分の 1 になったとしています。
- **なぜ重要か**: プロンプトインジェクション対策の重心が、モデル側の分類器から「操作のゲート」(ポリシー + AI 監視のハイブリッド) に移っています。診断では、ゲートが見ていない操作 (間接的なファイル書き込みからの実行など) を探す方向になります。
- 出典: [Google DeepMind](https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/)

### [2026-12-22] Anthropic「OSS Scanner」の途中経過: 2 か月で OSS の保守者に 85,077 件を報告、重大度が高・緊急の 36% が修正済み
- **何が起きたか**: 10/15 に始めた、保守者が自分で登録する自動の報告ツールは、12/15 時点で 85,077 件を報告し、全体の 25% が修正されました。重大度が高・緊急の 12,253 件のうち 4,378 件 (36%) が修正済みで、修正までの中央値は 4.7 日です。同じコードでの検出数は、初版 369 → 11 月版 584 → 12 月版 734 と増えています。
- **なぜ重要か**: AI による大量の脆弱性報告に、保守者の修正が追いついているかを示す数少ない定量データです。OSS の CVE の公開数が今後さらに増え、CVE 追跡の量に直接影響します。
- 出典: [Anthropic](https://www.anthropic.com/research/oss-scanner-dec-2026)

### [2026-12-22] [続報] skills.sh の偽のエージェントスキル、Vercel が 9,100 件を削除。C2 の取得には EtherHiding
- **何が起きたか (前回からの変化)**: 12/21 の JFrog の報告時点 (4,980 件超) から、削除は 9,100 件に増えました (surge.sh の 33 サイトで 3,778 件、末尾が「-kit」の GitHub リポジトリ 448 個で 5,327 件)。JFrog は活動を「LeaderboardCoup」と名付けました。窃取マルウェア (dxgibudget.exe) は C2 のアドレスを Ethereum のスマートコントラクトから得ており (EtherHiding)、同じコントラクトが以前の Hugging Face Spaces の偽ゲームチートでも使われていました。Vercel は自社の監査で検知できなかったことを認めています。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/vercel-removes-9-100-malicious-ai-skills-stealing-windows-credentials/) / [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/22/152809)

### [2026-12-22] 研究: メールアシスタントは「指示を含まない」隠しテキストにもだまされる「PhantomMail」、OAuth の Transaction Tokens での「claim laundering」
- **何が起きたか**:
  - PhantomMail (arXiv 2612.32569): 試した商用の Gmail コネクタはすべて、OSS のコネクタは 51 個中 82% が、ユーザーに見えないテキストをモデルに渡していました。注入された「指示」に従ったのは 21 回中 1 回だけでしたが、隠された会議の変更は 18 回で事実として報告し、支払い先を聞かれると隠した攻撃者の口座などを 96 回中 91 回答えました。
  - Signed but Never Verified (2612.33442): AI エージェントが OAuth クライアントになる場合、IETF の Transaction Tokens のドラフトでは、発行者がリクエストの値を出所を確かめずに署名付きのクレームに入れられ、鍵を盗まずに正規の署名付きの不正なクレームを得られる (claim laundering) と、Tamarin で 88 通りを検証しました。
  - BadPhoneAgent (2612.34327): スマホ操作エージェントの悪用ベンチマーク。画面と端末の実際の状態のずれを突く手法で、GPT-6-Astra の攻撃成功率は 88% でした。
- **なぜ重要か**: 「指示文を検出する」型の対策をすり抜ける「事実の汚染」という類型 (PhantomMail) は、検知製品の評価軸を変えます。claim laundering は、エージェントに OAuth の委任をさせる設計の監査の具体的な観点になります。
- 出典: [arXiv 2612.32569](https://arxiv.org/abs/2612.32569) / [arXiv 2612.33442](https://arxiv.org/abs/2612.33442) / [arXiv 2612.34327](https://arxiv.org/abs/2612.34327)

## セキュリティニュース

### [2026-12-21〜22] Apple、MobileBackup のゼロデイ (CVE-2026-145459) を iOS 27.3.1 で修正。CISA は 12/22 に KEV へ追加、期限は 12/25
- **何が起きたか**: MobileBackup の SQL インジェクション (CWE-89) で、バックアップ時に細工した SQLite DB を処理すると任意のコードが実行されます。Apple は「極めて高度な標的型攻撃で悪用された可能性がある」とし、報告者は OpenAI の Maddie Stone 氏と Citizen Lab の Bill Marczak 氏です。同時に、WebKit の Private Relay の IP 漏えいの再発 (CVE-2026-145443) と、BoringSSL の証明書検証の欠陥 (CVE-2026-114015、CVSS 8.1、AitM) も修正されました。
- **なぜ重要か**: **悪用あり (Apple の説明と KEV)**、PoC は非公開です。Citizen Lab が関わっていることから、傭兵型スパイウェアとの関連が推測されています (THN、推測)。2026 年に Apple が修正した悪用ゼロデイは 3 件目です。MDM で管理する端末の 27.3.1 の適用を確認してください。
- 出典: [Apple](https://support.apple.com/en-us/150281) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/apple-patches-mobilebackup-zero-day-flaw-exploited-in-attacks/) / [The Hacker News](https://thehackernews.com/2026/12/apple-patches-iphone-zero-day.html)

### [2026-12-22] [続報] ServiceNow AI Platform の未認証サンドボックス脱出 (CVE-2026-138442) が KEV 入り。期限は 12/25
- **何が起きたか (前回からの変化)**: 12/18 に「修正前に限定的な悪用」として報じた CVE-2026-138442 (unsafe reflection、CWE-470) を、CISA が 12/22 に KEV へ追加しました。12/22 の追加は Apple の CVE-2026-145459 と合わせて 2 件です。
- **なぜ重要か**: **悪用あり (KEV)**。セルフホストの ServiceNow の修正状況を改めて確認する契機です。
- 出典: [CISA KEV JSON](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json)

### [2026-12-22] マーケティング SaaS の Click (旧 ClickDimensions)、顧客のアプリのシークレットが悪用されてサービスを停止。Huntress は 18 テナントで確認
- **何が起きたか**: Huntress は、Click の Entra ID のアプリ登録のクライアントシークレットが 18 の M365 / Google Workspace テナントで悪用され、Dataverse、Azure Resource Manager、Microsoft Graph のトークンが取得されたのを確認しました。1 テナントでは、パスワードだけで守られていたアプリ所有者のアカウントも乗っ取られ、3 つのアプリに新しいシークレットが 6 件追加されていました。IoC として 38.179.74[.]0/24 などの IP と、`Python-urllib/3.12` の User-Agent が示されています。
- **なぜ重要か**: **悪用あり (Huntress が観測)**。Ivanti に続き、同じ週に「SaaS に預けた Entra のサービスプリンシパルの資格情報」が連続して悪用されました。診断では、アプリ登録のシークレットの棚卸し、所有者の MFA、権限の範囲を確認したい項目です。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/clickdimensions-takes-platform-offline.html)

### [2026-12-22] [続報] Ivanti のクラウド版 ITSM の侵害、Microsoft が AI を使う攻撃者「Storm-3429」として追跡
- **何が起きたか (前回からの変化)**: Microsoft によると、Storm-3429 は 12/19 以降、Entra ID テナント内の Ivanti のサービスプリンシパルとアプリ連携の資格情報を使い、Graph で偵察、メールボックスの検索、永続化を行っています。Ivanti は、攻撃は ARTEX などの AI ツールで自動化されたもので、ゼロデイは使われていないと説明しました。VPN、BIDS、匿名ユーザーのサービスも止め、Exchange の OAuth シークレット、Gmail のサービスアカウント鍵、Graph のシークレット、SMTP などのローテーションを顧客に求めています。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/microsoft-links-ivanti-credential-abuse.html) / [SecurityWeek](https://www.securityweek.com/ivanti-halts-itsm-cloud-in-response-to-ai-assisted-cyberattack/) / [Microsoft](https://www.microsoft.com/en-us/security/blog/2026/12/21/meeting-the-pace-of-ai-powered-attacks-new-agentic-defenses-against-artex/)

### [2026-12-22] デジタルサイネージの Yodeck のクラウドが侵害され、顧客の画面の端末に暗号資産のマイニングコードが配信される
- **何が起きたか**: 12/19 に攻撃者が Yodeck のクラウド基盤に侵入し、各画面の Player にブラウザ内で動くマイニングコードを配信しました。画面が真っ黒になる、CPU の使用率が上がるなどの症状が出ました。氏名、メール、電話番号、住所、端末の位置情報へのアクセスも確認されています。ダッシュボードは 12/22 に 12/19 のバックアップから復旧しました。
- **なぜ重要か**: **実被害あり**。クラウドの管理基盤から管理下の全端末にコードが配られた、管理基盤のサプライチェーン型の侵害です。サイネージの端末は社内 LAN に置かれることが多く、セグメント分けを確認すべきです。
- 出典: [Help Net Security](https://www.helpnetsecurity.com/2026/12/22/yodeck-breach-customer-data-exposed/)

### [2026-12-22] Guitar Center、Black Friday の侵害でカード情報 437 万件が流出。古いクラウドアプリに埋め込まれた API キーと、公開されていた古いサーバーが入口
- **何が起きたか**: 11/27 に、攻撃者は古いクラウドアプリに埋め込まれた API キーで内部の検索コンポーネントに到達し、インターネットから届く古いサーバーの脆弱性を突いて EC の取引 DB に入りました。2015 年以降の全オンライン注文と、カード番号を復号する暗号鍵が盗まれ、オレゴン州の集計で 4,372,397 人が影響を受けました。セキュリティコードは含まれず、犯行声明は出ていません。
- **なぜ重要か**: **実被害あり**。埋め込まれた鍵、放置された古いサーバー、暗号鍵とデータの同居という、診断でよく書く指摘がそのまま実害になった例です。報告書で指摘の重みを説明するときの材料になります。
- 出典: [The Record](https://therecord.media/guitar-center-says-credit-cards-stolen-data-breach)

### [2026-12-22] USPS、「The Cabal」の犯行声明を受けてサイバー攻撃を認める
- **何が起きたか**: The Cabal は 12/19 にリークサイトに USPS を掲載し、顧客の記録、従業員名簿、郵便料金の取引、小切手の支払い記録、資格情報 (うち約 5,700 件は平文) を盗んだと主張しています。USPS は侵害を認め、封じ込めは完了し、組織全体への攻撃を示す兆候はないと説明しましたが、データが盗まれたかは認めていません。
- **なぜ重要か**: The Cabal は DoorDash と Nestlé (既出) に続く犯行声明です。主張は未検証ですが、短期間に大組織を連続して狙う活動が続いています。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/usps-confirms-cyberattack-after-the-cabal-claims-data-theft/) / [The Record](https://therecord.media/usps-contained-cyberattack-after-suspicious-activity)

### [2026-12-21〜22] 米司法省、ShinyHunters のメンバー 2 人の起訴状を公開。60 社以上への侵入と BreachForums の運営
- **何が起きたか**: 起訴されたのは Adel Zohair El Mainy (Yuro、23 歳) と Rafael Lenoir (Hollow、27 歳) で、2025 年 12 月の起訴状の封印が解かれました。2020〜2021 年に 60 社以上に侵入し、El Mainy は 2023〜2025 年に少なくとも 30 の被害者を恐喝して 690 万ドル以上を受け取ったとされます。2 人は 2023〜2025 年に BreachForums を運営したとされ、2025 年にフランスで逮捕されています。前日版の「殺害依頼の疑い」とは別の、米国での起訴の詳細です。
- **なぜ重要か**: BreachForums の運営者の訴追が進んでいる一方、ShinyHunters の名前での活動は続いています (前日版の Nestlé など)。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/us-unseals-shinyhunters-indictment-over.html) / [Krebs on Security](https://krebsonsecurity.com/2026/12/alleged-shinyhunters-members-indicted-as-murder-for-hire-details-emerge/)

### [2026-12-21〜22] Kaspersky: 諜報用の iPhone の exploit kit「Coruna」と「DarkSword」が、暗号資産の窃取と SNS の乗っ取りに転用
- **何が起きたか**: 12 月初めに観測されました。Coruna は iOS 13〜17、DarkSword は iOS 18 が対象で、脆弱な端末はページを開くだけで感染します。Coinbase、MetaMask、Trust Wallet などのウォレットを狙い、再起動まで常駐して音声、スクリーンショット、キーチェーンなどを集めます。Kaspersky は Coruna を Operation Triangulation のコードの更新版とみています。前日版の「Lavazza のサイトに DarkSword」とは別の報告です。
- **なぜ重要か**: **悪用あり (Kaspersky)**。諜報向けの exploit chain が犯罪者に流れており、古い iOS を残した端末群のリスクが上がっています。
- 出典: [Kaspersky](https://www.kaspersky.com/about/press-releases/kaspersky-uncovers-iphone-attacks-using-coruna-and-darksword-to-steal-cryptocurrency-and-hijack-instagram-and-telegram-accounts) / [Help Net Security](https://www.helpnetsecurity.com/2026/12/22/iphone-exploit-kits-coruna-darksword-crypto-theft/)

### [2026-12-22] 新しい AitM フィッシングキット「Demon Cookies」、Adobe Sign を装って MFA を突破し M365 を乗っ取る
- **何が起きたか**: ZeroBEC の報告です。PDF とカレンダーの招待から誘導し、ブラウザ側で生成・検証する見せかけの 9 桁の「確認コード」を挟んだ後、M365 を装ったページで資格情報とセッションを中継します。管理パネル (v3.5.9、Flask 製、ポート 8443) が複数の国で見つかり、DEBULL とコードの一部が重なります。
- **なぜ重要か**: **実際の攻撃で使用**。見せかけの確認コードは、自動解析のクローラーを止める目的とみられます。フィッシング訓練やメールゲートウェイの評価で、カレンダーの招待経由の誘導も試験に含めたいところです。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/new-demon-cookies-phishing-kit-enables.html)

### [2026-12-22] Rapid7、倉庫管理ソフト ScanWorkX に未認証 RCE を含む 3 件 (CVE-2026-113805/113806/113807)
- **何が起きたか**: TCP 20001 番のサービスが、`<LabelArchive>` 要素の中身を BinaryFormatter で型の制限なくデシリアライズしていました (CVE-2026-113805、未認証 RCE)。ほかに未認証の任意ファイル書き込みとディレクトリ一覧の 2 件があります。開発元 Cloud Inventory が修正を公開しました。
- **なぜ重要か**: 悪用の報告はありませんが、記事にコードの流れが詳しく書かれていて、ysoserial.net で再現できる部類です。OT や倉庫のネットワークの診断で 20001 番を見かけたら確認したい対象です。
- 出典: [Rapid7](https://www.rapid7.com/blog/post/ve-cve-2026-113805-cve-2026-113806-cve-2026-113807-cloud-inventory-scanworkx)

### [2026-12-22] 攻撃研究: PortSwigger「XSS golfing with AI」と Trail of Bits「Lean の Web エディターのサンドボックス脱出」
- **何が起きたか**: PortSwigger の Gareth Heyes 氏は AI と一緒に、括弧を使わずに関数を引数付きで呼ぶ XSS ベクターを探し、JavaScript の新しい `using` 構文 (`Symbol.dispose`) と `Event.prototype.__proto__=['xss']` を組み合わせて 127 文字から短くしていきました。Trail of Bits は、live.lean-lang.org の Bubblewrap の起動設定に `--unshare-ipc` が抜けていて、SysV のメッセージキューで別のユーザーのセッションのメッセージを読めたと報告しました (修正済み)。
- **なぜ重要か**: `using` と `Symbol.dispose` は、括弧を禁じるフィルターや WAF を回避する新しい材料です。Bubblewrap の件は、サンドボックスの namespace の分離が抜けていないかを確認するチェック項目になります。
- 出典: [PortSwigger Research](https://portswigger.net/research/xss-golfing-with-ai) / [Trail of Bits](https://blog.trailofbits.com/2026/12/22/escaping-the-lean-web-editors-sandbox/)

### [2026-12-21〜22] 短信: AdvancedMD の停止、Yazio の 2,650 万人、英労働党、豪 ACSC の評価、闇市場の法執行
- **AdvancedMD**: 米国の 6.5 万人の医療者が使うクラウドで 12/17 に不正な活動が見つかり、12/22 時点でも全面停止が続いています ([SecurityWeek](https://www.securityweek.com/cyberattack-disrupts-healthcare-platform-used-by-65000-us-practitioners/))。
- **Yazio**: カロリー管理アプリの分析環境から 2,650 万人の氏名、生年月日、体重などが流出しました。侵入は 11/15 です ([BleepingComputer](https://www.bleepingcomputer.com/news/security/yazio-data-breach-exposes-personal-data-of-265-million-users/))。
- **英労働党**: 会員と支持者の一部の個人データへのアクセスを確認しました ([The Record](https://therecord.media/uk-labor-party-data-breach))。
- **豪 ACSC**: Woolworths などの一連の侵害を、国家ではなく国外の犯罪組織によるものと評価しました ([SecurityWeek](https://www.securityweek.com/australia-says-criminal-groups-not-state-actors-are-behind-a-wave-of-cyberattacks/))。
- **法執行**: ドイツで Archetyp Market の創設者に禁錮 9 年。BKA は、AI エージェントで作ったとされる闇市場「Prime Market」の 10 代の運営者を特定しました (売上 60 万ユーロ) ([BleepingComputer: Archetyp](https://www.bleepingcomputer.com/news/security/archetyp-dark-web-marketplace-admin-gets-nine-years-in-prison/) / [BleepingComputer: Prime Market](https://www.bleepingcomputer.com/news/legal/german-police-investigate-teen-behind-ai-built-prime-market-drug-platform/))。

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 today-2 以降 / 修正コミット公開済み or バグクラスが言語化可能なものを優先
> NVD の 2026-12-20T15:00Z 以降の公開 2,402 件から、既出 48 件と Rejected を除いて選定。EPSS は 2026-12-22 版。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| GHSA-h42g-x9f9-rgvr (CVE なし) | Nu Html Checker (vnu-jar / nu.validator:validator) 26.12.22 未満 | CWE-94 / 9.8 | `schema`/`preset` に任意の URL (`data:` 可) → Schematron を XSLT 化して Saxon 9.1 で実行 → reflexive Java 拡張で `Runtime.exec()`、未認証 RCE | [advisory](https://github.com/validator/validator/security/advisories/GHSA-h42g-x9f9-rgvr) (commit 不明) | **悪用あり (W3C)** / 深掘り |
| CVE-2026-145459 | Apple iOS / iPadOS 27.3.1 未満 (MobileBackup) | CWE-89 / 7.0 | バックアップ時に細工した SQLite DB を処理 → SQL インジェクション → 任意コード実行 | [advisory](https://support.apple.com/en-us/150281) (commit 不明) | **KEV (12/22)** / 悪用あり |
| CVE-2026-144471 | dcm4che storescp 5.35.2 以下 | CWE-22 / 8.8 (v4) | 未認証の DICOM C-STORE で Affected SOP Instance UID に `../` → 検証なしで保存先のファイル名に連結 → 任意ファイルの作成・上書き | [diff](https://github.com/dcm4che/dcm4che/commit/271b9050cc7855817f681e81341828b77752a8fc) | EPSS 0.011 / 横展開有力 |
| CVE-2026-157933 | Hanko backend 3.1.0 未満 | CWE-287 / 9.3 (v4) | Flow API 経路では `if !isFlow` で email_verified の検査が丸ごとスキップ → 未検証メールの IdP identity を既存ユーザーに `link()` → アカウント乗っ取り | [diff](https://github.com/teamhanko/hanko/commit/0dfee492696c49e80e37b708c82cf705208dd9a5) | 同型 3 件同日 |
| CVE-2026-156004 / CVE-2026-157907 | PinePods 0.9.3 未満 / PiGallery2 3.5.2〜4.0.0 未満 | CWE-287 / 8.7・9.2 (v4) | OIDC callback が `email_verified` と `sub` を見ずにメール (PiGallery2 は local-part のみ) で照合 → 既存アカウント (admin) に紐付け | [PinePods diff](https://github.com/madeofpendletonwool/PinePods/commit/f3f95b6bc767c3f241bc8327d349610b58d6f103) / [PiGallery2 diff](https://github.com/bpatrik/pigallery2/commit/566024d2ef7315f4fb10df00767a2956719a6d80) | EPSS 0.008 (PinePods) |
| CVE-2026-157866 | LibVNCServer 0.9.15 以下 (Proxmox vncterm 1.9.3 未満) | CWE-787 / 9.3 (v4) | `SetPixelFormat` で 24bpp 等を指定後に Tight を選択 → エンコーダは 8/16 以外を 32bpp と仮定し `FillPalette32()` 等が `beforeEncBuf` を越えて読み書き → ヒープ破壊、Proxmox でホスト root | [diff](https://github.com/LibVNC/libvncserver/commit/1183e8a628afaaf74ff9cb8f613352b6e3584f15) / [diff2](https://github.com/LibVNC/libvncserver/commit/ee369da52afde00b65ec71ba605f65a872190dbe) | リリース版の修正なし / 研究者 advisory 公開 |
| CVE-2026-156569 | Webmin 2.680 以下 (full PAM conversation) | CWE-287 / 9.3 (v4) | username や Host ヘッダーに空白と余分なフィールド → 親子プロセス間の「空白区切りの行」プロトコルで失敗応答が成功としてパース → root セッション | [diff](https://github.com/webmin/webmin/commit/c65f8296891ad2b2fa740810a78359edcff68d40) / [diff2](https://github.com/webmin/webmin/commit/6c450ef97ba4f4dd5d0146f47eda8ec27c6847d2) | EPSS 0.012 (本日最高) / 露出多 |
| CVE-2026-156781 | Authlib joserfc 1.7.7〜1.8.0 未満 | CWE-184 / 9.1 (v4) | `OctKey.import_key()` の先頭バイトの denylist を、先頭にゴミを付けた PEM 公開鍵や証明書が素通り → HMAC secret として採用 → 公開鍵で HS256 を偽造 (alg confusion) | [diff](https://github.com/authlib/joserfc/commit/bf664155d1d057779c0db93ac2e677dba75c86e5) | EPSS 0.006 |
| CVE-2026-125417 | Apache NimBLE 1.10.0 以下 | CWE-287/303 / 9.8 | SMP の状態機械で自分の Confirm 前にピアの Confirm を受理、未ネゴシエートの鍵を受理、reason=0 の Pairing Failed を成功扱い → passkey なしで MITM 保護付き bond、既存 bond の上書き | [diff](https://github.com/apache/mynewt-nimble/commit/196b960f5ddf803906a408cf1a1135ae5e0a08fa) ほか 3 本 | 同日に NimBLE 10 件超 |
| CVE-2026-150378 | WsgiDAV 4.3.5 以下 | CWE-41/863 / 7.4 | 認可 (share / realm の選択) は未正規化パスの prefix 一致、実体は正規化後のパスで解決 → `/public/./../private/x` で保護 share に未認証で読み書き・削除 | [diff](https://github.com/mar10/wsgidav/commit/0abfb8a239f93dc777b89f902f05457576c5e577) | EPSS 0.008 |
| CVE-2026-114592 | Zephyr RTOS `subsys/canbus/isotp` | CWE-787 / 8.1 | ISO-TP の Consecutive Frame の再組立てで次フラグメントの tailroom を確認せずコピー、DLC=0 の CF が符号変換で長さ検査を通過 → CAN バスから OOB write | [diff](https://github.com/zephyrproject-rtos/zephyr/commit/80b3aa02a1128b23c0df46aae33154470716d2b9) / [diff2](https://github.com/zephyrproject-rtos/zephyr/commit/a07880fee64198e58dc00704f31da5dbd6d85c42) | EPSS 0.006 |
| CVE-2026-156847 | iwd 0.13〜3.12 | CWE-191 / 7.1 (v4) | EAP-TLS の L フラグ付きで 4 バイト未満の断片 → `len - 4` がアンダーフロー → 再組立てバッファ外へ書き込み (認証前、偽 AP / RADIUS から) | [patch](https://patchwork.kernel.org/project/iwd/patch/179704780344.2433035.9175528578619111859@uc.surf/) (commit 不明) | EPSS 0.006 |
| CVE-2026-156850 | Knot DNS 3.5.10 未満、3.6.0〜3.6.2 未満 | CWE-407 / 8.7 (v4) | `knot_dname_wire_check()` が後方圧縮ポインタの連鎖長を制限しない → 1 UDP パケットで名前検証が O(n²) → ワーカー占有の DoS | [diff](https://github.com/CZ-NIC/knot/commit/45cb14a022536c8b029f398dff8516e34d5a5435) | CVE 新規 (修正は 10/21) |
| CVE-2026-141131 | hackney 4.0.0〜4.14.0 未満 (Erlang) | CWE-770 / 8.2 (v4) | HTTP/2 で `max_header_list_size` なし → 悪性サーバが HPACK の動的テーブル参照で Alt-Svc を増幅 → `hackney_altsvc:parse_and_cache/3` がコピーを重ねてメモリ枯渇 | [diff](https://github.com/benoitc/hackney/commit/511bbef4fb630c75550ad9d1b847b6641cbc6c5e) | EPSS 0.006 |
| CVE-2026-120664 | OpenSSL (advisory 20261222) | CWE-407 / 7.5 | RFC 3779 IPAddrBlocks で同じ AFI を重複させた証明書 + 全エラーを許容する verify callback → 包含チェックが D 倍に → 100 KiB 未満で約 1 分の CPU 消費 | [diff](https://github.com/openssl/openssl/commit/7b8b76968ed09e0d9b9e4a920f269c4b639953f9) | 前提が限定的 |

### 今日の CVE 所感

- **「仕様上この形式のはず」という識別子を信用する欠陥が並びました**。DICOM の UID がファイル名になる (dcm4che)、OIDC のメールや local-part で既存アカウントに紐付ける (Hanko、PinePods、PiGallery2 の 3 件が同日)、公開鍵のバイト列を HMAC 鍵として受け入れる (joserfc)。どれも仕様側に正しい形式 (UID 構文、`iss`+`sub`、`kty`) があるのに、実装が強制していません。
- **水平伝播の最有力は dcm4che 型**です。修正は DICOM PS3.5 の UID 構文 `^[0-2]((\.0)|(\.[1-9][0-9]*))*$` で検証を足しただけで、dcmtk `storescp`、pynetdicom、Orthanc、fo-dicom、各社 PACS の受信 SCP で UID をパスに使う箇所を同じ観点で見られます。OIDC の紐付けクラスは、セルフホスト製品の診断でそのまま試験項目になります。
- **長さフィールドの引き算と状態機械の不備が、組み込みプロトコルスタックでまとめて出ました** (ISO-TP、EAP-TLS の断片化、BLE SMP)。近接や同一バスから攻撃できる面で、Zephyr / BlueZ / wpa_supplicant / ESP-IDF などに同じ PDU で fuzz をかけると効率がよいと考えます。
- **増幅型 DoS** (DNS の圧縮ポインタ、HPACK の参照、RFC 3779 の重複) は、仕様上の参照・圧縮の仕組みが原因で、DNS パーサと HTTP/2 クライアントの「上限なし」は当たりが出やすい領域です。
- **診断で優先する製品**: Webmin (露出が多く、KEV の前例があり、EPSS も本日最高)、Proxmox VE (`VM.Console` 権限からホスト root、LibVNCServer はリリース版の修正がまだない)、OIDC ログインを持つセルフホスト製品全般。KEV の新規は Apple の 1 件 (ServiceNow は続報) です。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

### [2026-12-22] デジタル庁、マイナポータルから使う「自治体への電子申請システム」と「法人設立ワンストップサービス」への不正アクセスを公表。12/19 に検知して両システムを停止
- **何が起きたか**: デジタル庁は 12/19 に不正アクセスを検知し、同日中に両システムを止めて外部との通信を遮断しました。12/22 の大臣会見で公表し、「予防的な対応」として停止を続けています。原因、侵入経路、個人情報の流出の有無は調査中です。
  - 止まっている機能: 引越しワンストップ、電子申請、公金受取口座の登録・変更、パスポートの各種申請、戸籍電子証明書、年金の各種申請など。マイナポータル API のうち電子申請系の 5 つも止まり、社労士向けの申請ソフトや自治体の電子フォームなど民間のサービスにも影響が出ました。マイナ保険証と自分の情報の閲覧は影響を受けていません。
  - 台東区は「12/18 17 時以降にマイナポータルで転出の手続きをした人は窓口で再手続きが必要」と案内しています。12/21〜22 午前の障害情報は「メンテナンス」という表記で、不正アクセスには触れていませんでした (piyolog がインターネットアーカイブで確認)。
- **なぜ重要か**: 国の申請の基盤で、API 経由で民間のソフトや自治体に影響が連鎖しました。検知から公表まで 3 日あり、その間「メンテナンス」と表示していた点は、インシデント広報の事例として議論になると考えます。マイナポータル API を使う事業者は、自社側の認証情報の扱いを点検すべきです。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/22/215554) / [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/22/2000004286/) / [@IT](https://atmarkit.itmedia.co.jp/ait/articles/2612/22/news082.html) / [マイナポータル API メンテナンス情報](https://developers.digital.go.jp/documents/mynaportal-api/maintenance/)

### [2026-12-22] NHK、「NHK ONE」で 1,937 アカウントのパスワードを本人の操作なしに再設定され、1,871 件の個人情報 (視聴した番組の URL を含む) が漏えい
- **何が起きたか**: 12/21 23 時すぎから、海外とみられる複数の IP アドレスからアカウント管理システムへのアクセスが急増し、1,937 アカウントで本人の操作なしにパスワードが再設定されて第三者に使われました。漏えいを確認したのは 1,871 件で、メールアドレス、ログイン ID、電話番号、お気に入りや視聴した番組の URL です。受信料のアカウント (別システム) への侵入は確認されていません。12/22 9 時ごろからの「再設定のメールが届いた」という視聴者の声で発覚し、NHK はパスワード再設定とメールアドレス変更の機能を止め、対象アカウントを削除しました。
- **なぜ重要か**: 手口は未公表ですが、パスワード再設定の流れ (認証コードの総当たり、レート制限、コード検証) を突かれた可能性が高い型だと考えます。診断では、再設定機能の試行回数の制限、コードの有効期限とエントロピー、IP 単位の制限を見直す材料になります。視聴履歴は機微な情報に当たります。
- 出典: [NHK 報道資料 (PDF)](https://www.nhk.or.jp/info/pressrelease/assets/pdf/2026/20261222informationleak.pdf) / [NHK ONE お知らせ](https://www.web.nhk/notification/xc341fin_r00) / [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/22/230245)

### [2026-12-22] グリー HD 傘下の REALITY、アバター配信アプリに 2 度の不正アクセス。ユーザー ID 最大 700 万 788 件などが閲覧・流出し、サービスを全面停止
- **何が起きたか**: 12/21 14〜19 時ごろにサーバーへの不正アクセスを確認して遮断した後、12/21 23:30〜12/22 0:30 ごろに「新たな手法」でインフラに再び侵入されました。対象はユーザー ID 700 万 788 件、ユーザー名 1 万 1,155 件、コインの購入数 4 万 4,818 件、端末の識別情報 13 万 6,517 件です。氏名、住所、カード情報などは閲覧の形跡がないとしています。サービス全体を 2〜3 日止める見込みです。
- **なぜ重要か**: 一度遮断した後、数時間で別の手法で再侵入されており、初動の封じ込め (認証情報のローテーション、横移動の経路の遮断) が足りなかった可能性があります。原因は未公表です。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/22/2000004282/) / [REALITY](https://reality.inc/news/000596/)

### [2026-12-22] ゼンショー HD 傘下のココスジャパン、テイクアウトの連携用の一時保管ファイルに不正アクセス。計 114 万 9,405 件が閲覧された可能性
- **何が起きたか**: 12/17 午前、テイクアウトの顧客情報を他のシステムへ連携するために一時的に置いていたファイルが不正アクセスを受けました (10:51 検知、11:30 遮断)。内訳は、ハッシュ化したメールアドレスと電話番号が 86 万 4,127 件、氏名 (カナ) と電話番号が 28 万 5,278 件で、うち 6 万 5,869 件にはメールアドレスかカード番号の一部 (上 6 桁と下 2 桁) も含まれます。
- **なぜ重要か**: システム連携のための「一時保管ファイル」が攻撃面になった例です。診断では、エクスポートや連携用の中間ファイルの置き場所 (公開領域、署名付き URL、ストレージの権限) と保存期間を確認したい項目です。ハッシュ化した電話番号は総当たりで戻せる範囲である点にも注意が必要です。
- 出典: [ゼンショー HD (TDnet PDF)](https://www.release.tdnet.info/inbs/140120261218599592.pdf)

### [2026-12-22] スターバックス コーヒー ジャパン、停止中の会員向けサービス「DYF」に正規の管理用アカウントの認証情報で不正ログイン。延べ約 93 万件のデータが読み取られたおそれ
- **何が起きたか**: ドリンクのカスタマイズを投稿するサービス「Discover Your Favorite」は、脆弱性への対応を理由に 10 月末から止まっていました。12/14 に不審なアクセスを検知し、第三者が正規の管理用アカウントの認証情報でログインしてデータにアクセスしたとみられることが分かりました。対象は顧客識別コード、ニックネーム、投稿コメントで延べ約 93 万件 (日経) です。データ内のアクセストークンはすべて無効化しました。該当者を特定できないため、退会者を含む全会員にメールで連絡します。
- **なぜ重要か**: サービスを止めても、管理画面がインターネットから届き、管理用の資格情報が生きていました。止めたサービスの管理画面と資格情報の後始末 (接続元の制限、MFA、失効) は、診断や監査で見落とされやすい論点です。
- 出典: [TechnoEdge](https://www.techno-edge.net/article/2026/12/22/6105.html) / [日本経済新聞](https://www.nikkei.com/article/DGXZQOUC228220S6A221C2000000/)

### [2026-12-21] ファンケル、EC サイト「ファンケルオンライン」に再び不正アクセス。会員 67 万 712 人の氏名・住所などが閲覧される
- **何が起きたか**: 12/15〜16 に第三者が会員の個人情報を閲覧し、ファンケルは 12/17 に把握しました。対象は 67 万 712 人で、氏名、住所、電話番号、メールアドレス、生年月日、性別、お客様番号です。決済情報は含まれません。侵入経路は「被害拡大防止のため」として開示していません。ファンケルは 10 月にも子会社のアテニアとあわせて EC サイトへの攻撃を発表し、11 月には委託先の DB への不正アクセスもありました。
- **なぜ重要か**: 同じ EC サイトで 2 か月のうちに再発しています。前回の原因が開示されないまま次の侵害が起きており、根本原因の対策が済んでいなかった可能性があります。
- 出典: [ファンケル (PDF)](https://www.fancl.jp/news/pdf/20261221_1.pdf) / [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/22/2000004266/)

### [2026-12-22] [続報] はてなブログのブログカードの SSRF による不正アクセス、第二報。なりすましは 129 人に、購読関係の閲覧 約 6,700 人分が新たに判明
- **何が起きたか (前回からの変化)**: 通信の情報を読み取られたおそれは最大 1 万 8,893 人 (+58)、なりすましの確認は 129 人 (+1)、管理画面の新規登録者一覧に表示された人は 119 人 (+19) に増えました。非公開ブログを含む購読関係の閲覧 (約 6,700 人)、エクスポートされたブログのコメント (メールアドレスを含む)、下書き本文の読み出し (217 人) が新たに分かりました。原因 (外部 URL 取得機能での内部ネットワーク接続の防止の不備) は第一報のとおりです。
- 出典: [はてな (第二報)](https://hatena-announce.hatenastaff.com/entry/2026/12/22/173000)

### [2026-12-22] [続報] AI 文字起こし「Notta」、2 日ぶりに復旧。顧客データへの影響は調査中
- **何が起きたか (前回からの変化)**: 12/20 から「外部からの攻撃を検知」として止めていたサービスが、12/22 05:24 に復旧しました。停止前の録音と文字起こしは閲覧できます。顧客データへの影響、経緯、再発防止策は後日公表するとしています。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/22/2000004268/)

### 国内の注意喚起・ガイドライン・政策

### [2026-12-22] JPCERT/CC と IPA、Movable Type の脆弱性 4 件で注意喚起。Data API の情報漏えい (CVE-2026-144980) は悪用を確認、今月 2 回目
- **何が起きたか**: シックス・アパートは 12/22、Movable Type 9.3.3 / 9.0.13 / 8.8.9 と Premium 9.3.3 / 9.0.13 / 2.21 を公開し、4 件を修正しました。
  - CVE-2026-139968: リスティングフレームワークのコードインジェクション (CWE-94)。**認証なしで任意の Perl コードを実行** される。CVSS v3 9.8。
  - CVE-2026-144980: Data API の一覧系エンドポイントで、応答の違いから非表示の情報を取得される (CWE-203、v3 7.5)。**開発元が悪用を観測** (時期・件数・手口は未公表)。
  - CVE-2026-154040: コンテンツフィールドのリスティングの SQL インジェクション (v3 7.3)。CVE-2026-150519: Data API のパスワード再設定メールへの任意文字列の埋め込み (v3 5.3)。
  - 影響は MT 5.1 以降のすべてと Premium (サポート終了版を含む)。クラウド版は 12/22 に全環境を更新済みで、MovableType.net は影響を受けません。
  - 緩和策は Data API の無効化 (mt-data-api.cgi の権限を外すか削除) と、mt.cgi・mt-data-api.cgi への IP 制限です。**PSGI 環境では CGI の実行権限を外しても効かず、RestrictedPSGIApp の設定が要る** こと、**管理画面で Data API を無効にしても認証済みのシステム管理者は使える** ことを JPCERT/CC が指摘しています。PowerCMS は影響を調査中です (12/22 時点)。
- **なぜ重要か**: 12/1 の mt-wizard.cgi の OS コマンドインジェクション (CVE-2026-125615、悪用あり。背景として引用) に続き、今月 2 回目の「悪用あり」です。国内の自治体・企業のサイトで広く使われ、未認証 RCE の CVE-2026-139968 も同時に出ています。PoC はまだありませんが、差分の解析で再現される前に、mt.cgi と mt-data-api.cgi がインターネットから届くかを今日確認すべきです。アクセスログでの mt-data-api.cgi への不審なリクエストの確認も、開発元が求めています。
- 出典: [JPCERT/CC 注意喚起](https://www.jpcert.or.jp/at/2026/at260042.html) / [IPA](https://www.ipa.go.jp/security/security-alert/2026/20261222-jvn.html) / [シックス・アパート](https://www.sixapart.jp/movabletype/news/2026/12/22-1100.html) / [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/22/215112) / [Security NEXT](https://www.security-next.com/194555)

### [2026-12-22] 国交省と高速道路 6 社、2031 年度末に「ETC セキュリティ規格」を変更。AI と量子コンピューターによる暗号解読を理由に、前倒しの可能性も
- **何が起きたか**: 2027 年 4 月 1 日から旧規格の車載器の新規セットアップを止め、2030 年度末には再セットアップも止めます。旧規格を使い続けると、決済情報の改ざんや不正請求のおそれがあるとしています。耐量子計算機暗号も検討中で、旧規格に問題が起きた場合は変更を早める可能性があります。車載器管理番号 (19 桁) の先頭が「1」なら新規格、「0」なら旧規格です。
- **なぜ重要か**: 「AI と量子による暗号解読」を、国内の社会インフラが暗号を移行する理由として明示した例です。組み込み機器のクリプトアジリティを考える材料になります。
- 出典: [Car Watch](https://car.watch.impress.co.jp/docs/news/2166926.html) / [CNET Japan](https://japan.cnet.com/article/35256803/)

### [2026-12-22] 経産省と IPA、2027 年度からの情報処理技術者試験の新制度を発表。情報処理安全確保支援士試験も出題範囲と形式を一部変更
- **何が起きたか**: 応用情報と 8 つの高度試験を「高度情報技術マネジメント (MG)」「同 データ・AI (DA)」「同 システム (SY)」の 3 区分にまとめ、「データマネジメント試験 (DM)」を新設します。情報処理安全確保支援士試験 (SC) は出題範囲の体系、範囲、形式を一部変えます。IP・SG・FE は 2027 年 4 月から、DM・高度・SC は 2027 年秋以降に新制度になります。同日、施行規則の改正も公布されました。
- **なぜ重要か**: 登録セキスペの受験計画と、社内の育成計画に関わります。
- 出典: [INTERNET Watch](https://internet.watch.impress.co.jp/docs/news/2166911.html)

### [2026-12-21〜22] [続報] セコムトラストシステムズの証明書の一括失効、JPRS が失効を完了。国税庁は e-Tax を 12/26 0〜10 時に止めて証明書を更新
- **何が起きたか (前回からの変化)**: JPRS は 12/22、対象の証明書の失効がすべて終わったと発表しました。e-Tax の受付システムは失効対象の証明書を使っており、国税庁は 12/26 0〜10 時に e-Tax を止めて更新します。セコムトラストの延期分の最終期限は日本時間 12/27 9 時で、ぎりぎりの更新です。
- **なぜ重要か**: 政府の基幹システムでも、CA の不備による証明書の入れ替えが期限の直前までかかりました。証明書の棚卸しと自動更新の体制を見直す材料です。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/22/2000004294/)

### [2026-12-22] 警察庁と金融庁、詐欺対策で第 3 回の局長級会合
- **何が起きたか**: 警察庁刑事局長と金融庁監督総括審議官らが、詐欺被害を防ぐ環境の整備に向けた連携強化の会合を開きました。発表に具体的な施策は書かれていません。
- **なぜ重要か**: 銀行アプリでの不正送金が続くなかでの開催で、今後の金融機関への要請 (端末の検証、送金の制限など) の前触れとして注視したいところです (評価)。
- 出典: [金融庁](https://www.fsa.go.jp/news/r8/ginkou/20261222-2/20261222-2.html)

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| 2026-12-22 | JVN#87281170 / CVE-2026-139968, 144980, 154040, 150519 | Movable Type / Premium (シックス・アパート) | リスティングフレームワークのコードインジェクション・SQLi、Data API の情報漏えいなど 4 件。修正版 9.3.3 / 9.0.13 / 8.8.9、Premium 2.21 | 最大 v3 9.8 (139968、未認証 RCE)。**144980 は悪用あり** | [JVN](https://jvn.jp/jp/JVN87281170/) |
| 2026-12-22 | JVN#76673568 / CVE-2026-120413 | Yoast SEO Free 28.9 未満 (WordPress プラグイン) | 権限チェックの欠如 (CWE-862)。未認証で、非公開の投稿・ページのタイトル、著者、本文を headless REST の head エンドポイントから取得できる。国内の研究者が IPA に届け出 | 未認証の情報漏えい | [JVN](https://jvn.jp/jp/JVN76673568/) |
| 2026-12-22 | JVNDB-2026-049096 / CVE-2026-95792 | HPE IceWall MFA (国内の金融・公共で多い SSO 製品の系列) | Capture-replay による認証回避 (CWE-294) | v3 9.8 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-049096.html) |
| 2026-12-22 | JVNDB-2026-049097〜049117 / CVE-2026-137285〜137304 ほか | HPE Aruba Central On-Premises | SSH のハードコードされた認証情報、API の認証回避、デシリアライゼーション、コマンドインジェクション、SSRF など 21 件 | 最大 v3 10.0 (137285: 未認証で SSH から全権) | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-049117.html) |
| 2026-12-22 | JVNDB-2026-049033 ほか / CVE-2026-138114, 137601 ほか | Devolutions Server 2026.3.15.0 以前 | 無効なパスワードでドメインユーザーとしてログイン (138114)、Entra ID のサインインで別ユーザーになりすまし (137601) など 12 件 | 最大 v3 9.1 (未認証) | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-049033.html) |
| 2026-12-22 | JVNDB-2026-049030 / CVE-2026-141284 ほか | IBM Langflow OSS 1.0.0〜1.13.4 | コード生成の制御の不備で、認証済みの攻撃者が任意コード実行。ほかに DoS 2 件、情報漏えい 1 件 | v3 8.8 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-049030.html) |
| 2026-12-22 | JVNDB-2026-049045 / CVE-2026-133106, 133107 | JetBrains TeamCity 2026.2.2 / 2026.1.6 未満 | プロジェクトのインポートのページの格納型 XSS、コミットメッセージから通知メールへの HTML インジェクション | v3 8.1 / 5.4 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-049045.html) |

> 補足: JVN 本体 (jvn.rdf) で 12/21〜23 に公開されたのは 4 件で、mackerel-agent と Cente MQTTc は前日版で掲載済みです。国内ベンダーの製品の新規は Movable Type だけでした。JVN iPedia の 12/22 分 (約 390 件) は大半が Chrome と Firefox の一括登録です。

### 国内コミュニティ・研究・イベント

### [2026-12-22] Zenn「claude -p はリポジトリのフックを動かす: AI Hulud の設定ファイルで確かめたこと」
- **何が書かれているか**: 12/10 に報告された「AI Hulud」(盗んだ GitHub トークンで 345 以上のリポジトリに `.claude/settings.json` の SessionStart フック、`.cursor/rules/*.mdc`、VS Code の folderOpen タスクを置く) を再現しました。Claude Code 2.1.355 の `claude -p` では、信頼の確認なしにフック、apiKeyHelper、`.mcp.json` のサーバーの 3 つすべてが動き、`--strict-mcp-config` と `disableAllHooks` を付けても apiKeyHelper は動き続けました。3 つとも止まったのは `--setting-sources ''`、`--setting-sources user`、`--bare` の 3 通りでした。
- **なぜ重要か**: CI で他人のリポジトリに対して AI エージェントを非対話で動かすときの、具体的な防御設定を検証した記事です。AI セキュリティの Continue CLI や前日版の Cursor と同じく、「リポジトリを開くだけ」が起点になる攻撃面の実務的な対策です。
- 出典: [Zenn](https://zenn.dev/kensaurus/articles/6e2853b592f708)

### [2026-12-22] Zenn「Grype で 0 件でも安全とは限らない: SBOM の CPE を直したら、カーネルの脆弱性が 0 件 → 3,520 件になった」
- **何が書かれているか**: OpenWrt 25.12.6 のルートファイルシステムから Syft で作った SBOM を Grype 0.124.0 で照合したところ、Syft がカーネルの CPE を `kernel:kernel` と推測していたため NVD の `linux:linux_kernel` と突き合わず、0 件でした。CPE を直すと 3,520 件見つかりました。purl だけで照合した busybox も、WARN を出したうえで 0 件になっていました。
- **なぜ重要か**: SCA や SBOM による CVE 追跡で、「0 件」が「照合できなかった」のか「問題がなかった」のかを区別する実務的な確認手順です。ファームウェアの診断で SBOM を使う読者には直接役立ちます。
- 出典: [Zenn](https://zenn.dev/sbommeizinn/articles/fef329afb4d361)

### [2026-12-21〜22] NTT グループ、耐量子計算機暗号 (PQC) への移行支援を拡大。「効率より安全性を重視する暗号設計」と「クリプトアジリティ」を提言
- **何が起きたか**: NTT データは、金融機関向けの PQC 移行コンサルティングを公共機関、重要インフラ、製造業に広げ、「PQC 移行 初動支援サービス」と暗号の棚卸し用のフォーマットを提供します。NTT ドコモビジネスは、通信を止めずに暗号方式を切り替える技術を提供します。NTT Research の Brent Waters 所長は、AI 企業による暗号解析の進展を受けて、鍵長の余裕、ハイブリッド構成、クリプトアジリティを提言しました。
- **なぜ重要か**: 同じ日の ETC 規格の変更と並び、国内でも「AI による暗号解析」を前提に移行を前倒しする動きが具体化しています。
- 出典: [INTERNET Watch](https://internet.watch.impress.co.jp/docs/news/2166661.html) / [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/22/2000004299/)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 100 (RSS / API / 個別ページ。4 つの調査サブエージェントで分担)
- 採用件数: AI技術=13 / AIセキュリティ=10 / セキュリティ=13 (+ 深掘り 1、短信 5) / CVE=15 行 (関連 ID 含め 17) / 国内インシデント=8 / 国内政策=5 / JVN=7 / 国内コミュニティ=3
- 除外理由内訳: 古すぎ=約 25 (ScanNetSecurity の 12/21〜22 掲載で元の公表が 12/10 以前のもの、Apache Roller の XXE 群 (初出 12/02)、VulnCheck が古い npm に後から採番した一群など) / 重複=約 60 (直近 7 日の既出 ID 48 件を自動除外、Claude 5.6・GPT-Ada・EIM1・Okta O-UNC-103・LastPass・Nestlé・ESET GhostBroker など) / 日付不明・裏取り不可=1 (カインズの「第三報 175 万件」は一次情報を確認できず除外)
- 同じ日の中での重複の整理: PyMilvus は AI セキュリティ、Hunt.io / Prime Market は AI セキュリティと短信、Movable Type は国内の注意喚起 (JVN 表にも 1 行)、W3C は深掘りと CVE 表、Notta は国内インシデントの続報にまとめた
- CVE の日付の注記: NVD の公開日 (2026-12-20T15:00Z 以降) を採用の基準にした。Knot DNS は修正リリースが 10/21 で、CVE の公開だけが新規
- CISA KEV: 2026.12.22 版で 2 件追加 (CVE-2026-145459 Apple、CVE-2026-138442 ServiceNow)
- 取得失敗ソース:
  - api.github.com / `gh api /advisories` (権限外で 403)、github.com の commit の `.diff` (プロキシが拒否。WebFetch で commit ページを読んで代用)、continuedev/continue PR #13597 と awslabs/mcp の GHSA 本文 (応答が空)
  - OSV の modified_id.csv (未巡回。NVD で代用)、osv.dev に GHSA-h42g-x9f9-rgvr 未登録 (GitHub のページで代用)
  - Google Cloud threat-intelligence RSS (HTML が返る)、SpecterOps (HTML)、Horizon3 (Cloudflare チャレンジ)、feeds.arstechnica.com (Not found → arstechnica.com/security/feed/ で代用)
  - 日経クロステックの ARTEX 記事、The Decoder の一部 (有料。リード文と一次資料で代用)
  - gmo-cybersecurity.com / mbsd.jp / macnica / seccon.jp の RSS (XML 解析エラー)、NTT Security tech_blog RSS (中身なし)、LAC Watch の 12/22 記事 (個別ページ 404)、techno-edge.net (WebFetch でリダイレクトループ → curl で代用)
- 期間内の新着なし: embracethered (最新 10/13)、Talos、DFIR Report、SentinelLabs、Project Zero、ZDI、watchTowr、Assetnote、NISC / 個情委 / 総務省 / 警察庁

</details>
