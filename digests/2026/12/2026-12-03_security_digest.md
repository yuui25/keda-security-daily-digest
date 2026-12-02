# KEDA Daily Digest — 2026-12-03 (JST)

> 採用範囲: 公開日 2026-12-01 〜 2026-12-03
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

今日の中心は **Django の定例外のセキュリティリリース (6.1.4 / 6.0.11 / 5.2.20、7 件)** だ。GeoDjango の `RasterField` に値を入れるだけで、任意の場所にファイルを書ける (CVE-2026-124827、研究者の呼び名は「Django4Shell」)。研究者は `sitecustomize.py` を置いて RCE にする手口を公開した。同じ部分の修正漏れはこれで 3 回目だ。同時に ORM の `range` / `in` の SQLi (CVE-2026-132092) も直った。
海外のセキュリティでは、HPE Networking Central On-Premises の 12 件 (最高 10.0 のハードコードされた資格情報)、Chrome 158 の 229 件 (約 80 件は Anthropic と OpenAI の報告)、Android の 12 月の更新が重い。PortSwigger は HTML サニタイザー 15 種へのバイパスと、新しい HTML の機能による mXSS を公開した。CISA KEV は 11/30 から追加がない。
AI セキュリティでは、Microsoft が CyberStrikeAI の C2 につながった ISP への侵入 (最初のコマンドから 13 分で 3 台に Web シェル) を分析した。英国 AISI の堅い模擬企業網は、GPT-6.2 Astra に中央値 15.4 時間、168 ドルで攻略された。Unit 42 は、LLM が 300 秒ごとに次の攻撃を選ぶ RAT「Neural Override」を報告した。AI 技術では、Anthropic が「エージェントにコードを読ませる方が、ファジングや記号実行よりロジックバグを見つけた」という比較を公開し、AWS は Claude のオンプレミス提供を発表した。
国内では大型の漏えいが相次いだ。富国生命のマイページ (最大約 52 万人、口座情報を含む)、CBT-Solutions の試験の申込システム (他人のログイン ID とパスワードを書き換えられた。約 121 万件)、安楽亭 (約 56 万件)、メディカルノート (医療相談の内容を含む)、NTT データの LDPf を使う京都銀行、ビューカード、JTN マップ (パスワードを含む約 28 万件)、109 シネマズだ。
**今日まず見るべき 2 件**: (1) 担当する Django アプリで GeoDjango の `RasterField` を使っていないかを確かめ、使っていればすぐ更新し、管理画面とシリアライザーの入力経路を見る。(2) HPE Networking Central On-Premises を使っていれば 2.5.8.13 に上げ、管理画面が管理用の VLAN の外から届かないかを確かめる。

## 今日の深掘り

### Django「Django4Shell」(CVE-2026-124827): GeoDjango の `RasterField` への代入で任意の場所にファイルを書き、RCE に至る。同じ箇所で 3 回目の修正漏れ

- **概要** (事実):
  - Django は 12/2、6.1.4 / 6.0.11 / 5.2.20 を出し、7 件の脆弱性を直した。最も重いのは CVE-2026-124827 で、Django の基準では "high"。発見者 (Mohammed Fathy 氏) は CVSS 9.0 としている。
  - `django.contrib.gis.db.models.RasterField` に、利用者が決めた `name` と既定以外の GDAL ドライバーを含むラスターの定義を代入すると、GDAL が攻撃者の指定した場所にファイルを書く。Django は「ドライバーによっては RCE になりうる」と書いている。
  - `RasterField` のフォームは `CharField` に落ちるため、管理画面に登録したモデル、ModelForm、書き込みのできるシリアライザーから既定で届いた。`RasterField` は PostGIS でのみ使え、ジオメトリのフィールドは影響を受けない。
  - 同時に、`range` / `in` の SQLi (CVE-2026-132092、"high")、`truncatechars_html` の XSS (CVE-2026-115868)、`build_absolute_uri()` のドットセグメントの正規化によるキャッシュポイズニング (CVE-2026-125673)、管理画面の一覧での情報漏えい 2 件 (CVE-2026-119642 / CVE-2026-127929。後者は OpenAI の報告で、CVE-2010-4534 の 5.0.3 での回帰)、`OGRGeometry.wkb` のヒープオーバーフロー (CVE-2026-132809) も直った。
- **技術的な中身**:
  - sink は GDAL のラスターの作成だ。dict や JSON の文字列でラスターを定義すると、`name` が出力先のパス、`driver` が出力形式になる。GTiff などファイルを書くドライバーを選べば、パスと中身を攻撃者が決められる (研究者の説明)。
  - 研究者が示した RCE への道筋は、ワーカーのカレントディレクトリ (ふつう `sys.path` に入る) に `sitecustomize.py` を書くことだ。Python は起動のたびにこれを読むので、runserver の再読み込み、gunicorn のワーカーの fork、`manage.py` の cron、サブプロセスの起動のどれかでペイロードが動く。`site-packages` への `.pth`、ソースの上書き、static への Web シェルも挙げている。`model.save()` は要らない。
  - 前提は認証で、研究者によるとスタッフの権限だ。ただし、書き込みのできる API のシリアライザーに `RasterField` があれば、一般の利用者にも開いている可能性がある (自分の評価)。
  - 修正 (Django の発表): `RasterField` の `editable` を既定で `False` にし、ModelForm には明示しないと入らないようにした。dict や JSON の文字列で既定以外のドライバーを指定すると `GDALException` を出す。別のドライバーを使うには `GDALRaster` で包んで「信頼した値」と示す。**Django は、この変更が止めるのはファイルの書き込みだけで、信頼できない入力を代入すれば SSRF は今も起こりうると明記している。**
- **背景・経緯** (範囲外の過去の事象。THN と研究者の説明による背景):
  - CVE-2026-15307 (2026 年 8 月修正): GeoDjango の空間ルックアップでのラスターの解析から、サーバー側にファイルを書けた。
  - CVE-2026-87890 (2026 年 10 月修正): GDAL の VRT が外部のラスターを参照する値で SSRF。Django は「CVE-2026-15307 の修正で見落とされた」と説明し、bytes のラスターは `GDALRaster` で包む後方互換性のない変更を入れた。
  - 今回は、その保護が「フィールドへの代入」の経路に届いていなかった。sink (GDAL) は同じで、入口だけが違う。
- **なぜ今これが重要か** (評価):
  - 修正漏れが 3 回続いたのは、「GDAL に信頼できない定義を渡す経路」を全部数えずに、報告された入口だけを塞いできたからだと読める。コード監査では、sink 側から呼び出し元をすべてたどる練習台になる。
  - 管理画面のスタッフを「信頼できる利用者」とみなす診断は多い。スタッフ権限からホストの侵害に届く経路は、権限の分け方の報告で重く扱うべきだ。
  - 悪用の報告はまだない。ただし手口はかなり具体的に公開されており、完全な PoC はすぐ出ると見るべきだ。SSRF が残る点は、修正版でも診断の項目になる。
- **読者が今日できること**:
  - コードを検索する: `grep -rn "RasterField\|GDALRaster(" --include=*.py .`。`RasterField` を ModelForm やシリアライザーで書き込み可能にしている箇所と、利用者の入力を `GDALRaster(...)` で包んで代入している箇所 (修正後も危ない) を洗い出す。
  - 更新の確認: `python -c "import django; print(django.get_version())"` が 6.1.4 / 6.0.11 / 5.2.20 以上か。更新後は、CVE-2026-125673 に合わせてキャッシュを消す (既存のキャッシュは無効にならないと Django は書いている)。
  - 侵害の確認: アプリのディレクトリと `site-packages` に最近作られた `sitecustomize.py` / `*.pth` がないか (`find / -name sitecustomize.py -newermt 2026-11-01 2>/dev/null`)。GeoDjango の管理画面への POST のログで、`driver` や `name` を含む JSON を探す。
