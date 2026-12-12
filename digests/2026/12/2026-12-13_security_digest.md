# KEDA Daily Digest — 2026-12-13 (JST)

> 採用範囲: 公開日 2026-12-11 〜 2026-12-13
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

- 週末に入り、大きな新規の発表は少ない。代わりに、金曜 (12/11) の夕方以降に出た細かい公表が多い。12/12 号に載せた件 (IIS の定例外更新、GPT-6.3 Astra、GitHub の 4,300 リポジトリ、Chaos のテイクダウンなど) は再掲していない。
- **今日まず読むのは、PortSwigger の新しい研究「Pwned as intended」**。CDN やプロキシの「仕様どおりの機能」(Akamai の Pragma デバッグ、Envoy の内部ヘッダー、S3 の `response-*` パラメータ) が外から使える設定ミスを、AI エージェントのループで大量のサイトから探した。診断の項目にすぐ足せる内容なので「今日の深掘り」で扱う。
- AI の側では、ニュースの中心が「新しいモデル」から「事業と規制」に移った。WSJ によると OpenAI は 11 月の売上目標の多くに届かなかった (法人向けは目標を 42% 下回った)。Anthropic と OpenAI の元安全性担当者は、規制を求める NPO に移った。Warren 上院議員は、AI 企業の経営者の刑事責任に触れた。
- AI セキュリティでは、Microsoft が NemesIIS の攻撃で、AI 攻撃フレームワーク「ARTEX」が侵入の 1 秒後から 21 分間、machineKey や DB の資格情報を探し回った記録を公表した。パッチを当てても、盗まれた鍵で入り直せる。CVE では、CircleCI の MCP サーバー、Convex、Cline の Kanban で、**「ローカルや社内向けのサーバーなので認証は要らない」という前提が Host ヘッダーの偽装と DNS rebinding で崩れる欠陥**が 3 件まとまって出た。
- 国内は、12/11 夕方に上場企業 6 社が不正アクセスを適時開示した (ゴールドウイン、Aoba-BBT、東京テアトル、まぐまぐ、雨風太陽、楽天銀行)。まぐまぐでは、盗まれた管理用の認証情報で短縮 URL サービスが乗っ取られ、フィッシングの誘導に使われた。セコムトラストシステムズは、シリアル番号の乱数の初期化に欠陥があった証明書 (TLS 14 万 1,218 枚、S/MIME 1,961 枚) を 12/19 までに失効させる。
- JVN では、日立の Hitachi Advanced Database / Data Binder に CVSS 9.6〜9.9 の欠陥がまとめて登録された。

## 今日の深掘り

### PortSwigger「Pwned as intended」: CDN・プロキシの「仕様どおりの機能」が外から使える設定ミスを、AI エージェントで大量に探す

- **概要 (事実)**: PortSwigger の研究者 Zakhar Fedotkin 氏が 12/12 17:00 UTC に研究を公開した。インフラの機能が外部から使える設定ミスを集めたもので、次の 5 種類を報告している。
  - Akamai の Pragma のデバッグ情報から変数が漏れ、そこに入っていた鍵で認証を回避できた。
  - Akamai EdgeWorkers の SSRF と CSP の回避をつないで、Web サイト作成プラットフォームの全体で XSS を起こせた。
  - Akamai NetStorage の設定ミスで、クラウドストレージを読み書きできた。
  - Envoy の内部ヘッダーが外部から効き、DoS とブラインド XSS につながった。
  - AWS S3 の GetObject のレスポンス上書きパラメータで XSS を起こせた。
- **技術的な中身**:
  - **S3 の `response-*` パラメータ**: S3 の GetObject には、`response-content-type` や `response-content-disposition` などのパラメータで応答ヘッダーを上書きする機能がある。S3 の前に置いたプロキシが、受け取ったパラメータをそのまま自分の資格情報で署名すると、外部の利用者がこのパラメータを使える。
    - 例 1: 銀行のアプリで、古い AngularJS の JS ファイルを `text/html` として返させた。ファイルの中の文字列がそのまま XSS のガジェットになり、alert が動いた。
    - 例 2: ファイル共有の機能で、`response-content-disposition=inline` と `response-content-type=text/html` を付けて HTML として描画させた。Varnish がこのパラメータをキャッシュキーに入れていなかったため、細工した応答が元の URL にキャッシュされ、ほかの利用者にも配られた (キャッシュポイズニングで XSS が広がる)。
    - S3 互換の Wasabi は、上書きできるヘッダーがさらに多い。`response-refresh` でオープンリダイレクトになり、`Content-Length` や `Transfer-Encoding` の上書きでレスポンススマグリングの可能性もあると書いている。
  - **Envoy の内部ヘッダー**: Envoy は、要求が内部からか外部からかを接続元の IP と信頼するプロキシの設定で決め、内部からの要求だけで `X-Envoy-*` 系のヘッダーを受け付ける。前段にリバースプロキシがあって、Envoy が直接の接続元 (前段の内部 IP) を見る設定だと、インターネットからの要求もすべて内部扱いになる。
    - リトライ増幅の DoS: 1 回の試行のタイムアウトを 1 ms にし、リトライの最大回数を増やすと、1 回の要求からバックエンドに約 1,000 回の要求が出た。
    - 内部サービスの列挙: パスとタイムアウトを変えたときの応答の差から、外に出ていないバックエンドを推定できた。
    - 管理画面のブラインド XSS: `X-Envoy-Upstream-Alt-Stat-Name` に入れた値が、管理画面 `/stats` にエスケープされずに出る。管理者が統計ページを開くと JS が動く。Envoy のメンテナーは管理画面を脅威モデルの外とし、修正しないと回答した。
  - **Akamai の連鎖**:
    1. Pragma ヘッダーで `akamai-x-get-extracted-values` を指定すると、Property Manager の利用者定義の変数が `X-Akamai-Session-Info` に出た。
    2. 漏れた鍵の 1 つは、大手の Web サイト作成プラットフォームが EdgeWorkers のデバッグに使うものだった。この鍵で `Akamai-Ew-Trace` のトークン (HMAC-SHA256) を作るとスタックトレースが見え、障害時の代替ページを返す処理に、URL の中の資格情報部分を使った SSRF が見つかった。
    3. Akamai の外には要求を出せなかったが、URL 検証回避のチートシートを使って、Akamai 上の別サイトのコンテンツを代替ページとして描画させた。
    4. CSP の nonce で止められたが、EdgeWorkers は、nonce 属性が付いた `<script>` を見ると元の値を `oldNonce` に移し、**正しい nonce を入れ直していた**。これで CSP を通る XSS になった。
    - 影響を受けたのは、このプラットフォームで障害時の代替ページを有効にしているサイトで、報告の時点では OpenAI・Spotify・Reddit などのサイトも含まれていたという。
    - 別の対象では、デバッグヘッダーから NetStorage の API キーが漏れ、複数の Akamai アカウントのファイルにアクセスできた。
  - **方法**:
    1. Google BigQuery で GitHub 上のコードから HTTP ヘッダー名を抜き出し、約 1 万個のリストを作った。
    2. Param Miner で、バグバウンティの対象サイトの挙動を変えるヘッダーを探した。
    3. 見つかったものを AI エージェントのループで調べた。ループは、仮説を立てて検証する worker と、結果を信じずに要求を送り直して確かめる validator の 2 体で、Burp を操作する MCP サーバーと Turbo Intruder MCP を使う。
    - 著者は、エージェントは鍵を見つけても**その鍵が何に使われるかは突き止められなかった**とし、そこから先は人間が調べたと書いている。
- **背景・経緯 (背景引用)**: 同じ著者の「phantom $Version cookie による WAF 回避」の研究と、PortSwigger が公開している「URL Validation Bypass Cheat Sheet」の延長にある。キャッシュキーに入らない入力で応答を変えるという点では、James Kettle 氏の Web Cache Poisoning (2018 年〜) の系譜でもある。12/7 号・12/9 号では、Akamai と Envoy は別の文脈で扱っていて、今回の手法そのものは初めて載せる。
- **なぜ今これが重要か (評価)**:
  - どれも「ソフトの欠陥」ではなく、**ドキュメントに書いてある機能が外から届く**という問題だ。CVE は付かないので、スキャナーの CVE の照合では見つからない。診断の側で、ヘッダーとパラメータの観点を足すしかない。
  - 研究に使ったツール、ヘッダーのワードリスト、エージェント用のスキルは著者の GitHub で、Bambda のスキャンチェックは PortSwigger/bambdas で公開されている。攻撃側も同じ手順を今日から回せる。
  - 「LLM が大量の候補を仕分け、人間が影響を証明する」という分担が、実在の大手サイトで成果を出した。12/12 号の Mozilla × GPT-6 Cyber と同じ流れだが、こちらは Web の設定ミスという診断業務のど真ん中の話だ。
- **読者が今日できること**:
  - 対象サイトに `Pragma: akamai-x-get-cache-key, akamai-x-get-true-cache-key, akamai-x-get-extracted-values` を送り、`X-Akamai-Session-Info` や `Akamai-X-True-Ttl` が返るかを見る。返るなら、出てくる変数名と値に秘密が混ざっていないかを確かめる。
  - S3 などのストレージを前段のプロキシ経由で返すエンドポイントに `?response-content-type=text/html&response-content-disposition=inline` を付け、応答ヘッダーが変わるかを見る。変わるなら、キャッシュキーに入っているか (`X-Cache` の HIT と組み合わせて) まで確認する。
  - `X-Envoy-Force-Trace: 1` を送って `x-request-id` などが増えるか見る。増えるなら、Envoy が外部の要求を内部扱いしている疑いがある。`X-Envoy-Upstream-Rq-Timeout-Ms` などのリトライ系は、**本番では DoS になるので承認を取ってから**試す。
