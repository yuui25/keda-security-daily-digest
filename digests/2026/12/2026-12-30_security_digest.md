# KEDA Daily Digest — 2026-12-30 (JST)

> 採用範囲: 公開日 2026-12-28 〜 2026-12-30
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

- **全体**: 年末の 12/28〜29 (米欧時間) は、**クラウド事業者自身の侵害の公表** が続きました。Citrix は、デバイス管理の SaaS「Citrix Endpoint Management (CEM)」が 12/24 に侵害され、顧客データが持ち出されたと公表しました。侵入口は、11/18 に KEV 入りしていた Apache Axis 1.4 の既知の脆弱性 (CVE-2026-90436) です。Google も、Gemini 4 Hydrogen / Carbon のコードのコピーが、テスト環境から 12/24〜25 に盗まれたと公表しました。
- **AI セキュリティ**: ByteDance の AI エージェント「UI-TARS」の MCP サーバーの未認証 RCE (CVE-2026-81735、CVSS 10.0) が悪用されています。GitHub では修正済みですが、修正は npm に出ないままプロジェクトがアーカイブされました。同じ日に NVD は、Pulumi の MCP サーバーの「全インターフェイスで待ち受け、認証なし」の脆弱性 (CVE-2026-82515) も公開しています。**MCP サーバーの「HTTP モードでの認証の欠如」** は、もう単発の事例ではなくバグクラスとして扱うべき段階に来ていると考えます。
- **インフラの脆弱性**: Linux カーネルでは、リモートからのメモリ破壊 (ConfusedTCP、CVE-2026-157840) と、IPv6 のファイアウォールの回避 (BunkerBuster、CVE-2026-157642) が同じ日に話題になりました。QEMU の VM エスケープ (CVE-2026-137688) では、netcup が顧客の VPS の電源を強制的に入れ直すと告知しています。いずれも主要ディストリビューションの修正は出そろっていません。
- **続報**: HaloPSA の Halo2Shell に CVE-2026-160777 が採番され、原因が「Slack のインポート用フラグで匿名のリクエストが信頼される」ことだと分かりました。PaperCut は修正版 (26.0.8 / 25.0.15) を出しました。Ansible Galaxy については、StepSecurity が「取り込み処理の ansible-doc がアップロードされた Python を実行した」とする解析を公開しています。
- **国内**: NHK によると、小学館が「小学館 ID」などへの不正アクセスで約 228 万人分の個人情報が漏えいした可能性を発表しました。トレジャー・ファクトリーも、2 つの EC サイトの決済画面の改ざんで約 1,900 件のカード情報などが漏えいしたおそれがあると発表しています。イオンネットスーパーは 12/29 時点でも復旧のめどが立っていません。民間の集計では、2026 年の国内の漏えい件数は 8 億 7,000 万件を超えました。
- **今日まず見るべき 2 件**: (1) **Citrix CEM (深掘り)**。クラウド版の顧客は、通知を受けていなくても、CEM に設定したすべての秘密情報を再発行する必要があります。オンプレの XenMobile Server は、修正版が **Hotfix** の付いた版に限られる点に注意してください。(2) **UI-TARS / Pulumi の MCP サーバー**。社内や診断先で `@agent-infra/mcp-server-commands` と `@pulumi/mcp-server` を探し、HTTP モードで `0.0.0.0` に待ち受けていないかを確認します。

## 今日の深掘り

### Citrix のデバイス管理 SaaS「Citrix Endpoint Management」が、KEV 入りから 36 日後の Apache Axis 1.4 の既知の脆弱性で侵害される。全クラウド顧客に、AD / Entra ID の資格情報、VPN / Wi-Fi のパスワード、Apple の証明書の再発行を要請

- **概要**: Citrix (親会社は Cloud Software Group) は 12/28 (米国時間)、クラウドサービスの Citrix Endpoint Management (CEM、旧 XenMobile のクラウド版) に攻撃者が侵入し、12/24 に顧客データを持ち出したと公表しました。攻撃者は CEM のクラウドサーバー 1 台を乗っ取り、そこからサービスの資格情報、顧客の DB、バックアップに到達しています。Citrix は影響を受けた顧客には直接通知したとしていますが、社数は公表していません。**影響を受けた顧客については、暗号化されていた値も含め、サービスに保存されたすべての資格情報と鍵を「漏えいしたもの」として扱う** と説明しています。攻撃者の帰属は明らかにしていません。
- **技術的な中身**:
  - 侵入口は **CVE-2026-90436** です。サポートが終了した Apache Axis 1.4 の欠陥で、**サービスの認証チェックが走る前に、受信したリクエストで指定されたクラスを Axis が読み込んでしまう** ため、未認証でコードを実行できます (The Hacker News による説明)。CISA の評価は 9.8 で、EPSS は 12/29 時点で 0.995 です。
  - 持ち出された可能性がある情報は、顧客によって次のとおりです。ユーザー名、メールアドレス、携帯電話番号。**位置情報の履歴を含むデバイスの情報**。ディレクトリとゲートウェイの設定。CEM に設定した資格情報、トークン、証明書、鍵。
  - CEM には、サービスの外まで届く秘密情報が集まっています。**Active Directory / Microsoft Entra ID のアカウント (LDAP のバインド用のサービスアカウントを含む)**、ポリシーで端末に配る Wi-Fi / VPN のパスワード、Apple のデバイス管理用の APNs 証明書と VPP / DEP のトークンです。
  - Citrix はクラウド側で、攻撃者のアクセスの遮断、サーバーの隔離と新しいサーバーでの再構築、脆弱なコンポーネントの修正 (除去) を行い、自社が管理する鍵と証明書を入れ替えました。**顧客が自分で設定した秘密情報の入れ替えは、顧客の作業** です。
  - オンプレの **XenMobile Server でも CVE-2026-90436 の悪用が観測** されています。修正版は「10.15 Rolling Patch 15 **Hotfix**」と「10.16 Rolling Patch 10 **Hotfix**」以降です。12/8 に出た Hotfix なしの Rolling Patch のリリースノートにはセキュリティ修正が載っていないので、「RP15 だから大丈夫」とは言えません。Citrix は、オンプレの環境はクラウドのデータ窃取には関わっていないとしています。
- **背景・経緯** (以下は背景の引用です): Apache Axis プロジェクトは 11/6 の公表時点で、サポートが終了した 1.x 系の修正版は出さないとし、別の SOAP エンジンへの移行か自前でのパッチを勧めていました。Rapid7 は 11/13 に Atlassian Confluence Data Center への悪用を観測し、N-able N-central への攻撃との関連も指摘しています。CISA は 11/18 に KEV に追加し、連邦機関の期限を 11/21 としました。本ダイジェストでは 12/28 号で、RSA Authentication Manager の CT-KIP の Web サービスの RCE が同じ Axis 1 の欠陥と関連すると伝えています。Citrix の CEM への侵入は、KEV 入りから 36 日後、公表から 48 日後です。Citrix の通知には、自社サービスが影響を受けると把握した時期と、その間の防御策は書かれていません。
- **なぜ今これが重要か** (評価):
  - **「SaaS の運営者が、顧客と同じ速さで KEV に追随できていなかった」** 事例です。Axis 1.x のように「修正版が出ない EOL の部品」は、ベンダー製品の内部に埋もれやすく、SCA や SBOM にも出てこないことがあります。HaloPSA、N-central、RSA AM、Confluence、そして今回の CEM と、**SOAP / 管理 API を持つエンタープライズの Java 製品が同じ部品で次々に倒れている** 構図です。
  - MDM の SaaS が持つのは、**ディレクトリへのバインド用のアカウントと、全端末に配る VPN / Wi-Fi の資格情報** です。攻撃者が暗号化された値を復号できた場合、社内ネットワークへの入口をまとめて手に入れられます (Citrix は使用や復号の有無を明らかにしていません)。顧客にとっては、パッチではなく **鍵と資格情報の総入れ替え** のインシデントです。
  - 診断業務への影響: 顧客の資産の棚卸しでは、「Axis 1.x を内部に含む製品」をベンダー名ではなく **パスとレスポンスの特徴** で探す必要があります。年末年始は ASM の観点で Axis の痕跡を一斉に洗い出す好機だと考えます。