- 出典: [Django weblog](https://www.djangoproject.com/weblog/2026/dec/02/security-releases/) / [The Hacker News](https://thehackernews.com/2026/12/new-django4shell-vulnerability-enables.html) / [django4shell.com](https://django4shell.com/) / 修正コミット (main): [a3934ab](https://github.com/django/django/commit/a3934abd4c0d43430efec34d6ae933794df2c2f5)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-03] OAuth 2.0 (6): 提供者が確かめていない登録情報を信じる欠陥と、OpenID Connect の基本 (scope・claim・`id_token`) を押さえる
- **種類**: OAuth 2.0 / OpenID Connect / アカウント乗っ取り
- **今日の範囲**: OAuth の最初のページの残り「Unverified user registration」と、下位ページ OpenID Connect の前半 (What is OpenID Connect? / How does OpenID Connect work? の roles・claims and scopes・ID token)。
- **仕組みの肝**: クライアントは「提供者が持つ利用者の情報は正しい」と暗黙に信じるが、提供者がその情報を確かめているとは限らない。
  - **確かめていない登録**: 提供者によっては、メールアドレスを含む登録情報を検証せずにアカウントを作れる。攻撃者が被害者と同じメールアドレスで提供者に登録し、クライアントがその値で利用者を引き当てると、被害者として入れる。
  - **OpenID Connect の役割**: OAuth に本人確認の層を足した標準。登場するのは relying party (クライアント)、end user、OpenID provider の 3 者。
  - **scope と claim**: scope は提供者をまたいで共通で、`openid` が必須、`profile` `email` `address` `phone` が任意。各 scope が、利用者についての claim (`family_name` などのキーと値) の読み取りを許す。
  - **`id_token`**: JWS で署名された JWT で、claim と「いつ・どう認証したか」が入る。信頼の根拠は署名だけだ。Academy は、検証用の鍵がふつう同じ通信路 (`/.well-known/jwks.json`) で配られるので攻撃の余地は残ると注意している。`response_type=id_token token` や `id_token code` のように組み合わせられる。
- **実例で見ると**: **nOAuth (Descope、2023 年 6 月公開)**: Microsoft Azure AD のマルチテナントの OAuth アプリで、利用者の識別に `email` claim を使っていたものが対象。Azure AD の `email` は利用者が自由に書き換えられ、検証もされない。攻撃者は自分のテナントでメールの属性を被害者のアドレスに変え、「Microsoft でログイン」を押すだけで、メールでアカウントを統合するアプリの被害者のアカウントに入れた (被害者が Microsoft のアカウントを持っていなくても成立)。Microsoft は `xms_edov` claim と、未検証ドメインの `email` を消す `RemoveUnverifiedEmailClaim` を追加した。Academy の「提供者の未検証の情報を信じる」の実例で、識別には `sub` を使うべきだという結論になる。
- **自分の診断で試すこと**:
  - **識別に使う claim を特定する**: 自分の提供者アカウントのメールアドレスを別の自分のアカウントの値に変えてログインし直す。別アカウントに入れれば、`sub` ではなくメールで引き当てている。
  - **未検証のメールで連携する**: メールの確認をしない提供者 (または確認前の状態) で、対象に既にあるアカウントと同じアドレスを使ってソーシャルログインする。既存のアカウントに統合されれば当たり。
  - **先回りの登録も見る**: 逆向きに、対象のサービスへ先にメールアドレスだけで登録し、あとからソーシャルログインで入った本人と同じアカウントになるかを確かめる。
  - **OpenID Connect かを見分ける**: 認可の要求に `openid` の scope があるかを見る。無ければ `openid` を足す、`response_type` を `id_token` に変えて、エラーの出方を観察する。
  - **`id_token` の中身を読む**: 返った JWT をデコードし、どの claim が入り、クライアントがどれを使っているかを確かめる (署名の検証の確認は (8) で扱う)。
- 出典: [Web Security Academy: OAuth 2.0 authentication vulnerabilities](https://portswigger.net/web-security/oauth) / [Web Security Academy: OpenID Connect](https://portswigger.net/web-security/oauth/openid) / [Descope (Omer Cohen)](https://descope.com/blog/post/noauth)

### [2026-12-03] OAuth 2.0 (7): OpenID Connect 固有の入口。認証なしの動的クライアント登録と `request_uri` で SSRF と検証の回避を確かめる
- **種類**: OpenID Connect / SSRF / 動的クライアント登録
- **今日の範囲**: OpenID Connect のページの後半 (Identifying OpenID Connect / OpenID Connect vulnerabilities: Unprotected dynamic client registration / Allowing authorization requests by reference)。
- **仕組みの肝**: OpenID Connect は、提供者に「クライアントが指定した URL を取りに行く」機能をいくつも足す。そこが SSRF と検証回避の入口になる。
  - **設定ファイルが地図になる**: `/.well-known/openid-configuration` に、登録のエンドポイントや対応する機能が並ぶ。まずここを読む。
  - **動的クライアント登録**: 仕様では、専用の `/registration` エンドポイントへ JSON を `POST` してクライアントを登録する。提供者は認証を求めるべきだが、求めない実装では誰でも悪意のあるクライアントを登録できる。
  - **URI の項目は二次的な SSRF**: 登録の項目には `logo_uri` や `jwks_uri` のような URI がある。提供者がそれを保存し、あとで取りに行くと、内部の宛先に届く。
  - **`request_uri` (参照による認可要求)**: 認可のパラメーターを JWT にまとめ、その場所を `request_uri` で渡す方式。これも SSRF の入口になる。さらに、クエリの `redirect_uri` は検証しても JWT の中の同じ値は検証しない実装では、検証を迂回できる。`request_uri_parameter_supported` が目印だが、書かずに対応しているサーバーもある。
- **実例で見ると**: **MITREid Connect と ForgeRock OpenAM (PortSwigger Research、Michael Stepankin 氏、2021 年 3 月公開)**: MITREid Connect の `/register` はセッションを確かめず、認証なしでクライアントを登録できた。登録した `logo_uri` は、利用者がクライアントのロゴの API を開いたときにサーバー側で取得され、画像かどうかも確かめないので内部の URL に届いた (CVE-2021-26715。XSS にもなる)。同じ記事は、`jwks_uri` が token エンドポイントで `client_assertion` を検証するときに、`sector_identifier_uri` が登録時や認可時に取得されうること、`/authorize` の `request_uri` は動的登録が無効でも通る場合があることを挙げる。MITREid Connect では、内部転送先でクエリの値がそのまま束縛され、`redirect_uri` の検証を外せる欠陥 (CVE-2021-27582) も見つかった。Academy の 2 節がそのまま実物で確認された例だ。
- **自分の診断で試すこと**:
  - **設定ファイルを読む**: `/.well-known/openid-configuration` を取得し、`registration_endpoint` と `request_uri_parameter_supported` の有無を控える。
  - **認証なしで登録を試す**: 登録のエンドポイントへ、認証のヘッダーを付けずに最小の JSON を `POST` する。`client_id` が返れば認証が無い (検証用の環境か、許可された範囲で行う)。
  - **URI の項目の取得を見る**: 登録の `logo_uri` や `jwks_uri` に自分の管理する受け口の URL を入れ、登録時と、その後の同意画面の表示やトークンの要求のあとでアクセスが来るかを見る。来れば、宛先の制限 (内部アドレスの拒否) を確かめる。
  - **`request_uri` を足す**: `/authorize` に `request_uri` を足し、自分の受け口へ取得が来るかを見る。設定に書かれていなくても試す。
  - **JWT の中の値の検証**: `request_uri` や `request` に対応していれば、クエリでは拒否される `redirect_uri` を JWT の中にだけ入れて、扱いが変わるかを見る。
- 出典: [Web Security Academy: OpenID Connect](https://portswigger.net/web-security/oauth/openid) / [PortSwigger Research (Michael Stepankin)](https://portswigger.net/research/hidden-oauth-attack-vectors)

### [2026-12-03] OAuth 2.0 (8): 防ぎ方を診断のチェックリストに読み替える。完全一致・`state` の結び付け・`id_token` の署名検証
- **種類**: OAuth 2.0 / 対策 / JWT
- **今日の範囲**: 下位ページ How to prevent OAuth authentication vulnerabilities の全体 (For OAuth service providers / For OAuth client applications)。OAuth 2.0 はここまでで完了。
- **仕組みの肝**: 仕様そのものにはほとんど保護が無く、提供者とクライアントの両方が主要な入力を検証して初めて安全になる。対策の各項目は、そのまま「無ければ指摘」の確認項目になる。
  - **提供者: `redirect_uri` は完全一致**: クライアントに許可リストを登録させ、パターンではなく、できる限りバイト単位の完全一致で比べる。
  - **提供者: `state` を強制しセッションに結び付ける**: セッション cookie を含むハッシュなど、推測できずセッション固有の値にする。盗んだ認可コードも使いにくくなる。
  - **提供者: トークンの発行先と scope を確かめる**: リソースサーバーは、アクセストークンが要求元と同じ `client_id` に発行されたものか、要求の scope が最初に許可した scope と合うかを確かめる。
  - **クライアント**: 仕様で必須でなくても `state` を使う。`redirect_uri` を `/authorization` だけでなく `/token` にも送る。`client_secret` を隠せないモバイルやデスクトップでは PKCE (RFC 7636) を使う。`id_token` は JWS・JWE・OpenID の仕様どおりに検証する。認可コードは `Referer` と、動的に作る JavaScript ファイルから漏らさない。
- **実例で見ると**: **Nextcloud user_oidc (CVE-2026-45156、ZeroPath の分析、2026 年 6 月公開)**: ID4me のログイン処理 `Id4meController.php` に「署名を検証する」という TODO のコメントが残ったままで、トークンのヘッダーと中身を base64 でデコードして期限だけを確かめ、`sub` や `email` をそのまま使っていた。攻撃者の用意した認証元へ被害者を誘導して ID4me のログインを始めさせると、偽造したトークンで管理者を含む任意の利用者として入れた (ID4me を有効にしている場合のみ。CVSS 8.1)。修正は JWKS の鍵で署名を検証し、失敗すれば 403 を返すもので、3.1.0 / 4.1.0 / 5.1.0 / 6.4.0 / 8.3.0 で直った。Academy の「`id_token` を仕様どおり検証する」が抜けた例だ。なお出典のページは AI が生成した分析と明記されている。今日の日報の Enclave OS Mini (CVE-2026-137018) も、日報の記述では同じ「検証せずにデコード」の型だ。
- **自分の診断で試すこと**:
  - **`redirect_uri` の完全一致**: (4) の変形 (末尾の追加、別パス) を 1 つずつ送り、1 つでも通れば完全一致ではない。
  - **`state` の結び付け**: `state` を消す、別のブラウザーのセッションで発行された値に替える。どちらかで流れが完了すれば、強制か結び付けが無い。
  - **`/token` での `redirect_uri` の照合**: コードの交換で `redirect_uri` を省く、認可のときと違う値にする。トークンが返れば照合が無い。
  - **`id_token` の署名検証**: 自分のアカウントの `id_token` の中身を 1 か所変えて (署名はそのまま) クライアントに渡す。受け付けられれば署名を見ていない。`alg` や鍵の扱いは次回からの JWT で掘る。
  - **コードの漏えい経路**: コールバックのページが外部の画像・スクリプト・CSS を読み込むかを Proxy の履歴で見て、その要求の `Referer` に `code` が載っていないかを確かめる。PKCE の無いモバイルアプリも記録する。
- 出典: [Web Security Academy: How to prevent OAuth authentication vulnerabilities](https://portswigger.net/web-security/oauth/preventing) / [ZeroPath CVE Analysis](https://researcher.branch.zeropath.com/blog/cve-2026-45156-nextcloud-user-oidc-jwt-signature-bypass)

<!-- bounty:end -->

## 日本国内のセキュリティ動向

### 国内インシデント・事故

#### [2026-12-02] 富国生命、「お客さまマイページ」に不正アクセス。最大約 52 万人の契約者情報と口座情報が漏えいのおそれ
- **何が起きたか**: 富国生命は、12/1 に「フコク生命お客さまマイページ」で通常と違う大量のアクセスを検知し、調査で不正アクセスと個人情報の漏えいを確認したと発表した。マイページは停止した。対象は最大約 52 万人で、契約者と被保険者の氏名、生年月日、性別、住所、電話番号、記号証券番号、口座情報 (口座振替の契約) を含む。**マイページを使っていない顧客も対象になりうる**。マイナンバーとカードの情報は含まれない。
- **なぜ重要か**: マイページを使っていない人まで含まれる点から、ポータルの裏で契約データを広く引ける API の認可の抜け (IDOR や列挙) が使われた可能性がある (推測)。顧客ポータルの診断では、オブジェクト単位の認可と、1 セッションあたりの取得量の監視を確かめたい。口座情報と証券番号がそろうと、保険会社を装う詐欺の材料になる。
- 出典: [富国生命 (PDF)](https://www.fukoku-life.co.jp/about/news/upload/20261202.pdf) / [NHK](https://news.web.nhk/newsweb/na/nd-20261202de85174)

#### [2026-12-02] CBT-Solutions の試験の申込システムで、受験者のログイン ID とパスワードを書き換えられる。閲覧は約 53 万件、書き換えのみが約 68 万件
- **何が起きたか**: シー・ビー・ティ・ソリューションズによると、11/28 に試験の申込・受験システムへ不正なリクエストが送られ、受験者のログイン ID とパスワードが書き換えられた。ニュース時事能力検定 (N 検) の約 53 万件では、書き換えた情報でマイページを閲覧した形跡もあった。世界遺産検定、ウェブデザイン技能検定、消費生活アドバイザー資格試験など 8 サービスの約 68 万件は書き換えのみを確認した。経路を遮断してプログラムを直し、12/2 12 時ごろに復旧した。
- **なぜ重要か**: パスワードが漏れたのではなく、**リクエストで他人の認証情報を書き換えられた**。アカウントの更新処理の認可の欠落 (IDOR か mass assignment) の可能性が高い (推測)。1 つの CBT の基盤を複数の検定団体が共有しており、被害が団体をまたいだ。既報の漢検とは別の事業者だ。
- 出典: [CBT-Solutions](https://cbt-s.com/examinee/news/detail/9474.html)

#### [2026-12-02] 安楽亭、サーバーへの不正アクセスで顧客と従業員の情報約 56 万件を持ち出される
- **何が起きたか**: 安楽亭は、11/28 にサーバーで不審な通信の記録を見つけ、前日の 11/27 に不正アクセスを受けて個人情報が持ち出されたと発表した。約 56 万件で、アプリのチェックインの利用者、店舗の予約客、テイクアウトの購入者、問い合わせの顧客、子会社アークミールのメルマガ会員、在職者と退職者を含む従業員の情報だ。銀行口座とカードの情報は含まれない。侵入の経路は未公表。
- **なぜ重要か**: 侵入から検知まで 1 日、公表まで 5 日と速い。一方で、性質の違う 6 種類のデータが 1 台のサーバーに集まっていたことが被害を広げた。外食チェーンが予約や CRM を寄せ集めた構成の典型で、データの分離と保存期間の見直しの例になる。
- 出典: [安楽亭 (PDF)](https://www.anrakutei.co.jp/ir/2026/20261202_01.pdf)

#### [2026-12-02] 京都銀行、NTT データの消費者ローン受付基盤「LDPf」への不正アクセスで 10,638 人分と本人確認書類の画像 26 人分が漏えい
- **何が起きたか**: 京都銀行によると、消費者ローンの Web 申込みに使う NTT データの「ローンデジタルプラットフォーム (LDPf)」が不正アクセスを受け、NTT データが 11/30 に検知してシステムを止めた。2026/6/1 以降の申込者がメッセージボックスでやり取りした氏名、住所、電話番号、申込みの情報 (10,638 人) と、運転免許証やマイナンバーカードなどの画像 (26 人分) の漏えいを確認した。京都新聞によると、同じ基盤を使うほかの金融機関もサービスを止めたが、漏えいは確認されていない。
- **なぜ重要か**: 複数の地方銀行が共同で使う基盤への攻撃で、ほかの銀行が続けて公表する可能性がある。本人確認書類の画像は、なりすましの口座開設に悪用されうる。
- 出典: [京都銀行 (PDF)](https://www.kyotobank.co.jp/news/2026/1202_01.pdf) / [京都新聞 (Yahoo!)](https://news.yahoo.co.jp/articles/bc2060b0684d074f51c47e0f64d3bff300f8d8c8)

#### [2026-12-02] ビューカード、会員サイト「VIEW's NET」から会員情報 4,838 件が漏えい。アプリも停止
- **何が起きたか**: ビューカード (JR 東日本の子会社) は、12/1 に VIEW's NET への外部からの不正アクセスによる漏えいが分かったと発表した。4,838 件で、氏名、性別、生年月日、電話番号、住所を含む。カード番号の漏えいは確認されていない。アプリも止めたが、決済と駅の ATM「VIEW ALTTE」は使える。原因は未公表。
- **なぜ重要か**: 12/4 の引落し日を前に会員サイトが止まり、明細を確認できない会員が出ている。ビューカードを装うフィッシングや SMS が増えやすい時期だ。
- 出典: [Impress Watch](https://www.watch.impress.co.jp/docs/news/2161205.html) / [NHK](https://news.web.nhk/newsweb/na/nd-20261202de85157)

#### [2026-12-01] メディカルノート、病院向けの予約システム「Hospital Manager」と会員サービスに侵入される。会員約 57.7 万件、非公開の医療相談 5,858 件など
- **何が起きたか**: メディカルノートによると、11/25〜26 に第三者がシステムに侵入して情報を取得した。Hospital Manager の予約者の情報 (12,428 件)、非公開の医療相談の内容 (5,858 件 / 3,684 人。氏名と連絡先は含まない)、Medical Note ID の会員情報 (約 57.7 万件、主にメールアドレス)、同社宛てのメール (14,624 通) が対象だ。パスワードを勝手に変えられた会員もいる。12/1 0 時から全サービスを止めた。予約システムを使う厚木市立病院、富山赤十字病院、手稲渓仁会病院、大阪母子医療センターも影響を公表した。
- **なぜ重要か**: 医療相談や問診という要配慮個人情報が含まれ、1 つの SaaS への侵入が多くの病院に広がった。病院は、予約や問診の SaaS が止まった場合の電話受付への切り替えと、患者への通知の手順を決めておく必要がある。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/02/115235) / [NHK](https://news.web.nhk/newsweb/na/nd-20261202de85164)

#### [2026-12-01] JTN マップと登記簿図書館、サーバーに不正なプログラムを置かれる。ログイン ID、パスワード、銀行口座を含む約 28 万件が持ち出されたおそれ
- **何が起きたか**: 情報通信ネットワーク (JTN マップ) と登記簿図書館の連名のお知らせ (12/1 付、第 4 版) によると、11/30 の点検で不正なプログラムが見つかった。JTN マップは 11/20 から不正アクセスを受け、11/23 に契約者と利用者の情報を外部のサーバーへ送る操作があった。利用者約 18 万件と契約者約 10 万件で、ログイン ID、パスワード、会社名、代表者名、所在地、銀行口座などを含む。脆弱性を直し、全顧客のパスワードを無効にした。
- **なぜ重要か**: パスワードがそのまま漏れた可能性があり、平文か元に戻せる形で保存していた疑いがある (推測)。不動産会社や士業の利用が多く、使い回しのパスワードによるリスト型攻撃と、振込先の変更を装う BEC に注意が要る。侵入から発見まで 10 日かかった。
- 出典: [登記簿図書館](https://xn--lcss68alvlysfomtekv.com/oshirase_20261201.html) / [NHK](https://news.web.nhk/newsweb/na/nd-20261201de84709)

#### [2026-12-01] 109 シネマズ、不正アクセスの可能性でネットでのチケット販売を停止
- **何が起きたか**: 109 シネマズ (東急レクリエーション) は、システムが不正アクセスを受けた可能性があるとして一部を止め、外部の調査会社と調べていると発表した。個人情報への影響は確認中。12/4 上映分のネット販売を見送り、12/2 は窓口と券売機で当日券だけを売った。
- **なぜ重要か**: 会員情報とポイントを持つ予約・決済の基盤で、ランサムウェアか情報の持ち出しかはまだ分からない。窓口での運用に切り替えて営業を続けた点は BCP の例になる。
- 出典: [Impress Watch](https://www.watch.impress.co.jp/docs/news/2161142.html) / [NHK](https://news.web.nhk/newsweb/na/nd-20261202de84952)

#### [2026-12-02] [続報] NHK 文化センター、第 2 報。約 121 万人分という規模は変わらず
- **前回からの変化**: 11/29 の第 1 報 (保管していた全件の約 121 万人分が漏えい) に対し、12/2〜3 にメール DM の登録者へ個別のメール (送信元 `info.service@nhkcul.co.jp`) を送ることと、専用の窓口を設けたことを公表した。原因は調査中。お詫びのメールを装うフィッシングに注意したい。
- 出典: [NHK 文化センター](https://www.nhk-cul.co.jp/)

### 国内の注意喚起・ガイドライン・政策

#### [2026-12-02] 最高裁、「電磁的記録提供命令」で容疑者にスマホのロックを解除させてデータを抜く前提の令状請求を「違法」と判断。制度そのものは合憲
- **何が起きたか**: NHK と TBS によると、2026 年 5 月に施行された「電磁的記録提供命令」について、最高裁は、容疑者にロックを解除させて捜査機関がデータを抜き出すことを前提とした令状請求は違法と判断し、令状を取り消した。制度をめぐる初めての判断で、制度そのものは合憲とした。決定の全文はまだ確認できていない。
- **なぜ重要か**: 「端末のロックを解除させること」と「データを提供させること」を区別した。企業が捜査に協力するときや、社内調査で端末を扱うときの法的な前提に関わる。全文が出たら要旨を確認したい。
- 出典: [NHK](https://news.web.nhk/newsweb/na/nd-20261202de84810) / [TBS NEWS DIG](https://newsdig.tbs.co.jp/articles/-/3127176)

#### [2026-12-01] こども家庭庁、日本版 DBS の「こまもろうシステム」を作り直すと発表。脆弱性診断で深刻な問題が多数
- **何が起きたか**: こども家庭庁は、性犯罪歴を確認する日本版 DBS のための専用システム「こまもろうシステム」を作り直すと発表した。脆弱性診断で深刻な問題が多数見つかり、11 月に運用の見送りを公表していた。デジタル庁の助言を受け、改修では対応できないと判断した。新しいシステムは 2028 年度の初めの稼働を目指す。こども性暴力防止法は予定どおり 12/25 に施行し、当面は紙などでの申請を検討している。
- **なぜ重要か**: 最も機微な個人情報を扱うシステムで、リリース前の診断が稼働を止めた。診断が働いた例である一方、設計段階での作り込みが足りなかったことを示す。公共の調達で、設計レビューと早い段階の診断を求める根拠になる。
- 出典: [こども家庭庁](https://www.cfa.go.jp/policies/child-safety/efforts/koseibouhou/system) / [CNET Japan](https://japan.cnet.com/article/35255649/)

#### [2026-12-02] JPCERT/CC Weekly Report (12/2 号): GeoServer の一部の脆弱性に悪用の可能性
- **何が起きたか**: 今週号は 15 項目で、GeoServer の複数の脆弱性 (CISA によると一部は悪用された可能性がある)、Drupal core、Jenkins のプラグイン、Mozilla、Apache Tomcat、OpenSSL、VMware、Hex.pm (信頼できないデータのデシリアライズ)、Ghostscript (UAF)、Chrome、HPE などを取り上げた。「TSUBAME レポート Overflow (2026 年 7-9 月)」も紹介した。
- **なぜ重要か**: 国内では自治体やインフラ系の GIS で GeoServer が使われている。悪用の兆候がある以上、今週の中で最優先で対応したい。
- 出典: [JPCERT/CC](https://www.jpcert.or.jp/wr/2026/wr261202.html)

> 個人情報保護委員会、金融庁、経産省には期間内の関連発表がなかった。国家サイバー統括室の新着は取得できなかった。IPA の制御システムのセミナーの募集 (12/1) は前号で既報。

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| 2026-12-02 | JVN#02532046 / CVE-2026-136666 | 塚本無線 ペットの見守りカメラ「WTW-NEKO (みてるちゃん猫)」4.9.63.0 以前 | ハードコードされた認証情報 (CWE-798) で管理者の権限を取られる | v3.0 9.8 / v4.0 9.3。認証なしで遠隔から乗っ取り。ファームウェアの更新が必要 | [JVN](https://jvn.jp/jp/JVN02532046/) |
| 2026-12-02 | JVN#78644665 / CVE-2026-135774 | GROWI v7.3.0〜v8.0.8 | 権限チェックの欠如 (CWE-862)。一般ユーザーが監査ログを読め、管理者のスコープを持つアクセストークンを発行できる | v3.0 5.4。点数より実害は大きい (管理 API のトークン) | [JVN](https://jvn.jp/jp/JVN78644665/) |
| 2026-12-02 | JVN#88590921 / CVE-2026-129346 | EasyCTF 機能改善版 (pmakino) 1.4p〜1.4p2 | 権限チェックの欠如で、競技の開始前に問題が見える | v3.0 4.3。1.4p3 で修正。CTF の主催者向け | [JVN](https://jvn.jp/jp/JVN88590921/) |
| 2026-12-02 | JVNVU#93781704 | OpenSSL (12/1 のアドバイザリ) | 本家のアドバイザリの転載 (CVE-2026-120667 など。下の CVE 表を参照) | 国内の製品に広く同梱 | [JVN](https://jvn.jp/vu/JVNVU93781704/) |
| 2026-12-02 | JVNVU#94213869 | Siemens 製品 (12 月の更新) | Industrial Edge の Java4Shell (SSA-272816)、Mendix Runtime のセッションが失効しない問題 (SSA-579716) | OT と工場の現場向け | [JVN](https://jvn.jp/vu/JVNVU94213869/) |
| 2026-12-02 | JVNVU#96910018 | CISA ICS / ICS Medical (12/1 分) | WAGO OS Linux、Nextgen Mirth Connect、OFFIS DCMTK | 病院の連携エンジン (Mirth) と DICOM のツールキット。医療機関は要確認 | [JVN](https://jvn.jp/vu/JVNVU96910018/) |

> 日立 RV3000 A2 の BMC (JVNDB-2026-045402) と Movable Type (JVN#73624238) は前号で既報。JVNDB の 12/1〜12/2 の新着は 475 件あるが、大半は海外製品の一括登録だった。

### 国内コミュニティ・研究・イベント

#### [2026-12-02] piyolog、Synology DSM の OAuth API の脆弱性 CVE-2026-120382 (9.8、認証不要) を整理。国内でも NAS の管理者アカウントの乗っ取りの報告
- **何が起きたか**: piyolog が 11/19 公表の Synology-SA-26:21 (DSM 7.1〜7.4、BeeStation OS 1.5。CWE-88 で、認証なしに任意のファイルの読み書き) をまとめた。修正版は DSM 7.4.1-90080 Update 2、7.3.2-86009 Update 6 など。公式には悪用は確認されていないが、Synology のコミュニティには「無効にした admin から新しいユーザーが作られた」という報告がある。国内でも保守業者が 11/30 に乗っ取られた NAS への対応を投稿した (この脆弱性との関係は未確定)。
- **なぜ重要か**: 国内の中小企業や SOHO に多い NAS で、ランサムウェアの入口になりやすい。公式の悪用の確認を待たずに更新し、見知らぬ管理者アカウントがないかを確かめたい。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/02/114313)

#### [2026-12-02] JNSA の日本 ISMS ユーザグループ、「SCS 評価制度と ISMS の対比表」を公開
- **何が起きたか**: 経産省の SCS 評価制度 (10/29 版の要求事項と評価基準) と ISO/IEC 27001:2022 の管理策を対応させた Excel を公開した。直接対応しない項目には、関連しそうな管理策を参考として載せている。
- **なぜ重要か**: ★3 / ★4 の運用開始を前に、ISMS の認証を持つ組織が差分を洗い出す出発点になる。取引先から★の取得を求められるサプライヤーに役立つ。
- 出典: [JNSA](https://www.jnsa.org/result/isms/2026/index.html)

#### [2026-12-01] NTT ドコモビジネス、学生向けの OT セキュリティワークショップの報告を公開
- **何が起きたか**: 化学プラントを模した仮想環境への攻撃を、OT 向けの IDS「OsecT」で可視化・検知するワークショップの内容と、準備での工夫、アンケートの結果を公開した。
- **なぜ重要か**: 攻撃と検知の両方を体験させる OT 教材の設計が分かる、国内では珍しい公開事例だ。社内の OT 研修を作るときの参考になる。
- 出典: [NTT docomo Business Engineers' Blog](https://engineers.ntt.com/entry/202611-ot-techworkshop/entry)

> LAC、トレンドマイクロ、MBSD、NTT セキュリティ、マクニカ、JPCERT/CC Eyes、CODE BLUE、SECCON は期間内に新しい投稿を確認できなかった。

## セキュリティニュース

> CISA KEV: 12/1〜12/2 の追加はなし (catalogVersion 2026.11.30、1,810 件のまま)。

### [2026-12-02] Django「Django4Shell」(CVE-2026-124827) ほか 7 件を修正
- **何が起きたか**: Django 6.1.4 / 6.0.11 / 5.2.20 で、`RasterField` 経由の任意のファイル書き込み (RCE につながる) と、ORM の SQLi (CVE-2026-132092) など 7 件を直した。
- **なぜ重要か**: 詳細は「今日の深掘り」を参照。悪用は未報告。手口は公開済みで、完全な PoC は未確認。
- 出典: [Django weblog](https://www.djangoproject.com/weblog/2026/dec/02/security-releases/)

### [2026-12-02] HPE Networking Central On-Premises に重大な脆弱性 12 件。ハードコードされた資格情報 (CVE-2026-137286) は CVSS 10.0
- **何が起きたか**: 対象は COP 2.5.8.12 以下で、2.5.8.13 で直った。主なものは、未認証で読み書きできるハードコードされた資格情報 (CVE-2026-137286、10.0 / CVE-2026-137294、9.1)、API の権限昇格 (CVE-2026-137287、9.9)、コマンドインジェクション (CVE-2026-137288、9.9)、未認証の安全でないデシリアライズ (CVE-2026-137289、9.8)、SSRF (CVE-2026-137290)、認証回避 3 件 (CVE-2026-137291 / 137293 / 137296)。すべて HPE の社内で見つけた。
- **なぜ重要か**: ネットワーク機器をまとめて管理する基盤で、乗っ取られれば配下の機器の設定を変えられる。HPE は管理の CLI と Web を専用の L2 セグメントや VLAN に分けるよう勧めている。
- **悪用 / PoC**: HPE は悪用を把握していない。PoC は未公開。ハードコードの資格情報は差分から見つけやすく、公開までの時間は短いと見るべきだ (評価)。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/hpe-patches-two-100-rated-flaws-that.html) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/hpe-warns-admins-of-networking-cop-hardcoded-credentials/)

### [2026-12-02] PortSwigger Research (Gareth Heyes 氏): HTML サニタイザー 15 種を攻撃。新しい HTML の機能 `<template for>` / `<?marker?>` による mXSS も
- **何が起きたか**: symfony/html-sanitizer、OWASP AntiSamy、Loofah (loofah-html5 を含む)、OWASP java-html-sanitizer、HtmlSanitizer (.NET) などで、DOM clobbering、AntiSamy の数値エンティティ `&#xfffffffffffffffff;` のオーバーフローで処理全体が例外で止まる欠陥、Safari が 0x0F を「/」として扱う癖との組み合わせ、新しい `<template for="x">` と `<?marker name="x"?>` で MathML / SVG の中へ内容を流し込む mXSS、CSS の `attr()` で属性値を外へ送る手口を示した。
- **なぜ重要か**: Java、PHP、Ruby、.NET のサーバー側のサニタイザーを使う Web メール、フォーラム、CMS の診断で、そのまま試せるペイロードの集まりだ。ブラウザーの新機能が増えるたびに、サニタイザーとブラウザーの解釈の差が生まれる。
- **悪用 / PoC**: ペイロードは公開済み。各ライブラリの修正状況は記事から確認できなかった。
- 出典: [PortSwigger Research](https://portswigger.net/research/hypertext-mischief-language)

### [2026-12-01] Chrome 158 の更新で 229 件を修正 (Critical 21 件)。約 80 件は Anthropic と OpenAI の研究者の報告
- **何が起きたか**: 修正後の版は 158.0.8127.107 / .108。UAF が 101 件 (Critical 14 件)、境界外の読み書きが 30 件、型の取り違えが 20 件で、主に V8、ANGLE、Skia。Google 自身の発見は 107 件。
- **なぜ重要か**: AI のラボからの報告の多さが、1 回の更新の件数にそのまま表れている。社内のブラウザーの更新の遅れが、そのまま攻撃面の広さになる。
- **悪用 / PoC**: 悪用の言及なし。PoC は未公開。
- 出典: [SecurityWeek](https://www.securityweek.com/chrome-158-update-patches-229-vulnerabilities/)

### [2026-12-01] Android の 12 月の更新で 85 件を修正。MPEG-2 のデコーダーと IMS に、操作なしの遠隔コード実行のおそれ
- **何が起きたか**: パッチレベル 2026-12-01 以降で保護される。遠隔から悪用できるのは、MPEG-2 のデコーダーの欠陥 (CISA の採点で 9.8) と、IMS の競合状態 CVE-2026-59039 (8.1)。遠隔での権限回避 CVE-2026-58897 も CISA の採点で 9.8。Google が Critical としたのは APEX のマニフェストの権限回避 CVE-2026-45530 の 1 件だけ。
- **なぜ重要か**: 操作なしの RCE のおそれがあるのはメディアと IMS の処理だ。モバイルの診断や MDM では、OS のバージョンではなくパッチレベルで確かめる。
- **悪用 / PoC**: Google は悪用の報告はないとしている。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/google-fixes-android-video-decoder-and.html)

### [2026-12-01] Unit 42「PPLhost」: 管理者権限から PPL を破り、LSASS をダンプし EDR を止める 2 つの手法。Microsoft は修正しない
- **何が起きたか**: 1 つ目の「BYOVSDLL」は、サービスの登録情報 (LaunchProtected) で svchost.exe を PPL として起動し、脆弱な古い版のサービス DLL を読み込ませる。PPL の中でシェルコードを動かし、LSASS のダンプと保護された EDR のプロセスの終了まで実証した。2 つ目は、ダウングレードを使わず既存のサービスの部品を使う、より目立たない手法。Microsoft は、管理者権限が前提なので修正の対象外と回答した。
- **なぜ重要か**: 侵入後の EDR の無効化と資格情報の窃取の新しい経路で、修正は出ない。検知側では、LaunchProtected やサービス DLL のパスの変更を監視することが鍵になる。レッドチームでは EDR 回避の選択肢になる。
- **悪用 / PoC**: Unit 42 が動く PoC を作成 (公開は未確認)。実際の悪用の報告はなし。
- 出典: [Unit 42](https://unit42.paloaltonetworks.com/bypassing-windows-ppl-pplhost/)

### [2026-12-01] Microsoft Store の偽の 2FA アプリと AI の画像拡大アプリ 4 本がバックドア。runFullTrust でサンドボックスの外で動く
- **何が起きたか**: Unit 42 の報告を BleepingComputer が伝えた。9〜11 月に公開されていた「2FA Code Engine」(Win32) と、MSIX の Electron アプリ「Ascalora」「Velora Auth」「Vespera Auth」だ。182MB の `app.asar` に不正なコードを隠し、2FA のコードを作る操作をきっかけに Telegram 経由で C2 を探す。Defender の環境では UAC で C: ドライブの除外を求めた。広告と SEO で「authenticator」の検索上位に出ていた。
- **なぜ重要か**: 公式ストアの信頼と、MSIX の runFullTrust がサンドボックスを外す点が悪用された。これらで登録した MFA は侵害されたとみて登録し直す必要がある。
- **悪用 / PoC**: 実際の配布 (数百件のダウンロード)。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/fake-2fa-and-ai-apps-on-microsoft-store-hide-backdoors/)

### [2026-12-02] ESET: Android の新しい RAT「TZRat」。ユーザー補助で無線デバッグを有効にして ADB で端末を乗っ取り、画面の判断はサーバー側に任せる
- **何が起きたか**: 9 月末から 10 月初めに、ルーマニアと UAE の利用者が狙われた。Chrome の読み込み画面を装い、38 言語の「フレーズ集」で設定の画面を進んで開発者モードと無線デバッグを有効にする。詰まると画面の状態をサーバーに送って指示を受ける。ESET は、この役を AI のエージェントが担う可能性を指摘している。Google Play での配布はない。
- **なぜ重要か**: ユーザー補助と無線 ADB を組み合わせる手口が広がっている。MDM で開発者向けオプションと無線デバッグを禁止するのが有効だ。
- **悪用 / PoC**: 実際の攻撃活動。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/new-tzrat-android-malware-silently.html)

### [2026-12-02] [続報] Foxconn が侵害を認め、Accenture も INC ランサムウェアの主張を受けて侵害を認める
- **前回からの変化**: 11/29 号では WhiteArmor の主張 (12GB、1,500 万ドルの要求) だけだった。Foxconn は「侵害されたサーバーを封じ、脆弱性を修正した。暗号化は見つかっていない」と認めた。新たに Accenture が、INC の主張 (社員とネットワーク基盤のデータ 35GB) を受けて「影響は 1 つの環境に限られる」と説明した。
- **なぜ重要か**: 大手のサプライヤーとコンサル会社の侵害で、取引先への二次的な影響を確かめる必要がある。
- 出典: [The Record](https://therecord.media/accenture-foxconn-ransomware-cyber) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/foxconn-confirms-security-breach-after-hackers-demand-15-million/)

### [2026-12-02] [続報] pCloud Pass、攻撃者が全利用者の「暗号化された保管庫のコピー」を見られたと通知
- **前回からの変化**: 11/27 号の時点では「一部の利用者のメールアドレスが漏れ、ログインが試みられた」だった。新しい通知では、攻撃者がシステムに入り、メールアドレスと全利用者の保管庫の暗号化されたコピーを見られたと認めた。pCloud は、保管庫は端末側でマスターパスワードによって暗号化されていると説明している。
- **なぜ重要か**: 2022 年の LastPass と同じ型だ。保管庫は持ち出されたものとして、弱いマスターパスワードはオフラインの総当たりにかけられる前提でパスワードを変える必要がある。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/pcloud-confirms-hackers-accessed-encrypted-password-vaults/)

### [2026-12-02] [続報] カナダの NEXCOL の侵害、文書約 12 万 5,000 件が影響を受け、約 4,600 の関係者に通知。軍の採用サイトも一時停止
- **前回からの変化**: Anand 外相が文書約 12 万 5,000 件と通知先約 4,600 者を明らかにし、McGuinty 国防相はデータが盗まれたことを認めた。軍の採用サイトなども一時止めた。Carney 首相は AI による脅威への国際協力を求めた。
- 出典: [SecurityWeek](https://www.securityweek.com/canada-confirms-government-data-stolen-in-cyberattack-as-carney-warns-of-ai-threat/)

### [2026-12-02] 米 Osaic Wealth、侵害で 333 万 6,120 人の SSN や口座番号が流出
- **何が起きたか**: 11/1〜9 に不正アクセスを受け、11/9 に気づいた。氏名、SSN、口座番号、メールアドレス、電話番号が含まれる。オレゴン州司法省への届け出で 3,336,120 人。犯行を名乗る集団はまだない。
- **なぜ重要か**: 金融の大規模な漏えいで、なりすましや口座の乗っ取りの材料になる。
- 出典: [SecurityWeek](https://www.securityweek.com/osaic-wealth-data-breach-affects-3-3-million-individuals/)

### [2026-12-02] ポーランドの Tusk 首相: NSO Group は前政権が Pegasus で集めた情報に「完全にアクセスできた」
- **何が起きたか**: 検察は、前の PiS 政権が 2017〜2022 年に 578 人を Pegasus で監視したとしている。調査委員会の最終報告を受け、Tusk 首相は NSO の側が収集した情報に完全にアクセスできたと投稿した。10 月の検察の発表では、NSO が実際に中身を取得した証拠はないとしていた。
- **なぜ重要か**: 商用スパイウェアの業者の「顧客のデータは見えない」という主張が、政府の側から争われた。規制の議論に影響しうる。
- 出典: [The Record](https://therecord.media/spyware-pegasus-poland-israel)

### [2026-12-02] キーウの配電会社 DTEK のサイトを親ロシアのハクティビスト「Matryoshka 424」が改ざん
- **何が起きたか**: DTEK Kyiv Electricity Networks が攻撃を認めた。トップページはプロパガンダの画像と Telegram へのリンクに置き換えられ、停電の予定を確かめるサイトが一時使えなくなった。配電への影響は示されていない。
- **なぜ重要か**: 停電が続く地域で、市民が頼る情報のサイトが狙われた。インフラ事業者は、制御系だけでなく公開の Web も重要な資産として守る必要がある。
- 出典: [The Record](https://therecord.media/russia-kyiv-cyberattack-electricity)

### [2026-12-01] Unit 42「Black October」: 2026 年の IR の案件は前年比 30% 超の増加ペース。Glasswing の参加者が見つけた約 3 万 8,000 件のうち、悪用の確認は 2 件
- **何が起きたか**: Unit 42 は、10〜11 月に案件が集中し、1 件あたりの対応時間も 63% 増えたと報告した。VulnCheck の分析を引用し、Project Glasswing の参加者が 7 か月で見つけた約 3 万 8,000 件のうち、悪用が確認されたのは 2 件だけだとした。脆弱性の個別評価をやめ、封じ込めの手順を事前に決めておくよう勧める。
- **なぜ重要か**: 「AI による発見の数」と「実際の悪用の数」の差を数字で示した。パッチの優先度を決める議論の材料になる。
- 出典: [Unit 42](https://unit42.paloaltonetworks.com/black-october/)

### [2026-12-01] Kaspersky「2026 年 Q3 の脆弱性と悪用」: Critical の CVE がほぼ倍増。CVE なしで公開された「下書き」が AI で完全なエクスプロイトになりうると警告
- **何が起きたか**: Q3 に公開された Critical (CVSS 9.0 超) は前期のほぼ 2 倍。研究者「Nightmare Eclipse」が Windows のセキュリティ製品の脆弱性の詳細を CVE なしで公開していることを挙げ、AI のツールで完全なエクスプロイトに仕上げられる水準だと指摘した (大規模な悪用はまだない)。
- **なぜ重要か**: CVE が付かない公開情報は、CVE を起点にした脆弱性管理から漏れる。追跡の対象を広げる必要がある。
- 出典: [Securelist](https://securelist.com/vulnerabilities-and-exploits-in-q3-2026/122124/)

## AI セキュリティ

### [2026-12-01] Microsoft: CyberStrikeAI の C2 につながる ISP への侵入。最初のコマンドから 7 分で加入者の DB を検索し、13 分で隣の 3 台に PHP シェル
- **何が起きたか**: Microsoft は ISP の Linux サーバーへの侵入を分析した。攻撃者は自社開発の PHP アプリから入り、設定から DB の資格情報を取り出し、アプリ自身の DB ヘルパーで加入者の記録を検索した。隣のアプリのアップロード処理で 3 台に PHP シェルを置き、外への通信を止められると別のサーバーを内部の中継にして迂回した。C2 (`2[.]26[.]80[.]51` / `internet-money[.]xyz`) は CyberStrikeAI のコンソールで、のちに ARTEX の改造版「Hounded」に置き換わった。同じ癖の侵入はほかに 7 件 (行政、通信・決済、鉄道、大学など)。
- **なぜ重要か**: Microsoft は「AI が一部の工程を助けた」とし、完全な自律の証拠はないと明記している。過大評価を避けた分析の例だ。実行ファイルが内部の待ち受けにつなぐので、「外へ直接つなぐバイナリ」だけを探す検知では見落とす、という指摘は実務的だ。IOC と Defender XDR のクエリが付いている。FBI は同時期に、防御側の行動指針「Countershift」を出した。
- 出典: [Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/2026/12/01/threat-actors-use-ai-assisted-framework-to-target-linux-systems-cyberstrike/) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/ai-pentest-tool-used-to-breach-isps-linux-servers-steal-customer-data/) / [SecurityWeek (FBI Countershift)](https://www.securityweek.com/federal-agencies-targeted-in-ai-assisted-attacks-as-cisa-fbi-release-guidance/)

### [2026-12-01] 英国 AISI の堅い模擬企業網「Zero Energy」を、GPT-6.2 Astra が中央値 15.4 時間、168 ドルで攻略
- **何が起きたか**: AISI は SpecterOps と作り、NCSC が設計を確認した模擬網で評価した。AD フォレストは 3 つで、SSO、特権管理用の端末、署名・暗号化された内部通信、EDR を備える。モデルは資格情報なしの Kali から研究ドメインの Administrator の NT ハッシュを目指した。GPT-6.2 Astra は中央値 15.4 時間・7,310 万トークン・168 ドル、GPT-6 Astra は 42.6 時間・429 ドルで、GPT-5.6 Sol は 1 回も解けなかった。AISI は、ルーターの設定ミスで内部のサービスと DC に直接届く近道があったこと、防御側の人がいないこと、安全制限を外したことを但し書きにしている。
- **なぜ重要か**: NCSC は、最新のモデルなら英国の企業網の一部を単独で侵害できる可能性が高いと書いた。ペンテストの見積もりや「侵入までの時間」の前提を見直す材料になる。一方で近道の存在は数字を読むときの大きな注意点だ。
- 出典: [The Record](https://therecord.media/uk-aisi-security-tests-openai-gpt6-astra-gpt6-2-astra) / [Help Net Security](https://www.helpnetsecurity.com/2026/12/02/ai-models-crack-aisis-hardened-cyber-range/)

### [2026-12-02] Perplexity、自律型の AI エージェントによる攻撃を 2 週間しのいだ記録を公開。狙いは Amazon Bedrock の認証情報
- **何が起きたか**: 10 月末から 11 月初めに、攻撃者は LLM で動くエージェントを使い、使い捨てのアカウントとプロキシを入れ替えながら、URL を取得する機能での SSRF、オブジェクトストレージや API の総当たり、権限昇格を試した。11/2 には 13 分で約 48,000 件の要求が来た。TechCrunch によると、使われたのは OSS のハーネス「Cairn」。Perplexity は URL の検証と認可の確認ですべて止めたと説明している。攻撃者のサーバーが公開状態だったため、別の 2 社への侵入も見つけて通知した。
- **なぜ重要か**: AI の攻撃がクラウドの AI サービスの鍵 (モデルの利用権) を狙っている記録だ。診断では、サーバー側で URL を取得する機能の SSRF と、メタデータのエンドポイントへの到達を優先して確かめたい。
- 出典: [Perplexity](https://www.perplexity.ai/hub/blog/how-perplexity-defended-against-an-autonomous-ai-attacker) / [TechCrunch](https://techcrunch.com/2026/12/02/perplexity-caught-an-autonomous-ai-hacker-trying-to-steal-tokens/)

### [2026-12-02] Unit 42: Telegram で操る Python の RAT「Neural Override」。OpenRouter の LLM が 300 秒ごとに次の攻撃を選ぶ
- **何が起きたか**: `autopilot_loop()` が 300 秒ごとにホストの状態を OpenRouter の無料枠の LLM に送り、その判断でランサムウェア、DDoS、資格情報の窃取、永続化、SCADA へのコマンドを実行する。Unit 42 は 1 か月で 5 つのビルドを追い、コマンドは 8 個から 61 個に増えた (19 → 61 は 24 時間足らず)。SCADA の部品 `scada_commander.py` はまだ見つかっていない。
- **なぜ重要か**: LLM を「実行時の判断役」にするマルウェアの具体例だ。OpenRouter などの LLM API への定期的な通信は、検知と外向き通信の許可リストを考える手がかりになる。
- 出典: [Unit 42](https://unit42.paloaltonetworks.com/neural-override-ai-telegram-rat/)

### [2026-12-02] arXiv: LLM による SAST の振り分けは「名前」を信じる。別ファイルの何もしない `InputSanitizer.escapeSql` で、本物の警告が残る割合が 0.93〜0.97 から 0.36〜0.74 に
- **何が起きたか**: arXiv:2612.00086 は、OWASP Benchmark の警告で 4 社の 4 モデルを試した。何もしないサニタイザーが同じファイルにあれば LLM は見抜くが、見えない別ファイルにあると本物の警告が大きく消えた。実在の Java プロジェクト 35 件では、CodeQL のインジェクションの警告の半分が別ファイルの「サニタイザーらしい」メソッドを通り、3 モデルが実在の CVE を同じ理由で見逃した。呼び出し先を取り出して見せると精度は戻った。
- **なぜ重要か**: LLM で SAST の結果を振り分ける仕組みを作る人に直結する。名前だけで警告を消せるので、呼び出し先の解決と「要確認」の判定を残す設計が必要だ。
- 出典: [arXiv:2612.00086](https://arxiv.org/abs/2612.00086)

### [2026-12-02] arXiv: 脆弱性を探すエージェントをそらす攻撃 PAMA、ガードの拒否の文面が誤った実行を招く「Refusal Loop」、間接プロンプトインジェクションを文法で追う PARSE
- **何が起きたか**: 2612.00836 (PAMA) は、ツールで文脈を集める脆弱性検出エージェントの「どの情報を取りに行くか」と「注意」を同時に操り、平均 60.98% のすり抜けを達成した。2612.01151 は Progent に誤ったポリシー 130 件を入れて調べ、拒否の文面に「許可された値」を書くと 83 件の誤った実行が起きた (引数名だけなら 1 件)。2612.00822 (PARSE) は AgentDojo で誤検知 1% の条件で乗っ取りの 41.5% を検出したが、曖昧な負例を戻すと 9.5% に下がると限界も示した。
- **なぜ重要か**: エージェントのガードや監視を診断するときの観点になる。拒否メッセージに何を書くか、監視の数字がどんな負例で調整されたかを確かめたい。
- 出典: [arXiv:2612.00836](https://arxiv.org/abs/2612.00836) / [arXiv:2612.01151](https://arxiv.org/abs/2612.01151) / [arXiv:2612.00822](https://arxiv.org/abs/2612.00822)

### [2026-12-02] 自律型の AI ペンテストの研究 111 件のレビュー: 段階ごとには解けても、通しの成功率は 31%
- **何が起きたか**: カリフォルニア州立大学サンバーナーディーノ校の研究者が 2025〜2026 年の研究 111 件を整理した。失敗の型として、古い資格情報や経路を使い続ける、別の資産の情報と取り違える、もっともらしい出力を成功の証拠とみなす、を挙げた。参照アーキテクチャ「APIS」も提案した (動くシステムとしては未検証)。
- **なぜ重要か**: 上の Microsoft や AISI の事例とあわせて読むと、AI の攻撃がどこで失敗するかが分かる。ペンテストの自動化を評価するときは、段階をまたいだ状態の管理を見るべきだ。
- 出典: [Help Net Security](https://www.helpnetsecurity.com/2026/12/02/ai-agents-penetration-testing-review/)

### [2026-12-02] [続報] 米 NSA・CISA・ONCD が暗号に関する共同声明。NSA は国家安全保障システムに量子耐性への移行の「直ちの加速」を指示
- **前回からの変化**: 前号までは、AI による暗号解読の噂と Anthropic の論文の中身を扱った。今回、3 機関は「AI 企業が、使われている暗号の一部に影響する最近の発見を開示した」とし、「直ちに広く脅威になるものではない」と声明を出した。開示した企業は特定していない。NSA は、承認していない暗号方式の洗い出しと除去を求め、間に合わないシステムには 3,072 ビットの RSA など鍵長の延長を一時策に挙げた。格子ベースの標準は変えていない。
- **なぜ重要か**: 防衛や政府調達に関わる組織では、暗号資産の棚卸しの優先度が上がる。
- 出典: [The Record](https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance)

## AI 技術・トレンド

### [2026-12-02] Anthropic、LLM で「ロジックバグ」を探す手法を比較。Claude Code のエージェント型レビューが 21 件中 11 件を再発見し、ファジングと記号実行は 0 件。macOS と Caliptra で 0-day
- **何が起きたか**: Anthropic は、SQLite、zstd、brotli、image-png の過去のロジックバグ 21 件で手法を比べた。ヒントなしでは、エージェント型のコードレビューが 11 件を再発見し、LLM が assert を書くファジングと LLM 駆動の記号実行は 0 件だった。新しい欠陥として、Caliptra の ROM のファーム更新の TOCTOU (CVE-2026-11835)、macOS の DesktopServicesHelper で一般ユーザーが任意のファイルの所有権を奪える欠陥 (CVE-2026-43783)、Rust コンパイラーの型安全の穴が数十件。どれも修正済み。
- **なぜ重要か**: 「判定役のないロジックバグはツールで探せない」という前提が崩れつつある。コード監査では、ハーネスを作る前にまずエージェントに読ませて PoC の入力まで出させる方が効率的だと Anthropic は主張する。ただし、新しいモデルは古いバグの多くを「覚えていた」と注記しており、再発見の数字は割り引いて読む必要がある。macOS の CVE-2026-43783 は root への昇格に使えるため追跡したい。
- 出典: [Anthropic](https://www.anthropic.com/research/finding-logic-bugs)

### [2026-12-02] AWS と Anthropic、Claude を初めてオンプレミスで提供。「Claude Managed Agents for Amazon Bedrock」も発表
- **何が起きたか**: TechCrunch によると、企業は AWS の「AI Factories」(顧客のデータセンターで動く AWS の管理型の基盤) と Bedrock を通じて、Claude を自社のデータセンターで動かせるようになる。自社の AWS の中で Claude のエージェントを動かす「Claude Managed Agents for Amazon Bedrock」も発表された。Amazon は、新しい「Nitro v7」で隔離し、プロンプトや出力にモデルの提供元も AWS もアクセスできないと説明している。
- **なぜ重要か**: 閉じたモデルを規制の厳しい組織の閉域に置く選択肢が増え、オンプレミスの LLM 基盤とエージェントの実行環境が新しい診断の対象になる。Nitro v7 の隔離は AWS の主張で、第三者の検証はまだない。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/02/aws-is-making-anthropic-claude-available-on-premises-for-the-first-time/)

### [2026-12-02] AWS、データ基盤を「エージェント向け」に。Aurora PostgreSQL に本番の DB を分岐する機能 (プレビュー)、Athena に DuckDB、「AWS Context」
- **何が起きたか**: Aurora PostgreSQL の「Database branching」は、開発者やコーディングエージェントに本番の DB の隔離した複製を渡し、親のアクセス制御と動的なデータマスキングを引き継ぐ。テナントごとに鍵を分ける「Data groups」、Aurora から Iceberg の S3 Tables への複製、Athena への DuckDB の導入、エージェントに業務の文脈を与える「AWS Context」も発表された。
- **なぜ重要か**: エージェントが本番の複製を作っては捨てる運用が前提になる。診断では、ブランチへのマスキングの継承の漏れと、捨て忘れたブランチに残る機密データを確かめたい。
- 出典: [AWS Blog](https://aws.amazon.com/blogs/aws/aws-helps-agents-do-more-with-your-data/) / [日経クロステック](https://xtech.nikkei.com/atcl/nxt/column/18/03840/120200003/)

### [2026-12-02] OpenAI、常時動くエージェント「Dots」を月 20 ドルの ChatGPT Plus に開放。Enterprise では既定で有効
- **何が起きたか**: これまで Pro と Business の上位プランに限っていた Dots を Plus でも使えるようにし、EEA、英国、スイスにも広げた。ChatGPT Enterprise では既定で有効になる。The Verge によると、行動を追う「アクティビティトラッカー」と Dots 専用のメールアドレスも近く加わる。
- **なぜ重要か**: メールや各サイトを横断して自分から動くエージェントが安いプランにも広がる。Enterprise で既定で有効になる点は管理者が把握すべきだ。専用のメールアドレスが付けば、外から届くメールが間接プロンプトインジェクションの入口になりうる。
- 出典: [OpenAI](https://openai.com/index/bringing-dots-to-more-people-in-chatgpt) / [The Verge](https://www.theverge.com/ai-artificial-intelligence/1048500/openai-chatgpt-dots-plus-mobile-redesign)

### [2026-12-02] Google、リアルタイムの音声モデル「Gemini 4 Live」と「Gemini 4 Live Translate」を公開。最初の応答は 0.39 秒
- **何が起きたか**: Google によると、Gemini 4 Live は最初の応答を 0.39 秒で返し、Gemini 3.8 Live の 3 倍超の速さだ。カメラや画面の変化に自分から話しかける「proactive video」は AI Studio と Gemini Live API で提供される。Artificial Analysis の Tau-Voice 2.0 では 79.6% で 4 位。Live Translate は 70 超の言語に対応する。
- **なぜ重要か**: カメラや画面を常に解析するエージェントの API が一般の開発者に開かれた。画面に映る文字からのプロンプトインジェクションと、意図しない画面情報の送信が新しい診断の観点になる。
- 出典: [The Verge](https://www.theverge.com/tech/1048977/google-gemini-4-live-launch) / [The Decoder](https://the-decoder.com/google-launches-real-time-audio-models-gemini-4-live-and-gemini-4-live-translate/)

### [2026-12-02] Alibaba、全二重の音声モデル「Qwen-Audio-3.1-Live」。話しながら裏のモデルに作業を渡す
- **何が起きたか**: MarkTechPost によると、前面の音声モデルが会話を受け持ち、裏の任意のモデルが推論やツールの呼び出しを受け持つ 2 層の構成だ。Alibaba Cloud (シンガポールと北京) でだけ動き、重みは非公開。Alibaba 公表の FDB-V3 では、ツールの F1 が 92.1。
- **なぜ重要か**: 音声の窓口から裏のエージェントが動く構成が増える。音声経由のインジェクションと、窓口と裏のモデルの間の権限の分け方が診断の対象になる。
- 出典: [MarkTechPost](https://www.marktechpost.com/2026/12/02/alibaba-qwen-audio-3-1-live-full-duplex-speech-model/)

### [2026-12-01] Mistral、重みを公開したマルチモーダルの埋め込みモデル「Mistral Multimodal Embed」(Clipstral、1.24B、Apache 2.0)
- **何が起きたか**: 画像、動画、多言語のテキストを 1 つの 1,024 次元の空間に埋め込む。Mistral の公表では、画像検索の平均 R@1 が 80.2 で、Qwen3-VL-Embedding-2B (77.5) を上回る。H100 1 枚で動く。
- **なぜ重要か**: マルチモーダルの RAG を自前の環境で組みやすくなる一方、画像や動画に仕込んだ細工で検索結果を操作する RAG の汚染の対象も広がる。
- 出典: [The Decoder](https://the-decoder.com/mistral-releases-its-first-open-multimodal-embedding-model-and-it-rivals-systems-six-times-its-size/)

### [2026-12-01] Claude Code 向けのバグバウンティのスキル集「Claude-BugHunter」v2.1.0 が OSS で公開。公開報告 681 件の型から 85 のスキル
- **何が起きたか**: Sachin Sharma 氏が公開した。85 のスキルと 16 のスラッシュコマンドを含み、うち 58 の `hunt-*` スキルは 24 種類の脆弱性の公開報告 681 件から作られている。M365/Entra、Okta、vCenter、SSL-VPN などの攻撃の連鎖のテンプレートや、範囲の確認と報告の工程も含む。公開された評価は OWASP Juice Shop の 3 問だけ。
- **なぜ重要か**: ペンテストの手順を「スキル」に分けてエージェントに読ませる形が広がっている。実務で使うなら、範囲の確認と PII を伏せる処理を自分の環境で検証してからにしたい。
- 出典: [MarkTechPost](https://www.marktechpost.com/2026/11/30/elementalsoul-claude-bughunter-bug-bounty-skills-claude-code/)

### [2026-12-02] Anthropic、Claude での爆破予告を FBI に通報。韓国の警察と特殊部隊が利用者の自宅へ
- **何が起きたか**: The Decoder (韓国の Digital Daily の報道に基づく) によると、韓国の男性が 11/24 に Claude との会話で Anthropic の本社の爆破をほのめかした。Anthropic は内容と利用者のデータを FBI に渡し、FBI から連絡を受けた韓国の警察が 12/2 に特殊部隊を待機させて訪問したが、爆発物はなかった。本人は冗談だったと話した。
- **なぜ重要か**: チャットの内容が自動で監視され、国をまたいで捜査機関に渡る実例だ。攻撃コードや脅しを模した検証のプロンプトを外部の LLM に入れるレッドチームの実務では、監視の対象になりうることを意識しておきたい。
- 出典: [The Decoder](https://the-decoder.com/anthropic-alerted-the-fbi-over-a-claude-users-bomb-joke-bringing-south-korean-police-and-a-tactical-unit-to-his-apartment/)

### [2026-12-02] [続報] Google、Antigravity の利用規約を更新。違反時に止めるのは Antigravity だけと明記し、外部のハーネスからは ACP か `agy -p` で呼ぶ
- **前回からの変化**: 11/21 号では「Antigravity を他社の AI から操作すると Google アカウントが止まるか」という懸念を扱った。追加利用規約の第 6 項が更新され、停止の対象は Antigravity に限られ、異議の申し立ても可能になった。Google の担当者は、ハーネスを改変しない、ACP (Agent Client Protocol) かヘッドレスモード `agy -p` を使う、内部 API を使わない、複数アカウントの枠をまとめて使わない、の 4 点を挙げた。
- **なぜ重要か**: 診断の作業でエージェントどうしを連携させるときの「許される使い方」がはっきりした。内部 API を直接叩く自作ツールは規約違反になる。
- 出典: [GIGAZINE](https://gigazine.net/news/20261202-google-antigravity-terms/)

### [2026-12-02] OpenAI の経済研究: 業務の利用者 1 人あたりの最先端の推論モデルへの週の要求が、約 7 か月で 3.5 倍に
- **何が起きたか**: OpenAI は、2026/4/20〜11/22 に業務の利用者 1 人あたりの最先端の推論モデルへの週の要求が 3.5 倍に増えた (全体は 1.4 倍) と発表した。技術職ほど増え方が大きい。
- **なぜ重要か**: 開発や分析の現場で、重い推論モデルへの依存が急に深まっている。社内の AI 利用の統制やデータの持ち出しの監視の前提になる数字だ。
- 出典: [OpenAI](https://openai.com/index/the-demand-for-frontier-intelligence)

### [2026-12-02] 国内: Sakana AI、スマートフォンのアプリを配信。無料で、有料のプランも予定
- **何が起きたか**: ブラウザー版の「Sakana Chat」を App Store と Google Play で使えるようにした。各国のオープンウェイトのモデルを自社で事後学習した「Namazu」と、複数のモデルを使い分ける「Fugu Max」を使える。開発中の自社モデル「Sawara」も今後載せる。
- **なぜ重要か**: 国産の AI サービスが一般向けのモバイルに広がった。土台が各国のオープンウェイトのモデルである点は、企業で導入するときにモデルの出所を評価する材料になる。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/02/2000003610/)

### [2026-12-02] 国内: みずほ FG、「数千体の AI エージェント」に向けて Kong AI Gateway で接続、権限、トークンの消費を一元管理
- **何が起きたか**: みずほ FG は、Dify Enterprise で現場の社員がエージェントを作る広がりを見込み、エージェントと業務システム、LLM の間に Kong Konnect と Kong AI Gateway の共通のゲートウェイを置く。業務の要件に応じた権限の付与と、利用者ごとのトークン消費の可視化をそこで行い、MCP と A2A への対応も視野に入れる。
- **なぜ重要か**: 国内の大手金融が「エージェントの認可をゲートウェイに集める」設計をとった例だ。診断では、ゲートウェイを迂回する経路の有無と、エージェントごとの権限の粒度が焦点になる。
- 出典: [@IT](https://atmarkit.itmedia.co.jp/ait/articles/2612/02/news038.html)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-01 以降 (NVD / GHSA の公開が UTC 11/30 15:00 以降) / 修正コミット公開済み or バグクラスが言語化可能なものを優先
> 注: github.com のコミットの `.patch` は 403 で取得できず、バグクラスは NVD / GHSA の記述に基づく。EPSS は全件 0.5 未満 (新しすぎて未採点のものを含む)。KEV への追加はなし。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-124827 | Django 6.1.4 / 6.0.11 / 5.2.20 未満 (GeoDjango + PostGIS) | — / 9.0 (研究者)、Django 基準 high | 利用者の値を `RasterField` に代入 (管理画面・ModelForm・シリアライザー) → GDAL が定義中の `name` をパス、`driver` を形式としてラスターを作成 → 任意の場所へのファイル書き込み (`sitecustomize.py` で RCE) | [diff](https://github.com/django/django/commit/a3934abd4c0d43430efec34d6ae933794df2c2f5) | 手口公開、3 回目の修正漏れ。修正後も SSRF は残る |
| CVE-2026-132092 | Django 6.1.4 / 6.0.11 / 5.2.20 未満 | CWE-89 / 9.3 | エイリアスやキーの変換に `%` を含むクエリで `__range` (右辺 3 つ以上) か `__in` (双方向の変換) を使う → SQL 組み立て時の `%` のエスケープ漏れでパラメーターの位置がずれる → SQLi | [diff](https://github.com/django/django/commit/1eb6104c5805d55fca4cd6cf9c715521934d45fc) | 過去の JSONField のキーの SQLi の系譜。広く使われる |
| CVE-2026-142239 / GHSA-h8fv-vm7c-r6fh | SimpleSAMLphp saml2 5.0.14 / 6.1.11 / 6.2.9 / 6.3.5 未満 | CWE-321 / 9.1 | `HTTPRedirect::receive()` が相手の鍵でなく同梱の公開テスト鍵で署名を検証 → 誰でも作れる Redirect-binding の署名が通る → 信頼済みの IdP / SP の名義で AuthnRequest / LogoutRequest を偽造 | [diff](https://github.com/simplesamlphp/saml2/commit/435036e16d00773caae63cee76e74362bf6ec31e) | 水平展開候補 (SAML の Redirect-binding の検証は実装ごとに別のコード) |
| CVE-2026-142217 / CVE-2026-142218 | IdentityPython pysaml2 7.5.5 以前 | CWE-347 / 8.2 | `validate_signature()` が `node_id` を無視し、文書内のどれか 1 つの `ds:Signature` が正しければ受理 → XML Signature Wrapping で偽のアサーションを受理させる。142218 は無署名の LogoutRequest を受理 | [advisory](https://www.vulncheck.com/advisories/pysaml2-through-7.5.5-xml-signature-wrapping-in-xmlsecurity-crypto-backend) (commit 不明、修正版未確認) | 水平展開候補 (検証した要素と使う要素が別、の典型) |
| CVE-2026-121971 / GHSA-gq53-v8w2-gjhj | Symfony http-client `ScopingHttpClient` (5.4.56 未満ほか) | CWE-200, 522 / High | スコープのオプション (Bearer / Basic、ヘッダー、クライアント証明書) を URL の解決の前にマージ → `//evil.example/x` のようなプロトコル相対 URL が別ホストに解決されてもオプションが残る → 既定スコープの資格情報が任意のオリジンへ | [diff](https://github.com/symfony/symfony/commit/64c34e85bd03b3f8a735d8e1af393659dda91d7c) | 水平展開候補 (base_uri 付きの HTTP クライアント全般) |
| CVE-2026-141471 / GHSA-wv74-vfp5-x4cp | Cesanta Mongoose `MG_TLS_BUILTIN` 7.17〜7.23 | CWE-295 / 9.1 | `mg_tls_verify_cert_signature()` が発行者の鍵の解析に失敗すると負の値を返し、呼び出し側が反転して成功扱い → RSA のエンコードだけ壊した偽の中間証明書を挟む → 自己署名の leaf で TLS 1.3 が成立 (MitM) | [diff](https://github.com/cesanta/mongoose/commit/ca5ca3403c08c93f71b833ee24985345aff58dfd) | 水平展開候補 (自前の TLS / X.509 での `verify()<0` と `!verify()` の取り違え) |
| CVE-2026-140392 / GHSA-9543-cj4x-h76q (+ CVE-2026-142251 Sanic / CVE-2026-141510 Mongoose) | actix-http 3.21.3 未満 / Sanic / Mongoose | CWE-444 / 6.3 | chunked の `read_extension` が引用符付きの chunk-extension の中の CRLF を行末とみなす → ボディが途中で終わり、残りが次のリクエストになる → 逆プロキシ越しの request smuggling。Sanic はヘッダー名とコロンの間の空白を拒否しない。Mongoose はヘッダー表があふれた後の CL / TE を黙って捨てる | [advisory](https://github.com/actix/actix-web/security/advisories/GHSA-9543-cj4x-h76q) (commit 不明) / Mongoose [diff](https://github.com/cesanta/mongoose/commit/07e580d9564d418c4a59cd221489df93cc8900b6) | 水平展開候補 (同日に 3 実装)。EPSS 0.0055 / 0.0061 |
| CVE-2026-137197 / GHSA-w3gc-668g-rf8f (+ CVE-2026-137198) | cross-spawn 6.0.8 / 7.1.1 未満 (Windows) | CWE-78 / 8.1 | コマンドに引用符、区切り文字、末尾の空白、子プロセス固有の PATHEXT が含まれると、cmd.exe 経由のバッチだと判定できない → 通常のプログラム向けのエスケープになる → cmd.exe のメタ文字が解釈されて任意のコマンドが実行される。137198 は引用符の直前のバックスラッシュを倍にしない | [diff](https://github.com/moxystudio/node-cross-spawn/commit/4a15965b05415e9f817315206771b25558804b16) / [diff2](https://github.com/moxystudio/node-cross-spawn/commit/d0ead352a7380492cbb0f6548fa86f19448323c9) | 前号の CVE-2026-137199 (7.1.0 で修正) とは別件で、7.1.1 が必要。依存数が非常に多い |
| CVE-2026-120667 | OpenSSL (secadv 20261201) | CWE-787 / 7.5 | 4 GiB を超えるバッファから DER の CRL・証明書・CSR を解析 → `ossl_asn1_enc_restore()` がキャッシュしたエンコード長を `int` に切り詰めて返す一方、`long` の全長をコピー → `ASN1_item_i2d()` の 2 パス目でヒープの範囲外書き込み | [diff](https://github.com/openssl/openssl/commit/8257d58a42033fd7ea4cc439cddcb0c71a879d47) | 同じアドバイザリの ECH の 3 件は前号で既報。BoringSSL / LibreSSL の同じ箇所を確認したい |
| CVE-2026-113880 | illumos NFS サーバー (illumos-gate の修正前) | CWE-787 / 9.5 | `xdr_inline_decode_nfs_fh3()` がファイルハンドル内の可変長フィールドをハンドル全体の長さとだけ比べ、26 バイトのコピー先とは比べない → 最大 16 バイトのあふれで名前のバッファのポインターを上書き → 認証前にカーネルの任意のアドレスへ書き込み | [diff](https://github.com/illumos/illumos-gate/commit/c440d1a5c98147c55bf16e3d58b3aee618aa16d7) | EPSS 0.0123 (今日の候補で最高)。ONC-RPC / XDR の他実装に水平展開 |
| CVE-2026-137018 / GHSA-322v-xwfj-63cm | Privasys Enclave OS Mini (base 0.25.0 / vault 0.33.0 未満、wasm なしのビルド) | CWE-287, 347 / 9.8 | `verify_oidc_token()` が JWT の payload を署名の検証なしにデコード → iss / aud / exp の確認が攻撃者の作った claims に対して行われる → `sub` / `roles` を偽造して vault の鍵を取り出せる | [diff](https://github.com/Privasys/enclave-os-mini/commit/da9cf2983fe9ec73c44e68f65a4ce1b32d8a184e) | 水平展開候補 (decode と verify の取り違え。ビルドの feature で検証経路が分かれる実装)。EPSS 0.0046 |
| CVE-2026-139938 | Meta HHVM (69cfc9f より前) | CWE-502 / 9.8 | `SplDoublyLinkedList` の独自の `unserialize()` が入れ子のデータを再帰的に `unserialize()` してから反復 → 攻撃者が制御する入力で任意のオブジェクトを作らせ反復させる → gadget 次第で RCE | [diff](https://github.com/meta/hhvm/commit/69cfc9f046a3ac4720e9790686c5cc6adc04a3d9) | 水平展開候補 (PHP 本体や他のランタイムの `Spl*` の `Serializable::unserialize`)。EPSS 0.0040 |

**今日の CVE 所感**:
- 最も目立つのは **SAML の署名検証の欠陥が独立した 3 実装で同じ日に出たこと** だ (SimpleSAMLphp は公開テスト鍵で検証、pysaml2 は XSW と無署名の LogoutRequest、ZITADEL の CVE-2026-140412 は未認証のセッションで OIDC / SAML のフローを完了できる)。ruby-saml、node-saml、Keycloak、Shibboleth で、Redirect-binding の検証と「検証したノード = 使うノード」かを優先して確かめたい。
- **HTTP/1.1 のフレーミングの差** が actix-http、Sanic、Mongoose の 3 件 (http-proxy-middleware の CVE-2026-140103 も同じ系統)。hyper、h11、llhttp、uvicorn、aiohttp、Pingora に同じ入力を投げる差分テストの価値が高い。
- **「検証の結果の扱いを誤る」型** が Mongoose の自前 TLS (負の値の反転) と Enclave OS Mini (JWT を検証せずに使う) で出た。組み込みの TLS や自前の JWT 実装は、戻り値の扱いを grep で確かめるだけで当たることがある。JJWT の JWE の展開爆弾 (CVE-2026-142242) も JOSE 実装全般の確認の起点になる。
- Symfony の `ScopingHttpClient` は「オプションをマージしてから URL を解決する」順序の誤りで、base_uri を持つ HTTP クライアントのラッパー (Guzzle、axios の baseURL、httpx など) に横展開しやすい。
- 修正漏れの続報が多い日だ。Django は 3 回目、cross-spawn は前号の修正の翌週に再修正、node-tar は 8.0.0 で 20 件超を一括で直した (前号で一部を既報のため表からは外した)。「前回の修正の diff を読み、同じ sink への別の入口を探す」手順がそのまま当たっている。
- 診断で優先して見る製品: Django (GeoDjango を使う場合は最優先)、HPE Networking Central On-Premises、SAML の SP / IdP を自前で組んでいる PHP / Python のアプリ、Windows で Node.js から `.cmd` を呼ぶ CI。

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 70 (RSS / API / 個別ページ。AI 技術 約 20、セキュリティ・AI セキュリティ 約 25、CVE 5 系統 (NVD 1,495 件、OSV 8 エコシステム、EPSS、KEV)、国内 約 20)
- 採用件数: AI技術=13 / AIセキュリティ=8 / セキュリティ=16 / CVE=12 / 国内インシデント=9 (続報 1 を含む) / 国内政策=3 / JVN=6 / 国内コミュニティ=3
- 除外理由内訳: 古すぎ=約 15 (IIJ MailSaaS とスマートニュースの第 2 報は 11/30、NTT データの COBOL の件は発表が 11/17、1Password の FLAWED は 8 月の論文、Rapid7 の Zimbra は 11/30、Symfony X509 と isomorphic-git は NVD の初出が 11 月) / 重複=約 40 (AWS Greenlight、IPA の OT セミナー、日立 RV3000、node-tar の一部、Character.AI の競売、ARTEX 関連など) / 日付不明=約 5 (ミツカン、三井ショッピングパーク、佐久総合病院、Dark Reading の ARTEX 関連記事)
- セクションの順序: README の変更履歴 (2026-12-01) に従い、サマリ → 深掘り → 国内 → セキュリティニュース → AI セキュリティ → AI 技術 → CVE とした (「バグバウンティ・実践」は別の定期タスクが追記する)。
- 取得失敗ソース:
  - api.github.com の advisories と github.com のコミットの `.patch`: 403。NVD と OSV の参照で修正コミットの URL を確認し、diff は未読。
  - MarkTechPost の記事ページ: ブロック → RSS の pubDate と本文で代替。
  - Dark Reading の記事ページ: 本文が空で日付を確認できず不採用。
  - HiddenLayer、Lakera、Google Threat Intelligence、DeepMind、VentureBeat、Microsoft Research のフィード: 0 件または期間外のみ。
  - jreast.co.jp (ビューカードの PDF): Access Denied → Impress Watch と NHK で代替。
  - JVNDB の新しい番号の個別ページ: Not Found → RSS の記述で代替。
  - 国家サイバー統括室の新着: JS で描画のため取得不可。
  - NHK の記事: 冒頭のみ取得 → 見出し・日時・冒頭で確認。
  - 日経クロステック: 有料のため冒頭のみ。

</details>