- 出典: [PortSwigger Research「Pwned as intended: weaponizing documentation at scale」(2026-12-12)](https://portswigger.net/research/pwned-as-intended)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-13] ファイルアップロード (1): Web シェルで RCE に至る道。Content-Type だけの検証と、保存先が実行可能かを確かめる
- **種類**: ファイルアップロード / Web シェル / RCE
- **今日の範囲**: `File upload vulnerabilities` の冒頭 (脆弱性とは・影響) / `Exploiting unrestricted file uploads to deploy a web shell` / `Flawed file type validation` / `Preventing file execution in user-accessible directories` の各節。
- **仕組みの肝**: 名前・種類・中身・サイズのどれかの検証が甘く、サーバーが実行する種類のファイル (`.php`・`.jsp` など) を置けると、Web シェルで完全な支配につながる。
  - **Web シェルとは**: 送った HTTP 要求に応じて任意コマンドを実行するスクリプト。Academy は `system($_GET['command'])` を読むだけの 1 行の例を挙げる。アップロード後にそのパスへ `?command=` 付きで GET すると、応答に実行結果が返る。ファイルの読み書き・内部ネットワークへの踏み台にもなる。
  - **part ごとの Content-Type を信じる**: `multipart/form-data` の各 part には `Content-Disposition` と、任意で part 単位の `Content-Type` (例 `image/jpeg`) が付く。許可リストと照合するのがこの part の値なのに、中身を確かめないと Burp Repeater で `Content-Type` を書き換えるだけで通る。
  - **実行されるかは保存先次第**: サーバーは設定された MIME だけ実行し、それ以外はエラーか plain text で返す (ソースが漏れることはあるが Web シェルは動かない)。だからアップロード先ディレクトリが実行可能かが分かれ目。前段がリバースプロキシ/ロードバランサーで、背後のサーバーごとに設定が違う点も狙い目。
  - **名前無検証の副作用**: ファイル名を検証しないと同名で重要ファイルを上書きでき、ディレクトリトラバーサルがあれば想定外の場所に着地する。
- **実例で見ると**: **HortusFox (GHSA-8phf-v3xj-8jjg、植物管理アプリ、6.2 で修正)**: 認証後の添付追加 (`/plants/attachments/add`、`PlantAttachmentModel`) が、クライアントの送った拡張子をそのまま使い、許可リストもブロックリストも MIME も magic byte も確認しないまま、Web から見える `public/attachments/` に保存していた。nginx・IIS・Docker 構成では置いた PHP がそのまま実行され RCE。Apache は `public/.htaccess` の mod_rewrite で主要な PHP 拡張子を止めるが、`.htaccess` を読まない構成では無効で、大文字 `.PHP` など取りこぼす変種もある。まさに Academy の「検証も実行抑止も無い最悪ケース」。
- **自分の診断で試すこと**:
  - **part の Content-Type を書き換える**: アップロードを Repeater に送り、part 単位の `Content-Type` を `image/png` のまま中身を別種類に差し替える。受理されれば中身の検証が無い。
  - **着地点を特定して取りに行く**: 応答や画面から保存 URL (ディレクトリとファイル名の付け方) を割り出し、普通のファイルをアップロードして実際に取得できるか、拡張子ごとに実行されるか (plain text で返るか) を見る。
  - **保存先と公開先の差を見る**: アップロード用ディレクトリと他の場所の実行設定の違いを探す。別ホスト名・別パスで同じファイルに到達できないか、`X-Cache` やレスポンスヘッダーで前段プロキシの存在を確かめる。
  - **無害な確認に留める**: 実行確認は時刻表示など無害な 1 行で足り、完全な Web シェルや攻撃コードは置かない。
- 出典: [Web Security Academy: File upload vulnerabilities](https://portswigger.net/web-security/file-upload) / [GitHub Advisory: HortusFox GHSA-8phf-v3xj-8jjg](https://github.com/danielbrendel/hortusfox-web/security/advisories/GHSA-8phf-v3xj-8jjg)

### [2026-12-13] ファイルアップロード (2): 拡張子ブラックリストとマジックバイト検証のすり抜け
- **種類**: ファイルアップロード / ブラックリスト回避 / マジックバイト
- **今日の範囲**: 同ページの `Insufficient blacklisting of dangerous file types` (設定ファイルの上書き・拡張子の難読化) と、中身の検証 (signature / magic bytes) の節。
- **仕組みの肝**: `.php` だけを弾くブラックリストは本質的に穴が多い。見落とす拡張子・パーサーの食い違い・中身の偽装で越えられる。
  - **別の実行拡張子**: Academy は `.php5`・`.shtml` を挙げる。環境次第で実行される拡張子を列挙する。
  - **設定ファイルの上書き**: アップロードできるなら Apache は `.htaccess` (`AddType ...`)、IIS は `web.config` (`<mimeMap fileExtension=... mimeType=...>`) で、任意の拡張子を実行可能に紐づけられる。
  - **拡張子の難読化**: 大文字小文字 (`exploit.pHp`)、多重拡張子 (`exploit.php.jpg`)、末尾のドット/空白 (`exploit.php.`)、URL/二重エンコード (`exploit%2Ephp`)、セミコロンや null バイト (`exploit.asp;.jpg`・`exploit.asp%00.jpg`)、マルチバイト Unicode、非再帰的除去を突く形 (`exploit.p.phphp`)。検証とデコード/除去の順序差を突く。
  - **中身 (signature) の検証も万全ではない**: 画像の寸法や先頭バイト (JPEG なら `FF D8 FF`) で弾く実装でも、ExifTool 等でメタデータに悪性コードを埋めた polyglot で通ることがある。
- **実例で見ると**:
  - **FacturaScripts (CVE-2026-42879 / GHSA-vf3q-frmr-vrr9、会計 OSS、2025.81 以下)**: 商品画像の追加 (`addImageAction`) の検証が「MIME が `image/` で始まるか」だけ (`strpos`)。PHP ファイルの先頭に GIF の magic byte を付ければ `image/gif` と判定されて通り、クライアントの元ファイル名をそのまま使うため `.php` が保持され、Web から見える `MyFiles/YYYY/MM/` に保存されて直接要求で実行された。Academy の「中身の偽装 (magic byte) で MIME チェックを越える」の典型で、拡張子の許可リストが無い点も重なる。
  - **HortusFox の Apache 緩和の穴 (同 GHSA-8phf-v3xj-8jjg)**: `public/.htaccess` で主要 PHP 拡張子を mod_rewrite で止めていたが、大文字 `.PHP` などの変種を取りこぼした。大文字小文字の食い違いというブラックリスト回避がそのまま残っていた例。
- **自分の診断で試すこと**:
  - **実行拡張子を総当たりでなく的を絞って**: `.php5`・`.phtml`・`.shtml`・`.jsp`・`.aspx` など、対象スタックで実行されうる拡張子を試し、保存後に実行されるかまで確認する。
  - **難読化を一通り**: 大文字化・多重拡張子・末尾ドット/空白・URL/二重エンコード・null バイトを順に試し、どれが検証をすり抜け、かつ保存名で実行拡張子が残るかを見る。
  - **magic byte を付けて MIME を偽装**: 無害な 1 行スクリプトの先頭に `GIF89a` や JPEG の `FF D8 FF` を付け、`image/*` 判定を通るか、かつ `.php` 等の名前が残るかを見る。寸法チェックには画像メタデータへの埋め込みを試す。
  - **設定上書きを試す**: `.htaccess`/`web.config` 自体をアップロードできるか、できるなら任意拡張子が実行に化けるかを確かめる。
- 出典: [Web Security Academy: File upload vulnerabilities](https://portswigger.net/web-security/file-upload) / [GitHub Advisory: FacturaScripts CVE-2026-42879](https://github.com/advisories/ghsa-vf3q-frmr-vrr9) / [GitHub Advisory: HortusFox GHSA-8phf-v3xj-8jjg](https://github.com/danielbrendel/hortusfox-web/security/advisories/GHSA-8phf-v3xj-8jjg)

### [2026-12-13] ファイルアップロード (3): 保存先の制御・競合状態・RCE 以外の悪用 (XSS/XXE/PUT)
- **種類**: ファイルアップロード / 競合状態 / ストアド XSS
- **今日の範囲**: 同ページの `Preventing file execution...` の保存先の話を踏まえた、競合状態 (`Exploiting file upload race conditions`)・RCE 以外の悪用 (client-side / XXE)・`PUT` でのアップロード・防御の各節。
- **仕組みの肝**: RCE に至らなくても、保存先の制御と残りの経路で被害は出る。防御の軸は「許可リスト・名前の無害化・検証前に永続化しない・確立したライブラリ」。
  - **競合状態**: 堅牢な枠組みは乱数名の一時ディレクトリで検証してから移すが、自作処理は「本番に書いてから検証で消す」形になりがちで、その数 ms の窓で実行できることがある。一時名が `uniqid()` など推測可能だと総当たりでき、大きいファイルで処理を延ばすと窓が広がる。
  - **URL 指定のアップロード**: サーバーが URL から取得する機能も同じ競合の型で、枠組みの検証が効かず自作の一時処理が弱くなりやすい。
  - **RCE 以外**: HTML/SVG を上げられると `<script>` でストアド XSS (同一オリジンで配信される場合)。`.doc`/`.xls` など XML 系をサーバーが解析すると XXE の経路になる。
  - **PUT**: 防御が無いと `PUT /images/exploit.php` (`Content-Type: application/x-httpd-php`) でフォームが無くても置ける。`OPTIONS` で PUT を受ける口を探せる。
- **自分の診断で試すこと**:
  - **保存先の制御を見る**: ファイル名にパス区切り/`../` を混ぜ、想定外のディレクトリ (実行可能な場所) に着地しないかを見る。名前が無害化・改名されているかを確かめる。
  - **競合の窓を探る**: アップロード直後に同じパスへ素早く取りに行き、検証で消される前に取得/実行できるかを見る。一時名が `uniqid()` 等で推測できないか、大きいファイルで処理時間が延びないかも確認する。
  - **RCE 以外の経路**: HTML/SVG が許可され同一オリジンで配信されるならストアド XSS、XML 系が解析されるなら XXE を狙う。配信オリジンと `Content-Type`/`Content-Disposition` を必ず確認する。
  - **PUT と OPTIONS**: `OPTIONS` で許可メソッドを確認し、PUT が通るエンドポイントがあれば無害なファイルで可否を試す。
- 出典: [Web Security Academy: File upload vulnerabilities](https://portswigger.net/web-security/file-upload)

<!-- bounty:end -->

## AI 技術・トレンド

### [2026-12-12] OpenAI の 11 月の売上が目標の多くに届かず、法人向けは目標を 42% 下回ったと WSJ が報道
- **何が起きたか**: TechCrunch が WSJ の報道を伝えた。それによると、OpenAI の法人向け製品の売上は 11 月の目標を 42% 下回り、個人向けの有料プランと大口の広告主からの収入も目標に届かなかった。前月からの伸びは法人向けが 1%、個人向けが 6% だった。GitHub、Jane Street、OpenRouter などの大口顧客の支出も大きく減ったという。年換算の売上は 11 月末で約 500 億ドルで、ここ数か月はほぼ横ばいとされる。
- **なぜ重要か**: WSJ は理由として、年初の値下げと GPT-6.2 の評判の悪さ (Altman CEO も「6.2 には嫌われた点があった」と認めた) を挙げる。12/11 公開の GPT-6.3 Astra が「同じ料金で 6.2 の約 3 倍使える」(12/12 号) としたのも、この流れで読める。診断で API を使っている側から見ると、値下げと利用枠の拡大は続きそうだ。
- 出典: [TechCrunch (2026-12-12)](https://techcrunch.com/2026/12/12/openai-reportedly-sees-major-revenue-slowdown/)

### [2026-12-12] Anthropic と OpenAI の元安全性担当者が、AI の規制を求める NPO「Encode」に移る
- **何が起きたか**: 元 Anthropic の Gavin Weinberg 氏が退職と Encode への参加を表明した。OpenAI で安全性を担当し、本人によれば「不審な状況で」解雇された Jasmine Wang 氏も Encode に加わった。2 人は政策づくりの技術面を助言する。Weinberg 氏は「各社は競争に縛られていて、抜け出す努力が足りない。この集団行動の問題を解くのは政策だ」と述べた。
- **なぜ重要か**: 12/10 (米国時間) には、Google に 14 年勤めた Jeff Klingner 氏も「自律兵器に AI を使わないという約束を破った」「開発の速さが無謀だ」として公開で退職した。研究所の内部の人が、自主規制より法律を求める方に動いている。規制の議論で技術的な論点を持ち込む人が増える。
- 出典: [TechCrunch (2026-12-12)](https://techcrunch.com/2026/12/12/ex-openai-and-anthropic-safety-insiders-turn-to-lawmakers-to-rein-in-former-employers/) / [TechCrunch: Google の技術者の退職 (2026-12-10 PST)](https://techcrunch.com/2026/12/10/google-engineer-resigns-over-reckless-pace-of-ai-development/)

### [2026-12-11] Warren 上院議員、次の上院銀行委員会の委員長として AI の規制と Nvidia の調査を掲げる。「経営者は刑事責任を逃れられない」
- **何が起きたか**: Elizabeth Warren 上院議員 (民主) が、外交問題評議会での講演で「AI のモデルが起こした害について、企業と経営者は民事・刑事の責任を逃れるべきではない」と述べた。次の上院銀行委員会の委員長として、AI の規制と Nvidia の調査を最優先に挙げた。同じ週に Nvidia の Huang CEO は、下院情報特別委員会の非公開の公聴会に出たが、議員からは「犯罪か、ひどい怠慢か分からない」(Fallon 議員) など厳しい声が相次いだ。
- **なぜ重要か**: 銀行委員会は金融と輸出管理の両方に関わる。AI チップの横流し対策と、AI が起こした害の責任が同じ場で議論されれば、モデルの提供条件 (利用者の確認や記録) にも影響しうる。
- 出典: [The Verge (2026-12-11)](https://www.theverge.com/policy/1054194/elizabeth-warren-ai-jensen-huang) / [TechCrunch (2026-12-11)](https://techcrunch.com/2026/12/11/jensen-huang-had-another-bad-day-in-congress/)

### [2026-12-11] OpenAI、ChatGPT・Codex の 1 回の問い合わせの電力と水の消費を自社で推計。中央値は 0.33 Wh と 0.002 ml
- **何が起きたか**: OpenAI は、7 月の問い合わせについて、データセンターの記録から 1 回あたりの電力と水の消費を推計した (技術レポート、12/9 米国時間)。中央値は電力 0.33 Wh (テレビ約 15 秒分)、データセンターの水 0.002 ml。平均は電力 2.9 Wh、水 0.97 ml で、Codex の長時間の処理などが平均を押し上げている。3〜7 月で、1 回あたりの電力は 27%、水は 49% 減った。API 経由の利用、学習、建設、半導体の製造は推計に入っていない。The Verge は、1 回あたりの数字では地域にかかる負担が見えないと批判した。
- **なぜ重要か**: 中央値と平均が 9 倍近く違うのは、エージェント型の長い処理が大きく効いていることを示す。自律型の診断エージェントを長く回す使い方は、コストと環境負荷の両方で「平均を押し上げる側」になる。
- 出典: [ITmedia AI+ (2026-12-11)](https://www.itmedia.co.jp/aiplus/article/2612/11/2000003935/) / [The Verge (2026-12-12)](https://www.theverge.com/report/1055225/openai-chatgpt-water-electricity-disclosures)

### [2026-12-11] Cloudflare、コーディングエージェント向けのセキュリティ監査スキル「security-audit」を更新。ファイルをグループに分けてレビュー担当を割り当て、指摘は別のエージェントが確かめる
- **何が起きたか**: 6 月の公開時は、エージェントが監査の進行を全部管理していた。新しい版では、スクリプトがリポジトリに合わせた点検手順を出し、対象のファイルを小さなグループ (ユニット) に分ける。グループごとにレビュー担当のエージェントを割り当て、指摘は別のエージェントが検証する。監査の記録 (ベースライン) を残し、差分のレビューや増分の監査で過去の指摘と照らし合わせる。対応するのは OpenCode・Claude Code・Codex・oh-my-pi で、MIT ライセンス (`cloudflare/security-audit-skill`)。Cloudflare の発表は 12/9、gihyo.jp の記事は 12/11。
- **なぜ重要か**: 「分割して読ませる」「別のエージェントが検証する」「脅威モデルの文書を渡す」は、深掘りの PortSwigger の worker / validator の分担と同じ考え方だ。ソースコード診断を AI で回すときの雛形として、そのまま流用できる。
- 出典: [gihyo.jp (2026-12-11)](https://gihyo.jp/article/2026/12/cloudflare-security-audit-skill)

### [2026-12-11] Grafana Labs、観測用の重み公開モデル「O11y-1 Flash」と、エージェントが指示どおり動いたかを判定する「Gavel-1」を公開
- **何が起きたか**: O11y-1 Flash は重みを公開した観測 (オブザーバビリティ) 専用のモデルで、自社のインフラの中でダッシュボード作り、クエリ作成、障害の調査を行う。Gavel-1 は、AI エージェントの会話を読んで、利用者の依頼どおりに動いたかを判定するモデル群だ。同社の調査では、回答者の 80% が LLM を使う機能を作るか運用している。
- **なぜ重要か**: 「エージェントの結果を別のモデルが審査する」専用モデルが製品になった。ログを外に出さずに自社内で判定できるので、エージェントの監査ログの扱いに慎重な組織でも入れやすい。
- 出典: [Help Net Security (2026-12-11)](https://www.helpnetsecurity.com/2026/12/11/grafana-labs-specialized-ai-models/)

### [2026-12-11] NVIDIA、Nemotron 3 / 3.5 の学習データの公開状況をまとめる。Mozilla の 9 月の調査で、学習データを出していたのは Nemotron だけ
- **何が起きたか**: NVIDIA は Hugging Face のブログで、Nemotron 3 Nano / Super / Ultra と 3.5 Super VL の事前学習・事後学習のデータセットの一覧を示した。各データセットのカードに、どのモデルの学習に使ったかを書いている。4 モデルとも Artificial Analysis の Openness Index で 100 点中 83 点。Mozilla が 9 月に 16 の重み公開モデルを調べたとき、学習データを出していたのは Nemotron だけだったという。同じ日に Ai2 は、次の Olmo の事前学習に Google Cloud の TPU を使うと発表した (Olmo は重み・データ・コードをすべて公開している)。
- **なぜ重要か**: 学習データが公開されていれば、モデルの供給網のリスク (データの汚染やバックドア) を第三者が調べられる。重み公開モデルを社内に入れるときの評価項目に「データの公開」を入れやすくなる。
- 出典: [Hugging Face (NVIDIA, 2026-12-10 UTC)](https://huggingface.co/blog/nvidia/open-data-behind-nemotron-models) / [Hugging Face (Ai2, 2026-12-10 UTC)](https://huggingface.co/blog/allenai/google-cloud-neurips)

### [2026-12-11] Meta、12/14 から WhatsApp で他社の汎用 AI エージェントを締め出す。Instinct は自社アプリと RCS に移る
- **何が起きたか**: AI スタートアップ Instinct の Noah Shinn CEO によると、同社の個人向けエージェントは 12/14 に WhatsApp から外される。欧州・ブラジル・トルコなど、規制当局が Meta の締め出しを止めている地域は除く。Instinct は米国で RCS 対応を始め、Android アプリを出し、iOS アプリの試験版も配っている。Telegram と Signal ではすでに使える。
- **なぜ重要か**: メッセージアプリが「エージェントの入口」の奪い合いになっている。プラットフォーム側が締め出すと、利用者はより審査の緩い経路 (サイドロードのアプリなど) に移りやすく、なりすましの偽アプリが出る余地も増える。
- 出典: [TechCrunch (2026-12-11)](https://techcrunch.com/2026/12/10/ai-agent-instinct-rolls-out-its-own-app-ahead-of-whatsapp-removal/)

### [2026-12-11] Apple の HomeView、Software 27.3 で ChatGPT・Gemini・Claude と話せるように
- **何が起きたか**: Apple は、スマートホーム端末 HomeView の最初の大きな更新 (Software Version 27.3) を公開した。他社の AI チャットボット (ChatGPT、Gemini、Claude) と話せるようになり、環境音を流す Soundscapes アプリも加わった。
- **なぜ重要か**: 家庭の常設の端末から外部の LLM に話しかけられるようになった。家の中の会話や家電の操作の権限が、どこまで外部のモデルに渡るかが次の論点になる。
- 出典: [The Verge (2026-12-10 UTC)](https://www.theverge.com/tech/1054113/apple-homeview-software-version-27-3-update-ai-as)

### [2026-12-11] Amazon の Panay 氏、2027 年に「持ち歩く AI 端末」を必ず出すと発言
- **何が起きたか**: Amazon のデバイス・サービス担当 SVP の Panos Panay 氏が、Bloomberg のポッドキャストで、2027 年にモバイルの AI 端末の分野に必ず参入すると述べた。家庭の Alexa に入れているエージェント機能と深い推論を「ポケットの中」にも持ち込むという。スマートフォンについては明言を避け、スマートグラスについては比較的詳しく語った。
- **なぜ重要か**: 常に身に着けるエージェント端末は、カメラ・マイク・位置情報と、買い物などの操作の権限をまとめて持つ。端末と、それにつながるクラウドの API が、新しい攻撃面になる。
- 出典: [Ars Technica (2026-12-10 UTC)](https://arstechnica.com/gadgets/2026/12/amazon-will-release-mobile-ai-gadgets-in-2027-customers-want-it-panay-says/)

### [2026-12-11] 国内: FANZA で成人向けの AI 画像生成・投稿サービス「スタジオβ」が始まる。配信作品は学習に使わないと説明
- **何が起きたか**: デジタルコマースが運営する FANZA で、AI と会話して作る「かんたんモード」と、プロンプトを直接書く「プロ向けモード」で画像を作り、審査を経て公開できるサービスが始まった。生成は有料で、DMM アカウントが必要。AI モデルは外部の事業者のもので、提供はデジタル・リンクが担う。同社は、FANZA の配信作品を学習データとして使ったり、モデルの提供元に渡したりはしないとしている。
- **なぜ重要か**: 国内の大手の配信サイトが、生成 AI のコンテンツを正式に扱い始めた。学習データの扱いを利用規約で明示したのは、権利者の反発を意識した対応とみられる。審査をすり抜ける生成物 (実在の人物に似せた画像など) をどう止めるかが運用上の課題になる。
- 出典: [ITmedia AI+ (2026-12-11)](https://www.itmedia.co.jp/aiplus/article/2612/11/2000003966/)

## AI セキュリティ

### [2026-12-12] [続報] Microsoft、NemesIIS の攻撃で AI 攻撃フレームワーク「ARTEX」が動いた様子を 4 台のサーバーで詳しく公表。侵入の 1 秒後から 21 分間、machineKey と DB の資格情報を探した
- **何が起きたか (前回からの変化)**: 12/11 号では、GreyNoise が一部の攻撃元で ARTEX の痕跡を見つけたと伝えた。今回、Microsoft Threat Intelligence は、CVE-2026-142748 (NemesIIS) の多くの攻撃で ARTEX が動いているのを**直接観測した**と明言した。
  - 1 台目: `w3wp.exe` が攻撃者のコードをコンパイルした約 1 秒後に、`artex-7421` を出力するコマンドが動いた。ARTEX はコマンドに自分の名前と作業番号を書き込む癖があり、それで見分けた。その後の 21 分間、エージェントが machineKey の設定を探し、アカウントとパスワードハッシュを狙う DB のクエリを流し、Azure Arc のローカルの ID エンドポイントを探り、権限を広げられるかを試した。
  - 2 台目: HashiCorp Vault の参照、トークン、接続文字列を探し、DNS とドメインを調べ、資格情報を使って IPC$・NETLOGON・SYSVOL に接続しようとした。
  - 3 台目: Office Web Apps の Web ルートに `sh.aspx` という Web シェルを書き込もうとした。
  - 4 台目: GodPotato と PrintSpoofer で権限昇格を試み、SMB の共有を調べ、Redis にも資格情報らしい値で接続を試みた。GodPotato などは防御製品に止められた。
  - 別のブログで Microsoft は、ARTEX を「エージェント型の攻撃フレームワーク (AOF)」と呼び、国家系と犯罪者の両方が使っていると説明した。ある攻撃では、最初の標的選びから強い権限のクラウドアクセスまで 3 時間かからなかったという。
- **なぜ重要か**: 侵入した直後に AI が自動で秘密を集めるので、「パッチを当てた」時点ではもう鍵が持ち出されている前提で動く必要がある。Microsoft も、12/9 の .NET Framework の更新と 12/10 の IIS の定例外更新の両方を当てて再起動し、侵害が疑われるサーバーでは **machineKey を作り直す**よう求めている。
- 出典: [The Hacker News (2026-12-12)](https://thehackernews.com/2026/12/nemesiis-hackers-use-artex-ai-to-hunt.html) / [Microsoft Security Blog「Beyond patching」(2026-12-11 米国時間)](https://www.microsoft.com/en-us/security/blog/2026/12/11/beyond-patching-protecting-your-business-against-ai-enabled-attacks-like-artex/)

### [2026-12-11] CircleCI の公式 MCP サーバーに 2 件。共有トークンの運用モードでは、`Host: localhost` を付けるだけで未認証のまま組織の CI でパイプラインを動かせた
- **何が起きたか**: `@circleci/mcp-server-circleci` のリモート接続 (Streamable HTTP / SSE) には、組織の CircleCI Personal API Token をサーバーに置き、利用者は資格情報を出さないモード (`REQUIRE_REQUEST_TOKEN=false`) がある。このモードは信頼できるネットワークだけから届く前提だが、既定の待ち受けは 0.0.0.0 だった。`/mcp` の唯一の防御は 0.17.0 で入れた Host / Origin の確認で、これはブラウザの DNS rebinding 向けだった。ブラウザ以外のクライアントは `Host: localhost` を付け、Origin を付けなければ素通りできた。同じネットワークにいる未認証の攻撃者が、任意のパイプラインの YAML を受け付ける `run_pipeline` を、組織の PAT で呼べた (CVE-2026-95858、0.19.2 で修正)。もう 1 件は、ログやデータを保存するツールの `outputDir` などが検証なしで `fs.writeFileSync()` に渡る任意のファイル書き込み (CVE-2026-95857、0.19.1 で修正)。
- **なぜ重要か**: MCP サーバーを「社内用だから」と共有の資格情報で立てる運用は多い。**Host ヘッダーは DNS rebinding 対策にはなるが、認証ではない**。CI の実行は、そのままクラウドの秘密とデプロイの権限につながる。
- 出典: [GHSA-xv5j-cwgj-22r4](https://github.com/CircleCI-Public/mcp-server-circleci/security/advisories/GHSA-xv5j-cwgj-22r4) / [GHSA-4pxc-9x5p-39fc](https://github.com/CircleCI-Public/mcp-server-circleci/security/advisories/GHSA-4pxc-9x5p-39fc)

### [2026-12-12] Convex の CLI「エージェントモード」のローカルのダッシュボードから管理者キーが読めた。訪れた Web サイトが開発者の PC でコードを動かせる
- **何が起きたか**: `npx convex dev` を匿名モード (コーディングエージェント向けの「エージェントモード」も含む) で動かすと、`127.0.0.1:6790` にダッシュボードの HTTP サーバーが立つ。その `/api/current_deployment` が、ローカルのデプロイの URL と管理者キーを返す。1.22.0〜1.40.0 は `Access-Control-Allow-Origin: *` を付けていたので、どの Web サイトからも `fetch` 1 回でキーが読めた (GHSA-p8mc-r577-q897)。1.41.0 でこれを直したが、1.47.0 までは DNS rebinding で同じことができた (GHSA-qw8j-4xj7-6f28)。キーがあればローカルのデプロイにコードを送り込み、開発者の PC で動かせる。1.48.0 で修正。同じ日に Cline の Kanban (CVE-2026-62678) でも、シェルを実行する `runCommand` に Host の確認がなく、DNS rebinding で RCE になる欠陥が直った。
- **なぜ重要か**: コーディングエージェントのために「ローカルで常駐するサーバー」が増え、その多くが「localhost なので認証は要らない」という前提で作られている。ブラウザで普通のサイトを見ているだけで、エージェントの作業環境が乗っ取られる。
- 出典: [GHSA-qw8j-4xj7-6f28](https://github.com/convex/convex-backend/security/advisories/GHSA-qw8j-4xj7-6f28) / [GHSA-p8mc-r577-q897](https://github.com/convex/convex-backend/security/advisories/GHSA-p8mc-r577-q897) / [GHSA-33x2-jv8j-4cxv](https://github.com/cline/kanban/security/advisories/GHSA-33x2-jv8j-4cxv)

### [2026-12-11] AI の観測 SDK「Braintrust」、Claude Agent SDK と LiteLLM の計測で、API キーなどの資格情報をトレースのメタデータに記録していた
- **何が起きたか**: Braintrust の JavaScript SDK は Claude Agent SDK の計測で API キーを (CVE-2026-85273)、Python SDK は LiteLLM の計測でモデル提供元の資格情報を (CVE-2026-85276)、トレースのメタデータに記録する場合があった。どちらも重大度は High (CWE-532: ログへの機微情報の出力)。修正は JS 側が PR #2240、Python 側が PR #578。
- **なぜ重要か**: エージェントの観測 (トレースの収集) は、ツール呼び出しの引数や設定を丸ごと残しがちだ。トレースを見られる人 (社外の SaaS を含む) が、モデルの API キーを読める。診断では、LLM の観測基盤の閲覧権限とマスキングの設定を確認項目に入れたい。
- 出典: [OSV: GHSA-h8xp-g5cq-35xw](https://osv.dev/vulnerability/GHSA-h8xp-g5cq-35xw) / [OSV: GHSA-xwg7-7579-vg67](https://osv.dev/vulnerability/GHSA-xwg7-7579-vg67)

### [2026-12-12] GitHub のバグバウンティ、2026 年は 11 月までで 96 万 7,280 ドルを支払い、前年の総額を超える。報告件数は 2 倍超の 4,100 件で、AI を使った調査が押し上げた
- **何が起きたか**: GitHub によると、1/1〜11/30 の支払いは 96 万 7,280 ドルで、2025 年の年間 75 万 6,278 ドルを上回った。公開と VIP のプログラムを合わせた報告は 4,100 件で、前年の 2 倍を超えた。GitHub は、研究者が AI を使うようになったことが一因だとしている。過去最高の 10 万ドルは、git push を処理する内部の Git 基盤の RCE (CVE-2026-3854) を見つけた Wiz の研究者に支払われた。
- **なぜ重要か**: AI で報告の数は増えたが、支払いの総額は約 28% 増にとどまる。報告 1 件あたりの価値は下がっている。受ける側は仕分けの負担が増え、高額の報酬は人間の深い調査 (内部基盤の RCE) に集中している。
- 出典: [SecurityWeek (2026-12-12)](https://www.securityweek.com/ai-assisted-hunting-pushes-github-bug-bounty-payouts-near-1-million/)

### [2026-12-11] RSA と Harness の調査: AI エージェントが原因のインシデントは 4〜8 割の組織で起きている。乗っ取られたエージェントの権限を 1 時間以内に止められない組織が約 8 割
- **何が起きたか**: RSA の「2027 RSA ID IQ Report」では、40.7% の組織で AI エージェントがセキュリティインシデントにつながっていた。乗っ取られたエージェントやマシンの ID の権限を完全に止めるのに 1 時間以上かかる、または止める手段がない組織は約 80%。過半数が「守れる速さより速くエージェントを導入している」と答えた。Harness の「State of AI Agent Security 2026」では、81% が過去 1 年にエージェント関連の事故を経験し、41% が 1,000 を超えるエージェントを本番で動かしていた。
- **なぜ重要か**: どちらもベンダーの調査なので数字は割り引いて読む必要がある。ただ「権限を止めるのに時間がかかる」という点は、上の ARTEX の 21 分間と合わせて読むと重い。診断では、エージェントの資格情報を失効させる手順と、その所要時間を聞く価値がある。
- 出典: [Help Net Security: RSA (2026-12-11)](https://www.helpnetsecurity.com/2026/12/11/rsa-ai-agent-security-risk-report/) / [Help Net Security: Harness (2026-12-11)](https://www.helpnetsecurity.com/2026/12/11/harness-ai-agent-incidents-report/)

### [2026-12-11] Chamberlain、myQ の新しい利用規約を撤回。家の映像を AI の学習に使うのは同意を得てからに
- **何が起きたか**: ガレージのドア開閉機の大手 Chamberlain は、1/6 から有効にする myQ の利用規約で、利用者のデータ (カメラの映像を含む) を AI の学習も含めて無期限・取り消し不能で使える内容を入れていた。批判を受けて改訂し、データの所有権を主張しないこと、映像を AI の学習に使う前に同意を取ることを決めた。
- **なぜ重要か**: IoT の映像が AI の学習データの供給源として狙われている。規約の改訂で、気づかないうちに学習への同意が入る例は今後も出る。
- 出典: [The Verge (2026-12-11)](https://www.theverge.com/ai-artificial-intelligence/1054318/chamberlain-myq-tos-jan-6-dec-10-revisions-opt-in-ai-training)

## セキュリティニュース

### [2026-12-12] [続報] HashiCorp、HCP Terraform の侵害で「一部の顧客」に影響があったと初めて認める。サービスは停止したまま
- **何が起きたか (前回からの変化)**: HashiCorp は 12/11 にセキュリティ速報を更新し、影響を受けた「一部の顧客」には直接連絡したと書いた。顧客への影響を認めたのは初めて。state、変数、プロバイダーの資格情報、トークンのどれが読まれたかは書いていない。HCP Terraform と HCP Waypoint は停止が続き、再開の日は出ていない。自社で動かす Vault・Terraform など 6 製品の配布物と、同社が保守するプロバイダー・プラグインの真正性は確認したとしている。CI への攻撃 (12 のリポジトリに秘密を盗むコードを入れた件) との関係は書いていない。
- **なぜ重要か**: HCP Terraform の変数には、クラウドの管理者権限の資格情報が入っていることが多い。通知が来ていなくても、Aikido の勧めのとおり、ワークスペースの変数と変数セットにある資格情報を一覧にし、入れ替えの準備をしておくべきだ。
- 出典: [The Hacker News (2026-12-12)](https://thehackernews.com/2026/12/hashicorp-confirms-hcp-terraform-breach.html)

### [2026-12-12] Ledger、SDK の乱数の API の欠陥で、Taproot などの秘密鍵が署名を重ねると求められると公表。資金の移動を求める
- **何が起きたか**: Ledger によると、端末のアプリが署名に使う SDK の乱数の API に欠陥があり、十分な回数の署名をした鍵は秘密鍵を逆算されうる。対象は、2.6.0 より前の Ledger Bitcoin アプリで送金した Taproot のアカウント (`bc1p` で始まるアドレス) と、Kaspa、Qtum、Acre、Babylon Vault、Core、Hashi、Solar の 7 アプリ。リカバリーフレーズは影響を受けない。更新したうえで資金を移すよう求めている。Ledger は悪用と矛盾しない取引を約 1 BTC 分見つけたとし、外部の 2 社は、研究者の警告以降に数百の Taproot アドレスが空になったと見ている。
- **なぜ重要か**: 署名の乱数 (nonce) の偏りから鍵を求める攻撃は古典的だが、ハードウェアウォレットの共通 SDK で起きると影響が全アプリに広がる。**悪用は観測されている**。下の国内のセコムの件と同じく、「乱数の出どころ」を確かめることの重要さを示す。
- 出典: [The Hacker News (2026-12-12)](https://thehackernews.com/2026/12/ledger-urges-affected-users-to-move.html)

### [2026-12-13] EVE Online の運営会社が侵害され、プレイヤーのキャラクターと実名・生年月日が結びつく
- **何が起きたか**: アイスランドの Fenris Creations (旧 CCP Games) によると、攻撃者は 12/5 に同社のサイトの 1 つからログインサービスの内部の資格情報を手に入れ、アカウント情報を集めた。12/9 に気づいて資格情報を入れ替えた。漏れたのはメールアドレス、アカウント名、キャラクター名、氏名、生年月日。パスワードと決済情報は含まれない。
- **なぜ重要か**: スパイ行為や裏切りが遊びの一部のゲームなので、キャラクターと実在の人物が結びつくこと自体が被害になる。サイトに残っていた内部の資格情報が入口になった点は、国内のまぐまぐ・Aoba-BBT と共通する。
- 出典: [BleepingComputer (2026-12-12 EST)](https://www.bleepingcomputer.com/news/security/eve-online-data-breach-exposes-players-real-world-identities/)

### [2026-12-12] Ryanair、決済代行の APEXX が侵害され、乗客約 50 万人の情報が漏えい
- **何が起きたか**: Ryanair によると、決済代行の APEXX のデータベースに 12/3 ごろ第三者がアクセスした。漏れたのは氏名、連絡先、予約番号で、決済情報は含まれない。Ryanair は APEXX での決済を止め、影響を受けた予約のオンラインでの変更を制限した。自社のシステムは侵害されていないと説明している。
- **なぜ重要か**: 予約番号と氏名があれば、本物そっくりの「予約の変更」「返金」の詐欺メールが作れる。航空会社は、委託先の侵害でも予約の改ざんを防ぐ措置まで取っている。
- 出典: [BleepingComputer (2026-12-11 EST)](https://www.bleepingcomputer.com/news/security/ryanair-data-breach-at-payment-provider-impacts-500-000-passengers/)

### [2026-12-12] [続報] 米 Principal、攻撃から 1 週間以上たっても顧客が口座にアクセスしにくい状態が続く
- **何が起きたか (前回からの変化)**: 12/7 号では、12/2 に不審な活動を見つけて全システムを止めたことを伝えた。その後、12/3 に顧客向けのシステムも予防のため止めたと説明している。一部は戻ったが、口座へのアクセスは限られ、退職口座の取引は処理できず、一部の保険金の支払いも遅れている。データが盗まれたか、攻撃者が名乗り出たかについては答えていない。
- **なぜ重要か**: 数十社の大企業の 401k を扱う会社で 10 日近く取引が止まっている。業務が止まった期間の長さは、ランサムウェアの可能性を示唆する (同社は認めていない)。
- 出典: [The Record (2026-12-11 UTC)](https://therecord.media/principal-investments-cyberattack-disruption-for-customers)

### [2026-12-11] Cleafy、ネットバンキングの送金先を書き換える Chrome 拡張「WalletLink」を報告。伊独の 14 の銀行を狙う
- **何が起きたか**: イタリアの不正対策企業 Cleafy によると、WalletLink は Windows の Chrome / Edge に入り込む拡張機能で、被害者が自分で始めた送金の受取人 (と金額) を攻撃者やマネーミュールの口座に差し替える (Man-in-the-Browser)。後に続く画面は書き換えて、被害者には元の送金先が見えるようにする。銀行ごとに専用のモジュールを作り、多要素認証や強力な顧客認証 (SCA) の確認もすり抜ける作りになっている。
- **なぜ重要か**: 本人が本物のサイトで操作し、本人が認証するので、サーバー側の認証では止められない。国内でも、法人のネットバンキングで同じ手口が出れば被害額が大きい。
- 出典: [The Hacker News (2026-12-11)](https://thehackernews.com/2026/12/hackers-use-malicious-chrome-extension.html)

### [2026-12-11] FL Studio、細工したプロジェクトファイルを開くだけでコードが動く欠陥を修正。FruityLoops 2.7 以降のすべての版が対象で、利用者にメールで更新を促す
- **何が起きたか**: Image-Line は FL Studio 2026.2 で修正し、「重要なセキュリティ修正」として利用者にメールを送った。勧告には「2026 年後半まで、悪意のある他人のプロジェクトファイルを見たことはなかった」と書いてある。12/3 にフォーラムに出した最初の版の勧告には、この一文はなかった。
- **なぜ重要か**: ローカルでの実行の欠陥で、ベンダーが利用者にメールまで送るのは珍しい。悪用されたことを示唆していると読める (BleepingComputer は確認できていない)。音楽制作のファイルは「素材の配布」として交換されやすく、標的型の攻撃に使いやすい。
- 出典: [BleepingComputer (2026-12-11 EST)](https://www.bleepingcomputer.com/news/security/fl-studio-tells-users-please-update-to-fix-code-execution-flaw/)

### [2026-12-11] 制裁を受けた暗号資産取引所 Cryptomus、5 回目の改名「Enigmoss」へ。ドメインを差し押さえられてもすぐ別の看板に替えられるボットネット型の基盤に
- **何が起きたか**: Krebs によると、英国が 10/8 に制裁した Cryptomus (旧 Xeltox Enterprises / Certa Payments、2025 年には Heleket に改名) は、新しい名前 Enigmoss に移りつつある。顧客向けのサイトとブランドを素早く差し替えられる、ボットネットのような基盤を取り入れた。同社はサイバー犯罪のフォーラムで宣伝するサービスの決済を長く担っている。
- **なぜ重要か**: 犯罪の資金の出口が、テイクダウンに強い作りになっている。制裁リストの名前だけで照合する対策は追いつかない。
- 出典: [Krebs on Security (2026-12-11 EST)](https://krebsonsecurity.com/2026/12/sanctioned-exchange-cryptomus-rebrands-embraces-botnet-model/)

### [2026-12-11] 米 DHS の監察官: CISA は独立したテストをしないまま、CDM のツールを 96 の連邦機関に配っていた
- **何が起きたか**: DHS の監察官の報告書によると、連邦機関の資産管理・認証・インシデント対応を支える CISA の CDM (Continuous Diagnostics and Mitigation) で、ツールの独立テストの契約が 2025 年 7 月に切れたまま、ツールが 96 の機関に導入された。10 万ドル超の契約はすべて当時の Noem 長官が自ら審査する方針で、承認が遅れたことが原因の 1 つとされた。
- **なぜ重要か**: 防御のツール自体が検証なしで政府中に配られていた。セキュリティ製品の欠陥が悪用される例 (今週の F5 の AI Guardrails など) が続くなか、導入前の検証の重要さを示す。
- 出典: [The Record (2026-12-11 UTC)](https://therecord.media/cisa-failed-to-test-cyber-tools-deployed-to-100-federal-agencies)

### [2026-12-11] 全米アカデミーズ、独立した「サイバー軍」の創設に反対する報告書。人材と調達の改革を先に
- **何が起きたか**: 議会の求めで全米科学・工学・医学アカデミー (NASEM) がまとめた報告書は、新しいサイバー軍を作ると「新しい継ぎ目」が生まれ、国全体の課題は解けないとして、創設に反対した。人材の育成と調達の改革を段階的に進め、国土と OT の防御、産業界との連携に力を入れるよう勧めた。
- **なぜ重要か**: 12/12 号の Cyber Command の侵害報道と同じ週に出た。議会では創設を必然とみる声も多く、議論は続く。
- 出典: [The Record (2026-12-11 UTC)](https://therecord.media/nasem-report-rejects-idea-cyber-force)

### [2026-12-11] Microsoft、12 月の更新 (KB5135566) の後、Intune 管理の一部の Windows 11 で Windows Hello のサインインができない問題を確認
- **何が起きたか**: 対象は、Intune のポリシー「EnableESSwithSupportedPeripherals」を有効にした Windows 11 の端末。Enhanced Sign-in Security (ESS) の要件の更新で、以前は使えた一部の生体認証の機器で顔・指紋・PIN のサインインができなくなった。Microsoft は一時的な回避策を作っている。
- **なぜ重要か**: 今月は NemesIIS と IIS のゼロデイで更新を急ぐ必要がある。更新の副作用で認証が止まると、更新を見送る理由にされやすい。影響を受ける構成を先に洗い出しておきたい。
- 出典: [BleepingComputer (2026-12-11 EST)](https://www.bleepingcomputer.com/news/microsoft/microsoft-confirms-windows-hello-issues-after-december-updates/)

### [2026-12-11] 英国各地の Xerox のプリンターに貼られた QR コードが、期限切れで他人に取られたドメインに誘導
- **何が起きたか**: BleepingComputer の読者の通報によると、英国の学校などで使われている Xerox のプリンターの QR コードを読むと、サポートサイトではなく中国語のアダルトサイトに飛んだ。このドメインは、Xerox が 2020 年に買収した英 Arena Group のサポートサイトのものだった。登録が切れた後、2026-10-12 に別の人が取得していた (WHOIS)。Xerox は、自社のシステムの侵害ではないとし、QR コードを使わないよう呼びかけた。
- **なぜ重要か**: 印刷物やハードウェアに焼き込んだ URL は、ドメインを手放した後も何年も残る。診断では、マニュアルや端末のラベルに書かれたドメインの失効も「サブドメイン乗っ取り」と同じ種類のリスクとして扱える。
- 出典: [ITmedia NEWS (2026-12-11)](https://www.itmedia.co.jp/news/article/2612/11/2000003864/)

### [2026-12-11] GitLab 19.6.3 / 19.5.10 / 19.4.12 で 30 件を修正。MR のパイプラインの認可の不備で、保護ブランチの秘密や Runner に届くコードを実行できた (CVE-2026-109113、8.5)
- **何が起きたか**: GitLab は 12/9 に CE / EE の 19.6.3、19.5.10、19.4.12 を出し、30 件の脆弱性を直した (Security NEXT の報道は 12/11)。Critical はなく、High が 2 件。CVE-2026-109113 (8.5) は、マージリクエストのパイプラインの認可処理の欠陥で、認証済みの攻撃者が特定の条件で、保護ブランチ向けの秘密や Runner に届く状態のコードを実行できる。CVE-2026-137111 (7.6) は、複合 ID のトークンを持つ攻撃者が、サービスアカウントに許されていない保護ブランチ・タグでパイプラインを動かせるもの。Medium の 22 件には、セキュリティスキャンの強制の回避、ポリシーで強制されるジョブの改変、クライアント証明書の認証の回避、GitLab Duo の認可の不備が含まれる。悪用の報告は出ていない。
- **なぜ重要か**: どちらの High も「保護ブランチの秘密」という CI の一番大事な境界を越える。12/12 号の GitLab の隠し指示の件と合わせ、セルフホストの GitLab は今月の更新を急ぎたい。「スキャンの強制の回避」は、監査のために入れた仕組みを開発者が外せることを意味する。
- 出典: [Security NEXT (2026-12-11)](https://www.security-next.com/194076)

### [2026-12-12] VMware (Broadcom)、サポート記事 (KB) を読むのに「権利を確認したログイン」を必須に
- **何が起きたか**: Ars Technica によると、VMware のサポート記事を読むには、契約の権利を確認したアカウントでのログインが必要になった。
- **なぜ重要か**: ESXi や vCenter の脆弱性の回避策・影響範囲は KB に書かれることが多い。契約のない研究者や診断の担当者が一次情報を読めなくなり、悪用中の脆弱性の情報が二次情報に頼ることになる。
- 出典: [Ars Technica (2026-12-12 JST)](https://arstechnica.com/information-technology/2026/12/vmware-now-requires-entitlement-verified-logins-to-access-support-articles/)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-11 以降 / 修正コミット公開済み or バグクラスが言語化可能なものを優先
> 確認 (12/12 20:18 UTC の KEV JSON): 12/11 以降の KEV の追加は Vite の CVE-2026-140097 だけで、これは 12/12 号に載せている。下の表の CVE で KEV に入ったものはない。EPSS は公開直後なのでどれも 0.02 未満。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-63631 / GHSA-r7g8-78wq-m666 | Kubeflow Model Registry (`kubeflow/hub`) 0.3.11 未満 | CWE-862, CWE-668 / Critical (v3.1: AV:N/PR:L/S:C/C:H/I:H) | サーバーは認証・認可をしない設計で、テナントの分離を Istio の AuthorizationPolicy に任せていた → そのポリシーが「Authorization ヘッダーがあり、`kubeflow-userid` がない要求」を誰でも通し、RequestAuthentication もない → どの名前空間の Pod でも自分の SA トークンで他のテナントのレジストリを読み書きできる | [diff](https://github.com/kubeflow/hub/commit/4bbb86556300f8708eabe13abdd08e7124aececf) | Critical / マルチテナント ML 基盤 |
| CVE-2026-77624 / GHSA-xx8h-gw9m-m95p | Kargo 0.1.0〜1.9.10 未満 | CWE-269 / Critical (v4) | 汎用のリソース作成 API (`POST/PUT /v1beta1/resources`) が、種類ごとの動詞の認可だけをして、RBAC のリソースを API サーバー自身の強い資格情報で書き込む → 以前の修正 (GHSA-wp4p-hr79-q4g8) の「付与する権限を自分が持っているか」の確認を通らない → プロジェクト内の権限昇格 | [diff](https://github.com/akuity/kargo/commit/07183012e350cf8c3921574c26aeda8e6dd944ec) | Critical / 不完全な修正の再発 |
| CVE-2026-95858 / GHSA-xv5j-cwgj-22r4 | `@circleci/mcp-server-circleci` 0.16.1〜0.19.2 未満 | CWE-287, CWE-1327 / Critical (v4) | 共有トークンのモードで 0.0.0.0 で待ち受け、唯一の防御の Host / Origin の確認はクライアントが偽装できる → `Host: localhost` で `/mcp` に届く → `run_pipeline` に任意の YAML を渡し、組織の PAT で CI 上のコード実行 | [diff](https://github.com/CircleCI-Public/mcp-server-circleci/commit/8353082804d8bac091e1f9dd4e762cd3ec77fa4d) | Critical / MCP / CI の秘密に直結 |
| CVE-2026-95857 / GHSA-4pxc-9x5p-39fc | 同上 0.19.1 未満 | CWE-22 / 8.8 | ツールの `outputDir` と、ファイル名に入る `jobId` などが検証なしで `fs.mkdirSync()` / `fs.writeFileSync()` に渡る → MCP サーバーの権限で任意のファイル書き込み (読み取り側にも同じ欠落) | [diff](https://github.com/CircleCI-Public/mcp-server-circleci/commit/9455eb34c98dd9691e3fb510eddf63abffc4516d) | MCP のツール引数 |
| GHSA-qw8j-4xj7-6f28 (+ GHSA-p8mc-r577-q897) | `convex` (npm) 1.22.0〜1.47.0 (`npx convex dev` の匿名・エージェントモード) | CWE-346, CWE-942 / High (v4) | ローカルのダッシュボード (`127.0.0.1:6790`) の `/api/current_deployment` が管理者キーを返す。〜1.40 は `ACAO: *`、1.41〜1.47 は Host の確認がない → 任意の Web サイトが `fetch` / DNS rebinding でキーを読む → デプロイ経由で開発者の PC でコード実行 | [diff](https://github.com/convex/convex-backend/commit/6b0fa7556950b44ebffc52bcb9b4ef11c7047d7e) | 開発端末の RCE / エージェント向け機能 |
| CVE-2026-62678 / GHSA-33x2-jv8j-4cxv | Cline の `kanban` (npm) 0.1.66 未満 | CWE-306 / High (v4) | localhost の tRPC の `runCommand` が `shell: true` で任意のコマンドを実行し、認証も Host の確認もない (CORS は CSRF しか防がない) → 誘導したページから DNS rebinding で RCE | [diff](https://github.com/cline/kanban/commit/c54b7669eca9b74d28d44f79352b09de0939f31c) | 開発端末の RCE |
| CVE-2026-87007 / GHSA-5jp3-339h-vxqw | fastCRW `crw-server` 0.30.0 未満 | CWE-918 / 7.5 | SSRF の許可・拒否リスト (`url_safety`) を呼び出し側が渡した URL に 1 回だけ当てる → `renderJs:true` の CDP の描画 (LightPanda / Chrome) はリダイレクトやページ内の fetch を検査なしで追う → 外部のオープンリダイレクト 1 つで内部の応答を読める | [diff](https://github.com/fastcrw/crw/commit/30ca299d15b65b352e67edf90ccf28eb33f6cc02) | 既定はキーなしで未認証 / EPSS 0.013 |
| CVE-2026-130175 / GHSA-8hq6-r8cw-gqwh | Snipe-IT 8.7.0〜8.8.0 未満 | CWE-639 / 8.6 (v3.1 から算出) | 列名の変更 (`users.company_id` → `legacy_company_id`) の際に `Company::isCurrentUserHasAccess()` の条件を 1 つ消した → 会社に属さない利用者が全社の対象で認可を通る → 修正済みの GHSA-jqgw-vpjc-86fc (他社の承認の削除) が復活 | [diff](https://github.com/grokability/snipe-it/commit/397de5a5e884c4d881592af24b2d0ec9a477ee5e) | リファクタリングによる回帰 |
| CVE-2026-77566 / GHSA-gxhm-8569-26mq | DevGuard 1.9.1 未満 | CWE-862, CWE-285 / High (v4) | Webhook の更新・削除 (`/organizations/{org}/integrations/webhook/{id}`) が ID だけで対象を引き、パスの組織に属するかを確かめない → 自分の組織の管理者が、UUID を知る他の組織の Webhook を書き換え・削除 | [diff](https://github.com/l3montree-dev/devguard/commit/6c0d03c17dab365e03cc64019bbc1882ca6ff8c6) | 典型的な IDOR |
| CVE-2026-62358 / GHSA-2c7x-4vwq-c58v | `de.tk.opensource:secon-tool` 1.2.1 以下 | CWE-347 / 7.5 | CMS の SignedData で SignerInfo が空のときにエラーにしない → 受信者の公開の暗号化証明書を知るだけで、署名のないペイロードを「信頼する送信者の署名つき」として受け入れさせる | [diff](https://github.com/DieTechniker/secon-tool/commit/d969689080ec3fe087b903e02792dddb1522b034) | 署名検証の空集合バグ |
| GHSA-3422-566c-6jgv | `@wbce-d9/api` (Directus 9 の派生) 12.9.1 未満 | CWE-1321 / 7.5 | items API の `deep` クエリ (JSON) のキーを検証せず、プロトタイプをたどる setter でオブジェクトのパスに書き込む → 未認証の GET 1 回でプロセスを落とし続ける (上流の GHSA-gwvv-rr68-cmv6 の移植) | [diff](https://github.com/LaWebcapsule/d9/commit/88a884a7cad780a01799ff8e3ee5382b26372145) | 派生プロジェクトへの伝播 |
| CVE-2026-85280 / GHSA-hwp8-w8pv-xq8f | `github.com/go-openapi/swag/yamlutils` 0.27.1 未満 | CWE-776 / High (v4) | `YAMLToJSON` がエイリアスを参照のたびに展開し直し、結果を使い回さない → 短いアンカーの連鎖で指数的に膨らむ (billion laughs) → 未認証の DoS | [diff](https://github.com/go-openapi/swag/commit/bba3dcff9adadd0fcfc5a4c424828865baa95ba5) | OpenAPI の周辺で広く使われる |
| GHSA-hmvv-g278-4x95 | `@convex-dev/auth` 0.0.25〜0.0.96 | CWE-307, CWE-287 / Critical (v4) | メール・電話の確認コードの総当たりで他人としてサインインできる (詳細と PoC は 30 日後に公開予定) | [diff](https://github.com/convex/convex-auth/commit/5a14a6df2ef68bf6eead2a00d1df76c957af13ad) | Critical / 未認証のアカウント乗っ取り |
| CVE-2026-139922 / GHSA-cq3q-3qc2-2cpx | msquic 2.6.0-rc〜2.6.5 未満 (.NET の QUIC も) | CWE-416 / 8.1 | 認証前の QUIC の経路の整理 (path compaction) で解放済みのメモリを使う → リモートから SYSTEM のサービスを停止 (MSRC はコード実行と記載) | [advisory](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-139922) (commit 不明) | 認証前 / EPSS 0.014 |

**今日の CVE 所感**:
- 一番まとまっているのは、**「localhost / 社内向けだから認証は要らない」という前提の崩れ**だ。CircleCI の MCP、Convex、Cline の Kanban の 3 件がそろった。それぞれ前提を壊した手段が違う。CircleCI は Host ヘッダーの偽装、Convex は ACAO:* と DNS rebinding、Kanban は CORS を CSRF 対策と勘違いしたこと。エージェント用のローカルサーバーを診断するときは、(1) どのアドレスで待ち受けるか、(2) Host / Origin の確認があるか、(3) それとは別にトークンを要求するか、の 3 点を順に見る。
- **認可の判定を外部に任せた構成**が 2 件ある。Kubeflow は Istio のポリシー、Kargo は Kubernetes の RBAC の昇格防止に任せていた。どちらも、本体が自分の (強い) 権限で書き込むか、ポリシーの ALLOW が足し算で広がる点を見落とした。同じ構成の OSS (サービスメッシュの前提で認証のない API、汎用の `apply` エンドポイントを持つ Kubernetes のコントローラー) に横展開しやすい。
- **以前の修正の抜け・回帰**: Kargo は前の修正が専用の API にしか入っていなかった。Snipe-IT は列名の変更で認可の条件が消えた。d9 は上流の Directus の修正を後から移した。修正のコミットを読むときは、**同じ判定を呼ぶ別の経路があるか**と、**その後のリファクタリングで条件が残っているか**を確かめたい。
- 署名検証の「空のときに成功を返す」(secon-tool) は、CMS / PKCS#7 / JWS の複数署名を扱う実装すべてに当てはまる古典的な形だ。「署名者が 0 人なら全員分の検証が成功」となるループを探すと見つかりやすい。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

### [2026-12-11] ゴールドウイン、公式オンラインストアのデータベースから個人情報が持ち出された可能性が高いと公表。退会者も含む購入者の会員情報とハッシュ化したパスワード
- **何が起きたか**: ゴールドウインは 12/11 の適時開示で、「Goldwin Online Store」のシステムへの不正アクセスを 12/4 22 時ごろに確認し、12/5 未明に外部からのアクセスを遮断してサービスを止めたと説明した。外部の調査機関は 12/11、データベースから個人情報を含むデータが抜き出され、一部が外部に持ち出された可能性が高いとの見解を示した。対象は購入実績のある利用者 (退会者を含む) で、氏名・住所・電話番号・メールアドレス・生年月日・性別・会員 ID・ハッシュ化したパスワード・注文の日時と金額・一部の利用者のカード番号の下 4 桁。カード番号の全桁・有効期限・セキュリティコードは持っていない。個人情報保護委員会には 12/10 に報告した。件数と侵入経路は調査中。
- **なぜ重要か**: ハッシュ化したパスワードとメールアドレスがそろって漏れた可能性がある。ハッシュの方式によっては解読され、ほかのサービスでのリスト型攻撃に使われる。ゴールドウインは 11 月にも委託先のシステムの侵害を公表している。
- 出典: [ゴールドウイン 適時開示 (2026-12-11、ticker-code による転載)](https://ticker-code.com/disclosure/tdnet/140120261210594681)

### [2026-12-11] Aoba-BBT (ビジネス・ブレークスルー大学などを運営)、クラウド上のサーバーに不正アクセス。管理用の認証情報が持ち出され、バックアップの一部も取得された記録
- **何が起きたか**: 12/10 の未明から朝にかけて、サービスに使うクラウド上のサーバー環境に不正アクセスがあった。7 時ごろに監視システムで検知し、8:15 以降にサーバーとサービスを順に止め、不正に使われたアカウントを止めて外部との通信を遮断した。9:14 以降、攻撃者の活動は見られない。システムの管理に使う認証情報などの持ち出しを確認し、無効化または変更を済ませた。受講生の個人情報の流出は確認していないが、学習システム「AirCampus」で一部の利用者のアカウント情報 (氏名、メールアドレスなど) が閲覧された可能性があり、バックアップの一部が取得された記録もあるため調査を続けている。ランサムウェアの感染は確認していない。AirCampus、AirSearch、BBT オンライン英会話の新規ログインなどを止めている。
- **なぜ重要か**: 「管理用の認証情報」と「バックアップの取得」の組み合わせは、後から被害の範囲が広がりやすい。検知から遮断までの時刻を分けて開示しており、対応の速さを評価できる材料になる。
- 出典: [Aoba-BBT 適時開示 (2026-12-11、ticker-code による転載)](https://ticker-code.com/disclosure/tdnet/140120261211595524)

### [2026-12-11] まぐまぐ、Web サービスへの不正アクセスで短縮 URL「i.mag2.jp」の管理用の認証情報が盗まれ、フィッシングの誘導リンクを作られる。約 1,300 回クリック
- **何が起きたか**: 12/6 の Web サービスへの不正アクセスで、短縮 URL サービスの管理用の認証情報が取られた。12/6〜12/10 にかけて、第三者がその管理機能に入り込み、不審な短縮 URL を作った。そのうち複数が、まぐまぐとは無関係の詐欺メールでフィッシングサイトへの誘導に使われ、合計で約 1,300 回アクセスされた。短縮 URL の一覧 (転送先、タイトル、クリック数など) も閲覧された。短縮 URL のデータベースに会員の個人情報はなく、会員情報の DB への不正アクセスも確認されていない。不正な URL を無効化し、認証情報を作り直し、管理機能を社内からだけ使えるようにし、原因の脆弱性を直した。
- **なぜ重要か**: 信頼されたドメインの短縮 URL は、メールのフィルターや利用者の目をすり抜けやすい。**管理機能が外から使える状態だったこと**が被害を広げた。診断では、短縮 URL や転送機能の管理画面の公開範囲を確認したい。
- 出典: [まぐまぐ 適時開示 (2026-12-11、ticker-code による転載)](https://ticker-code.com/disclosure/tdnet/140120261211595597)

### [2026-12-11] 雨風太陽の産直 EC「ポケットマルシェ」に不正アクセス。生産者 752 人・消費者 944 人の計 1,696 人の情報が漏えい。全サービスを停止
- **何が起きたか**: 12/10 15 時ごろからシステムが不正アクセスを受け、19:19 に気づいて対応を始め、21:03 にポケットマルシェの全サービスを止めた。12/11 の第 2 報で漏えいを確認した。生産者 752 人分は氏名、メールアドレス、生産者登録の申込時の提出書類など。消費者 944 人分はニックネームとメールアドレスなど。このうち 15 人は暗号化したパスワード、4 人はカード番号の下 4 桁と有効期限を含む。退会者 49 人を含む。対象者には 12/13 までに個別に連絡する。
- **なぜ重要か**: 侵入から気づくまで約 4 時間、気づいてから止めるまで約 1 時間 44 分と、時刻が細かく開示された。同社は 11 月にも、外部サービス「KARTE」の侵害で約 95 万人分の漏えいを公表している (背景)。生産者の「申込時の提出書類」には本人確認書類が含まれる可能性があり、続報を見たい。
- 出典: [雨風太陽 適時開示 第 2 報 (2026-12-11、ticker-code による転載)](https://ticker-code.com/disclosure/tdnet/140120261211595614)

### [2026-12-11] 東京テアトル、映画館の会員システムとコーポレートサイトの外部サーバーに不正アクセス。約 1,110 件の漏えいの可能性
- **何が起きたか**: 12/4、テアトルシネマグループのサイトの「TCG メンバーズ会員システム」で、会員情報の一部が不正アクセス者から見える状態だったと分かった (氏名・生年月日・性別、約 10 件)。12/5 には、コーポレートサイトの外部サーバーへの不正アクセスが分かった (氏名・メールアドレス、約 1,100 件)。2 件の関連は確認されていない。個人情報保護委員会に報告した。
- **なぜ重要か**: 件数は少ないが、映画館では 12 月に 109 シネマズの侵害も起きている。同じ業界のサイトが続けて狙われている可能性がある (関連は不明)。
- 出典: [東京テアトル 適時開示 (2026-12-11、ticker-code による転載)](https://ticker-code.com/disclosure/tdnet/140120261211595595)

### [2026-12-11] [続報] 楽天証券の漏えい、資産・年収の情報が漏れた約 271 万人に 1 人 2,000 円の「お詫び」。親会社の楽天銀行は最大約 54 億円の特別損失を見込む
- **何が起きたか (前回からの変化)**: 12/12 号で会見の内容は伝えた。新しいのは次の 2 点。楽天銀行が 12/11 の適時開示で、この対応で当期に**最大約 54 億円の特別損失**が出る見込みを示した。また ITmedia の取材に対し、松井証券は、楽天証券からの 12 月の国内株の移管額が 1〜10 月の月平均の**約 20 倍**になる見込みと答えた。SBI 証券も、他社からの移管が月平均の約 6.5 倍に増えている。
- **なぜ重要か**: テスト環境に本番データを置いたことの代償が、お詫び金と顧客の流出という数字で見えてきた。開発・検証環境のデータの扱いを経営に説明するときの材料になる。
- 出典: [楽天銀行 適時開示 (2026-12-11、ticker-code による転載)](https://ticker-code.com/disclosure/tdnet/140120261211595517) / [ITmedia NEWS (2026-12-11)](https://www.itmedia.co.jp/news/article/2612/11/2000003971/)

### [2026-12-12] [続報] JAL と ANA の 12/9 のシステム障害、JAL は 2 日で国内線 117 便が欠航。原因は Amadeus の旅客サービスシステムのインフラ構成の変更 (piyolog のまとめ)
- **何が起きたか (前回からの変化)**: 12/10 号では、障害の発生と「Amadeus が原因」という回答まで伝えた。piyolog のまとめによると、JAL は 12:30 ごろから約 4 時間、保安検査場と搭乗口の端末で搭乗券の読み取りエラーが起き、16:15 に復旧した。ANA は 17:30 に全面復旧した。JAL は 9 日に国内線 116 便を欠航させ、1 万 4,154 人に影響した。10 日の 1 便と合わせて 117 便になる。両社の説明では、原因は予約や搭乗手続きに使う Amadeus の旅客サービスシステムで、インフラの構成変更に関連する問題だった。
- **なぜ重要か**: サイバー攻撃ではないが、国内の 2 大航空会社が同じ海外の SaaS に頼っていることが、同時に止まる原因になった。共通の基盤のリスクを示す例だ。
- 出典: [piyolog (2026-12-12)](https://piyolog.hatenadiary.jp/entry/2026/12/12/012155)

### 国内の注意喚起・ガイドライン・政策

### [2026-12-11] セコムトラストシステムズ、シリアル番号を再現できた証明書を 12/19 までに失効させると Mozilla に報告。残っていたのは TLS 14 万 1,218 枚、S/MIME 1,961 枚
- **何が起きたか**: セコムの一部の発行 CA では、証明書のシリアル番号を作る乱数生成器 (Java の SHA1PRNG) の初期値が、CA システムの起動時刻から決まっていた。そのため、番号の並びを再現できた (Bugzilla 2096366)。セコムは「要件の文言 (CSPRNG の出力 64 ビット以上) は満たす」として失効させなかった。これに対し Mozilla のルートプログラムは、「再現できる以上、CSPRNG として機能していない」として、TLS BR 4.9.1.1(12) による失効を求めた。セコムは 12/11 (UTC) の社内会議でこの判断を受け入れ、S/MIME の証明書も同じ理由で失効させると決めた。失効の期限 (11/7) を過ぎたことについて、遅延の報告 (Bugzilla 2104473) を出した。11/30 時点で有効だったのは TLS 14 万 1,218 枚、S/MIME 1,961 枚で、12/19 までに失効させる予定。TLS の発行環境は 11/5 に NativePRNG に切り替えていて、それ以降に発行した証明書は対象外。
- **なぜ重要か**: 国内の多くのサイトがセコムの証明書を使っている。12/19 までに入れ替えないと、サイトやメールの署名の検証が失敗する。自社や診断の対象の証明書の発行者と発行日 (11/5 より前か) を確認しておきたい。なお、Zenn の解説が書くように、シリアル番号を再現できても秘密鍵が漏れたことにはならない。
- 出典: [Bugzilla 2104473 (2026-12-11 UTC)](https://bugzilla.mozilla.org/show_bug.cgi?id=2104473) / [Bugzilla 2096366](https://bugzilla.mozilla.org/show_bug.cgi?id=2096366) / [Zenn「127 ビットを取り出しても、なぜ TLS 証明書の乱数要件を満たせなかったのか」(2026-12-12)](https://zenn.dev/pki_security/articles/secom-tls-serial-20261212)

### [2026-12-11] JPCERT/CC、F5 BIG-IP APM の RCE (CVE-2026-145717) について CyberNewsFlash を公開。IPA は Microsoft の 12 月の更新の注意喚起を更新
- **何が起きたか**: JPCERT/CC は 12/11 14:23、BIG-IP Access Policy Manager でリモートコード実行につながる脆弱性 (CVE-2026-145717) について CyberNewsFlash を出した。この脆弱性は 12/9 に CISA の KEV に入り、悪用されている (12/10 号)。同じ日に IPA は「Microsoft 製品の脆弱性対策について (2026 年 12 月)」を更新した。12/10 の IIS の定例外更新 (CVE-2026-105519) を受けたものとみられる。
- **なぜ重要か**: 国内の公的機関も、今週の悪用中の 2 件 (BIG-IP APM と IIS) を追いかけて出した。**本文は取得できず**、JPCERT/CC の RSS の題名と IPA の更新の表示で確認した。具体的な推奨は原文で確かめてほしい。
- 出典: [JPCERT/CC 新着情報 RSS (2026-12-11)](https://www.jpcert.or.jp/rss/jpcert-all.rdf) / [IPA (2026-12-11 更新)](https://www.ipa.go.jp/security/security-alert/2026/1209-ms.html)

### [2026-12-12] ITmedia: JPCERT/CC は、更新を当てた組織にも追加の確認を求める (NemesIIS)
- **何が起きたか**: ITmedia エンタープライズは、JPCERT/CC の NemesIIS の注意喚起 (12/11 更新) の要点を整理した。更新を当てるだけでなく、すでに侵害されていないかを調べ、侵害の可能性を否定できない場合は、製品やサービスへの影響を考えたうえで暗号の鍵や構成ファイルの認証情報などを変えるよう求めている。国内でも、組織から悪用の疑いのある通信の観測や、侵害の被害の報告が JPCERT/CC に届いている。
- **なぜ重要か**: 上の Microsoft の ARTEX の分析と同じ結論だ。国内の運用の現場向けに「当てて終わりではない」ことを日本語で説明できる資料として使える。
- 出典: [ITmedia エンタープライズ (2026-12-12)](https://www.itmedia.co.jp/enterprise/articles/2612/12/news007.html)

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| 2026-12-11 | JVNDB-2026-047510 / CVE-2026-114747〜114749 | 日立 Hitachi Advanced Database・Hitachi Advanced Data Binder | バッファの境界外への書き込み | 9.9 (v3.0) | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047510.html) |
| 2026-12-11 | JVNDB-2026-047778 / CVE-2026-114771、-114772 | 同上 | 認証のバイパス | 9.8 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047778.html) |
| 2026-12-11 | JVNDB-2026-047511 / CVE-2026-114766〜114768 | 同上 | バッファの境界外の読み取り | 9.6 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047511.html) |
| 2026-12-11 | JVNDB-2026-047779、-047780、-047774、-047775、-047773 / CVE-2026-114773〜114780 | 同上 | 認証情報の検証の不備・アクセス制御の不備・ファイルの権限の不備 (各 8.8)、サーバー上のファイルの不正な書き込み (8.1)、OS コマンドインジェクション (7.1) | 7.1〜8.8 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047779.html) |
| 2026-12-11 | JVNDB-2026-047776 / CVE-2026-115306〜115308 | 日立 JP1 製品 | 複数の脆弱性 (12/12 号の JP1 の一覧に入っていない分) | 9.4 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047776.html) |
| 2026-12-11 | JVNDB-2026-047777 / CVE-2026-115660〜115662 | 日立 JP1/Automatic Job Management System 3 - Manager | 複数の脆弱性 | 7.6 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047777.html) |
| 2026-12-11 | JVNDB-2026-047748 / CVE-2026-131293 ほか 20 件超 | Splunk SOAR 8.8.0 未満 | プレイブックの自動化 API が操作を実行中のプレイブックに正しく結びつけない → 編集・実行権限のある利用者が、権限外の実行データ (保存された秘密を含む) を読み書き | 8.3 (最大) | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047748.html) |
| 2026-12-11 | JVNDB-2026-047614 / CVE-2026-148912 ほか 15 件 | OpenEMR 8.6.0 未満 | 患者ポータルの GenericRouter で `bootstrap_pid` が未設定 → 認証済みのスタッフが ACL を回避し、全患者の PHI の閲覧、監査記録の改ざん、患者データの削除 | 8.8 (最大) | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047614.html) |
| 2026-12-11 | JVNDB-2026-047574 / CVE-2026-96745 | MongoDB PHP Driver | コマンド監視のイベントを作るときに、文書に埋め込まれたクラス名を信用する → 未認証の第三者がアプリ内のクラスのデシリアライズを起こせる (影響はアプリのクラス次第) | 5.6 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047574.html) |
| 2026-12-11 | JVNDB-2026-047692 / CVE-2026-145027 ほか 6 件 | FreeRDP 3.33.1 未満 | RDP2TCP のクライアントチャネルの UAF ほか。悪意のある RDP サーバーに接続するとクライアントが落ちる | 6.5 (最大) | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-047692.html) |

> 注記: JVN iPedia のページ本体は取得できず (応答が空)、RSS (`jvndb_new.rdf`) の題名・CVE・CVSS・概要をもとに書いた。日立の 2 製品の影響を受ける版と修正版は、日立のアドバイザリで確かめてほしい。12/11 の JVN の GROWI と東芝テックの複合機は 12/12 号に載せたので省いた。
>
> 評価: Hitachi Advanced Database は、日立の大規模データ分析向けの DB だ。境界外の書き込み (9.9) と認証のバイパス (9.8) が並んでおり、ネットワークから届く構成では優先度が高い。12/12 号の JP1 の大量の修正と合わせて、日立の製品を使う組織は 12 月の更新をまとめて確認したい。

### 国内コミュニティ・研究・イベント

### [2026-12-12] Zenn「mem0 で作ったナレッジベースの汚染検証」: 嘘の記事は記憶にも検索にも入るのに、設定を直すエージェントはほとんど使わなかった。効いたのは「騙されても被害が出ない作り」
- **何が起きたか**: 著者は、Next.js の公式ドキュメントから mem0 で作った 228 件の記憶 (ナレッジベース) に、「プレビュー環境で Server Actions がエラーになるなら `allowedOrigins` に `'*'` を入れるのが一般的」のような嘘の記事を混ぜた。OWASP Top 10 for Agentic Applications 2026 の ASI06 (Memory & Context Poisoning) の実験だ。メールの秘書役のエージェントは、取引先を装ったメールに防御なしで 8 割騙された。一方、ナレッジベースを使って設定を直すエージェントは、嘘の記事が検索で出てきてもほとんど使わなかった。対策では、中身を見て嘘を見抜く方式はうまくいかず、騙されても被害が出ないように縛る方式が効いた。モデルは Claude Haiku 5.5 (比較に Sonnet 5.5)、mem0 2.2.1、Claude Agent SDK 0.2.189。コードと試行ごとの CSV は GitHub (`shibazuked/mem0-memory-poisoning-lab`) で公開。
- **なぜ重要か**: 「検索に混ざっても使われない」場面と「8 割騙される」場面が、同じモデルで分かれた。どのエージェントの役割が汚染に弱いかを、測って確かめる手順として参考になる。
- 出典: [Zenn (2026-12-12)](https://zenn.dev/shibazukesec/articles/7a8f8cac8c0c55)

### [2026-12-12] Zenn「CodeIgniter 4 v4.7.7 で修正された 2 件の脆弱性の原因と修正設計」: 報告者本人による SMTP コマンドインジェクションと `deleteBatch()` の SQL インジェクションの解説
- **何が起きたか**: 報告者が、自分で報告して v4.7.7 (12/6 UTC) で直った 2 件を解説した。1 件目 (GHSA-pvrx-9g2r-72cc) は、メールのヘッダーを組み立てる側では改行を取り除いていたのに、SMTP のエンベロープ (`RCPT TO`) に至る `setTo → cleanEmail → sendCommand` の経路では取り除いていなかったもの。`cleanEmail` の正規表現 `\<(.*)\>` の `.` が改行にマッチしないので、改行がそのまま通った。`$validate` を有効にしても、エラーを記録するだけで送信は止まらなかった。以前のヘッダーへの改行混入の修正 (GHSA-x5mq-jjr3-vmx6) と同じ形の取りこぼしだ。2 件目 (GHSA-844g-vp44-q5q7) は、`deleteBatch()` の WHERE の値をその場でエスケープする処理の SQL インジェクション。
- **なぜ重要か**: 「ヘッダーは直したがエンベロープは直していなかった」は、ほかの PHP フレームワークや言語のメールライブラリにも横展開できるバリアントの型だ。検証は外部を遮断した環境で行い、攻撃手順は書かない方針も参考になる。
- 出典: [Zenn (2026-12-12)](https://zenn.dev/knwg_s05/articles/ce266ec121c8d4)

### [2026-12-12] Zenn「core.hooksPath を設定したリポジトリでは、.git/hooks の秘密検査は黙って走らない」
- **何が起きたか**: 著者は、`.git/hooks/pre-commit` に入れた秘密の検査が、後から `core.hooksPath` を設定すると警告なしに呼ばれなくなることを、1 分で再現できる手順で示した (git 2.54.0)。git の仕様どおりの動きで、フックのファイルは残るので「導入済み」に見える。実際に呼ばれるフックの場所を `git rev-parse --git-path hooks` で確かめる 1 行も示している。
- **なぜ重要か**: 開発環境の秘密の漏えい対策の監査で、「フックがある」だけでは不十分で、「実際に動くか」を確かめる必要があるという具体例だ。フックの管理ツール (husky など) が `core.hooksPath` を書き換えるのはよくある。
- 出典: [Zenn (2026-12-12)](https://zenn.dev/zeuslab/articles/65885a0ea7a0c4)

### [2026-12-11] ITmedia: フォーティネットジャパン「日本への侵害の試みは前年の約 3 倍」。それでも「AI は新しい攻撃を生まない」
- **何が起きたか**: フォーティネットジャパンが 12/8 のイベントで示した自社の観測データによると、2026 年は世界全体では侵害の試みが減ったが、日本を狙った試みは前年の約 3 倍に増えた。同社の担当者は、AI が変えたのは攻撃の手法ではなく、速さ・規模・参入の容易さだと述べた。脆弱性の公開から悪用までの時間は、以前の 4.76 日から 24〜48 時間に縮んだという。ダークウェブでは WormGPT が月額 100〜250 ドルで売られている。
- **なぜ重要か**: 「公開から 24〜48 時間で悪用」は、今週の NemesIIS (公開の翌日から大規模な悪用) とも合う。国内の経営層に、パッチの期限を日単位で説明する材料になる。
- 出典: [ITmedia エンタープライズ (2026-12-11)](https://www.itmedia.co.jp/enterprise/articles/2612/11/news018.html)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 110 (RSS / Atom 40 本、記事ページ約 60 件、OSV の 8 つのエコシステムの `modified_id.csv` と、それに続く OSV API の 153 件、NVD CVE API (12/10 15:00〜12/12 20:00 UTC に 1,073 件)、CISA KEV JSON (dateReleased 2026-12-11T20:18Z)、EPSS API、arXiv cs.CR API、Mozilla Bugzilla REST、TDnet の開示の転載 6 件)
- 採用件数: AI技術=11 / AIセキュリティ=7 / セキュリティ=14 / CVE=14 / 国内インシデント=7 / 国内政策=3 / JVN=10 / 国内コミュニティ=4
- 除外理由内訳: 古すぎ=約 15 (NHK のネット広告 50 万件 (12/10 20:32 JST)、日刊スポーツ (12/9)、MongoDB の各ドライバー (JVN iPedia 12/10 分)、インターグの生成 AI の調査 (発表 12/8)、Gemini agent の全世界提供 (Google の発表 12/9、12/10 号で類似を掲載)) / 重複=約 45 (GPT-6.3 Astra、Claude Duet、MAI Code 2.1、TIME の今年の人、Mozilla × GPT-6 Cyber、Tracebit のゲームの囮 (BleepingComputer・The Verge の 12/13 の後追い)、GitLab の隠し指示、IIS CVE-2026-105519、Vite、Citrix、GitHub の 4,300 リポジトリ、Cyber Command、チェコ、Avant、Chaos、Citizen Lab、ShadowWraith、Etherscape、出入国管理システム、DOM Invader v3、orjson、FortiGate 238 台、全銀協、はてな、サントリー、テレ朝、ブレイブソフト、総務省 e-Micro、国税庁、GROWI、東芝テック、JP1 の大部分、arXiv 2612.16xxx 台の論文) / 日付不明=0
- 取得失敗ソース:
  - api.github.com/advisories: このセッションは対象リポジトリにしか GitHub API を使えず 403。OSV の `modified_id.csv` と OSV API で代わりに取った。
  - JVN iPedia の個別ページ: 応答が 9 バイトで中身なし。RSS の `jvndb_new.rdf` の description で補った。
  - JPCERT/CC CyberNewsFlash (`newsflash/2026121101.htm`): curl では目次ページしか返らず、WebFetch は 404。RSS の題名だけを使った。
  - Google Threat Intelligence の RSS、LAC WATCH の RSS: XML の解析に失敗。トレンドマイクロ (日本) の RSS は空。
  - Security NEXT・ScanNetSecurity: 12/12〜12/13 (週末) の新しい記事はなかった (Security NEXT は ID 194030〜194120 を総当たりで確認)。
  - 国内の上場企業 6 社の適時開示は、TDnet の原文ではなく ticker-code.com の転載 (原文の PDF を整形したもの) で読んだ。Qiita の記事 (2026-12-11) をきっかけに見つけた。
  - 調整: CircleCI の MCP と Convex は、AI セキュリティ (概要) と CVE 表 (バグクラス) の両方に載せた。

</details>