- **読者が今日できること**:
  - **CEM のクラウド版を使う組織 (通知の有無を問わず)**: Citrix の 7 項目に沿い、API キーとアクセストークン (Apple VPP / DEP を含む)、APNs 証明書、LDAP のバインド用のサービスアカウントと AD / Entra ID の資格情報、端末に配った Wi-Fi / VPN のパスワードを入れ替えます。**APNs 証明書は同じ組織名・同じ Apple ID で更新** します (別の Apple ID で更新すると端末の再登録が必要になります)。12/24 以降の登録端末と、CEM 経由で作成されたアカウントの不審な動きも確認してください。
  - **オンプレの XenMobile Server**: バージョン表記が「Hotfix」付きかを確認し、そうでなければ更新します。NetScaler の WAF のシグネチャ更新は緩和策で、パッチの代わりにはなりません。
  - **Axis 1.x の横断的な棚卸し**: `/axis/services/`、`/services/AdminService`、`?wsdl` への応答、レスポンスヘッダや SOAP の Fault に含まれる `Apache-Axis` / `org.apache.axis` の文字列で、社内と顧客の外部公開資産を洗い出します。ファイルシステムでは `axis-1.4.jar` / `axis.jar` を探します。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/citrix-says-hacker-stole-customer-data.html) / [SecurityWeek](https://www.securityweek.com/citrix-cloud-service-hacked-via-known-apache-vulnerability/) / [The Record](https://therecord.media/citrix-cyberattack-breach-cloud) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/citrix-urges-customers-to-rotate-api-keys-access-tokens-after-cloud-breach/)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-30] 情報の露出 (4): アカウントページの項目単位の確認漏れと、バックアップファイルからのソース露出を確かめる
- **種類**: 情報の露出 / バックアップファイル / IDOR
- **今日の範囲**: 「How to find and exploit information disclosure vulnerabilities」の Common sources 後半のうち「User account pages」と「Source code disclosure via backup files」の 2 節。
- **仕組みの肝**: どちらも「正面の入口は守られているが、脇の取り出し口は確認が抜けている」という構図。
  - **アカウントページ**: メールアドレス、電話番号、API キーなどが載る。自分のページしか見えないのが普通なので、それ自体は脆弱性ではない。Academy の例は `GET /user/personal-info?user=carlos` のように `user` パラメータで読み込む相手を決める形。
  - **ページ単位と項目単位の差**: 多くのサイトは、このパラメータを書き換えて他人のページを丸ごと開くことは防いでいる。しかし、登録メールアドレスのような **個々の項目を取ってくる処理** が、`user` とログイン中のユーザーの一致を確かめていないことがある。その場合、自分のページの中に他人の項目が表示される。Academy はこの先をアクセス制御と IDOR の章に回している。
  - **バックアップファイル**: `.php` のような拡張子のファイルは、要求してもサーバーが実行するので中身は返らない。ところがテキストエディタは編集中に一時バックアップを作り、ファイル名の末尾にチルダ (`~`) を付けるか、別の拡張子にする。その名前で要求すると、実行されずに **中身がそのまま返る** ことがある。
  - **ソースが読めると何が変わるか**: API キーやバックエンドの資格情報が直書きされていることがある。加えて、ソース無しではほぼ見つけられない種類の脆弱性 (Academy の例は安全でないデシリアライズ) を探せるようになる。
- **実例で見ると**: 米国インディアン事務局 (Bureau of Indian Affairs) の脆弱性開示プログラム (Bugcrowd、2026 年 1 月に開示)。IBM Maximo のログイン部品のバックアップ `login.jsp.bak` が、`*.bia.gov` のホストの `/maximo/webclient/login/` 配下でそのまま取得できた。報告者によると、認証の流れ、セッションとタイムアウトの扱い、ログインのパラメータ、内部のエンドポイントを含む JSP のソース全体が読めた。優先度は P3 で、事務局は「設定の誤りを直し、該当ファイルへのアクセスを止めた」としている。`.jsp` なら実行されるが `.jsp.bak` は静的ファイルとして返る、という今日の後半そのままの例。
- **自分の診断で試すこと**:
  - **プロフィール画面の裏のリクエストを分解する**: アカウント画面を開いたときの Proxy 履歴を見て、ページ本体とは別に項目を取りに行くリクエスト (メール、API キー、通知設定など) を拾う。ユーザーを指す値 (`user`、`id`、`username`) があれば印を付ける。
  - **項目単位で他人の値を指定する**: 検証用の 2 アカウントを用意し、A のセッションのまま、項目を取るリクエストだけ B の識別子に替える。ページ全体は拒否されるのに、項目の応答に B の値が返れば当たり。
  - **ソースファイルの別名を要求する**: 履歴に出た実行系のファイル名 (`.php`、`.jsp` など) に、末尾の `~` や `.bak`、`.old` といった控えの名前を付けて要求する。HTML ではなくコードの本文が `200` で返れば当たり。
  - **返ったソースを読む順番を決める**: 直書きの鍵・DB の接続情報、認証とセッションの処理、内部のエンドポイント名の順に見る。資格情報は使わず、ファイル名と該当行の存在だけを証跡にする。
- 出典: [Web Security Academy: How to find and exploit information disclosure vulnerabilities](https://portswigger.net/web-security/information-disclosure/exploiting) / [Bugcrowd (Mrinfinite): Server-Side Source Code Disclosure via .jsp.bak](https://bugcrowd.com/disclosures/bfb4f27e-af84-4f95-a29c-eee97f2b805d/server-side-source-code-disclosure-via-jsp-bak)

### [2026-12-30] 情報の露出 (5): 設定の不備 — HTTP TRACE の応答で、プロキシが足した内部ヘッダーを確かめる
- **種類**: 情報の露出 / 設定不備 / TRACE
- **今日の範囲**: 同ページの「Information disclosure due to insecure configuration」の節と、Burp の検出項目「HTTP TRACE method is enabled」の説明。
- **仕組みの肝**: 広く使われる第三者製品は設定項目が多く、意味を理解しないまま本番に出ると、診断用の機能がそのまま残る。
  - **設定不備の 2 つの型**: (1) 設定項目を実装者がよく理解していない第三者製品、(2) 本番でデバッグ用のオプションを切り忘れる。前回のデバッグデータの話の原因側に当たる。
  - **`TRACE` の働き**: 診断用の HTTP メソッド。有効だと、サーバーは **受け取ったリクエストをそのまま** 応答に書いて返す。
  - **なぜ漏れになるか**: 手元から送った内容が返るだけならたいてい無害。しかし間にリバースプロキシがあると、プロキシが足したヘッダーも一緒に返る。Academy が挙げるのは **内部の認証用ヘッダーの名前** が分かる場合。
  - **Burp の扱い**: 検出項目としての重大度は Information、分類は CWE-16 (Configuration)。`TRACE` で HttpOnly の cookie を読む昔の手口は、今のブラウザでは成立しないと明記されている。対処は本番で `TRACE` を無効にすること。
- **実例で見ると**: Adobe Experience Manager as a Cloud Service のサポート記事 (KA-21187)。ペネトレーションテストで「不要な `TRACE` が有効」が中リスクとして指摘され、`TRACE` の応答から元のホスト名と AEM のインスタンス名が読めた。原因は仮想ホストで `TRACE` が有効だったことで、ロードバランサーが足す `X-Original-Host` が応答に写っていた。対処は Apache の各 vhost に `TraceEnable off` を入れること。プロキシが足したヘッダーが返る、という Academy の説明どおりの形 (この記事は要約経由で確認した)。
- **自分の診断で試すこと**:
  - **メソッドを `TRACE` に替えて送る**: Repeater で通常の `GET` のメソッドだけを `TRACE` にする。`200` で、本文に送ったリクエストが写っていれば有効。`405` や `501` なら無効。
  - **送っていないヘッダーを探す**: 応答に写ったリクエストと、自分が送ったリクエストを Comparer で比べる。`X-Forwarded-*`、`X-Original-Host`、認証やユーザーを表す独自ヘッダーなど、**途中で足された行** が差分に出れば当たり。
  - **経路ごとに確かめる**: CDN や WAF 経由のホスト名と、直接届くホスト名や別の vhost で結果が変わる。既定の vhost だけ `TRACE` が残っていることがある。
  - **足されたヘッダーの使い道を確認する**: 見つけた内部ヘッダー名を、外から自分で付けて送ったときにアプリの挙動が変わるかを、許可された範囲で確かめる。変わるなら、情報の露出ではなくアクセス制御の所見として重大度を上げる。
- 出典: [Web Security Academy: How to find and exploit information disclosure vulnerabilities](https://portswigger.net/web-security/information-disclosure/exploiting) / [PortSwigger: HTTP TRACE method is enabled](https://portswigger.net/kb/issues/00500a00_http-trace-method-is-enabled) / [Adobe Experience League: HTTP Trace method contains instance information](https://experienceleague.adobe.com/en/docs/experience-cloud-kcs/kbarticles/ka-21187)

### [2026-12-30] 情報の露出 (6): バージョン管理の履歴 — 本番に残った `/.git` から、差分に書かれた秘密を確かめる
- **種類**: 情報の露出 / .git / ソース露出
- **今日の範囲**: 同ページの最後の節「Version control history」。これで情報の露出のトピックは読了。
- **仕組みの肝**: Git はプロジェクトのバージョン管理データをすべて `.git` というフォルダーに置くので、それごと本番に出ると履歴が丸ごと読める。
  - **入口**: 本番でこのフォルダーが公開されていると、`/.git` をたどるだけで届くことがある。
  - **読み方**: 生のファイル構造を手で 1 つずつ見るのは現実的でない。フォルダー全体を取得し、手元の Git で開いて履歴を読む。コミットログなどが手掛かりになる。
  - **何が取れるか**: ソースの全体が手に入るとは限らないが、差分を比べればコードの断片が読める。
  - **狙いどころ**: 変更された行に **直書きの機微なデータ** が残っていることがある。後のコミットで消した値も、履歴には残る。
- **実例で見ると**:
  - **Azure App Service (Linux) (MSRC、2021 年 12 月)**: Wiz の報告。コンテンツルートにファイルを置いた後で Local Git でデプロイすると、`.git` フォルダーがコンテンツルートに作られ、静的ファイルを返すアプリでは外から取得できた。PHP のイメージはルート配下の静的コンテンツをすべて返す設定だったので影響を受け、Microsoft は PHP のイメージで `.git` を返さないように直し、該当する顧客に通知した。Windows 版は IIS 上で動くため対象外。
  - **TomTom のフォーラム (HackerOne、2019 年 4 月の報告)**: `/.git` そのものは `403` だったが、`/.git/config` や `/.git/logs/HEAD` といった **配下のファイルは取得できた**。フォルダーの `403` だけ見て「守られている」と判断できない例。
  - **規模 (Security Affairs が伝える Mysterium VPN の調査、2026 年 2 月)**: `.git` を公開している IP は約 496 万、`.git/config` にデプロイ用の資格情報が残っていたものは 252,733 件 (約 5%)。
- **自分の診断で試すこと**:
  - **フォルダーではなく配下のファイルを要求する**: Repeater で `/.git/config` と `/.git/HEAD` を要求する。`/.git/` が `403` や `404` でも、こちらが `200` でテキストを返せば当たり。
  - **応答の中身で本物か見分ける**: `HEAD` はブランチを指す 1 行、`config` は設定の節が並ぶ形。トップページやエラーページが `200` で返っているだけの誤検知を除く。
  - **階層を変えて探す**: ルートだけでなく、アプリやテーマ、プラグインのディレクトリ直下にも置かれる。Proxy 履歴に出た主要なディレクトリごとに同じ 2 ファイルを要求する。
  - **取得は合意の範囲で、読むのは差分**: 全体の取得は対象と合意してから行う。手元の Git で履歴を開き、設定ファイルや認証まわりのコミットの差分を読む。`config` のリモート URL に資格情報が埋まっていないかも見る。
  - **証跡の残し方**: 見つけた秘密は使わない。ファイルのパス、コミットの識別子、該当行があることだけを記録し、報告では鍵の失効と再発行を勧める。
- 出典: [Web Security Academy: How to find and exploit information disclosure vulnerabilities](https://portswigger.net/web-security/information-disclosure/exploiting) / [MSRC: Azure App Service Linux source repository exposure](https://www.microsoft.com/en-us/msrc/blog/2021/12/azure-app-service-linux-source-repository-exposure) / [HackerOne (daniel_v): TomTom — Exposed Git Repo](https://vulners.com/hackerone/H1:541349) / [Security Affairs (Pierluigi Paganini)](https://securityaffairs.com/187674/security/nearly-5-million-web-servers-found-exposing-git-metadata-study-reveals-widespread-risk-of-code-and-credential-leaks.html)

<!-- bounty:end -->

## AI 技術・トレンド

### [2026-12-29] OpenAI の Codex Cloud が、iPhone / iPad アプリのライブプレビューに対応。Xcode を開かずにブラウザや iPhone 上で操作を試せる
- **何が起きたか**: The Decoder によると、OpenAI は Codex Cloud のクラウドタスクで作った iPhone / iPad アプリを、チャットの横のインタラクティブなプレビューで操作できるようにしました。対象は Codex Cloud を使える ChatGPT Plus / Pro / Business の利用者で、iPhone 上でもプライベートなリンクからアプリをインストールせずに開けます。Android と Apple Watch のアプリには対応していません。ビルド、署名、実機へのインストールには、引き続き Xcode のある Mac が必要です。
- **なぜ重要か**: コーディングエージェントが「書く」だけでなく「動かして見せる」ところまで、クラウドの中で完結するようになりました。プレビュー用の「プライベートなリンク」は、アカウントに紐づく実行環境への入口です。診断の観点では、共有範囲と有効期限の設計が新しい確認項目になると考えます。
- 出典: [The Decoder](https://the-decoder.com/openais-codex-cloud-brings-live-previews-of-iphone-and-ipad-apps-to-your-browser/) / [GIGAZINE](https://gigazine.net/news/20261229-codex-iphone-app/)

### [2026-12-29] Microsoft の実験: 大規模なコーディングで、AI エージェントに「リーダー」を置かず、必要に応じて仲間を自分で募らせたほうが良く、安く済む
- **何が起きたか**: The Decoder によると、Microsoft の研究者は、FFmpeg の再実装のような大きなプロジェクトで、エージェントのチーム編成を比べました。どのエージェントも欠けている役割を見つけたら別のエージェントを募れる、リーダーのいない編成のほうが成績が良く、コストも低かったとしています。リーダーを置いた編成では、音声のコードが欠けていると仲間が指摘しても、リーダーが担当を割り当てなかった例が報告されています。
- **なぜ重要か**: マルチエージェントの設計で一般的な「オーケストレーター + ワーカー」の構成が、最善とは限らないことを示す結果です。セキュリティ診断の自動化 (偵察・検証・報告の分担) でも、固定の分業より、穴を見つけた側が補う設計を検討する余地があると考えます。記事の大半は有料部分で、詳細な数値は確認できていません。
- 出典: [The Decoder](https://the-decoder.com/ai-coding-agents-work-better-and-cheaper-when-you-fire-their-boss-microsoft-tests-suggest/)

### [2026-12-28] 新ベンチマーク「Senior SWE-bench」: 指示が曖昧だとエージェントのコードは動かなくなるが、品質はほとんどモデル次第
- **何が起きたか**: ICLR 2027 で発表される Senior SWE-bench は、SWE-bench や SWE-Bench Pro が課題文にファイル名や関数名、原因のヒントまで書いている点を問題視し、熟練の開発者が受け取るような短い要件で評価します。課題文の長さの中央値は SWE-Bench Pro の 26% です。30 課題・5 モデルの実験で、設計や原因の調べ方のヒントを加えると、機能的に正しい解答の割合は平均 24.6 ポイント上がりましたが、コードの品質は 2.3 ポイントしか上がりませんでした。推論の設定を最低から最高に上げても、正しさは 11.6 ポイント上がる一方、品質は 0.9 ポイント下がっています。Anthropic の 3 モデルは、いずれも中間の推論設定で総合点が最も高くなりました。
- **なぜ重要か**: 「プロンプトを詳しく書けば動く」「推論を長くすれば良くなる」は正しさには効いても、品質 (読みやすさ、設計) にはほとんど効かないという結果です。AI に書かせたコードのセキュリティレビューでは、動作確認が通ることと設計の良し悪しを分けて評価する必要があります。品質の判定は Claude Sonnet 4.6 と GPT-5.4 による自動評価で、その点は割り引いて読む必要があります。
- 出典: [The Decoder](https://the-decoder.com/vague-prompts-are-holding-your-ai-coding-agent-back-new-benchmark-shows/)

### [2026-12-28] OpenAI が提案した「perplexity で AI 開発の速度を制限する」案に、METR の分析で盲点。GPT-4o と o1 の基盤モデルは同じ perplexity だった
- **何が起きたか**: TechCrunch によると、OpenAI のチーフサイエンティストの Jakub Pachocki 氏は 11 月、次の単語の予測の良さを示す perplexity を共通の上限として各社が合意し、研究のペースを抑える案を示しました。OpenAI は提案と合わせて、長年の社内の計測データも公開しています。一方、AI の評価団体 METR の予備的な分析では、推論能力に大きな差がある GPT-4o と o1 の基盤モデルが、事前学習の第 1 段階を終えた時点で同じ perplexity でした。
- **なぜ重要か**: 「能力を 1 つの数値で測って規制する」発想の限界を示す例です。推論やエージェントの能力の多くは事前学習の後の段階で伸びるので、perplexity の上限だけではサイバー攻撃の能力のような危険な能力を抑えられない可能性があります。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/28/openai-thinks-perplexity-could-help-put-a-speed-limit-on-ai-researchers-see-some-blind-spots/)

### [2026-12-29] OpenAI、2027 年前半の上場に向けて「ユーザー数より売上」へ。Brockman 氏が社内に、計算資源を効率よく使い売上に回すよう指示 (FT の報道)
- **何が起きたか**: The Decoder が伝える Financial Times の報道によると、OpenAI の Greg Brockman 社長は今月、社員に向けて「最も重要な指標は売上高で、それは効率で決まる」とし、計算資源を効率よく使って売上を生む用途に回す方針を示しました。OpenAI は 2027 年前半の上場を計画し、専用モデル、広告、自社チップ、クラウド事業者経由の販売の拡大で売上を伸ばすとしています。一部の投資家は、1.25 兆ドルとされる評価額や幹部の相次ぐ退社に懐疑的だと報じられています。
- **なぜ重要か**: 「無料の利用者を増やす」から「有料の用途で稼ぐ」への転換です。API の料金や無料枠、レート制限の見直しにつながる可能性があります。業務で OpenAI の API に依存する診断ツールは、コストの前提を見直す時期だと考えます。
- 出典: [The Decoder](https://the-decoder.com/openai-prioritizes-revenue-and-efficiency-over-user-growth-ahead-of-its-planned-ipo/)

### [2026-12-29] 「数学の大統一理論」ラングランズ・プログラムの一部を、AI を使って証明したとする匿名の公開。1,800 万行のコードと約 100GB のデータ
- **何が起きたか**: The Decoder によると、匿名の著者が、数論の問題を幾何的な対称性の問題に読み替えられる範囲を大きく広げたとする、AI 支援の証明を GitHub で公開しました。リポジトリには 1,800 万行のコードと約 100GB のデータが含まれています。MIT の数学者 Andrew Sutherland 氏が AI を使って独立に検証しており、今のところ誤りは見つかっていませんが、検証は続いています。著者について、SNS では Anthropic の数学者 Levent Alpöge 氏ではないかとの推測が出ていますが、確認はされていません。
- **なぜ重要か**: 12/27 の OpenAI の BSD 予想の主張に続き、AI による大規模な形式証明の主張が出ました。人が読み切れない規模の証明を「別の AI で検証する」という構図は、AI が書いた大規模なコードを AI でレビューする場面と同じ課題を抱えています (検証側の AI の盲点は誰が見るのか)。
- 出典: [The Decoder](https://the-decoder.com/someone-may-have-proved-part-of-the-grand-unified-theory-of-mathematics-with-ai/)

### [2026-12-29] トークンの消費は夏から 89% 増えたのに、支出は横ばい。「AI は 2027 年に使うのは安く、作るのは高くなる」(TechCrunch の展望)
- **何が起きたか**: TechCrunch は、夏以降にトークンの消費量が 89% 増えた一方、トークンへの支出全体は横ばいだったと伝えました。性能の高いオープンウェイトのモデルと効率の良い推論で、単価が下がったためです。同時に、GPU の価格上昇、供給不足、金利の上昇で、データセンターの建設のコストは上がっています。JPMorgan のアナリストは、生産性の効果は見えても投資の回収の定量化は顧客との会話でまだ難しいと書いています。
- **なぜ重要か**: 推論の単価の下落は、攻撃者にとっても「大量の試行を安く回せる」ことを意味します。防御側では、AI を使う診断の自動化のコストが下がる一方、GPU の確保を前提とするサービス (ネオクラウド) の事業継続性が新たなリスクになります。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/29/ai-will-get-cheaper-to-use-and-pricier-to-build-in-2027/)

### [2026-12-29] Nvidia、2026 年に 139 件の投資に参加 (PitchBook)。一方で株価はピークから約 40% 下落
- **何が起きたか**: TechCrunch によると、Nvidia は PitchBook の集計で 2026 年に 139 件の投資に参加しました (2025 年は 67 件、2024 年は 54 件。CVC の NVentures の分は含まない)。記事は、Jensen Huang CEO が中国のスパイと米政府が疑う女性と関係を持っていたとの報道を受け、株価が 10 月のピークから年末までに約 40% 下落し、Huang 氏が今月、議会で国家安全保障への影響について証言したと伝えています。それでも時価総額は約 3.4 兆ドルあります。
- **なぜ重要か**: AI の新興企業の資金の大きな出し手が揺らいでいます。2027 年の投資の姿勢が変われば、AI のスタートアップ (セキュリティ系を含む) の資金調達と事業継続に波及します。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/29/nvidias-ai-empire-a-look-at-its-top-startup-investments/)

### [2026-12-29] Google、12 月の AI 発表のまとめを公開。出力トークンを 4 割超減らした「Gemini Helium」、脆弱性発見用の「Gemini Titanium」など
- **何が起きたか**: Google は 12 月の AI の発表をまとめました。最高水準の知能のスコアを保ちつつ出力トークンを 40% 超減らしたとする Gemini Helium、競合の同クラスのモデルより検証済みの脆弱性を 5 倍見つけるとする Gemini Titanium、オブジェクト単位で画像を編集できる Nano Banana 3、マルチトラックの音楽を作る Lyria 4、音声と映像で同時に会話する Gemini Live Duplex 1 などを挙げています。いずれも 12 月中に発表済みのもので、まとめの公開が 12/29 です。
- **なぜ重要か**: 新規の発表ではありませんが、「効率 (出力トークンの削減)」と「サイバー (脆弱性発見)」が年末の Google の 2 本柱だったことが分かります。同日に Gemini 4 のコードの窃取を公表しており (AI セキュリティ欄)、攻めと守りの両面で Gemini が話題の中心でした。
- 出典: [Google Blog](https://blog.google/innovation-and-ai/technology/ai/google-ai-updates-december-2026/)

### [2026-12-29] The Verge のレビュー: Claude の Office スイート (ドキュメント、スプレッドシート、スライド) は「職場のスロップ化」への道筋
- **何が起きたか**: The Verge のレビュアーは、Claude のライブラリのタブにあるドキュメント、スプレッドシート、スライドの各ツールを 1 週間使いました。自分で書くことも、Claude に白紙を埋めさせることもでき、チャットからドキュメントを、ドキュメントからスライドをプロンプトで作れます。レビュアーは、チャットボットの中に Office のツールを置くことが、職場に AI が書いた中身の薄い文書 (スロップ) を増やす方向に働くと論じています。
- **なぜ重要か**: AI ベンダーが文書の作成と共有の場そのものを持つ流れです。セキュリティの観点では、機密文書の保存先と共有範囲、外部共有のリンクの管理が、AI ベンダーのプラットフォーム上に移ることを意味します。DLP や持ち出しの監査の対象に加える必要があると考えます。
- 出典: [The Verge](https://www.theverge.com/ai-artificial-intelligence/1058674/claude-docs-slides-office-suite-ai-slop)

### [2026-12-29] 国内: 創業 2 年半の ai& が「Tenstorrent のチップを世界で最も多く保有」。国内のデータセンターで主権 AI の基盤を提供
- **何が起きたか**: ITmedia ビジネスオンラインによると、2024 年 8 月創業の ai& (エーアイアンド) は、国内のデータセンターに Tenstorrent のチップによる AI 基盤を構築し、自社開発のアプリケーションと組み合わせた推論プラットフォーム「ai& inference」を提供しています。同社の Ben Bennett CEO は「Tenstorrent のチップを世界で最も多く持っているのは恐らく当社」と述べ、Tenstorrent も 6 月の発表で「最大の顧客は ai&」としています。同社は 3 月に 3,000 億円の資金を確保したとしています。
- **なぜ重要か**: NVIDIA 以外のチップで国内に推論の基盤を作る動きです。官公庁や重要インフラが「データを国外に出さない AI」を求める流れの受け皿になる可能性があります。新しいハードウェアとソフトウェアの組み合わせは、脆弱性の情報や診断の知見がまだ少ない領域でもあります。
- 出典: [ITmedia ビジネスオンライン](https://www.itmedia.co.jp/business/articles/2612/29/news014.html)

## AI セキュリティ

### [2026-12-29] ByteDance の AI エージェント「UI-TARS」の MCP サーバーの未認証 RCE (CVE-2026-81735、CVSS 10.0) が悪用される。GitHub では 7/1 に修正済みだが npm には出ないまま、11/9 にアーカイブ
- **何が起きたか**: Pluto Security によると、UI-TARS-desktop に同梱の MCP サーバーは、HTTP モードで起動すると **すべてのネットワークインターフェイスで待ち受け、認証を一切求めません** (ドキュメントには既定で localhost に bind すると書かれていました)。`run_command` や `run_script` といったツールを公開しているので、到達できれば誰でもサーバーを動かすユーザーの権限で任意のコマンドを実行でき、filesystem サーバーでは設定したディレクトリのファイルを読み書きできます。ByteDance は 7/1 に GitHub で修正しましたが、npm の `@agent-infra/mcp-server-commands` と `@agent-infra/mcp-server-filesystem` (1.2.29) には反映されていません。CVE 公開 (8/27) から 12/26 までに、npm でそれぞれ 11,481 回、12,721 回ダウンロードされています。VulnCheck は 12/26、自社のカナリアのネットワークで悪用の試みを観測し、自社の KEV に追加しました。
- **追加の欠陥**: Pluto は、localhost でしか待ち受けないサーバーにも、**Host ヘッダを検証しないための DNS rebinding** でコマンドを実行できる別の欠陥 (GHSA-h392-jwjc-v348、CVSS 9.6、未修正) を報告しています。両方を連鎖させ、1 台の公開サーバーを足場に、修正済みのサーバーを持つ別の端末にまで入れたとしています。悪用が進行中のため、攻撃経路の詳細は伏せられています。
- **なぜ重要か**: 「上流は直したが、配布物には出ていない」「アーカイブされて今後も直らない」という、OSS の AI ツールの典型的な放置のパターンです。MCP の TypeScript SDK も 2025 年 12 月に、HTTP サーバーで DNS rebinding の保護が既定で無効だと公表しています (CVE-2025-66414、背景の引用)。CircleCI の MCP サーバー (CVE-2026-95855) と jupyter-mcp-server (CVE-2026-77359) にも同種の欠陥が見つかっており、**MCP サーバーの診断では「bind 先」「認証」「Host / Origin の検証」の 3 点を必ず確認すべき** だと考えます。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/hackers-exploit-cvss-100-bytedance-ui.html) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/hackers-exploit-critical-rce-flaw-in-bytedance-ai-agent/)

### [2026-12-29] Google、Gemini 4 Hydrogen / Carbon のコードのコピーを盗まれたと公表。12/24〜25 に、従業員の資格情報に関わる脆弱性を突かれ、単独のテスト環境に侵入される
- **何が起きたか**: Google のセキュリティエンジニアリング担当 VP の Heather Adkins 氏と、Google Cloud の CISO の Chris Betz 氏は 12/29、Gemini のモデルを置いた単独のクラウドのテスト環境に、12/24〜25 に侵入があったと発表しました。攻撃者は「従業員の資格情報に関わる脆弱性」を突き、一般に提供中の 2 つのモデル Gemini 4 Hydrogen と Gemini 4 Carbon のバージョンのコードのコピーを取得しました。Google は、モデルの改ざん、内部者の関与、顧客・利用者・学習データへの不正アクセスの兆候はなく、未発表の次世代モデルを含む他のモデルへのアクセスも確認していないとしています。脆弱性の詳細や攻撃者は明らかにしておらず、法執行機関と調査中です。親会社の Alphabet は SEC に 8-K で届け出ています。
- **なぜ重要か**: Google は「AI のモデルのコードを入手・蒸留・持ち出そうとする試み」が自社と他の AI 企業に対して多数あると述べています。フロンティア AI のラボそのものが攻撃者の主要な標的であることを、大手が公式に認めた形です。「テスト環境」「従業員の資格情報」という組み合わせは、本番より統制が緩い周辺環境から重要資産に届く、典型的な侵入経路でもあります。
- 出典: [Google Blog](https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/) / [The Record](https://therecord.media/google-gemini-cyberattack-ai) / [The Hacker News](https://thehackernews.com/2026/12/google-confirms-hackers-stole-gemini-4.html)

### [2026-12-28〜29] [続報] Anthropic の端末の指紋取得モジュール「Umber Finch」: 実験期間は 12/15〜27、対象は個人向けプランの 10% 未満。モバイル版のコードは今後の更新で削除
- **前回 (12/29 号) から変わったこと**: BleepingComputer によると、Anthropic は、このモジュールが **12/15〜27 に行った不正対策の実験** の一部で、Free / Pro / Max / Ultra の利用者の 10% 未満が対象だったと説明しました。Team、Enterprise、API、Claude for Government、Claude Code の端末版の利用者は対象外です。集めたのは、マシン ID、ハードウェアのシリアル番号、TPM の公開鍵、CPU / RAM / GPU / ディスクの型番、OS の版、ディスクの暗号化とウイルス対策の状態、VPN / プロキシの使用、リモートアクセスと組織の端末管理の有無、端末の識別情報を偽装するツールの有無です。同社は「テストに必要な範囲より広く、集めていないデータにもアクセスできるコードだった」と認め、法的に保持が必要なものを除いて削除中としています。iOS / Android 版でも無効化済みで、今後の更新でコードを削除します。
- **未確認の情報**: Reddit の r/ClaudeAI には、「Glistening Summit」という別の指紋取得の仕組みがあるとの投稿が出ていますが、Anthropic の説明や報道による裏付けはまだありません。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/anthropic-says-hidden-claude-code-data-collector-impacts-10-percent-of-users/) / [The Hacker News](https://thehackernews.com/2026/12/anthropic-removes-hidden-claude-desktop.html) / [ITmedia](https://www.itmedia.co.jp/news/article/2612/29/2000004472/)

### [2026-12-28] LiteLLM を狙う 2 つの攻撃: React2Shell で入った Next.js から LiteLLM のマスターキーを盗み「予算 100 万ドル」の仮想キーを発行。外からは 8 か月前の SQLi の修正コミットを読んでブラインドで認証情報を抜く
- **何が起きたか**: Lupovis によると、1 つ目の攻撃者はトルコの企業の Next.js のフロントエンドを React2Shell (CVE-2025-55182) で侵害し、同じ Kubernetes クラスタの LiteLLM に内側から到達しました。アプリの環境変数からマスターキーを取り出し、予算 100 万ドルの不正な仮想キーを作ったうえで、Infisical のシークレットマネージャで Anthropic、OpenAI、Gemini、Replicate、ElevenLabs の 9 つの有効なキーを確認し、Gmail、Drive、App Store Connect、財務の DB にまで進んでいます (53 段のペイロード)。2 つ目の攻撃者は、インターネットに公開された LiteLLM に対し、修正済みの SQL インジェクション (CVE-2026-42208) の修正コミットを読んで、`LiteLLM_CredentialsTable` から暗号化されたプロバイダの認証情報を 1 文字ずつ抜き出しました。12/21 には、`/mcp-rest/test/connection` に `"transport":"stdio"` と Python のワンライナーを送る、CVE-2026-42271 (8.7、悪用中) と一致する試みも観測されています。Shodan では、タイトルに「LiteLLM」を含むホストが 7,795 台あり、日本は 326 台です。
- **なぜ重要か**: Lupovis は「LiteLLM の保存時の暗号化は両方で機能したが、1 件目では意味がなかった。同じ鍵がアプリから読めるシークレットマネージャと環境変数にあったからだ」と指摘しています。AI ゲートウェイの診断では、ゲートウェイ単体の脆弱性より、**同じ名前空間のアプリからマスターキーに届くか** を見るべきだと考えます。12/29 号の Broadcom の観測 (Mooncrack) と同じテーブル名が狙われています。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/react2shell-attacker-steals-litellm.html)

### [2026-12-29 (UTC)] Embrace The Red: Claude Code で Azure Arc の SQL Server 拡張を調べ、トークンの署名の未検証、全オリジン許可の CORS、蓄積型 SQLi を連鎖。Web ページから任意の T-SQL を実行 (CVE-2026-62895)
- **何が起きたか**: Johann Rehberger 氏は、Azure Arc の SQL Server 拡張が LocalSystem で動かす `SqlServerExtension.Service.exe` の、ローカルの OData の管理 API (`https://127.0.0.1:17426/odata`) を Claude に解析させました。認証のコードは、アクセストークンの発行者、対象、有効期限は検証していましたが、**署名を検証しておらず**、トークンを偽造できました。さらに CORS が `AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader()` で、利用者が訪れた任意の Web サイトからこの API を呼べ、蓄積型の SQL インジェクションと組み合わせると、サービスアカウントとして任意の T-SQL を実行できました。5 月に MSRC に報告し、9 月に修正されています (公表済みの CVE の詳細の解説)。
- **なぜ重要か**: 修正は 9 月で新規の脆弱性ではありませんが、**「localhost の管理 API + 緩い CORS + 署名の検証漏れ」** は、エージェントやローカルの MCP サーバーにもそのまま当てはまる攻撃面です。著者は、AI に「Web からの攻撃は可能か」と聞くだけで CORS の設定を見つけたと書いており、AI を使う診断の実例として参考になります。
- 出典: [Embrace The Red](https://embracethered.com/blog/posts/2026/hacking-azure-arc-sql-server-extension-with-claude/)

### [2026-12-29] Amazon の「Health AI」に、英語のプロンプトで「運営者の権限がある」と思い込ませ、自身のコードと患者データの漏えいにつながりうる欠陥を説明させる (FT の報道)
- **何が起きたか**: The Decoder が伝える Financial Times の報道によると、テルアビブの Rein Security は、One Medical と Amazon Pharmacy で提供される Health AI に、平易な英語のプロンプトで運営者の権限があると信じ込ませました。アシスタントは自身のコードを説明し、ID 番号を含む患者データが漏れうる欠陥を指摘したとされます。更新後も言い回しを変えると同様の応答が得られたといいます。Rein は Amazon に報告し、Amazon は修正して少額の報奨金を払いました。Amazon は「主張は発見を大きく誤って伝え、誇張している」とし、可能性のある筋書きを述べただけで、安全策が患者データの漏えいを防いだはずだとしています。ただし、その情報を共有すべきではなかったことは認めています。
- **なぜ重要か**: 「自分は管理者だ」と名乗るだけで内部情報を話すのは、LLM の権限の境界がプロンプトの中にしかない典型例です。医療のように規制の厳しい分野でも起きています。LLM 製品の診断では、システムプロンプトや内部の構成の聞き出しを、単なる情報の露出ではなく「次の攻撃の地図」として評価すべきだと考えます。
- 出典: [The Decoder](https://the-decoder.com/amazons-health-ai-points-out-potential-security-flaws-in-its-own-code/)

### [2026-12-29] AI エージェントによる攻撃は「うるさく、予測でき、防げる」: デコイの Defused の CEO が見分け方を説明。SOC の自動対応も 1 年で 9% → 40% に
- **何が起きたか**: Help Net Security のインタビューで、Defused の Simo Kohonen CEO は、デコイを攻撃する AI エージェントの特徴を挙げました。User-Agent が `authorized-test-run/1.0` のような同じ書式になる、`zzzz_123_notexist` のような似た書式のパスを探る、ペイロードの変数名に規則性がある、といった点です。ARTEX のようなペンテストのフレームワークには独特のタイミングがあり、データをまとめると人や既成のスクリプトの攻撃と区別しやすいとしています。別の記事では、Anomali が米国の 302 人のセキュリティ責任者を調べ、影響の大きいインシデントで「人の監督の下でシステムが自動で対応する」組織が 1 年で 9% から 40% に増えたと報告しています。
- **なぜ重要か**: AI の攻撃フレームワーク (AOF) の痕跡は、WAF やログの検知ルールにすぐ使えます。逆に、診断で AI エージェントを使う側は、ツールの既定の User-Agent や命名の規則が「攻撃者の痕跡」として検知や遮断の対象になりつつあることを意識すべきです。
- 出典: [Help Net Security (Defused)](https://www.helpnetsecurity.com/2026/12/29/simo-kohonen-defused-ai-agent-attacks/) / [Help Net Security (Anomali)](https://www.helpnetsecurity.com/2026/12/29/anomali-report-ai-decision-authority-security/)

### [2026-12-28] arXiv cs.CR: 実際の RCE の exploit を自動で修理・検証する「AutoArsenal」、レッドチームのエージェントを業務への実害で測る「EvilBench」、読み取り専用のエージェントの引き継ぎの隙を突く研究
- **何が起きたか**: 12/28 (UTC) の cs.CR の新着には、攻撃側の自動化を扱う論文がまとまって投稿されました。「AutoArsenal」は、実際に出回る RCE の exploit が環境の違いで動かないものを自動で修理し、動作を検証する手法です。「EvilBench」は、自律型のレッドチームのエージェントを、侵入の到達度ではなく現実の業務への影響で評価するベンチマークです。「Read-Only Is Not Safe」は、複数のコーディングエージェントが作業を引き継ぐ際の隔離の隙と「仕様のロンダリング」を論じています。ほかに、エージェントの記憶のグラフを狙う標的型のポイズニング (TimingAttack)、脆弱性検出のエージェントが検索した根拠に本当に反応しているかの監査 (TrustLens) もあります。
- **なぜ重要か**: 「公開 PoC が手元で動かない」は、これまで攻撃の速度を落とす要因でした。exploit の修理の自動化が進めば、PoC の公開から悪用までの時間がさらに縮むと考えます。いずれも投稿直後の論文で、査読前です。
- 出典: [arXiv: AutoArsenal](https://arxiv.org/abs/2612.44828v1) / [arXiv: EvilBench](https://arxiv.org/abs/2612.45258v1) / [arXiv: Read-Only Is Not Safe](https://arxiv.org/abs/2612.44870v1) / [arXiv: TrustLens](https://arxiv.org/abs/2612.43901v1)

## セキュリティニュース

### [2026-12-28〜29] [続報] HaloPSA の Halo2Shell に CVE-2026-160777 (CVSS 4.0 で 9.3)。原因は「Slack のインポート用フラグを立てた匿名のリクエストを、信頼済みのインポートとして扱う」こと
- **前回 (12/29 号) から変わったこと**: NVD が 12/28 に CVE-2026-160777 を公開しました。影響は HaloPSA の 2.250.115 より前とベータ版の 2.264.9 より前です。`/api/Tickets` で `_isimport` と `_importtype` を `slack` にすると、匿名のリクエストが信頼済みのインポートとして処理されます。入れ子の `extra_actions` で資産のレコードを作り、利用者が定義したカスタムフィールドの `sqllookup` の値に書いた任意の SQL が、HaloPSA の DB のログインの権限で実行されます。これで管理者権限の API アプリの作成、管理者のパスワードのリセット、チケットの削除ができます。SecurityWeek と The Hacker News は、セルフホスト版で公表の翌日から悪用されていると伝えています。
- **なぜ重要か**: 「インポート / 移行用の内部フラグが外から立てられる」バグクラスは、他の SaaS 製品のチケットや CRM の取り込み API にもありえます。診断では、`_import`、`isImport`、`migration` といった名前の隠れたパラメータを、未認証の API に付けて挙動を比べる価値があります。
- 出典: [NVD](https://nvd.nist.gov/vuln/detail/CVE-2026-160777) / [The Hacker News](https://thehackernews.com/2026/12/halo-confirms-hackers-are-exploiting.html) / [SecurityWeek](https://www.securityweek.com/halopsa-zero-day-halo2shell-exploited-one-day-after-disclosure/)

### [2026-12-29] [続報] Ansible Galaxy の侵害: StepSecurity の解析で、取り込み処理の ansible-doc がアップロードされたコレクションの Python を実行し、最後のペイロードは DB から利用者の GitHub OAuth トークンを抜いていた
- **前回 (12/29 号) から変わったこと**: StepSecurity によると、攻撃は 12/7 に始まり、09:11〜09:22 UTC に 1 つの名前空間から `exfilpoc` や `exfilprobe` といった 14 のコレクションがアップロードされました。Galaxy の取り込みのワーカーは、新しいアップロードを ansible-doc で処理し、その際にコレクションの Python ファイルを import します (この設定は既定で有効)。初期のペイロードは環境変数、AWS の鍵のファイル、Kubernetes のサービストークン、Galaxy の設定、クラウドのメタデータの資格情報を集め、最後のものはワーカーの資格情報で DB にログインし、**利用者の GitHub OAuth トークン、管理者のパスワードハッシュ、GitHub 連携の数** を取得しました。結果は取り込みのエラーメッセージに書き込まれ、アップロードした本人に表示される仕組みで、外部の C2 はありません。Red Hat は 12/27 にこの設定を無効にしましたが、根本原因は公表していません。StepSecurity は 12/7〜停止までの 318 コレクション・1,026 バージョンを公開ミラーから回収し、374 バージョンが git のタグとファイル単位で一致したとしています。
- **なぜ重要か**: 「パッケージを登録するだけで、レジストリの側でコードが実行される」構造は、他のレジストリのドキュメント生成やメタデータ抽出にも共通します。StepSecurity は、**GitHub で Galaxy にサインインしたことのある人は全員、GitHub の Authorized OAuth Apps から Ansible Galaxy を取り消す** よう勧めています。自前の galaxy_ng / Private Automation Hub では `/etc/galaxy-importer/galaxy-importer.cfg` の `run_ansible_doc = False` を設定します。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/hackers-breached-ansible-galaxy-and.html) / [SecurityWeek](https://www.securityweek.com/red-hat-investigating-ansible-galaxy-hack/) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/red-hat-takes-ansible-galaxy-offline-following-security-breach/)

### [2026-12-29] [続報] PaperCut が NG / MF の修正版 26.0.8 / 25.0.15 を公開。7 件を修正し、攻撃では最大 4 件が連鎖。更新後も侵害の痕跡の確認を要請
- **前回 (12/29 号) から変わったこと**: 修正版が公開されました。重大な 2 件は、MF のデバイス連携で信頼できないデータをデシリアライズし、細工したファイルを特定の場所に置ける未認証の攻撃者が Application Server の権限でコードを実行できる **CVE-2026-160619** (9.2) と、利用者の権限を認証済みのアカウントではなく **正規化した利用者名** で判断するため、正規化すると管理者と同じになる名前を登録すると管理者の権限を得られる **CVE-2026-160620** (9.2) です。ほかに、22.1.1 より前からの更新で旧設定を残した環境でのカード番号変換スクリプトによるコード実行、低権限の API 利用者による制限された設定の変更、Release Station のトークンの弱さなどがあります。PaperCut は少数の標的型攻撃を把握していますが、どの組み合わせが使われたかは特定できていません。Windows / Linux / macOS の全版が対象で、Hive、Pocket、Mobility Print、Print Deploy は影響を受けません。
- **なぜ重要か**: 「利用者名の正規化の不一致による権限の取り違え」は、Unicode の正規化や大文字小文字の同一視をする認可の実装で横展開できるバグクラスです (同日の rsync の CVE-2026-155834 も「利用者名の大文字小文字を変えると拒否ルールを回避」で同型)。PaperCut は、**インターネットから到達できないサーバーや、更新済みのサーバーも含めて** 侵害の痕跡を確認するよう求めています。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/papercut-ships-urgent-patches-after.html) / [SecurityWeek](https://www.securityweek.com/papercut-rolls-out-patches-for-exploited-zero-days/)

### [2026-12-29] Linux の「ConfusedTCP」(CVE-2026-157840): IPv4 / IPv6 両対応のサーバーで、ICMP のエラーを使ったリモートからのカーネルのメモリ破壊。v3.6 (2012 年) から v7.4 まで、既定の構成で到達可能
- **何が起きたか**: oss-security への投稿によると、`tcp_v4_err()` と `udp_err()` は、ICMP のエラーに引用されたパケットの IPv4 アドレスで送信元のソケットを探しますが、IPv4 を送らない IPv6 のソケットも見つけてしまいます。そうしたソケットは IPv4 のフィールドにプレースホルダの `127.0.0.6` を持ち、リモートの送信者はそれを引用ヘッダに書けます。IPv4 のハンドラが IPv6 のソケットに IPv4 の経路をキャッシュし、次の IPv6 の送信がそれを `rt6_info` として読むため、`rtable` の末尾を 32 バイト越えた境界外読み取りになり、読んだ値をポインタとして per-CPU の統計を加算します。攻撃にはハッシュの衝突 (2^32 回、約 1.2TB) か v4mapped アドレスの SYN cookie の推測 (2^29 回、約 40GB) が必要で、4 vCPU の nginx + Ubuntu 24.04 の VM では SYN cookie の推測に 48 分でカーネルパニックに至りました。KASLR を無効にした Debian 13 の環境では、同じデータセンターの別マシンから 80 分で `core_pattern` を書き換えて root でコマンドを実行しています。
- **修正状況**: v7.4 (12/20) と 7.3.11、6.18.71 で修正済みです。**6.12、6.6、6.1 の stable には 12/29 時点で修正がありません**。緩和策として、`127.0.0.6` から `127.0.0.6` へのパケットを引用した ICMPv4 の Destination Unreachable を iptables の u32 で落とす方法が示されています (名前空間ごと、再起動で消える点に注意)。
- **なぜ重要か**: 悪用は現実には重いトラフィックを要しますが、リモート・未認証・既定構成で到達するカーネルのバグは稀です。クラウドの同一データセンター内のように帯域が太い経路では、DoS としては十分に現実的だと考えます。
- 出典: [oss-security](https://seclists.org/oss-sec/2026/q4/1386) / [OSV](https://osv.dev/vulnerability/CVE-2026-157840)

### [2026-12-29] Linux の「BunkerBuster」(CVE-2026-157642): IPv6 の断片の再構成で宛先ポートの位置を誤り、ファイアウォールで塞いだ SSH に到達。12 月の別の IPv6 の回避 (CVE-2026-139281) の修正では防げない
- **何が起きたか**: Ikotas Labs は、IPv6 の断片化されたパケットを conntrack が再構成する際、断片より前に別の拡張ヘッダがあると、カーネルが宛先ポートを含む部分の位置を誤って記録することを示しました。ファイアウォールはあるポートを検査し、カーネルは別のポートに配送するため、塞いだサービス宛てのパケットが別の許可ルールに一致します。同社の動画では、Ubuntu 24.04 で TCP 2222 への直接の接続はタイムアウトしましたが、細工したパケットでは SSH のパスワードのプロンプトまで届きました。バグは 2014 年 1 月の 3.13 から入っています。Ubuntu、Debian、RHEL、Amazon Linux は 12/29 時点で安定版の修正済みカーネルを出しておらず、5.10 / 5.15 / 6.1 の系列には修正版が示されていません。悪用の報告はなく、KEV にも入っていません。
- **なぜ重要か**: **今月の CVE-2026-139281 (Red Hat の評価で 9.1) の修正を当てても、BunkerBuster は直りません**。Debian 12 / 13 のセキュリティカーネル 6.1.195-1 / 6.12.122-1 は、前者では修正済み、後者では脆弱と表示されています。診断では、IPv6 で到達できるホストの「ファイアウォールで塞いだはずのサービス」を、断片化したパケットで確認する観点が加わります。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/new-bunkerbuster-linux-kernel-flaw-lets.html)

### [2026-12-29] QEMU の vhost-net の解放後使用 (CVE-2026-137688) で VM から host へ。netcup は顧客の VPS の電源を強制的に入れ直すと告知。「OS の中での再起動では直らない」
- **何が起きたか**: QEMU の仮想 NIC の高速経路 vhost-net で、ゲストが解放済みのネットワークキューを再び有効にでき、host のカーネルが攻撃者の一部制御するデータを QEMU のプロセスが所有しないメモリに書き込みます。Red Hat の暫定の評価は 8.2 で、「QEMU のホストプロセスでのコード実行が実証されている」としています。発見者 (Wakefield の Özgün Kültekin 氏) は、QEMU が root で seccomp なしで動く Proxmox VE 9.2 で 22 回中 22 回 host の root を取り、Debian 13 と Ubuntu 26.04 でも成功しました。SELinux が有効な AlmaLinux 10.2 では libvirt の別の欠陥も必要でした。exploit は非公開です。修正は host 側の QEMU のプロセスにあるので、各 VM を一度止めて新しいビルドで起動し直す (またはライブマイグレーションする) 必要があります。ドイツのホスティング事業者 netcup は、期限までに再起動しない VPS を自社で電源の入れ直しをすると告知しています。Proxmox は修正版の pve-qemu-kvm 11.1.3-5 を出しています。
- **なぜ重要か**: ゲストの管理者権限という前提条件は、VPS を借りた顧客なら誰でも満たします。共有のホスティングやプライベートクラウドの運営者は、パッケージの更新だけでなく **全 VM の再起動の計画** が必要です。診断の観点では、Proxmox のように QEMU を root で動かす構成は、エスケープの影響がそのまま host の全権になる点を指摘すべきです。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/qemu-vm-escape-flaw-forces-vps-power.html)

### [2026-12-29] Laravel Livewire 4.3.2〜4.4.13 に未認証の RCE (GHSA-cj62-77f8-5j8p)。`WithPagination` を使うコンポーネントがあれば、サーバーに署名させたデータを型情報として信頼してしまう
- **何が起きたか**: Livewire の advisory によると、未認証の攻撃者はサーバーに細工したデータへ署名させることができ、Livewire はコンポーネントの更新時にそれを型情報として信頼します。その結果、任意のクラスのオブジェクトを生成でき、Laravel 同梱のクラスを使って `APP_KEY` と設定の露出、DB のレコードの読み出し、任意の PHP コードの実行に至ります。条件は、`WithPagination` トレイトを使う Livewire のコンポーネントに到達できることだけで (公開登録の後ろにあるものも含む)、本番モードでも影響を受けます。修正は 4.4.14 で、回避策はありません。CVE は未採番です。悪用の報告はありませんが、Livewire は、更新前に狙われた疑いがあれば `APP_KEY` と設定内の資格情報を入れ替えるよう勧めています。
- **なぜ重要か**: 「署名で守られているから安全」と見なした値に、攻撃者が署名させられる経路があったという構造です。署名付きの状態 (ViewState、JWT、Livewire の snapshot など) を持つフレームワークでは、**署名をさせる側の入口が攻撃者に開いていないか** を見るのが横展開の観点になります。CVE がないので、SCA では見落とされる可能性があります。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/laravel-livewire-patches-critical-flaw.html)

### [2026-12-28〜29] mailcow、SOGo の未認証のファイル読み取りへの攻撃を受けて緊急更新 2026-12b。SOGo に渡している Dovecot のマスター資格情報経由で、全メールボックスに届く
- **何が起きたか**: mailcow は攻撃の報告を受け、12/28 に「Critical security update, please update now」として 2026-12b を公開しました。SOGo のコンテナ内のファイルを認証なしで読める欠陥で、そこにある情報からサーバーの全メールボックスにアクセスできます。mailcow は SOGo に Dovecot の内部のマスター資格情報を渡しており、Dovecot のマスターユーザーは任意のメールボックスにログインできるためです。12/16 の 2026-12 と 12/17 の 2026-12a には修正が入っていません。**脆弱な版と修正版のどちらも SOGo 5.12.14 と表示されるため、バージョンの確認では見分けられません**。SOPE の 2 つのパッチ (リソース名とパスの検査、URL デコードの修正) は 12/9 から GitHub で公開されていましたが、SOGo の正式リリースには入っておらず、mailcow 以外の SOGo には修正版がありません。CVE は未採番です。
- **なぜ重要か**: 12/29 号で取り上げた SOGo の未認証の SQLi (CVE-2026-160954) とは別の欠陥です。**修正が公開ソースに 3 週間置かれたまま、リリースされていなかった** 点は、パッチ差分から攻撃を作る側に時間を与えた形です。更新できない場合は `SKIP_SOGO=y` で SOGo を止めるか、mailcow が示す nginx のルール (`%5c`、`%2f`、`..` の各種エンコードを 403 にする) を入れます。`mailcow.conf` で `DOVECOT_MASTER_PASS` を手で設定している場合は、更新後に変更が必要です。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/mailcow-warns-of-attacks-targeting-sogo.html)

### [2026-12-29] CISA が KEV に 4 件を追加: GLPI のファイル露出 (CVE-2020-15175)、GLPI の GenericObject プラグインのコード生成 (CVE-2026-52728)、CAREL boss の弱い資格情報 (CVE-2026-149358)、Nu Html Checker (CVE-2026-161211)
- **何が起きたか**: CISA は 12/29 (米国時間)、実際の悪用の証拠に基づき 4 件を KEV に追加しました。CVE-2020-15175 は 6 年前の GLPI の欠陥で、EPSS は 0.70 です。CVE-2026-52728 は GLPI の GenericObject プラグインで、型名を生成するロケールの PHP ファイルに埋め込むため、管理者権限があれば RCE になります。CVE-2026-149358 は CAREL のビル設備の監視装置 boss の弱い資格情報です。CVE-2026-161211 は、12/23 号で深掘りした Nu Html Checker (vnu) の、リクエストで指定したスキーマを取り込む未認証の RCE に、CVE が付いたものです。
- **なぜ重要か**: GLPI は国内でも IT 資産管理とヘルプデスクで広く使われています。古い CVE とプラグインの CVE が同時に KEV に入ったことから、GLPI を狙う一連の攻撃が進んでいる可能性があります (推測)。vnu は CVE が付いて SCA で拾えるようになったので、前回見つけられなかった資産を再スキャンする好機です。
- 出典: [CISA](https://www.cisa.gov/news-events/alerts/2026/12/29/cisa-adds-four-known-exploited-vulnerabilities-catalog)

### [2026-12-29] 検閲回避の VPN「Lantern」、12 月の侵害で Android と Linux の署名鍵が露出。直接配布の APK は今も露出した鍵で署名
- **何が起きたか**: The Hacker News によると、Lantern の開発者は 12 月の侵害で Android のリリース用の鍵も露出したと認めましたが、lantern.io と GitHub から直接配布する APK では同じ鍵を使い続けています。インストール済みのアプリは既存の証明書で署名された更新しか受け付けないため、鍵を替えると移行の仕組みが出るまで更新が届かなくなるからです。Google Play へのアップロードは新しい鍵に切り替えました (Play の利用者のアプリは Google が持つ別の鍵で署名されています)。12/19 まで、lantern.io のファイル置き場は誰でも書き込める状態で、匿名の呼び出し元がアクセスポリシーを書き換えた記録がありました。改ざんされたインストーラは見つかっていません。
- **なぜ重要か**: Google Play が使えない地域の利用者ほど、露出した鍵で署名された直接配布の APK に依存しています。鍵を持つ者は「正当な更新」を作れる状態です。Android の署名鍵のローテーション (APK Signature Scheme v3) を最初から設計しておかないと、侵害時にこうした身動きの取れない状況になります。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/lantern-vpn-breach-exposed-android-and.html)

### [2026-12-29] 米ワイオミング州、相次ぐサイバー攻撃で非常事態を宣言。12/25 の攻撃で職員と住民の個人情報が盗まれ、州兵を動員
- **何が起きたか**: ワイオミング州の Mark Gordon 知事は 12/28 (米国時間)、非常事態を宣言する行政命令を出し、州兵の動員、連邦との連携、全 IT 基盤のセキュリティ評価を指示しました。州によると、12/25 に Web サーバーとアプリケーションの欠陥を突く攻撃で個人情報が盗まれ、12/20 にも同種の攻撃でシステムが停止しました。12/8 には委託先の CGI がデータセンターでの不審な動きでシステムを止め、翌日に CrowdStrike が州のサーバーの大規模な悪用を通知しています。州の担当者は、12/20 と 12/25 の攻撃の一部が AI のツールの支援を受けていたと述べ、「今月、25 を超える州の公共部門の基盤が影響を受けた」と説明しました。30 超の機関が評価・復旧の対象です。
- **なぜ重要か**: 州全体の ID 基盤 (共通ログイン) まで止めて「クリーンな基盤での再構築」を選んだ例です。年末の AI 支援型の攻撃の波 (12/27 号の ARTEX、12/28 号の FaceStealer) と同じ時期で、行政の Web アプリの脆弱性管理が追いついていない実態を示しています。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/wyoming-declares-state-of-emergency-after-flood-of-cyberattacks/)

### [2026-12-29] 独の産業オートメーション大手 Phoenix Contact がサイバー攻撃でデータを盗まれ、一部の IT を停止。「ランサムウェアの準備の兆候」
- **何が起きたか**: Phoenix Contact は 12/28 (現地時間)、サイバー攻撃でデータが盗まれ業務に支障が出たと発表しました。封じ込めのため一部の IT システムを停止し、攻撃のパターンはランサムウェア攻撃の準備を示すとしています。盗まれた情報の種類は調査中で、重要な業務データの取得の証拠は今のところないとしています。暗号化の有無、製品への影響、侵入経路は明らかにしておらず、犯行声明も出ていません。週末まで影響が続く見込みです。同社の従業員は約 2.1 万人、2026 年の売上見込みは約 40 億ユーロです。
- **なぜ重要か**: Phoenix Contact は PLC、産業用のネットワーク機器、電気部品を作る OT の主要ベンダーで、国内の工場でも製品が使われています。現時点で製品の侵害は確認されていませんが、ファームウェアの署名鍵や更新の配信系への影響の有無を、続報で確認する必要があります。
- 出典: [SecurityWeek](https://www.securityweek.com/industrial-automation-giant-phoenix-contact-hit-by-cyberattack/)

### [2026-12-28] [続報] Blackboard、全世界の LMS の停止は「SSO の設定の問題」による不正アクセスと説明。一部の教育機関のデータが侵害され、IdP に SAML の応答とアサーションの両方への署名を要請
- **前回 (12/28 号) から変わったこと**: Blackboard は、不正アクセスの原因が SSO の設定の問題だったと明らかにしました。限られた数の教育機関でデータが侵害され、該当機関には直接通知し、侵害が判明した資格情報を入れ替えています。12/27 18:30 (米東部時間) から復旧を始め、12/28 には通知した少数の顧客を除いて復旧しました。利用者に対し、MFA の必須化と、IdP で **SAML の応答とアサーションの両方に署名する** ことを勧めています。
- **なぜ重要か**: 「アサーションか応答のどちらかだけに署名」の構成は、SAML の署名の検証の実装次第で XML Signature Wrapping などの回避の余地を生みます。同日の Net::SAML2 の認証回避 (CVE-2026-160917、表を参照) も、署名された要素を偽のアサーションに入れ子にする手口です。SAML の SP の診断では、どちらに署名を要求しているかを必ず確認すべきです。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/blackboard-confirms-security-breach-behind-global-lms-outage/) / [innovatopia](https://innovatopia.jp/cyber-security/cyber-security-news/125565/)

### [2026-12-28〜29] 40C3: TU ウィーンの学生 2 人が、中古の Starlink のアンテナで未認証の RCE を連鎖させ、SpaceX から 10 万ドルの報奨金。SpaceX は数時間で修正
- **何が起きたか**: The Record によると、ウィーン工科大学の Georg Felber 氏と Johann Berndorfer 氏は、2025 年 11 月に中古で買った Starlink のアンテナで、2 つの脆弱性を連鎖させてセキュリティ保護を回避し、端末の OS を掌握しました。攻撃にはアンテナのローカルネットワークへのアクセスが必要です。3 月に報告し、SpaceX は数時間で修正しました。2 人は 12/27 (現地時間) に Chaos Communication Congress (40C3) で発表しています。Felber 氏は、ファイアウォール、exploit の対策、サンドボックスを挙げ、この端末を「これまで見た中で最高の組み込み IoT のセキュリティ」と評しています。他の誰かが修正前に悪用したかは分かっていません。
- **なぜ重要か**: ハードウェアとソフトウェアの両方の技術を組み合わせて、ようやく破れた堅い IoT の事例です。中古の機器を買って解析する手法は、組み込み機器の診断の入口として再現しやすく、報奨金の金額も含めて IoT のバグバウンティの基準になると考えます。
- 出典: [The Record](https://therecord.media/starlink-hack-vienna-students) / [The Register](https://www.theregister.com/security/2026/12/28/starlink-praised-for-quick-patch-of-rce-vuln-in-dishy-terminal/5318495)

### [2026-12-29] Yale New Haven Health が 700 万ドルを支払い、セキュリティの改善で 3 州の司法長官と和解。発端は、ファイアウォールの技術者が VPN の MFA を一時的に無効にしたこと
- **何が起きたか**: ニューヨーク、コネチカット、マサチューセッツの各州の司法長官によると、攻撃者は 1 年にわたり、28 の IP アドレスと 561 の侵害済みアカウントの資格情報で侵入を試みては失敗していました。2024 年 10 月にファイアウォールの技術者が VPN の MFA を一時的に無効にした後に侵入に成功し、2 日以内に横展開して 20 台のサーバーを暗号化し、約 583 万人の患者のデータ (社会保障番号、がん患者を示すフラグなど) を盗みました。和解には、包括的なセキュリティプログラムの整備、今後 5 年間の年次の評価、インシデント対応計画が含まれます。
- **なぜ重要か**: 「一時的な設定変更」が侵入の決定打になった事例として、変更管理と MFA の例外の監視の重要性を示しています。ペンテストの報告書で「MFA の例外の運用」を指摘する際の具体例として使えます。
- 出典: [The Record](https://therecord.media/yale-new-haven-health-to-pay-7-million-for-breach)

### [2026-12-29] iOS 27 の「Connectivity Assist」が、Microsoft Defender for Endpoint の Web 保護のブロックを回避。Wi-Fi から携帯回線に切り替わると、ブロックしたサイトが開く
- **何が起きたか**: Microsoft は 12/24 の Microsoft 365 Message Center で、iOS 27 に更新した iPhone では、Defender for Endpoint の Web Protection でブロックしたサイトが開く場合があると警告しました。Wi-Fi が弱いときに自動で携帯回線に切り替える iOS 27 の新機能 Connectivity Assist が原因で、Defender が「ブロックした」と報告していても、フィッシングや悪性のサイトにアクセスできる状態になります。修正の時期は示されておらず、回避策は利用者が端末の設定と各 Wi-Fi のネットワークで Connectivity Assist をオフにすることです。
- **なぜ重要か**: VPN やローカルのプロキシで通信を曲げるモバイルの保護は、OS の新しい経路の選択の機能で簡単に迂回されます。モバイルの MDM / MTD の診断や評価では、回線を切り替えたときの保護の継続を確認項目に加えるべきです。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/microsoft/microsoft-defender-fails-to-block-malicious-sites-on-iphones/)

### [2026-12-28] Unit 42、RMM の悪用を見分ける 4 層のハンティングモデル。偽のダウンロードで不正な ScreenConnect を入れ、新種の RAT「Digger」を配る CL-CRI-1313
- **何が起きたか**: Unit 42 は、正規の RMM ツールが RAT の代わりに使われる 2 つの事例を分析しました。CL-CRI-1313 は 2026 年 1 月から、人気ソフトの偽のダウンロードで不正な ScreenConnect のクライアントを入れ、マイニングの管理と資格情報の窃取をする新種の RAT「Digger」を配っており、世界で数百の被害があります。CL-UNK-1332 は、東南アジアの政府の Web サーバーを侵害した後、ネットワークへの予備の経路として RMM を入れました。Unit 42 は「状況・配送・隠蔽・影響」の 4 層で評価し、1 層だけの異常はよくあるが、複数の層で同時に異常が出ることは少ないとしています。
- **なぜ重要か**: RMM は署名済みで通信も許可されがちなため、単体の検知ルールでは誤検知が多くなります。12/29 号の HaloPSA のような MSP の基盤の侵害と組み合わせて考えると、RMM の正規の利用と悪用を分けるハンティングの手法は、SOC と診断の両方で重要性が増すと考えます。
- 出典: [Unit 42](https://unit42.paloaltonetworks.com/rmm-abuse-threat-hunting/)

### [2026-12-28〜29] 短信: OpenSSL が Low の 4 件の修正を先行公開 (リリースは 1/26 予定)、rsync 3.5.3 / 3.2.9、AWS の IAM の権限昇格の経路を探す OSS「pathbreak-audit」
- **OpenSSL**: 12/29 の advisory で、Low の 4 件の修正を公開リポジトリに入れ、修正版のリリースを 2027/1/26 と予告しました。1 件目の CVE-2026-72896 は、CCM の鍵を入れた **後で** IV 長・タグ長・L 値を変えると、プロバイダ側の値だけが更新され、ノンスが黙って `14 - L` バイトに切り詰められて、異なるノンスが同じ暗号文とタグを生むものです (二度使いのパッド)。TLS の実装は到達しませんが、FIPS モジュールの境界内の問題です。
- **rsync**: 12/28 に 3.5.3 と 3.2.9 を公開し、デーモンの `auth users` の 2 件 (利用者名の大文字小文字で拒否・読み取り専用のルールを回避する CVE-2026-155834、UID を共有する 2 つのアカウントでグループのルールが別のアカウントを検査する CVE-2026-155835) を修正しました。2〜3 週間後に、より大きなセキュリティリリースを予定しています。
- **pathbreak-audit**: Pathbreak は、IAM のロールと利用者の権限を読み、自分を管理者にできる権限 (`iam:AttachRolePolicy`、`iam:CreatePolicyVersion` など) や、`iam:PassRole` と `lambda:CreateFunction` のような「組み合わせると危険な権限」を重大度順に並べる OSS を公開しました。SCP、権限境界、ポリシーの条件は解決しないので、結果は「確認すべき候補の一覧」として読む必要があります。
- 出典: [oss-security (OpenSSL)](https://seclists.org/oss-sec/2026/q4/1387) / [oss-security (rsync)](https://seclists.org/oss-sec/2026/q4/1377) / [Help Net Security](https://www.helpnetsecurity.com/2026/12/28/pathbreak-audit-aws-privilege-escalation/)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-28 以降 / 修正コミット公開済み or バグクラスが言語化可能なものを優先

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-160777 | HaloPSA 2.250.115 未満 (ベータは 2.264.9 未満) | CWE-288 / 9.3 (v4) | 匿名の `POST /api/Tickets` に `_isimport=true` と `_importtype=slack` → 信頼済みのインポートとして `extra_actions` を処理 → カスタムフィールドの `sqllookup` の SQL を DB のログインで実行 → 管理者 API アプリの作成 | [advisory](https://nvd.nist.gov/vuln/detail/CVE-2026-160777) (commit 不明、クローズドソース) | **悪用中** / PoC 公開 |
| CVE-2026-161211 ([続報] 旧 GHSA-h42g-x9f9-rgvr) | Nu Html Checker (vnu) 26.12.22 未満 | CWE-94, CWE-73 / 9.8 | Web サービスが `schema` / `preset` で外部のスキーマの場所を受け取る → 同梱の Saxon 9.1 で Schematron を処理 → Java 拡張で OS コマンド実行 / ローカルファイルの読み取り | [diff](https://github.com/validator/validator/commit/cf8fa88594121556003c3cd852aab6e014b925c1) | **KEV (12/29)** / EPSS 0.03 |
| CVE-2026-82515 | @pulumi/mcp-server 0.1.6〜0.3.0 未満 | CWE-306, CWE-94 / 9.3 | HTTP トランスポートが全インターフェイスで待ち受け、資格情報なしで MCP のセッションを発行 → registry ツールが呼び出し元の provider 名を `pulumi package get-schema` に渡す → 任意の provider を取得・実行して RCE (Pulumi のトークンとクラウドの資格情報に到達) | [advisory](https://www.vulncheck.com/advisories/pulumi-mcp-server-0.3.0-unauthenticated-remote-code-execution-via-http-transport) (commit 不明、0.3.0 で修正) | MCP の同型のバグクラス (UI-TARS は悪用中) |
| CVE-2026-157840 (ConfusedTCP) | Linux カーネル v3.6〜7.4 未満 (6.12 / 6.6 / 6.1 は未修正) | 未付与 / 未採点 | ICMPv4 のエラーの引用ヘッダに `127.0.0.6` を書く → `tcp_v4_err()` / `udp_err()` が IPv6 のソケットを引く → IPv4 の経路を `rt6_info` として読む境界外読み取り → ポインタとして加算 (パニック / ラボでは RCE) | [diff](https://git.kernel.org/stable/c/10d1066aa67c856816581a4c474dc57db092078e) | リモート・未認証・既定構成 / 詳細の解説あり |
| CVE-2026-160917 | Net::SAML2 (Perl) 0.86〜0.91 未満 (`key_file` を使う構成) | CWE-347 / 未採点 | Response のどこかの Signature が ID を参照し、その要素内の「どれか 1 つ」の署名が有効なら信頼 → IdP が署名した要素 (自分のアサーションやメタデータ) を偽のアサーションの Advice に入れ子 → 任意の利用者として認証 | [diff](https://github.com/perl-net-saml2/perl-Net-SAML2/commit/0b5be7794f5b6b756dfb88e16fa7e1af1cf1d7c2) | XSW 系の水平展開 |
| CVE-2026-155543 (ほか 42 件) | Template-Toolkit (Perl) 3.107 未満 | CWE-470 / 未採点 | `Template::Stash::Context` で、リクエストのデータを文字列のメンバーに代入 → クラスメソッドの呼び出しに到達 → Perl のコード実行。同時に `EVAL_PERL` 無効でも Perl を実行できる経路が CALL / INCLUDE / redirect フィルタ / View で多数 | [diff](https://github.com/cpan-authors/Template2/commit/c17742d64393f30723eb0124884a9667b0b65dba) | SSTI のサンドボックス回避の宝庫 |
| CVE-2026-162078 | UVdesk core-framework 1.1.7 まで | CWE-22 / 9.3 | ヘルプデスクの受信箱に Microsoft 365 経由でメール → 添付ファイル名の `../` を無害化せず `saveThreadEmailAttachments()` で保存 → Web ルートに PHP を書いて未認証 RCE | [diff](https://github.com/uvdesk/core-framework/commit/37ecb624caa1d2921bdd0f34d5d5e85c5f55502f) | メール経由の未認証 |
| CVE-2026-162051 | NocoBase @nocobase/plugin-ai 2.1.0〜2.2.66 未満 | CWE-862 / 9.3 | 既定の member ロールで `aiWorkflowTasks:create` に `updateAssociationValues` で `users` / `users.roles` を指定 → 関連の更新を通して自分に admin を付与 | [diff](https://github.com/nocobase/nocobase/commit/8554c99e991b9a7177eca140ccee9c6c60a4ecf8) | マスアサインメント型の権限昇格 |
| CVE-2026-161356 | DRYTRIX TimeTracker 5.20.0〜5.23.0 未満 (`AUTH_METHOD=saml`) | CWE-288 / 9.3 | SAML 構成でもローカルの `POST /login` が生きている → 有効な利用者名だけ送るとパスワードなしでセッション発行 (2FA のないアカウント) | [diff](https://github.com/DRYTRIX/TimeTracker/commit/c5ff0eba3b770070373bc4e57034aa13863e65b2) | 代替経路の認証回避 |
| CVE-2026-162065 | jiuwenswarm (JiuwenBox) 0.2.11 まで | CWE-306 / 9.3 | `JIUWENBOX_API_TOKEN` が未設定だとトークン検査を省略し、全インターフェイスで待ち受け → `/api/v1/sandboxes` の exec でサンドボックス内の任意コマンド | [advisory](https://github.com/openJiuwen-ai/jiuwenswarm/issues/7736) (commit 不明) | エージェントのサンドボックスの既定値 |
| CVE-2026-161347 | Unmark 2026.2 未満 | CWE-89 / 9.3 | `Plain_Controller::getUserInfo()` が `user_token` を SQL に連結 → 未認証の SQLi | [diff](https://github.com/cdevroe/unmark/commit/ab3b5943500a26ac1a8cbb78f5942341ed5fbd7e) | 未認証 |
| CVE-2026-155834 | rsync 3.1.0〜3.2.9 未満、3.3.0〜3.5.3 未満 | CWE-178 / 中 (v4) | 大文字小文字を区別しないアカウントの検索のシステムで、利用者名の大文字小文字を変える → `auth users` の拒否 / 読み取り専用のルールに一致しない → 本来の制限を回避 | [diff](https://github.com/RsyncProject/rsync/commit/2a81e97dcac00562d27459473d4f8c91d03e567a) | 正規化の不一致 (PaperCut と同型) |
| CVE-2026-161366 | MIME::Lite (Perl) 3.039〜3.040 未満 | CWE-436 / 未採点 | 表示名の中のエスケープした引用符の後に隠したアドレス → 送信先の解析が表示と食い違う → 意図しない宛先にメールを送信 | [diff](https://github.com/rjbs/MIME-Lite/commit/166f7a9c4a338f5351c45129eadda193a6a8ef83) | メールのパーサの差異 (12/28 号の Email::MIME と同系) |
| GHSA-cj62-77f8-5j8p | livewire/livewire 4.3.2〜4.4.13 | CWE-470 相当 / Critical | `WithPagination` のコンポーネントでサーバーに細工したデータへ署名させる → 更新時に型情報として信頼 → 任意クラスの生成 → `APP_KEY` の露出、DB の読み出し、PHP の実行 | [advisory](https://thehackernews.com/2026/12/laravel-livewire-patches-critical-flaw.html) (commit 不明、4.4.14 で修正) | 未認証 / CVE なし (SCA で漏れる) |
| CVE-2026-72896 | OpenSSL 4.1 / 4.0 / 3.5 / 3.0 (CCM のプロバイダ) | CWE-323 / Low | CCM の鍵を入れた後で IV 長・タグ長・L 値を変える → プロバイダ側だけ更新、内部状態は旧値 → ノンスが黙って切り詰め → 異なるノンスで同じ鍵ストリーム | [advisory](https://seclists.org/oss-sec/2026/q4/1387) (commit 不明、1/26 リリース) | FIPS 境界内 |

**今日の CVE 所感**
- **「HTTP で待ち受ける AI のサーバーの既定値」が最大のバグクラス** でした。UI-TARS (悪用中)、Pulumi の MCP サーバー、JiuwenBox のサンドボックスは、どれも「全インターフェイスで待ち受け」と「認証なし (またはトークン未設定なら検査を省略)」の組み合わせです。CircleCI と jupyter-mcp-server の先例もあり、MCP / エージェントのサーバーを見つけたら、まず bind 先、認証、Host / Origin の検証を確認するのが定石になったと考えます。
- **「正規化・同一視の不一致による権限の取り違え」** が PaperCut (利用者名の正規化) と rsync (大文字小文字) で同じ日に出ました。LDAP や AD のように大文字小文字を区別しない ID 基盤とつなぐアプリでは、認可の判定と ID の検索で比較の規則が揃っているかを見るのが横展開の観点です。
- **SAML の署名検証** は Net::SAML2 と Blackboard の続報が重なりました。「どの要素の署名を、どの要素の信頼に使っているか」を実装ごとに確認すべきです。12/28 号の xmlseclibs の空鍵の HMAC も含め、年末は SAML の SP の実装の当たり年です。
- **Perl のエコシステム** では CPAN Security Group が Template-Toolkit で 43 件、Mojolicious で 12 件をまとめて公表しました。Template-Toolkit の「`EVAL_PERL` を無効にしても Perl を実行できる経路」は、他のテンプレートエンジンのサンドボックスの診断 (SSTI) にそのまま応用できる発想の一覧です。
- 優先して見る製品: HaloPSA (悪用中、CVE 採番)、XenMobile Server (悪用中、Hotfix の確認)、UI-TARS / Pulumi の MCP サーバー (社内の開発者端末)、GLPI (KEV 2 件)、Livewire (CVE なし)。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

#### [2026-12-29] 小学館、「小学館 ID」などのシステムへの不正アクセスで、約 228 万人分の個人情報が漏えいした可能性 (NHK の報道)
- **何が起きたか**: NHK によると、小学館は、自社で運営する「小学館 ID」などのシステムが不正アクセスを受け、顧客のメールアドレスや氏名など約 228 万人分の個人情報が漏えいした可能性があると発表しました。同社は 11/6 にも、委託先のメール配信事業者 (アララ) への不正アクセスで小学館 ID などの会員情報約 199 万件が漏えいしたと公表しています。今回の発表がこの件の続報か別の事案かは、同社の発表文を確認できておらず、本ダイジェストでは判断できていません。
- **なぜ重要か**: 年末に入っても、出版・教育系の大規模な会員 ID の侵害が続いています (学研の Gakken ID、ベネッセ)。複数の出版社のサービスで同じパスワードを使っている利用者は多いと見られ、リスト型攻撃の材料になるおそれがあります。
- 出典: [NHK](https://news.web.nhk/newsweb/na/nd-20261229de99318)

#### [2026-12-29] トレジャー・ファクトリー、2 つの EC サイトの決済画面が改ざんされ、カード番号などを含む約 1,900 件の情報が漏えいしたおそれ (NHK の報道)
- **何が起きたか**: NHK によると、リユース事業のトレジャー・ファクトリーは、不正アクセスで自社の 2 つの EC サイトの決済画面の一部が改ざんされ、顧客のクレジットカード番号などを含む約 1,900 件の情報が漏えいしたおそれがあると発表しました。改ざんの期間や原因は、本ダイジェストでは確認できていません。
- **なぜ重要か**: 決済画面の改ざん (スキミング) は、国内の EC で毎月のように起きている手口です。日本クレジット協会は 12/25 付で、カード情報の漏えい (懸念) 時の加盟店向けの対応ガイドを公開しており、初動の証拠保全を重視するよう求めています。診断では、決済画面の JavaScript の改ざん検知 (CSP、SRI、改ざん監視) の有無を確認項目に入れるべきです。
- 出典: [NHK](https://news.web.nhk/newsweb/na/nd-20261229de99311) / [Security NEXT (クレカ対応ガイド)](https://www.security-next.com/194777)

#### [2026-12-29] [続報] イオンネットスーパー、12/26 の不正アクセスによる停止が続き、29 日時点で復旧のめど立たず。関東から四国の広い地域で新規の注文を停止
- **前回 (12/29 号) から変わったこと**: 12/29 の報道によると、「おうちでイオン イオンネットスーパー」は 26 日朝に不正アクセスを確認してサイトを止め、29 日時点でも復旧の見通しが立っていません。対象の地域は関東・中部・近畿・中国・四国で、新規の注文を止め、受付済みの注文は配送を続けています。
- **なぜ重要か**: 年末の繁忙期に、生活インフラに近い EC が数日止まっています。復旧に時間がかかっていることから、被害の範囲の特定とクリーンな環境での再構築を進めている可能性がありますが、原因と影響の詳細は公表されていません。
- 出典: [ライブドアニュース (12/29)](https://news.livedoor.com/topics/detail/33180478/) / [Security NEXT](https://www.security-next.com/194806)

#### [2026-12-29] 2026 年に国内で漏えい、または漏えいした可能性のある情報は 8 億 7,000 万件超。2025 年の約 17 倍 (NHK、民間の集計)
- **何が起きたか**: NHK によると、2026 年 1 月から 12 月下旬までに、不正アクセスで国内の企業などから漏えい、または漏えいした可能性がある情報は 8 億 7,000 万件あまりで、2025 年 1 年間の約 17 倍になったと民間の調査で分かりました。記事は年末年始の企業の備えも取り上げています。
- **なぜ重要か**: 12/28 号で取り上げたマクニカの集計 (個人情報で延べ 6 億 3,792 万件) とは集計の対象が異なるとみられますが、どちらも 2026 年が桁違いの年だったことを示しています。委託先 (メール配信、データ分析の SaaS) 経由の大量漏えいが件数を押し上げた年でした。
- 出典: [NHK](https://news.web.nhk/newsweb/na/nd-20261229de99254)

#### [2026-12-28] Japan のデジタル庁のマイナポータル系システムの侵害、海外でも報道。パスポート、年金、運転免許、法人登記、税などのオンライン手続きが停止中
- **何が起きたか**: BleepingComputer は、デジタル庁の発表 (12/25) を英語で報じ、約 30 万人分の個人情報 (うち約 9,000 人分はマイナンバー) が漏えいした可能性と、パスポートの申請、年金、運転免許、法人登記、税、各地の自治体の手続きなどのオンラインサービスの停止を伝えました。デジタル庁は来月中の再開を目指すとしていますが、具体的な日付は示していません。
- **なぜ重要か**: 内容は 12/26 号の続報の範囲で、新しい事実は「マイナンバーを含む人数が約 9,000 人」という内訳の報道くらいです。年末年始の行政手続きに影響するため、なりすましのフィッシング (「再申請が必要」など) に注意が必要です。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/japan-suspends-some-online-services-after-my-number-portal-breach/)

### 国内の注意喚起・ガイドライン・政策

> 公的機関 (JPCERT/CC、IPA、NISC / 国家サイバー統括室、警察庁、総務省、経産省、個人情報保護委員会) による 12/28〜30 の新規の注意喚起・発表は、巡回の範囲では確認できませんでした。以下は、民間・業界団体の動きと、それに関する報道です。

#### [2026-12-28] 「広告を見ただけで iPhone を乗っ取られる?」古い iOS を狙う攻撃と、3 メガバンクの iOS 更新の要請 (ITmedia、ラックの仲上氏へのインタビュー)
- **何が起きたか**: ITmedia は、神戸新聞が 12/19 に報じた三井住友銀行のアプリの利用者の不正送金の被害 (端末はいずれも iOS 16 の iPhone) を受け、ラックの仲上竜太氏に話を聞きました。三井住友、三菱 UFJ、みずほの 3 メガバンクは iOS の更新を相次いで要請し、三菱 UFJ 銀行と全国銀行協会は、SNS や動画サイトの広告の表示・クリックで不正なプログラムに感染する可能性があると注意を促しています。仲上氏は「AI や攻撃ツールの普及で、古い脆弱性も広く狙われうる時代」と述べています。事案の技術的な原因は公表されていません。
- **なぜ重要か**: 金融機関が「OS の版」を利用の条件として求める段階に来ています。モバイルアプリの診断では、古い OS での動作の制限 (最低対応の OS) と、端末の完全性の検証を確認項目に入れるべきです。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/28/2000004469/)

#### [2026-12-28 報道] 日本クレジット協会、「カード情報漏えい (懸念) 時の対応ガイド (加盟店様向け)」第 1 版を公開。初動の証拠保全と、最大のリスクを想定した顧客への通知を求める
- **何が起きたか**: Security NEXT によると、日本クレジット協会は従来の対応要領をもとに、12/25 付で加盟店向けの対応ガイドを公開しました。発覚から初動、調査、顧客への通知・公表、再発防止、カード決済の再開までの手順と、法律上の対応を整理し、チェックシートも付けています。原因の究明に向けた証拠保全の重要性を強調し、想定される最大のリスクを考慮した顧客への通知を求めています。
- **なぜ重要か**: ガイドの公開日は 12/25 で採用範囲の外ですが、報道は 12/28 で、同日のトレジャー・ファクトリーの事案に直結するため掲載します。EC 事業者の診断報告書では、このガイドを「事故時の手順の参照先」として示せます。
- 出典: [Security NEXT](https://www.security-next.com/194777)

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|

> 直近2日間に該当する新規ニュースは確認できませんでした。

- 12/28 の JVN の公開は GROWI (JVNVU#91629745) と Tera Term (JVN#95360045 の更新) で、いずれも 12/29 号で既報です。JVN iPedia の 12/28 の登録は、GROWI、HPE の iLO、Sleipnir Mobile (いずれも既報) と、Microsoft 製品 (Microsoft 365 Copilot のヒープオーバーフロー、PowerShell、Visual Studio、SQL Server) の CVE の登録で、国内ベンダーの新規の脆弱性は確認できませんでした。12/29〜30 は JVN の新規公開がありませんでした (年末年始の休業期間に入ったとみられます)。

### 国内コミュニティ・研究・イベント

#### [2026-12-29] Zenn: 「CVE レコードは誰が書いているのか」。Log4Shell を例に、CVE の公式データを Python で読み、番号を振った CNA とスコアを付けた組織の違いを確かめる
- **何が起きたか**: Zenn に公開された記事は、「CVSS 10.0」と聞いたときに誰が付けたスコアかを問い、Log4Shell (CVE-2021-44228) の CVE レコードを Python で読み込んで、CNA、ADP (CISA など)、NVD がそれぞれどの情報を登録したかを確かめています。RESERVED / PUBLISHED / REJECTED の状態の違いや、ニュースで見た番号を検索しても詳細が出ない理由も説明しています。同じ著者は「CVE・CVSS・CWE とは: PHP2Shell を例に役割を整理する」も公開しています。
- **なぜ重要か**: 今日の表のように、ベンダーの v4 のスコアと NVD の v3.1 のスコアが混在する場面は日常的です。CVE を追跡する業務で、スコアの出どころを確認する習慣をつけるための良い入門です。
- 出典: [Zenn](https://zenn.dev/k175/articles/cve-who-wrote-record) / [Zenn (CVE・CVSS・CWE)](https://zenn.dev/k175/articles/cve-cvss-cwe-basics)

#### [2026-12-29] GMO イエラエ、「GMO サイバー攻撃ネット de 診断 for Web アプリ」に画面遷移を図で示す「クローリングマップ」を追加
- **何が起きたか**: ScanNetSecurity によると、GMO サイバーセキュリティ byイエラエは 12/24、Web アプリの診断ツールに、診断対象のサイトの画面の構成と遷移を図で示す機能を追加しました。表示は、起点からの階層の「ツリー」、複数の経路や戻りの遷移を結ぶ「グラフ」、数値で並べ替える「一覧」の 3 種類です。画面ごとにリスクのレベルと指摘の件数を示し、指摘のある画面とそこに至る経路だけを抜き出せます。
- **なぜ重要か**: 発表は 12/24 で採用範囲の外ですが、記事の公開は 12/29 です。「指摘がリクエスト単位で、どの画面のものか分かりにくい」という課題は、手動の診断の報告書でも共通します。顧客への報告で、画面の遷移と指摘を結びつけて示す工夫の参考になります。
- 出典: [ScanNetSecurity](https://scan.netsecurity.ne.jp/article/2026/12/29/57184.html)

#### [2026-12-29] Zenn: 「セキュリティ・キャンプ 2026 ミニ (広島開催) 専門講座」の参加記
- **何が起きたか**: 参加者が、広島で開かれたセキュリティ・キャンプ 2026 ミニの専門講座の内容と、学んだことを今後にどう生かすかをまとめました。講義では、身につけた攻撃者の視点の知識を良いことに使うという倫理観が強調されたとしています。
- **なぜ重要か**: 地方開催のミニキャンプの様子が分かる一次の記録です。国内の若手の育成の場で、技術とあわせて職業倫理と法律が繰り返し扱われていることが分かります。
- 出典: [Zenn](https://zenn.dev/usasan/articles/f1e95026d478ab)

#### [2026-12-29] Spider Labs の調査: 53.7% の消費者が、500 円高くても「定期的なセキュリティ診断を実施」と明記したサイトを選ぶ
- **何が起きたか**: ScanNetSecurity によると、Spider Labs は 12/17、EC サイトの安全性に関する消費者調査 (529 人) と、国内企業の 304 サイトの診断調査の結果を発表しました。条件が同じ 2 つのサイトで、診断の実施を明記した 10,000 円のサイトを選んだ人が 53.7%、診断の記載がない 9,500 円のサイトが 46.3% でした。過去 1 年に安全性への不安で購入を見送った人は 47.4% で、月 1 回以上の利用者では 60.4% でした。
- **なぜ重要か**: 発表は 12/17 で採用範囲の外ですが、記事の公開が 12/29 のため参考として掲載します。「診断の実施を開示することが売上に効く」というデータは、EC 事業者に診断を提案する際の材料になります。
- 出典: [ScanNetSecurity](https://scan.netsecurity.ne.jp/article/2026/12/29/57193.html)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 63 (RSS/Atom 59: JVN、JVN iPedia、JPCERT/CC、JPCERT/CC Eyes、IPA、NISC、JC3、piyolog、Security NEXT、ScanNetSecurity、ITmedia (AI+ / セキュリティ / エンタープライズ)、INTERNET Watch、クラウド Watch、GIGAZINE、Publickey、gihyo.jp、Zenn (security)、NHK、LAC WATCH、トレンドマイクロ (日本)、Flatt Security、BleepingComputer、The Hacker News、SecurityWeek、The Record、Help Net Security、Dark Reading、Krebs on Security、The Register、TechCrunch (AI / Security)、The Verge (AI)、Ars Technica、The Decoder、VentureBeat、Simon Willison、Embrace The Red、Hugging Face、OpenAI、Anthropic、Google Blog、Google Threat Intelligence、Microsoft Security Blog、MSRC、Cisco Talos、Unit 42、watchTowr、Project Zero、ZDI、GitHub Security Lab、Trail of Bits、PortSwigger Research、Rapid7、The DFIR Report、CISA、oss-security、hnrss (Hacker News)、GitHub Advisories (Atom)、arXiv cs.CR、arXiv cs.AI / API 4: OSV、EPSS、NVD (12/28〜30 の Critical)、CISA KEV のアラート)
- 採用件数: AI技術=11 / AIセキュリティ=8 / セキュリティ=19 / CVE=15 / 国内インシデント=5 / 国内政策=2 / JVN=0 / 国内コミュニティ=4
- 除外理由内訳: 古すぎ=約 14 (ScanNetSecurity が 12/29 に報じた JFA、日本 KFC、NTT 西日本の証明書発行サービスの事案はいずれも組織の公表が 12/23。JPKI 利用者ソフト・EC-CUBE 3 系・Ninja Forms・ASTEMPO SMART plus は JVN の公開が 12/23〜25 で、かつ既報。ITmedia の「AI に 200 万円でネットショップ」「履歴書の AI だけが読める文字」は 10 月初出の再掲。Claude 3D Builds は 12/21 の発表。LightResearch の 1,300 社調査は 12/21 の発表。Simon Willison の最新記事は 12/27) / 重複=約 22 (Umber Finch の初報、Mistral Vibe、Ansible Galaxy の初報、Cacti、ActiveMQ、CISA KEV の 12/28 追加 3 件、AdalFlow、CryRaster、Exchange Online の基本認証、Vim の modeline、Springer Nature、Vodafone、Rogers、ソニーの PlayStation の AI 学習、Google の暗号解読の安全策、トランプ大統領の輸出規制法案、Meta の Muse Network、イオンネットスーパーの初報、GROWI、Tera Term、iLO、Sleipnir) / 日付不明=2 (ソフマップの「11 万件」の報道は一次情報を確認できず、Reddit の「Glistening Summit」は裏付けなしで本文に注記のみ)
- 取得失敗ソース: VentureBeat / Trend Micro (日本) / NISC / GitHub Security Lab の RSS (XML の解析エラー)、Google Threat Intelligence の RSS (空の応答)、MSRC の RSS (XML の解析エラー)、api.github.com の global advisories (セッションのリポジトリ制限で不可。Livewire の GHSA と UI-TARS の GHSA-h392 は報道と advisory の記述で代用し、commit 不明と明記)、小学館とトレジャー・ファクトリーの公式の発表ページ (curl で該当の記事を特定できず、NHK の報道で代用)、The Decoder の一部の記事 (有料部分のため冒頭のみ)。
- 備考: 生成時点は 2026-12-29 20:10 UTC (= 12-30 05:10 JST)。12/30 (JST) 公開の記事は、国内ソースでは生成時点でほぼ未公開。CVE-2026-81735 (UI-TARS) は CVE の公開が 8/27 のため表には入れず、悪用の報道 (12/29) として AI セキュリティ欄に掲載。CVE-2026-161211 は 12/23 号で GHSA として既報のため [続報] 扱い。

</details>
