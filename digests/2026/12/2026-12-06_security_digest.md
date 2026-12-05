# KEDA Daily Digest — 2026-12-06 (JST)

> 採用範囲: 公開日 2026-12-04 〜 2026-12-06
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

今日の中心は、OpenAI と Anthropic の **暗号に関する共同声明** (12/5) だ。両社は、未公開モデルのテスト中にそれぞれ「インターネットを守る暗号の一部」の数学上の弱点を見つけたことを認め、12/2 の NSA の警告がこの発見を指していたと明かした。アルゴリズム名は伏せたままだが、NIST の PQC 標準には影響しないとし、自社の PQC 移行を 2027 年上半期へ前倒しすると表明した。暗号学者の Bruce Schneier 氏は「信頼できる筋から P-256 が破られたと聞いた」とブログに追記しており、Chrome の P-256 CA 鍵の不信任 (2027-03-15) と合わせて、「楕円曲線の鍵交換と署名を早く外す」方向がはっきりした。
AI の側では、FBI が自律型 AI の攻撃フレームワークについて公共広告 (PSA) を出し、対象に法執行機関を加えた。米法曹協会 (ABA) のサイトは「AI による悪意ある活動」で 10 日以上止まっている。OSS では MCPJungle の `/init` の未認証 (PoC 公開済み)、LangChain4j のメタデータフィルタへのインジェクション、PraisonAI・OpenClaw の承認回避と、**エージェント基盤の認可漏れ** が並んだ。OpenAI と外部評価機関 Apollo Research の間では、評価に必要なアクセスの範囲をめぐって公の応酬があった。
セキュリティ側では、メモリーメーカー G.SKILL の公式サイトのダウンロードリンクが改ざんされ、署名済みの正規アプリの `app.asar` を書き換えたバックドアが配られた。GL.iNet は、11 月に「攻撃者のもの」と見られていた root のリバースシェルが自社の調査作業だったと認めた。CVE では dotCMS が SAML の署名検証の既定値「None」やパスワード照合の不備など 9 点台を一度に公開した。
国内では、LINE ヤフーが Yahoo!メールなど 9 アプリで、メールの件名や送信者を最長 7 年にわたり広告効果測定サービスへ送っていたと公表した。オートバックスセブン (最大 38,510 名)、バリュー HR (128,926 名、保険証の記号・番号を含む)、エムスリーの委託先 (61,650 名)、家事代行のベアーズ (約 9.7 万人、鍵の管理情報を含む) と、12/4 の公表が相次いだ。政府はサイバー対応業務を残業上限規制の例外とする指針の検討に入ったと報じられた。
**今日まず見るべき 2 件**: (1) 担当する TLS / SSH / VPN の鍵交換と署名で、P-256・X25519・Ed25519 だけに頼る箇所を洗い出し、ハイブリッド (X25519MLKEM768 / sntrup761x25519 / mlkem768x25519) を有効にする。(2) dotCMS を診断対象に持つなら、SAML の Validation Type と、SAML・LDAP で作られたアカウントのパスワード列を確認する。

## 今日の深掘り

### [続報] OpenAI と Anthropic が共同声明。「未公開モデルが既存の暗号の数学上の弱点を発見」と認め、NSA の 12/2 の警告はこの件と明言。自社の PQC 移行を 2027 年上半期に前倒し

- **前回 (12/1〜12/5 号) からの変化**: これまでは、NSA・CISA・ONCD の 12/2 の声明が「フロンティア AI 企業の開示」とだけ書き、どの企業が何を見つけたのかは公式には不明だった。Anthropic の格子暗号の論文 4 本 (11/30〜12/1) との関係もはっきりしていなかった。今回、当事者 2 社が名乗り出て、格子暗号の論文とは別件だと明言した。
- **概要** (事実):
  - 両社は 12/5、同じ文面の声明をそれぞれのサイトに載せた。ここ数か月、未公開モデルのテスト中に、両社の研究者が **別々に** 「インターネットを守る暗号の一部」の弱点を見つけた。弱点は実装ではなく数学そのものにあり、「以前から存在していた」としている。
  - 発見は速やかに米政府に報告し、開示の内容と時期を政府と相談してきた。12/2 の政府の発表はこの発見に触れたものだという。
  - NIST の耐量子暗号 (PQC) の標準には影響せず、「一般の人々への差し迫った脅威ではない」としている。
  - 両社は自社システムの PQC 移行を「数年先」から **2027 年上半期** に前倒しし、重要なシステムはさらに早く終える。発見へのアクセスを制限し、最も能力の高いモデルの管理を強め、手法と正確な発見時期は公表しない。商用・社内モデルが広く使われている暗号への新しい攻撃の開発を手伝わないよう、セーフガードも強める。
  - 声明は、Turing 賞受賞者の Shafi Goldwasser 氏の「正当な研究を遅らせても、敵が同じ発見をするのは防げない」という趣旨の発言を引き、「米国の研究所だけが研究しているわけではない」と書いた。
- **技術的な中身** (分かっていること・分かっていないこと):
  - 対象のアルゴリズム、量子計算機が要るかどうか、攻撃の費用は **公表されていない**。The Hacker News もこの点を明記している。
  - Bruce Schneier 氏は 12/3 のブログ記事に「信頼できる筋から ECC P-256 が破られたと聞いた」と追記した。ただし詳細は知らず、暗号学者の言う「破られた」は「想定より弱い」の意味で、運用中のシステムが直ちに破られるという意味ではない、と念を押している。同記事のコメント欄では、NSA のメモの書き方 (承認していない方式を除外する列挙) から、P-256 に加えて X25519 / Ed25519 も同じ扱いを受けているという読みが紹介されている (第三者の推測)。
  - NSA のメモ「Immediate Actions to Push Toward Post-Quantum」(Ars Technica の 12/4 の解説) は 6 段階の手順を示す。棚卸し → TLS サーバーとロードバランサーを TLS 1.3 + PQC 設定へ (ハイブリッドは RFC 10024 に従う) → 弱い楕円曲線と非推奨の DH を削除 → 自前の PKI は暫定で RSA 3072 か P-384 → 証明書・コード署名・ファームウェアの再署名 → 更新できない機器は隔離して緩和計画へ、という流れだ。CNSA 2.0 は ML-KEM-1024 / ML-DSA-87 / AES-256 / SHA-384 以上を指定する。
- **背景・経緯** (範囲外の過去の事象。背景としての引用):
  - 11 月下旬から「AI が RSA を破った」という噂が広がり、11/30〜12/1 に Anthropic が構造化格子の論文 4 本を公開して「実用上の脅威ではない」と説明した。今回の声明は、この格子の件とは **別の** 発見だと明言した。
  - THN によると、Anthropic は 7 月にも、Claude 由来の攻撃で署名方式の候補 HAWK のテスト用パラメータから署名鍵を復元した (HAWK は翌日に取り下げ)。
  - 12/3〜4 に、Chrome が P-256 の CA 鍵を 2027-03-15 から信頼しないと発表し、Mozilla は「少なくとも 1 つの広く使われる公開鍵方式に、古典的な暗号解析で大きな進展があったと理解している (内容は共有されていない)」と書いた。Cloudflare は PQC 移行の完了を 2029 年から 2027 年に前倒しし、Let's Encrypt は 2027 年 2 月から耐量子の証明書を出す計画を示した。
- **なぜ今これが重要か** (評価):
  - 「2 つの研究所が独立に見つけた」ことは、同等の能力のモデルを持つ他国の研究所や、追いついてくる重み公開モデルでも再発見されうることを意味する。両社の言う「差し迫った脅威ではない」は今日の時点の話で、**鍵交換は後から解読される (Harvest Now, Decrypt Later)** ため、手当ては今やるほど効く。
  - 診断業務では、TLS / SSH / IPsec の設定確認で「ハイブリッドの PQC 鍵交換が有効か」「P-256 の CA チェーンが残っていないか」が、近いうちに標準の指摘項目になると見る。macOS 標準の ssh で PQC の鍵交換が優先されていない、という国内ブロガーの検証 (後述) のように、クライアント側の既定値にも穴がある。
  - 他方で、どのアルゴリズムがどの程度弱いのかが公表されていない以上、「P-256 が破られた」と断定して顧客に伝えるのは早い。報告書では「NSA・主要ブラウザーが移行を前倒ししている」という事実ベースで書くのが妥当だろう。
- **読者が今日できること**:
  - TLS の確認: `openssl s_client -connect host:443 -groups X25519MLKEM768` (OpenSSL 3.5 以降) でハイブリッドの鍵交換が通るかを見る。証明書チェーンの CA 鍵の種類は `openssl s_client -showcerts` の各証明書を `openssl x509 -noout -text | grep -A1 "Public Key Algorithm"` で確かめ、`id-ecPublicKey` + `prime256v1` の CA を洗い出す。
  - SSH の確認: `ssh -Q kex` で `mlkem768x25519-sha256` / `sntrup761x25519-sha512` の有無を見て、`ssh -vv host 2>&1 | grep "kex: algorithm"` で実際に使われた方式を確かめる。サーバー側は `KexAlgorithms` の先頭にハイブリッドを置く。
  - 棚卸しのクエリ: ソースコード診断で `grep -rnE "P-256|prime256v1|secp256r1|SECP256R1|ES256|Ed25519|X25519"` を走らせ、JWT の `ES256`、コード署名、IoT のファームウェア署名など「鍵の差し替えに時間がかかる箇所」を先にリスト化する。
- 出典: [OpenAI](https://openai.com/index/joint-statement-recent-advances-cryptography) / [Anthropic](https://www.anthropic.com/news/joint-statement-cryptography) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/anthropic-openai-confirm-flaws-in-cryptography-securing-the-internet/) / [The Hacker News](https://thehackernews.com/2026/12/openai-and-anthropic-confirm.html) / [The Verge](https://www.theverge.com/ai-artificial-intelligence/1050928/openai-anthropic-weaknesses-internet-cryptography) / [Schneier on Security](https://www.schneier.com/) / [Ars Technica (NSA の 6 段階)](https://arstechnica.com/gadgets/2026/12/the-nsas-six-steps-to-prepare-for-post-quantum-cryptography/)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-06] JWT (7): 防ぎ方の 4 点と運用の作法 (期限・`aud`・失効・URL に載せない) を、診断の確認項目に読み替える
- **種類**: JWT / 防ぎ方 / aud
- **今日の範囲**: JWT attacks のページの最後の 2 節、How to prevent JWT attacks と Additional best practice for JWT handling。JWT はここまでで完了。
- **仕組みの肝**: Academy は「これまでの攻撃の多くを防ぐ 4 点」と、「必須ではないが勧める 4 点」に分けている。後者は署名検証が正しくても残る穴なので、署名まわりで何も出なかった診断でも指摘になる。
  - **防ぎ方 (1) ライブラリ**: 最新の JWT ライブラリを使い、開発者がその動きと安全上の意味を理解する。仕様が柔軟なので、新しいライブラリでも危険な使い方はできてしまう。
  - **防ぎ方 (2) 署名検証**: 受け取るすべての JWT で堅く検証する。想定外のアルゴリズムで署名されたトークンのような端の場合も含める。
  - **防ぎ方 (3)(4) ヘッダー**: `jku` は許可するホストを厳格な許可リストにする。`kid` はパストラバーサルと SQL インジェクションが起きない扱いにする。
  - **運用の作法**: 発行するトークンに必ず有効期限を付ける。トークンを URL のパラメータで送らない。`aud` (または同等の claim) で宛先を示し、他のサイトで使えないようにする。発行サーバーがトークンを失効できるようにする (ログアウト時など)。
- **実例で見ると**:
  - **AI を無料で使えるサービス (Zenn、il2cpp 氏、2025 年 8 月)**: 筆者は、ある Web UI と API のサービスで、JWT の payload の利用者 ID を書き換えても要求が通ることを見つけた。サーバーが署名を検証しておらず、空や不正な値の payload も受理された。他人の ID でのなりすましと会話履歴の閲覧、JWT 内の利用者情報に頼るレート制限の無効化につながり、報告して修正済みという。防ぎ方 (2) の「すべての JWT で検証する」が抜けた例。
  - **Hono の JWT ミドルウェア (CVE-2025-62610、Zenn、okazu 氏、2025 年 10 月)**: `hono/jwt` は `aud` を既定で検証していなかった。同じ発行者と鍵で複数のサービス向けにトークンを出す構成だと、サービス B 向けのトークンがサービス A で通る。4.10.2 で `verification` に `aud` の指定が加わったが、指定しなければ検証されないままだと筆者は注意している。運用の作法の `aud` そのもの。
- **自分の診断で試すこと**:
  - **期限を見る**: payload に `exp` があるか、どれだけ先かを控える。期限を過ぎたトークンをそのまま送り、通れば期限を検証していない。
  - **ログアウト後に再送する**: ログアウトやパスワード変更の前に取ったトークンを、その後に Repeater で送る。通れば失効の仕組みが無い (期限が長いほど影響が大きい)。
  - **宛先を取り違えさせる**: 同じ発行者を使う別のサービスや別の環境 (検証環境、別テナント) で得た自分のトークンを、対象に送る。通れば `aud` を見ていない。payload に `aud` が無い場合も記録する。
  - **URL に載っていないか探す**: Proxy の履歴を `eyJ` で検索し、クエリ文字列やリダイレクト先にトークンが出ていないかを見る。出ていれば Referer・アクセスログ・ブラウザーの履歴に残る。
  - **ソースが見られるなら**: 検証の呼び出しで受け付けるアルゴリズムを明示しているか、`aud` と発行者を指定しているか、署名を確かめずにデコードだけする関数を使っていないかを追う。
- 出典: [Web Security Academy: JWT attacks](https://portswigger.net/web-security/jwt#how-to-prevent-jwt-attacks) / [Zenn (il2cpp): JWTの検証はちゃんとするべき](https://zenn.dev/il/articles/9ac239f9426984) / [Zenn (okazu): HonoでJWTのaudクレームを検証する機能がなかった問題](https://zenn.dev/okazu_dm/articles/d72419e2431761)

### [2026-12-06] ビジネスロジック (1): 「利用者はこう使うはず」という思い込みを探す。欠陥の生まれ方・影響・防ぎ方の全体像
- **種類**: ビジネスロジック / 思い込み / 手動診断
- **今日の範囲**: Business logic vulnerabilities の最初のページ全体 (何か / どう生まれるか / 影響 / 例の案内 / 防ぎ方)。
- **仕組みの肝**: ビジネスロジックの欠陥は、設計と実装の穴を突いて、正規の機能を意図しない形で動かせるもの。普通に使う限り表に出ず、業務の知識が要るので自動スキャナーでは見つけにくい。Academy は、手動の診断とバグバウンティに向く対象だとしている。
  - **原因は思い込み**: 設計・開発の側が「利用者はこう操作する」と決めてかかり、外れた状態を扱う処理を書いていない。例として、データはブラウザーからしか来ないと考えてクライアント側の制御だけに頼る作りを挙げる。
  - **複雑さが温床**: 開発チーム自身が全体を把握できないほど複雑なシステムで起きやすい。ある部品の担当者が、別の部品の動きを誤って仮定する。仮定が文書に残っていないと入り込む。
  - **影響は機能しだい**: 認証の処理にあれば権限昇格や認証の回避、金銭の処理にあれば資金の窃取や不正。攻撃者の得にならなくても事業に損害を与えられる。悪用の道筋が分からない「変な動き」も直すべきだとしている。
  - **防ぎ方**: 業務の領域を開発者と診断者が理解する。利用者や他の部品の動きを暗黙に仮定しない。サーバー側の状態についての仮定を洗い出し、それを確かめる処理を入れる (入力の値が妥当かの確認を含む)。処理の流れと各段階の仮定を設計書に残す。
- **実例で見ると**: **Stripe の手数料割引 (HackerOne のブログ、2024 年 11 月、報告 1849626)**: 研究者は自分の Stripe アカウントに適用された 2 万ドル分の手数料割引の「受け取る」操作に、並列で多数の要求を送った。1 回限りのはずの受け取りが 30 回成立し、60 万ドル分の取引が手数料なしになる状態だった。Stripe が入れた最初の確認は競合状態でまだ抜けられ、2 回目の修正で直った。報奨金は 5,000 ドル。「受け取りは 1 回しか押されない」という仮定をサーバーが確かめていなかった例で、Academy の言う「金銭の処理の欠陥」に当たる。
- **自分の診断で試すこと**:
  - **仮定を書き出す**: 機能ごとに「開発者は利用者が何をすると思っているか」を 1 行ずつ書く (1 回しか押さない、順番どおり進む、画面にある値しか送らない、など)。それぞれを破る要求を 1 つずつ作る。
  - **業務を先に理解する**: 料金・割引・ポイント・在庫・承認の流れを、利用規約やヘルプも読んで把握する。規則が分からないと、返ってきた結果が異常かどうか判断できない。
  - **部品の境目を見る**: 複数の機能が同じ値 (残高、カート、権限) を触る箇所を探す。片方で検査した値を、もう片方から検査なしで変えられないかを見る。
  - **変な動きを捨てない**: 悪用に結びつかない不整合 (合計が合わない、状態が戻る、エラー後も処理が進む) も記録する。別の機能と組み合わせて成立することがある。
  - **報告は仮定で書く**: 原因を「どの仮定をサーバーが確かめていないか」で書き、再発防止として同じ仮定を持つ他の機能の点検を添える。
- 出典: [Web Security Academy: Business logic vulnerabilities](https://portswigger.net/web-security/logic-flaws) / [HackerOne (Sandeep Singh): How a Business Logic Vulnerability Led to Unlimited Discount Redemption](https://www.hackerone.com/blog/how-business-logic-vulnerability-led-unlimited-discount-redemption)

### [2026-12-06] ビジネスロジック (2): 画面の制御を信じるサーバーと、想定外の値 (負の数・巨大な数・別の型) を扱えない処理を確かめる
- **種類**: ビジネスロジック / クライアント側の制御 / 入力の検証
- **今日の範囲**: Examples of business logic vulnerabilities の冒頭と、最初の 2 節 Excessive trust in client-side controls / Failing to handle unconventional input。
- **仕組みの肝**: 例のページは、欠陥を「最初にどんな設計・開発の誤りがあったか」で分類する。今日の 2 つは、画面を通らない要求を想定していない誤りと、型としては正しいが業務としておかしい値を想定していない誤り。
  - **クライアント側の制御への過信**: 「利用者は画面からしか操作しない」という仮定から、「画面の検証が不正な入力を止める」という次の仮定が生まれる。Burp Proxy で、ブラウザーが送ったあと・サーバーが受け取る前に値を変えれば、画面の制御は効かない。
  - **想定外の入力**: 数値の型は負の値も受け付けるが、業務としては意味が無い。在庫より多い数量、予算を超える額なども同じ。開発者がその場合の処理を明示的に書いていないと、予期しない動きになる。
  - **Academy の送金の例**: `amount` を受け取り、送金額が残高以下なら送金する、という検査だけの処理。負の額は必ず残高以下なので検査を通り、金の流れが逆向きになる。画面が負の値を止めていると、開発でもテストでも見落としやすい。
  - **応答から読む 3 点**: データに上限・下限はあるか。その限界に達すると何が起きるか。入力は変換や正規化をされているか。1 つのフォームで扱いが甘ければ、他のフォームも同じである見込みが高い。
- **自分の診断で試すこと**:
  - **画面の制約を一覧にする**: 入力欄の最大長、選択肢、無効化されたボタン、hidden の値、JavaScript の検証を控える。Proxy で通した要求を Repeater に送り、制約を 1 つずつ外した値で送る。サーバーが受理すれば、その検証は画面にしか無い。
  - **サーバーが決めるべき値を探す**: 価格、割引率、ポイント、権限、通貨のように、本来サーバーが持つはずの値が要求に入っていないかを見る。入っていれば自分の注文で小さく変え、確認画面や合計に反映されるかを見る (決済の確定までは進めない)。
  - **数値の端を送る**: 数量や金額に、負の値、0、小数、非常に大きい値を入れる。合計が減る、負になる、桁があふれて小さな値や負に回り込む、などの変化があれば当たり。Intigriti の解説も、数量の負の値と小数、整数のあふれ、通貨だけの差し替えを確認点に挙げている。
  - **型と長さを変える**: 数値の欄に文字列や配列、文字列の欄に極端に長い値を入れる。切り詰め・丸め・型の変換が起きるかを見る。変換の前と後で検査の結果が食い違う箇所が次の入口になる。
  - **横に広げる**: 1 か所で当たったら、同じ値を扱う他の入口 (カートの追加と数量の変更、Web と API、スマホ向けの API) にも同じ値を送る。
- 出典: [Web Security Academy: Examples of business logic vulnerabilities](https://portswigger.net/web-security/logic-flaws/examples) / [Intigriti (blackbird-eu): Hunting the 6 most common price manipulation vulnerabilities in e-commerce websites](https://www.intigriti.com/blog/news/top-5-price-manipulation-vulnerabilities-ecommerce)

<!-- bounty:end -->

## AI 技術・トレンド

### [2026-12-05] OpenAI が選んだ外部評価機関 Apollo Research、「約束されたアクセスが得られていない」と公に批判。OpenAI は「誤った描写」と反論
- **何が起きたか**: Apollo Research の研究責任者 Alex Meinke 氏は、OpenAI が評価の範囲を「1 つのモデルの訓練の一部」に限ったと SNS で述べた。OpenAI の研究責任者 Mark Chen 氏は、Apollo には GPT 次期フロンティアモデルの「過去最大の計算量の RL 実行」、全訓練トランスクリプト、チェックポイントのサンプリング、モニターへのアクセスを渡していると反論した。非営利の Nightingale は「当初の約束より少ない」とのメモを出した。
- **なぜ重要か**: OpenAI は「政府ではなく業界が選んだ第三者評価で安全性を担保できる」と主張してきた。その試験運用で評価者側が不満を公にした形で、自主規制の枠組みへの信頼と、今後の規制議論に響く。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/04/openai-is-restricting-its-independent-evaluators-apollo-research-exec-says/)

### [2026-12-05] GitHub Copilot の VS Code (11 月の 4 リリース): 署名済みの Chrome / Edge をエージェントが操作する「Browser Use」がプレビュー、Inbox モードで並列のセッションを管理
- **何が起きたか**: VS Code 1.145〜1.148 で、Copilot が既定の Chrome / Edge をログイン済みのセッションごと操作できる Browser Use (プレビュー、`chat.agentHost.browserUse.enabled`) が入った。統合ブラウザーは SSH / WSL / Dev Containers のリモートの HTML を開けるようになり、複数のエージェントのセッションを「要対応」順に並べる Inbox モードも追加された。
- **なぜ重要か**: エージェントが利用者の本物の Cookie を持つブラウザーを操作するため、閲覧したページに仕込まれたプロンプトインジェクションの影響範囲が「ログイン中のすべてのサービス」に広がる。GitHub もサイトごとの承認と、機微な操作は人が行うよう案内している。診断用の端末では有効にしない方がよい。
- 出典: [GitHub Changelog](https://github.blog/changelog/2026-12-04-github-copilot-in-visual-studio-code-november-2026-releases/)

### [2026-12-04] OpenAI、Sierra が Codex の「app server」で社内エージェント基盤を構築した事例。RBAC を 3 か月の見積もりに対し 2 日で実装
- **何が起きたか**: 顧客対応エージェントの Sierra は、社内向け AI 基盤「Pinecone」を、Codex のエージェントハーネスを app server 経由で使って作った。ツール・MCP 接続・スキル・スレッドの管理を Codex 側に任せ、1 週間で端から端まで動くクラウドエージェントを用意し、公開 3 か月で社員の 90% 超が使っているという (OpenAI の顧客事例としての主張)。
- **なぜ重要か**: 「ハーネスを自作せず、ベンダーのハーネスを部品として組み込む」形が広がると、MCP 接続や権限の境界が外部の実装に依存する。社内エージェントを診断するときは、app server の権限モデルとデータ分離の実装を確認対象に含める必要がある。
- 出典: [OpenAI](https://openai.com/business/customer-stories/sierra-internal-ai-codex)

### [2026-12-04] Google、Gemini 4 で 2D / 3D のゲームを作って公開できる実験的ツール「Pillowfort」を発表
- **何が起きたか**: Google Labs の Pillowfort は、コンセプトや操作、絵柄を質問に答える形で決めるか、手描きのスケッチや自前の素材をアップロードしてゲームを組み立て、公開までできる。アップロードした素材はモデルの訓練に使わないとしている。Ustwo や Plai などのスタジオが既に使ったという。
- **なぜ重要か**: 生成から公開までが 1 つのサービスで完結する種類のツールは、利用者が作った公開ゲームにスクリプトや外部リンクが入り込む経路にもなる。公開機能を持つ生成サービスの悪用 (フィッシングの踏み台など) は、今後の評価観点として押さえておきたい。
- 出典: [The Verge](https://www.theverge.com/tech/1049659/google-pillowfort-labs-ai-experiment-gaming)

### [2026-12-04] Arc の代替ブラウザー「Dew」が登場。独自の CLI と MCP を持ち、ページを右クリックでエージェントに渡せる
- **何が起きたか**: SigmaOS の元 CEO の Mahyad Ghassemibouyaghchi 氏が、サイドバーやワークスペースなど Arc 風の機能に AI エージェントを組み合わせたブラウザー Dew を公開した。WebKit と Chromium の 2 つのエンジンを同時に動かす。無料枠は月 500 AI クレジット、有料は月 20 ドルから。
- **なぜ重要か**: ブラウザー自体が MCP サーバーと CLI を外に出す設計は、ローカルの他のエージェントやプロセスからブラウザーの操作を呼べることを意味する。Bito の件 (12/5 号) のような「ローカル HTTP の認証なし」と同じ型の欠陥が入りやすく、AI ブラウザーの評価ではまずローカルのポートと認証を確認したい。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/03/dews-new-web-browser-is-an-arc-alternative-featuring-ai-agents/)

### [2026-12-05] 米カリフォルニア州、2027 年 1 月から大企業に「人間のサポート担当」への切り替えを義務化 (AB 1609)
- **何が起きたか**: 年間売上 5 億ドル以上の企業は、利用者が求めたら 15 分以内に人間の担当者につなぐか、1 営業日以内に予約を受ける必要がある。チャットボットを人間だと偽ることを禁じ、AI であることの明示も義務づける。違反は初回 5,000 ドル、以降 1 件 10,000 ドル。
- **なぜ重要か**: 「AI のみの窓口」から人間に切り替える経路が法的に必須になると、ソーシャルエンジニアリングで人間の担当者に到達しやすくなる面もある。サポート窓口の本人確認の手順は、AI と人間の両方で揃っているかを見直す必要がある。
- 出典: [Ars Technica](https://arstechnica.com/tech-policy/2026/12/california-to-chatbot-weary-customers-starting-in-2027-you-can-demand-a-human-agent/)

### [2026-12-04] Amazon、生成 AI を使う子ども向け玩具 (14 歳未満) を事前承認制に。カリフォルニア州では 16 歳未満向けを販売停止
- **何が起きたか**: Amazon は、子どもの声や画像などから応答を生成する玩具を「強化された安全性の出品審査」の対象にし、プライバシー法令への適合、子ども向けのコンテンツフィルター、保護者による管理とデータ削除の機能の証拠を求める。PIRG の再調査では、7 製品中 2 製品が依然として性的な情報や危険物の場所を答えたという。
- **なぜ重要か**: 小売の大手が「ガードレールの有効性」を出品条件にした。玩具の LLM のガードレールは長時間の会話で崩れることが繰り返し報告されており、IoT 診断で「会話型の機能の脱獄耐性」を評価項目に入れる根拠になる。
- 出典: [Ars Technica](https://arstechnica.com/ai/2026/12/amazon-tightens-safety-rules-after-ai-toys-teach-kids-about-knives-and-sex/)

### [2026-12-06] YouTube、「完全に AI が作った」楽曲をサブスクリプション収益の分配から除外。AI で声をまねた楽曲を探して削除を求めるツールも
- **何が起きたか**: YouTube は 12/5、音楽のサブスクリプションの収益を「完全に AI 生成」の楽曲には分配しないと発表した。AI の要素を一部に使った楽曲は対象外で、広告収益についての言及はない。自分の声を AI で模した楽曲を探し、削除を申請できるツールも提供する。
- **なぜ重要か**: 「完全に AI か否か」の判定を誰がどうするかが、今後の不正 (人間の作品と偽った AI 楽曲の水増し再生) の焦点になる。音声のなりすまし検出をプラットフォームが提供する流れは、ディープフェイク詐欺の対策にもつながる。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/05/youtube-says-its-cutting-off-fully-ai-tracks-from-subscription-payouts/)

### [2026-12-06] 英 MI6 長官、ドーハ・フォーラムで「AI の潜在的に壊滅的なリスク」と「広く複雑なサイバー混乱の時期」に備えるよう警告
- **何が起きたか**: Blaise Metreweli 長官は、AI が悪用される恐れとして化学・生物・自律兵器の開発、重要インフラへの攻撃、「世界経済を支える暗号」への攻撃を挙げ、「差し迫った再帰的な自己改善」に備えた監督の仕組みが必要だと述べた。英国は G20 の議長国として国際合意を目指すとした。英首相は同じ週に、雇用年金省 (DWP) への攻撃が「AI を使ったもの」だったと説明している。
- **なぜ重要か**: 情報機関のトップが「暗号への攻撃」を名指しで並べたのは、上記の共同声明と同じ週だ。各国政府の PQC 移行の前倒しと、AI 攻撃を前提にした規制の動きが続くと見る。
- 出典: [SecurityWeek](https://www.securityweek.com/british-spy-chief-warns-of-ais-catastrophic-risks-and-cyber-disruption-ahead/)

### [2026-12-04] Method Security、1 億 4,000 万ドルを調達。米サイバー軍や宇宙軍が使う「AI エージェントによる防御とレッドチーム」の基盤
- **何が起きたか**: Palantir 出身者が 2023 年に創業した Method は、Thrive Capital と Elad Gil 氏が主導するシリーズ B で 1 億 4,000 万ドルを調達した。AI モデル・計算資源・エージェント・セキュリティツールを、クラウド・オンプレ・閉域の環境に置き、エージェントが動ける範囲と人の承認が必要な操作を顧客が決められるという。顧客に Blackstone、米サイバー軍、米宇宙軍を挙げ、OpenAI・Palantir とも協業する。
- **なぜ重要か**: 「エージェントによる本番環境のレッドチーム」を閉域で提供する市場に大型の資金が入った。ペンテストの自動化は、ツール提供から「エージェントの権限設計込みの運用」へ移りつつある。
- 出典: [Help Net Security](https://www.helpnetsecurity.com/2026/12/04/method-140-million-funding/)

## AI セキュリティ

### [2026-12-05] [続報] FBI、自律型 AI の攻撃フレームワークについて公共広告 (PSA)。対象に法執行機関を追加し、ARTEX 以外も含む「種類全体」への警告に
- **前回からの変化**: FBI は 11/13 の FLASH で ARTEX を、CISA は 12/1 に 5 つの AOF (ARTEX / Cairn / PentAGI / HexStrike / Cyber Strike AI) を警告した。今回の PSA は 1 つのツールから種類全体へ焦点を広げ、標的の業種に法執行機関を加え、IOC と堅牢化の助言を更新した。被害件数は示していない。
- **補足**: THN の集計では、ARTEX のリポジトリが 10/8 に削除された後も、公開されたコンソールは 6/1〜11/24 の 8,427 件のうち 7,596 件が削除後に現れた (研究者やレッドチームのものを含む)。
- **なぜ重要か**: CISA の言うとおり「手口ではなくテンポが変わる」のが要点で、既知の脆弱性の修正の遅れがそのまま突かれる。外部公開資産の棚卸しと KEV の期限内の修正が、AI 攻撃への一番の対策になる。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/fbi-warns-hackers-are-using-autonomous.html)

### [2026-12-05] MCP ゲートウェイ「MCPJungle」の `POST /init` に認証なし (CVE-2026-145359、CVSS 4.0 で 9.2)。未初期化のサーバーを乗っ取り、STDIO の MCP サーバー登録で RCE
- **何が起きたか**: MCPJungle 0.1.11〜0.4.7 で、enterprise モードのサーバーが未初期化のまま公開されていると、未認証の攻撃者が `/init` を呼んで管理者トークンを得るか、認証のない開発モードに切り替えられる。その後 STDIO 型の MCP サーバーを登録すると、任意のコマンドがサーバー上で動く。
- **悪用 / PoC**: 研究者が GitHub に PoC リポジトリ (mcpjungle-init-rce) を公開している。悪用の報告はない。
- **なぜ重要か**: 「初回セットアップ API が公開されたまま」の型は、Jenkins や各種 CMS のインストーラーで何度も起きてきたものが MCP の基盤に持ち込まれた形だ。STDIO の MCP 登録は「任意コマンドの登録」と同じなので、MCP のゲートウェイやレジストリを診断するときは初期化 API と登録 API の認可を最優先で見る。
- 出典: [VulnCheck](https://www.vulncheck.com/advisories/mcpjungle-0.1.11-through-0.4.7-missing-authentication-via-post-init-endpoint) / [PoC](https://github.com/Teycir/mcpjungle-init-rce)

### [2026-12-05] LangChain4j のベクトルストアのメタデータフィルタにインジェクション (CVE-2026-145153)。LLM のツール出力が SQL / クエリ演算子に化ける
- **何が起きたか**: LangChain4j は、メタデータフィルタの文字列でない値 (入れ子の List や Map) を `toString()` でエスケープせずにクエリへ書き込んでいた。リクエストの JSON や **LLM のツール呼び出しの出力** から型の緩い値を渡せる攻撃者は、pgvector / MariaDB / Milvus / MongoDB Atlas / Chroma のストアで SQL やクエリ演算子を注入し、他テナントの文書を読んだり `removeAll` で行を消したりできる。
- **なぜ重要か**: RAG のマルチテナント分離をメタデータフィルタに頼る設計は多い。「LLM の出力を信頼できない入力として扱う」ことが、プロンプトの層だけでなくデータベースの層でも必要だと示す例だ。Java の RAG 案件では、フィルタの値がどこから来るかをソースで追いたい。
- 出典: [GHSA-6wgf-c23j-fj2v](https://github.com/langchain4j/langchain4j/security/advisories/GHSA-6wgf-c23j-fj2v) / [修正コミット](https://github.com/langchain4j/langchain4j/commit/055468af94754c981958bbadad45eb282d86efce)

### [2026-12-05] エージェント基盤の「承認回避」が 2 件: OpenClaw の委任でツールポリシーを迂回 (CVE-2026-145077)、PraisonAI の安全でない既定値 (CVE-2026-145055)
- **何が起きたか**: OpenClaw 2026.9.2〜2026.10.33 未満と 2026.11.1〜2026.11.4 未満では、`openclaw` ツール経由の委任で、ツールポリシーが実行やファイル書き込みを禁じていても、承認なしに永続的な設定変更ができた。制限されたエージェントがこれを使ってホストでのコマンド実行を有効にできる。PraisonAI (pip / npm、各サブパッケージ) は、組み込みサーバーが全インターフェースで待ち受けたりトークンなしで要求を受けたりし、ファイル・フェッチの補助関数に作業フォルダー外や内部アドレスへの制限がなく、プロジェクトの設定ファイルから MCP サーバーやツールのコードを読み込んでいた。
- **なぜ重要か**: どちらも「ポリシーで禁じた操作が、別の経路 (委任・設定ファイル) で通る」型だ。エージェントの評価では、直接のツール呼び出しだけでなく、サブエージェントへの委任や設定の再読み込みを使った迂回を必ず試したい。
- 出典: [GHSA-pw3x-g8v8-fvj2](https://github.com/openclaw/openclaw/security/advisories/GHSA-pw3x-g8v8-fvj2) / [GHSA-9426-q567-pc36](https://github.com/MervinPraison/PraisonAI/security/advisories/GHSA-9426-q567-pc36)

### [2026-12-04] CodeQL 2.27.5、「ai」の脅威モデルで MCP SDK と fastmcp のツール・リソース・プロンプトのハンドラーへの引数を汚染元として追跡
- **何が起きたか**: CodeQL 2.27.5 は、JavaScript / TypeScript / Python で、`ai` 脅威モデルを有効にするとモデルが生成した引数を汚染データとして扱う。Rust の安全でないデシリアライズのクエリ、シェル有効時の `spawn` / `execFile` の検出も加わった。2.27.6 は同梱の JDK を Java4Shell (CVE-2026-114938) の修正版に更新した。
- **なぜ重要か**: MCP サーバーのコード監査で「LLM から来る引数」を自動でソースとして扱えるようになった。自社・顧客の MCP サーバーに `--threat-model ai` 相当の設定で CodeQL をかけるのは、今日からできる手軽な点検だ。
- 出典: [GitHub Changelog](https://github.blog/changelog/2026-12-04-codeql-2-27-5-6-improves-precision-and-updates-bundled-jdk/)

### [2026-12-05] 米法曹協会 (ABA) のサイト、「AI による悪意ある活動」で 11/24 から停止が続く
- **何が起きたか**: ABA は「AI を使った悪意ある活動が大量に発生している」としてサイトを止め、復旧の時期は未定とした。会員の更新もできない。機微な情報の流出や身代金の要求の有無については回答していない。テキサス州の弁護士会も 11/22 からサイトを止め、12/3 に再開した。
- **なぜ重要か**: 英 DWP、カナダ政府に続き、「AI による攻撃」を理由とする長期停止が業界団体にも広がった。中身 (DDoS か侵入か) を明かさない公表が多く、AI を理由にする開示の質そのものが問題になりつつある。
- 出典: [The Record](https://therecord.media/american-bar-extended-website-outage-ai-attacks)

### [2026-12-04] Microsoft Security の 12 月の更新: Defender の「Triage Agent」が判定案と根拠を出し、「Attack Investigation Agent」が複数インシデントを横断して攻撃経路を再構成
- **何が起きたか**: Microsoft は Ignite (11/17〜20) で発表した機能の実務上の使い方をまとめた。Triage Agent は利用者報告のフィッシング、パスワードスプレー、不審な PowerShell、不審な OAuth アプリなどで判定案を出し、自動実行も選べる。Attack Investigation Agent は Okta や AWS のデータも含めて、侵入口・進行・影響範囲・推奨対応をまとめる。
- **なぜ重要か**: SOC の一次判定をエージェントが担うと、攻撃者は「エージェントに無害と判定させる」入力 (ログに混ぜた指示文など) を狙う。レッドチームの演習で、検知エージェントへのプロンプトインジェクション耐性を試す観点が要る。
- 出典: [Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/2026/12/03/whats-new-in-microsoft-security-december-2026/)

### [2026-12-04] arXiv: エージェントの実行時防御と PQC 移行の評価の論文 3 本
- **何が起きたか**:
  - 「Signals, Not Verdicts」(2612.06137): 実行時のモニターを「ユーザーの意図」と「実行環境」の 2 つの状態に分けて要約し、判定ではなく構造化したリスク信号を出す PrismGuard を提案。長い履歴で初期の制約が落ちる問題に対処する。
  - 「PQCMigrate-Bench」(2612.06106): 9 言語・17 の OSS の実際の PQC 対応の変更から 22 課題を作り、LLM エージェントが PQC 移行をどこまでできるかを測るベンチマーク。
  - 「SoK: Mapping LLM Agent Guardrails Against Real-World Incidents」(2612.06023): ガードレールと実際の事故を、代理法・不法行為法などから導いた共通の格子に並べ、守られていない領域を体系的に洗い出す。
- **なぜ重要か**: PQC 移行を AI エージェントに任せる流れは、上記の共同声明で現実味を増した。PQCMigrate-Bench は「どの種類の移行作業が自動化に向くか」を判断する材料になる。
- 出典: [arXiv 2612.06137](http://arxiv.org/abs/2612.06137v1) / [arXiv 2612.06106](http://arxiv.org/abs/2612.06106v1) / [arXiv 2612.06023](http://arxiv.org/abs/2612.06023v1)

## セキュリティニュース

### [2026-12-05] メモリーメーカー G.SKILL の公式サイトが改ざんされ、照明制御ソフトのダウンロードがバックドアに。署名済みの正規アプリ「Twake」の `app.asar` を書き換え
- **何が起きたか**: gskill.com のダウンロードリンクが、12/1 に登録された外部ドメイン gskill[.]cfd を指すよう書き換えられていた。配られた ZIP には署名のない MSI が入り、`TechMaxliteTechSoft` フォルダーに展開される。Trident Z の照明制御ソフトを装った検体は、クラウド同期アプリ Twake Desktop の署名済み実行ファイルはそのままに、`resources/app.asar` 内の `gui/main.js` を改ざんして、正規の署名付きプロセスから不正なコードを動かす。ログオン時の自動起動と端末固有 ID の生成も行う。11/23 のアーカイブでは正規のドメインに置かれていた。
- **悪用 / PoC**: 実際の被害が Reddit で報告されている。BleepingComputer が配布を独立に確認した。
- **なぜ重要か**: Electron アプリの `app.asar` は実行ファイルの署名の対象外で、改ざんしても署名検証を通る。EDR の「署名済みプロセス」の信頼を逆手に取る手口で、Electron アプリの診断では asar の整合性検証 (ASAR Integrity) の有無を確認したい。ハードウェアメーカーの付属ソフトの配布経路は、ゲーマー向けで管理が手薄になりやすい。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/gskill-website-hacked-to-distribute-malware-in-software-downloads/)

### [2026-12-06] [続報] GL.iNet、「攻撃者のもの」と見られていた root のリバースシェルは自社の調査・修復作業だったと認める
- **前回からの変化**: 11 月、GoodCloud の侵害で GL.iNet のルーターと KVM にマルウェアが入り、170.39.226[.]219 への root のリバースシェルが見つかっていた (RemoteToHome Consulting は 183 台中 24 台で確認)。GL.iNet は 12/4 の更新で、11/20 19:13〜11/21 12:57 (UTC) のこの IP への接続 (リバースシェルを含む) は自社の調査と修復の一環だったと認め、ポート 5088 を修理に使ったと説明した。「もっと早く伝えるべきだった」と謝罪した。
- **なぜ重要か**: ベンダーが顧客の機器に root のリバースシェルを張れること自体が、クラウド管理の攻撃面を示している。顧客の同意の有無も不明だ。インシデント対応のログ分析で「ベンダーの作業か攻撃者か」を切り分けられない事態は、IR の報告書の結論を揺るがす。クラウド管理型のネットワーク機器の評価では、ベンダー側からの遠隔シェルの可否と監査ログを確認項目に入れたい。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/glinet-admits-using-reverse-shells-on-routers-during-breach-response/)

### [2026-12-05] dotCMS、SAML の署名検証の既定値「None」、パスワード照合の不備、Velocity サンドボックスの脱出など重大な脆弱性をまとめて公開
- **何が起きたか**: dotCMS は既知の問題の一覧 (SI-88 / SI-159 / SI-166 など) で、CVSS 4.0 で 9 点台の CVE を複数公開した。同梱の dotSAML プラグインは Validation Type の既定値が「None」で、応答とアサーションの署名を検証せず、audience・有効期間・宛先・InResponseTo・使い捨ての検査もしていなかった (CVE-2026-115977、SAML 有効時に未認証で任意ユーザーとしてログイン)。ネイティブのパスワード照合は、保存値が現在の安全なハッシュ形式でない場合に「入力 = 保存値」で成功させていた (CVE-2026-126106)。Velocity テンプレートのサンドボックスは request / session からサーブレットコンテナの内部に届き、スクリプトインタプリタを作れた (CVE-2026-126099)。WebDAV のパストラバーサル (CVE-2026-64883) もある。
- **悪用 / PoC**: 報告なし。
- **なぜ重要か**: dotCMS は大企業や公共機関のサイトで使われる Java の CMS で、SAML の「既定で検証なし」は設定次第で未認証の管理者ログインになる。後述の CVE 表に技術的な条件をまとめた。
- 出典: [dotCMS Known Security Issues](https://dev.dotcms.com/docs/manage/access-and-security/security-and-privacy/known-security-issues?issueNumber=SI-88)

### [2026-12-05] Apache Solr の RuleBasedAuthorizationPlugin が一部エンドポイントに誤った権限を対応づけ、「read」だけのユーザーが書き込み操作を実行できた (CVE-2026-48963)
- **何が起きたか**: Solr 6.0.0〜9.10.1 と 10.0.0 で、2 つのケースで read 権限のユーザーが、update や collection-admin-edit が必要な書き込み操作のエンドポイントに届いた。RuleBasedAuthorizationPlugin を使い、read の事前定義権限に頼り、上位の権限を持たない read ロールがある構成が対象だ。権限リストの組み直しでも緩和できる。
- **悪用 / PoC**: 報告なし。
- **なぜ重要か**: Solr は社内検索や EC の裏で、読み取り専用のアカウントを外部連携に配っている例が多い。「read アカウントで書き込み系の API を叩く」は Solr の診断の定番項目に加えたい。
- 出典: [oss-security](https://seclists.org/oss-sec/2026/q4/1018) / [Apache のアナウンス](https://lists.apache.org/thread/q899sfm3ox0komg8ksjzz71r6f8dmc49)

### [2026-12-05] Apache Polaris (Iceberg カタログ) で、テーブルの名前変更・保存場所の重なり判定などの認可の欠陥 6 件。Apache Ozone の Recon にも認可漏れ
- **何が起きたか**: Polaris の CVE-2026-129974 (CVSS 4.0 で 7.7) は、テーブルを別の名前空間に移すときに保存場所を移動先の許可場所・名前空間の境界・兄弟テーブルとの重なりで検証せず、元の場所を保ったままにしていた。認証情報の払い出し時も、テーブルの場所と親の名前空間の場所を比べていなかった。ほかに保存場所の重なり判定 (CVE-2026-130015 / 129921)、許可場所の検証 (CVE-2026-129962)、クリーンアップのパス検証 (CVE-2026-130017)、テーブルのメタデータの検証 (CVE-2026-130019) がある。Ozone の Recon は、認証済みなら誰でも `PUT /api/v1/datanodes/remove` を呼べた (CVE-2026-55109、2.1.2 / 2.2.0 で修正)。
- **悪用 / PoC**: 報告なし。
- **なぜ重要か**: データレイクのカタログは、テーブル単位の権限と「オブジェクトストレージのパス」の対応が崩れると、払い出された一時認証情報で他テナントのデータに届く。Iceberg REST カタログ (Polaris / Nessie / Unity Catalog / Gravitino) 全般に同じ観点で確認する価値がある。
- 出典: [oss-security (CVE-2026-129974)](https://seclists.org/oss-sec/2026/q4/1014) / [oss-security (Ozone)](https://seclists.org/oss-sec/2026/q4/1008) / [Polaris PR #5856](https://github.com/apache/polaris/pull/5856)

### [2026-12-04] Xen XSA-543 (CVE-2026-142564): HVM / PVH ゲストが同じページを読み取り専用と書き込み可能の両方で grant マップすると、書き込み可能なマッピングを残せる
- **何が起きたか**: x86 の Xen で、grant のアンマップの検査が「マップされているか」だけを見て、それが読み取り専用か書き込み可能かを区別していなかった。悪意のある HVM / PVH ゲストは、記録されない書き込み可能なマッピングを保持でき、ホスト全体の DoS、権限昇格、情報漏えいにつながりうる。パッチ (xsa543.patch) が公開されている。
- **悪用 / PoC**: 報告なし。
- **なぜ重要か**: マルチテナントの Xen 基盤 (一部のクラウド、Qubes OS、組み込み) ではゲストからの脱出に直結しうる。参照カウントの「種類」を区別しない型は、他のハイパーバイザーの共有メモリ実装にも探す価値がある。
- 出典: [oss-security](https://seclists.org/oss-sec/2026/q4/1005) / [Xen Project XSA-543](https://xenbits.xen.org/xsa/advisory-543.html)

### [2026-12-05] XZ Utils 5.8.5 公開。LZMA2 エンコーダーのデータ破損と、4 GiB 超のバッファでの x86 BCJ フィルターの破損・デッドロックを修正
- **何が起きたか**: 5.8.4 以前の LZMA2 エンコーダーはデータを壊すことがあり (少し変えたデコーダーで復元できることが多い)、64 KiB 未満の辞書サイズでは不正な出力にもなりうる (GHSA-vhhh-g38j-pr8q)。x86 BCJ フィルターは、フィルター関数に渡すバッファが 4 GiB を超えると破損かデッドロックを起こす (GHSA-6237-3fq8-r2hg)。
- **悪用 / PoC**: 攻撃に使えるという報告はない。
- **なぜ重要か**: 主にバックアップや配布物の完全性の問題で、攻撃面は小さい。ただし、xz で圧縮したバックアップの復元検証をしていない環境では、静かな破損に気づけない。ライブラリを組み込む製品の SBOM の更新対象として押さえておく。
- 出典: [oss-security](https://seclists.org/oss-sec/2026/q4/1019) / [GHSA-vhhh-g38j-pr8q](https://github.com/tukaani-project/xz/security/advisories/GHSA-vhhh-g38j-pr8q)

### [2026-12-05] CTM360「FameBait」: MrBeast などの AI 画像広告から、Google Play / App Store を装った 3 万 6,000 超のページで偽カジノの PWA を入れさせる
- **何が起きたか**: 偽の Google Play ページが 3 万 5,000 超、偽の App Store ページが 1,100 超で、96.6% が同じ Google Play のテンプレートを使っていた。以前は APK を配っていたが、警告やスキャンを避けるため PWA に切り替えた。通知を許可させると、元のサイトが消えた後も「ボーナス」の通知で任意のサイトに誘導できる。PWA 自体はマルウェアではなく、出金できない無許可のカジノに誘導する。
- **悪用 / PoC**: 実際のキャンペーン。
- **なぜ重要か**: 「インストールするファイルがない」ため、モバイルのセキュリティ製品では検出しにくい。ブラウザーの通知許可の管理と、PWA のインストールを従業員向けの啓発に加える必要がある。国内でも類似の偽ストアの報告が増えている。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/ctm360-fake-google-play-and-app-store-pages-push-casino-scams/)

### [2026-12-05] GitHub、2027-01-05 から新規の GitHub App / OAuth App は「期限付きのユーザートークン」のみに。8 時間で失効
- **何が起きたか**: これまでは登録時に期限なしのユーザートークンを選べたが、2027-01-05 以降に登録する新しいアプリでは選べなくなる。アクセストークンは 8 時間で失効し、リフレッシュトークンで更新する。既存のトークンには影響しない。GitHub.com と GHE.com が対象。
- **なぜ重要か**: 漏えいした GitHub のユーザートークンが無期限に使える問題への手当てで、CI やツールの認証情報漏えいの影響範囲が縮む。逆にリフレッシュトークンの保管場所が新たな狙い目になるため、診断ではリフレッシュトークンの保存先と失効処理を確認したい。
- 出典: [GitHub Changelog](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)

### [2026-12-05] Microsoft、Azure のバグバウンティを「影響」ではなく「根本原因」でまとめる方式に改定。Entra ID は Identity プログラムへ移し、MFA 回避は高影響シナリオに
- **何が起きたか**: SecurityWeek の週次まとめによると、Microsoft は Azure のバウンティで、同じ根本原因の報告を 1 つにまとめ、報奨金を深刻度と報告の完成度で決める。高影響シナリオの割合による上乗せは廃止した。Entra ID は Identity プログラムの対象になり、対象サービスとドメインを分けて列挙し、古いドメインを外し、MFA 回避を専用の高影響シナリオに移した。
- **なぜ重要か**: 同じ欠陥の「影響の違う複数報告」で報奨金を積み上げるやり方が通らなくなる。バウンティに参加する場合は、根本原因と再現の完全性を 1 本の報告にまとめる書き方が求められる。
- 出典: [SecurityWeek](https://www.securityweek.com/in-other-news-exploited-veeam-bugs-ai-assisted-linux-hacking-plc2shell-vulnerabilities/)

### [2026-12-05] Vast.ai への外部評価: 276 件の指摘のうち 17 件の Critical が「P4」か「重複」で返され、46 日目でも修正の確認なし (oss-security への公開)
- **何が起きたか**: GPU 貸し出しの Vast.ai の OSS の配布経路とテナント分離について、10/19 に 276 件 (独立した指摘は 111 件) の評価が提出された。投稿者によると、ベンダーの CLI やツールと同じ名前の第三者パッケージが npm / PyPI にあり、その 1 つは利用者に本物の API キーを入力させる。17 件の Critical は低い優先度か重複として扱われたという (投稿者の主張で、Vast.ai の見解は未確認)。
- **なぜ重要か**: AI の計算資源のマーケットプレイスは、テナント分離とパッケージ名の乗っ取りが同時に問題になりやすい。バウンティのトリアージと研究者の対立が公開の場に出た例でもあり、利用側は公式の配布元の名前空間を自分で確かめる必要がある。
- 出典: [oss-security](https://seclists.org/oss-sec/2026/q4/1010)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-04 (JST) 以降 (NVD published が 2026-12-04T10:00Z 以降) / 修正コミット公開済み or バグクラスが言語化可能なものを優先。CISA KEV は 12/5 の追加なし (最終更新 12/4)。EPSS は公開直後のため全件未算出。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-115977 | dotCMS dotSAML 26.10.22-01 未満 / 25.07.10 LTS v24 未満 (SAML 有効時) | CWE-347 / 9.2 (v4) | Validation Type の既定値が「None」で応答・アサーションの署名を検証せず、audience / Destination / InResponseTo / 使い捨ても未検査 → 偽造した SAML 応答で任意ユーザー (管理者含む) としてログイン | [SI-88](https://dev.dotcms.com/docs/manage/access-and-security/security-and-privacy/known-security-issues?issueNumber=SI-88) (commit 不明) | 未認証 / SAML 実装全般へ展開 |
| CVE-2026-126106 | dotCMS 26.11.09-01 未満 | CWE-836 / 9.2 (v4) | `LoginFactory.passwordMatch` が、保存値が現行のハッシュ形式でない (SAML / LDAP / CAS で作られた) アカウントで「入力 = 保存値」を成功扱い → ログイン名を知るだけで、または保存値を得て管理者になりすまし | [SI-166](https://dev.dotcms.com/docs/manage/access-and-security/security-and-privacy/known-security-issues?issueNumber=SI-166) (commit 不明) | pass-the-hash 型 / 移行期のハッシュ混在 |
| CVE-2026-126099 (+ CVE-2026-64883) | dotCMS 26.11.03-01 以前 / 25.07 LTS | CWE-1336 / 9.4 (v4) | Velocity のサンドボックス (`SecureIntrospectorImpl`) が request / session からサーブレットコンテナの内部に届くのを止めず → テンプレート編集権限で埋め込みスクリプトインタプリタを作り Java / OS コマンド実行 (別件で WebDAV の COPY / MOVE にパストラバーサル) | [SI-159](https://dev.dotcms.com/docs/manage/access-and-security/security-and-privacy/known-security-issues?issueNumber=SI-159) (commit 不明) | SSTI サンドボックス脱出 |
| CVE-2026-129109 | Calico (Tigera Operator 管理、FlexVolume `nodeagent~uds`) | CWE-22, CWE-178 / 9.4 (v4) | ドライバーがボリュームのオプションキーを大文字小文字を無視して照合 → API サーバーが予約キーと認識しない別綴りで pod UID を渡せ、`../` を含む UID を root でホストパスに使用 → restricted PSS でない名前空間で pod を作れる利用者がノードの root 権限 | [PR #14506](https://github.com/projectcalico/calico/pull/14506) / [operator #5380](https://github.com/tigera/operator/pull/5380) | ノード乗っ取り / 予約キーの綴り揺れ |
| CVE-2026-62360 (GHSA-hvjc-whr9-649f) | RabbitMQ Cluster Operator 2.22.0 未満 | CWE-441 / 8.8 (v4) | 名前空間の利用者が作る `RabbitmqCluster` の上書き指定をそのまま StatefulSet に反映し、クラスター全体の権限を持つ Operator が hostPID / hostNetwork / hostPath の特権 pod を代理作成 → PSA を回避してノード侵害 | [advisory](https://github.com/rabbitmq/cluster-operator/security/advisories/GHSA-hvjc-whr9-649f) (commit 不明) | Confused deputy / Operator 全般へ展開 |
| CVE-2026-45262 (GHSA-5qmh-x653-g8qj) | FacturaScripts 2026.2 未満 | CWE-89 / 9.9 | `Where::sqlColumn()` が `(` と `)` を含む列名を識別子のエスケープから除外し、API の `filter[<key>]` のキーを生のまま `WHERE <key> =` に連結 → `(0)UNION SELECT …` で任意テーブルの列を窃取 | [advisory](https://github.com/NeoRazorX/facturascripts/security/advisories/GHSA-5qmh-x653-g8qj) (commit 不明、v2026.2) | キー側の注入 / 関数呼び出しの例外扱い |
| CVE-2026-145025 (GHSA-fqv4-9pm4-v2q2) | Grav API プラグイン 1.1.21 未満 | CWE-436 / 9.4 (v4) | `admin_base_url` / `Origin` を PHP の `parse_url()` で検査するが、リセットメールには生の文字列を埋め込み → バックスラッシュ入りの URL が検査を通りブラウザーは攻撃者ホストへ → リセットトークン窃取で super-admin を乗っ取り | [advisory](https://github.com/getgrav/grav/security/advisories/GHSA-fqv4-9pm4-v2q2) (commit 不明) | URL パーサの解釈差 / 水平展開 |
| CVE-2026-145572 | Verbb Formie (Craft CMS) 1.7.0 / 2.2.34 / 3.1.37 未満 | CWE-1336 / 8.8 (v4) | 公開フォームの送信時にクエリパラメーターをリダイレクト URL に結合し `renderObjectTemplate()` で Twig として評価 → 未認証で Craft の security key や DB の DSN を窃取 | [diff](https://github.com/verbb/formie/commit/a26f8ea6065839e5b0ac911c56774efdf2738471) | 未認証 SSTI |
| CVE-2026-77432 (GHSA-h5xx-m7vj-5vg2) | activity_notification (Rails) 2.7.0 未満 | CWE-89 / 9.3 (v4) | `notifications_api_controller` の `open_all` / `destroy_all` が未フィルターのパラメーターを `filtered_by_options` に渡し、`custom_filter` を `where()` に生の SQL 文字列として渡す → 未認証で一括更新・削除・ブール型の窃取 | [diff](https://github.com/simukappu/activity_notification/commit/ec3b658d1f0b968589148d5db994201546dc0869) | Rails の `where(String)` 型 |
| CVE-2026-145040 / 145051 | WWBN AVideo 29.9.0 未満 | CWE-89 / 9.3 (v4)、CWE-287 / 9.3 (v4) | ① 公開の動画一覧のソートキーを ORDER BY に埋め込み → 未認証のブラインド SQLi で `users.recoverPass` を抜いて任意アカウントを乗っ取り ② LoginWordPress プラグインがユーザー名の一致だけでログインを許可 | [advisory](https://github.com/WWBN/AVideo/security/advisories/GHSA-p26w-9mq2-6cf7) (commit 不明) | ORDER BY 注入 (OpenEMR と同型) |
| CVE-2026-145153 (GHSA-6wgf-c23j-fj2v) | LangChain4j 1.5.4-beta11 / 1.11.12-beta19 / 1.19.4-beta29 / 1.23.0-beta33 未満 | CWE-89, CWE-943 / 9.2 (v4) | メタデータフィルタの非文字列値 (入れ子の List / Map) を `toString()` でエスケープせずクエリに書き込み → JSON や LLM のツール出力から pgvector / MariaDB / Milvus / MongoDB / Chroma に注入 → 他テナントの文書読み取り・削除 | [diff](https://github.com/langchain4j/langchain4j/commit/055468af94754c981958bbadad45eb282d86efce) | AI 経由の入力 / RAG のテナント分離 |
| CVE-2026-145157 (GHSA-j5gg-hxv4-74gm) | orange-orm 5.6.1 未満 | CWE-915 / 8.7 (v4) | Express / Hono のアダプターがリクエストボディの `options` で、サーバー側の `baseFilter` / `readonly` / `disableBulkDeletes` を上書き可能 → `baseFilter:null` で他テナントの行を読み書き・一括削除 | [diff](https://github.com/alfateam/orange-orm/commit/09c4ac5ac8d855240bd595c5674364e3f1a6e6ad) | Mass assignment / ORM の HTTP アダプター全般 |
| CVE-2026-145359 | MCPJungle 0.1.11〜0.4.7 | CWE-306 / 9.2 (v4) | 未初期化の enterprise モードで `POST /init` が認証なし → 管理者トークン取得か開発モードへ切り替え → STDIO の MCP サーバー登録で RCE | [advisory](https://www.vulncheck.com/advisories/mcpjungle-0.1.11-through-0.4.7-missing-authentication-via-post-init-endpoint) (commit 不明) | **PoC 公開** |
| CVE-2026-144956 (GHSA-p5c5-p2gx-h6q6) | Hoverfly 1.12.17 未満 | CWE-295 / 9.1 (v4) | `core/http.go` の `GetHttpClient` が `-client-authentication-ca-cert` 未指定時に上流の TLS 検証を無効化 → 中間者で上流の通信を改ざん・窃取 | [diff](https://github.com/SpectoLabs/hoverfly/commit/fa45f658a7affb993b2d41f44f51151864de723b) | 任意設定の欠落で検証オフ / 水平展開 |
| CVE-2026-121827 | ManageEngine Applications Manager 182800 以下 | CWE-306 / 9.8 | 管理用ソケットに認証がなく、リモートからコマンド実行 (技術詳細は非公開) | [ベンダー勧告](https://www.manageengine.com/products/applications_manager/security-updates/security-updates-cve-2026-121827.html) (commit 不明) | 未認証 RCE / ManageEngine は悪用歴多数 |
| CVE-2026-118323 / 118325 | ZKTeco BioTime Pro 2.0.2 未満 | CWE-78 / 9.3 (v4)、CWE-321 / 9.3 (v4) | ① 言語管理のエンドポイントで未認証の OS コマンドインジェクション ② パスワードリセットトークンの検証にハードコードの鍵と IV → 実行ファイルから定数を読み管理者権限 | [MNDT-2026-0053](https://github.com/mandiant/Vulnerability-Disclosures/blob/master/2026/MNDT-2026-0053.md) (commit 不明) | Mandiant 報告 / 勤怠・入退室システム |

**今日の CVE 所感**
- **「検査した形」と「使う形」の不一致** が今日も目立つ。Grav (`parse_url()` で検査し、生の文字列をメールに埋め込む)、Calico (大文字小文字を畳んだ照合で予約キーをすり抜ける)、FacturaScripts (括弧を含む列名を「関数呼び出し」とみなして素通し) は、前日の Dolibarr や Snipe-IT と同じ設計ミスだ。パスワードリセットのリンク生成で `Host` / `Origin` / `X-Forwarded-Host` を使う実装は、Django・Laravel・Rails・各 CMS で横展開して確かめる価値がある。
- **認証のプロトコルを「既定で検証なし」で出荷する** 型として、dotCMS の SAML (Validation Type の既定値 None) は典型例だ。Java の SAML の実装 (OpenSAML を直接使う自作 SP、Keycloak 以外の組み込み SSO プラグイン) では、署名検証・audience・InResponseTo・リプレイ防止の 4 点を必ず診断する。dotCMS の「入力 = 保存値」のパスワード照合は、ハッシュ方式の移行期に旧形式を許す分岐の典型で、他の CMS の移行コードにも同じ分岐が残りやすい。
- **Kubernetes の Operator が confused deputy になる** 型: RabbitMQ Cluster Operator は、強い権限のサービスアカウントで利用者の CR をそのまま pod 仕様に写した。CR に `override` / `podTemplate` 相当の自由記述欄を持つ Operator (データベース系・メッセージング系) は、admission webhook で特権設定を止めているかを確認したい。
- **注入の「入口」が LLM・ORM・ソートキーに移っている**: LangChain4j (LLM のツール出力)、orange-orm (クライアントがサーバー側の制約を上書き)、activity_notification (`where(String)`)、AVideo (ORDER BY) は、パラメーター化で守れない位置か、そもそも信頼境界を誤った箇所だ。Node / Python の ORM の HTTP アダプター (Prisma の REST ラッパー、Hasura 系の自作ゲートウェイ) は orange-orm と同じ観点で見たい。
- 診断の優先は、未認証の dotCMS SAML / MCPJungle / ManageEngine Applications Manager / ZKTeco BioTime、次に Calico・RabbitMQ Operator のマルチテナント K8s。KEV への新規追加は 12/5 時点ではない。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

### [2026-12-04] LINE ヤフー、Yahoo!メールなど 9 アプリで、メールの件名や送信者などを最長 7 年にわたり広告効果測定サービスへ送信
- **何が起きたか**: 自主点検で判明した。iPhone / iPad 版の Yahoo!メールでは、ホーム画面やロック画面のウィジェットから受信メールを開くと、そのメールの件名・メッセージ ID・送信者の表示名とアドレス、受信者の Yahoo! JAPAN ID とアドレスが外部の広告効果測定サービスに送られていた (他社のメールアカウントを登録した利用者も対象)。対象はスポーツナビ、Yahoo!オークション、Yahoo!天気、Yahoo!ニュース、Yahoo!フリマ、Yahoo!マップなど 9 アプリで、期間はアプリにより異なり最長 2019 年 10 月〜2026 年 10 月。原因は設定の不備で、不正アクセスではないとしている。送信先は最長 14 日保管後に削除し、二次利用は確認されていないという。影響を受けた人数と送信先の企業名は公表していない。
- **なぜ重要か**: メールの件名と送信者は、取引先・金融機関・医療機関との関係が分かる機微な情報だ。モバイルアプリの SDK による「意図しない外部送信」は、外部送信規律 (電気通信事業法) の対象でもある。アプリ診断では、ウィジェットや拡張機能など本体以外のコンポーネントから出る通信も計測対象に入れる必要がある。
- 出典: [LINE ヤフー](https://www.lycorp.co.jp/ja/privacy-security/announcement/021037/) / [CNET Japan](https://japan.cnet.com/article/35255867/)

### [2026-12-04] オートバックスセブン、EC サイト「オートスタイル」に不正アクセス。会員最大 38,510 件と配送先 117,170 件、メール送信機能も悪用され約 3.27 万件の通知メール
- **何が起きたか**: 11/28〜30 に第三者の不正アクセスがあり、11/30 に検知した。会員情報 38,510 件と配送先情報 延べ 117,170 件が取得された可能性がある。同じ期間に、サイトのメール送信機能が悪用され、約 32,700 件の顧客にシステム通知メールが送られた。パスワードの不正変更やアカウントの乗っ取りは確認されておらず、カード情報は保持していない。12/4 から個別に通知する。
- **なぜ重要か**: 侵入した攻撃者が「正規のシステム通知メール」を送れる状態は、続くフィッシングの信頼性を大きく上げる。EC の診断では、管理画面や API からメール送信機能を呼べる権限の範囲と、送信の上限・監視を確認項目に入れたい。
- 出典: [オートバックスセブン](https://www.autobacs.co.jp/ja/news/news-202612041000.html)

### [2026-12-04] バリュー HR、健診予約システムの管理者版への不正アクセスの第 2 報。128,926 名分、保険証の記号・番号も
- **何が起きたか**: 「バリューカフェテリア」の健診予約システム管理者版で 11/21 に不正アクセスを検知した (初報 11/25)。管理者版の一部機能の脆弱性を突かれたと判明し、128,926 名分の従業員番号・保険証の記号と番号・氏名・生年月日・住所・電話・メールアドレス、所属情報、受診予定日や医療機関名などの健診予約情報が漏えいした。健診結果とパスワードの漏えいは確認されていない。AI を使った脆弱性診断などで安全性を確認してから再開するとしている。
- **なぜ重要か**: 保険証の記号・番号と生年月日の組み合わせは、なりすましに使われやすい。健保組合を通じて複数の企業の従業員が対象になるため、委託元の企業にも説明責任が及ぶ。「管理者版」の脆弱性で、管理画面の外部公開と認可の診断の重要性を示す例だ。
- 出典: [バリュー HR](https://www.valuehr.com/news/news_20261204.html)

### [2026-12-04] エムスリー、m3.com のポイント交換「Point Club」の委託先 (クレアンスメアード) への不正アクセスで 61,650 名分が漏えい
- **何が起きたか**: 交換商品の手配・配送を委託するクレアンスメアードのシステムへの不正アクセスにより、Point Club の利用者 61,650 名 (重複除外) の氏名・メールアドレス・住所・電話番号・オーダー番号と日時・会員識別コードが漏えいした。12/2 に委託先から報告を受けた。エムスリー自身のシステムへの侵入は確認されておらず、m3.com のパスワードは委託先に渡していない。
- **なぜ重要か**: 医療従事者の自宅住所とメールアドレスの組み合わせは、医療機関を狙う標的型攻撃の起点になりうる。エムスリーは 10 月にも「MR 君」への不正アクセスを公表しており、委託先を含めたデータの持ち方の見直しが続く。
- 出典: [エムスリー (PDF)](https://corporate.m3.com/assets.ctfassets.net/1pwj74siywcy/MP9AVF0r6RWUpIe8cFvL0/ef9f78459a8984429065ed4b186d072f/20261204_Public_J.pdf)

### [2026-12-04] 家事代行のベアーズ、不正アクセスで利用者約 9.7 万人分の氏名・住所・口座情報と「鍵の管理情報」が漏えい
- **何が起きたか**: NHK によると、家事代行サービスのベアーズは、不正アクセスを受け、利用者 9 万 7,000 人余りの氏名、住所、電話番号、メールアドレス、口座情報、鍵を管理する情報などが漏えいしたと発表した。
- **なぜ重要か**: 「住所 + 鍵の管理情報」は物理的な侵入につながる情報で、通常の個人情報漏えいより被害の質が重い。家事代行・ハウスクリーニング・民泊など、鍵を預かる業態の業務システムは、データの分離と暗号化を特に厳しく見る必要がある。
- 出典: [NHK](https://news.web.nhk/newsweb/na/nd-20261204de86630)

### [2026-12-04] 熊本市、ふるさと納税の受託事業者サイバーレコードの Chatwork 乗っ取りで寄附者の情報が漏えいの恐れ。フィッシングでログイン情報を盗まれる
- **何が起きたか**: 熊本県が 12/1 に公表した、ふるさと納税の受託事業者 (株式会社サイバーレコード) への不正アクセスで、同社は熊本市の業務も受託していた。社員が取引先を装う偽の投稿の URL にアクセスしてログインし、ビジネスチャット「Chatwork」の認証情報を盗まれた。チャットに記載・添付されていた寄附者等の氏名、住所、電話番号、メールアドレス、生年月日、寄附金額、返礼品などが漏えいした恐れがある。件数は精査中としている。
- **なぜ重要か**: 業務チャットにファイルや個人情報を貼る運用が、アカウント 1 つの乗っ取りでそのまま漏えいになる。委託先の評価では、チャットツールの MFA の強制とファイル共有の運用ルールを確認項目に入れたい。他の自治体にも同じ受託事業者経由の影響が広がる可能性がある。
- 出典: [熊本市](https://www.city.kumamoto.jp/kiji00374124/index.html)

### [2026-12-04] 中部電力ミライズ、「カテエネ」などのサーバーで不審な外部通信を検知し Web サービスを停止。漏えいの可能性はメールアドレス 14 件
- **何が起きたか**: 12/3 5:42 に Web サービスを構成するサーバーから外部への不審な通信を検知し、6:18 までに隔離した。翌日 7:58 に新たな不正アクセスを検知し、停止範囲を広げた。同日には北陸電力がポイントサービス「ほくリンク」の不正利用 (ポイント減少 9 件) を、大阪ガスが「マイ大阪ガス」などの停止を公表したと報じられている (大阪ガスは報道ベース)。
- **なぜ重要か**: 電力・ガスの会員サイトで同じ日に公表が重なった。中部電力ミライズは「外向きの不審な通信」で検知しており、送信 (egress) の監視が侵入の早期発見に効いた例だ。
- 出典: [中部電力ミライズ](https://miraiz.chuden.co.jp/info/press/1218795_1938.html) / [北陸電力 (PDF)](https://www.rikuden.co.jp/press/attach/26120402.pdf)

### [2026-12-04] [続報] ZOZO、開発環境の DB から取引先 3,324 社分と従業員最大 3 万 8,000 人の氏名も漏えい。うち 1,506 社は振込口座
- **前回 (12/1 号) からの変化**: 11/27 の最大 594 万人分の注文情報に加え、開発環境の DB にあった取引先の会社名・住所・電話など 3,324 社分 (1,506 社は金融機関コード・口座番号・名義を含む) と、取引先担当者最大 2 万 8,000 人・従業員最大 3 万 8,000 人の氏名が漏えいまたはその可能性があると公表した。ITmedia の取材に、開発環境では本番データを複製して使い、顧客の氏名・連絡先はマスキングしていたが、取引先と従業員の情報は対象外だったと説明した。
- **なぜ重要か**: 楽天証券 (STG 環境の本番データ) と同じく、「開発・検証環境に本番データ」の問題だ。マスキングの対象を顧客情報だけに限る運用は珍しくなく、診断では検証環境の DB の中身まで確認範囲に含めたい。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/04/2000003745/)

### [2026-12-04] [続報] NTT データのローン申込基盤「LDPf」への不正アクセスで、りそなグループ 4 行を含む 8 金融機関がローン申込を停止
- **前回 (12/3 号) からの変化**: 京都銀行の 10,638 人分の漏えいに続き、NTT データは ITmedia の取材に、同システムを使う 8 金融機関 (京都銀行・愛媛銀行・三十三銀行・北洋銀行と、りそな銀行などりそなグループの 4 行) がローン申込サービスを止めていると明かした。侵入経路と本人確認書類の画像の内訳は「セキュリティ上の理由」で回答しなかった。10 月以降の NTT データ関連の別の 2 件とは関連がないとしている。
- **なぜ重要か**: SaaS 型の基盤 1 つの侵害で、複数の銀行の窓口が同時に止まった。金融機関の委託先管理では、同じ基盤を使う他の金融機関の状況を自社で把握できる仕組みが課題になる。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/04/2000003730/)

### 国内の注意喚起・ガイドライン・政策

### [2026-12-05] 政府、企業のサイバー攻撃対応を労働基準法 33 条の「臨時の必要がある場合」に当たると明記し、残業上限規制の例外とする指針を検討 (日経報道)
- **何が起きたか**: 日本経済新聞によると、国家サイバー統括室 (NCO) が厚生労働省などと連携し、攻撃の調査・分析や脆弱性対策の業務を、災害時と同じく法定労働時間を超えて働ける例外規定の対象とする運用指針を検討している。
- **なぜ重要か**: インシデント対応の長時間労働を法的に整理する一方、例外の範囲 (平時の脆弱性対応まで含むか) によっては、セキュリティ人材の恒常的な長時間労働を固定しかねない。CSIRT や受託の IR チームでは、指針の範囲と労使協定の扱いを注視したい。
- 出典: [日本経済新聞](https://www.nikkei.com/article/DGXZQOUA028RC0S6A201C2000000/)

### [2026-12-04] フィッシング対策協議会、自らを名乗り「無料のセキュリティアプリ」と称する不正 APK を入れさせるフィッシングメールに注意喚起
- **何が起きたか**: 「巧妙なフィッシング SMS や不正サイトの被害が急増」などと説明し、協議会のサイトを模したメールのリンクや QR コードから偽サイトに誘導し、Android 向けの「フィッシング対策ガード」という不正アプリを配っていた。端末の警告が出てもインストールを続けるよう求めていた。12/4 9 時の時点で配信は確認されていないが、第一生命など他のブランドをかたって不正アプリに誘導するメールが急増しているという。
- **なぜ重要か**: 「セキュリティ対策」を口実にするのは、警察庁が 12/4 に注意喚起した「フルコントロール」型の Android マルウェア (12/5 号) と同じ流れだ。社内の啓発では「対策機関はアプリの配布をしない」ことを明確に伝える必要がある。
- 出典: [フィッシング対策協議会](https://www.antiphishing.jp/) / [Security NEXT](https://www.security-next.com/193776)

> 12/4〜6 は週末を挟み、JPCERT/CC の注意喚起、IPA の重要なセキュリティ情報、個人情報保護委員会・金融庁・総務省・経済産業省のサイバーセキュリティ関連の新しい発表は確認できなかった (JPCERT/CC の最新は 12/4 の CJDoor の解析記事で 12/5 号で掲載済み)。

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| 2026-12-04 | JVNDB-2026-046441 / CVE-2026-123342 ほか (046425 / 046426 / 046440) | Adobe Campaign | コードインジェクション、SQL インジェクション、XSS、不正な認証の 4 件 | 9.9 / 9.6 / 9.3 / 9.6 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046441.html) |
| 2026-12-04 | JVNDB-2026-046483 / CVE-2026-118285 | Microsoft Azure Machine Learning | サーバーサイドリクエストフォージェリ | 9.6 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046483.html) |
| 2026-12-04 | JVNDB-2026-046482 / CVE-2026-118286 | Microsoft Azure Site Recovery | アクセス制御の不備 | 9.1 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046482.html) |
| 2026-12-04 | JVNDB-2026-046461 / CVE-2026-120777 | Microsoft Entra ID | 不正な認証 | 8.8 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046461.html) |
| 2026-12-04 | JVNDB-2026-046478 / CVE-2026-119356 ほか (046479〜046481) | IBM Concert Software | データの信頼性の検証不足、暗号強度、ハードコードの認証情報、リソース枯渇 | 9.1 / 7.5 / 5.5 / 6.5 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046478.html) |
| 2026-12-04 | JVNDB-2026-046408 / CVE-2026-137531 ほか (046401〜046406) | ToolJet | 利用者が制御する鍵による認証回避、SSRF、セッション期限の不備、情報漏えい | 6.5 / 7.1 / 7.3 / 6.5 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046408.html) |
| 2026-12-04 | JVNDB-2026-046398 / CVE-2026-140372 ほか (046396〜046400) | ImageMagick | 境界外読み取り・境界外書き込み・NULL ポインタ参照・未初期化リソースの使用 | 8.2 / 6.1 / 7.5 / 5.3 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046398.html) |
| 2026-12-04 | JVNDB-2026-046422 / CVE-2026-104712 | Apache Struts | 非対称のリソース消費 (DoS) | 7.5 | [JVNDB](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046422.html) |

> 窓内に jvn.jp で新たに公開された国内ベンダー製品の調整案件と、JVNDB の国内ベンダーの新規登録はなかった (12/4 の JVNDB は約 360 件の大半が海外製品の一括登録で、国内の Deco BE68 と日立の各件は 12/5 号で掲載済み)。上の表は、国内でも利用の多い製品のうち重大度の高いものを選んだ。CVSS と概要は JVNDB の新着 RSS から取った。

### 国内コミュニティ・研究・イベント

### [2026-12-04] hnw の日記「macOS 標準の ssh で耐量子暗号が優先されていない件」
- **何が起きたか**: 筆者は NSA の勧告を受けて手元の Mac の SSH 接続を調べ、OpenSSH 本体は以前から sntrup761 と X25519 のハイブリッドの鍵交換を既定にしているのに、macOS 標準の ssh では耐量子暗号の鍵交換が優先されていない状況に気づいた、と報告した。鍵交換は後から解読されうるため、P-256 が実際に破られたかどうかに関わらず早めに対策する意味がある、と説明している。
- **なぜ重要か**: 今日の深掘りの「クライアント側の既定値」の具体例だ。診断用・運用用の Mac で `ssh -vv` の `kex: algorithm` を確かめ、`~/.ssh/config` の `KexAlgorithms` で明示する価値がある。
- 出典: [hnw の日記](https://hnw.hatenablog.com/entry/2026/12/04/214758)

### [2026-12-05] onk「DOM Clobbering と UGC の Markdown」(はてなエンジニア Advent Calendar 2026)
- **何が起きたか**: Markdown の見出しから h1〜h6 に `id` を付ける実装で、Claude に「ページの JavaScript のグローバル変数と名前がぶつかる恐れ」を指摘されたことから、`window.foo` で `id="foo"` の要素が取れる named property アクセスを悪用する DOM Clobbering と、利用者が書く Markdown (UGC) での対策を解説した。
- **なぜ重要か**: サニタイズ済みの Markdown でも `id` / `name` 属性が残れば DOM Clobbering は成立する。UGC を扱うサービスの診断では、XSS がなくても `window.<設定変数> || 既定値` のような書き方を探す観点として使える。
- 出典: [id:onk のはてなブログ](https://onk.hatenablog.jp/entry/2026/12/05/021603)

### [2026-12-05] piyolog「Perplexity への自律型 AI エージェントによる攻撃についてまとめてみた」
- **何が起きたか**: Perplexity の 12/2 の公表をもとに、10/24〜28 の使い捨てアカウントによる偵察、11/2 からの高頻度の SSRF の試行と API 経路の総当たり、レート制限のたびにアカウントを切り替える手口、送信元 IP・使い捨てメールのドメイン・コールバック先の共通性からの名寄せ、11/3 以降の攻撃者専用の監視ワークフローまでを時系列で整理した。
- **なぜ重要か**: 本件は 12/3〜5 号で扱ったが、日本語で時系列と観測された 6 種類の試行がまとまった資料として、社内共有や検知ルールの検討に使いやすい。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/05/032943)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 52 (RSS 38 本 + 国内セキュリティ企業の RSS 9 本 + NVD API / CISA KEV JSON / EPSS API / arXiv API / はてなブックマーク検索)
- 採用件数: AI技術=10 / AIセキュリティ=8 / セキュリティ=11 / CVE=16 (行) / 国内インシデント=9 / 国内政策=2 / JVN=8 / 国内コミュニティ=3
- 除外理由内訳: 古すぎ=約 25 / 重複=約 45 / 日付不明・裏取り不可=3
  - 古すぎ: 三菱自動車 (公表 12/1)、共立美容外科 (公表 11/24)、ScanNetSecurity の 12/4 掲載のうち元の公表が範囲外のもの (日本アムウェイ 11/27、U.S.M.H の Scan&Go ignica 11/12、SpeeCAN RAIDEN 10/14、源内 Web・baserCMS の JVN 11/25〜26)、TSUTAYA DISCAS (カルチュア・エンタテインメントの公表は 12/3)、Akamai Agent Security (12/1)、Meta Muse Charm (店頭発売 12/3)、ITmedia の AWS と OpenAI の FDE (Publickey の 12/3 記事の転載)、Let's Encrypt の暗号アルゴリズム計画 (12/3)
  - 重複: TeamCity、OpenEMR、Veeam、Chrome の P-256、Woolworths、DoorDash、Meta の詐欺広告、Acronis (CVE-2026-87887)、CODESYS、EAGERBEE、Zimbra、UltraMob、Alibaba Cloud CLI、偽 MCP サーバー、Acquia、F5 / Zenity、Cognition の資金調達、Talos の UAT-10147、Gemini 4 の 11 月まとめ、usb2shell、TZRat、DTEK、Bito、Gemini CLI、Sec-ACE 以外の SecurityWeek の週次まとめ、ミズノ、ビューカード、京都銀行、楽天証券第 3 報、ダイソー、北國銀行、B-EN-G、Deco BE68、日立 VSP、CJDoor、警察庁の「フルコントロール」型アプリ
  - 裏取り不可: 熊本市の件数「約 72,000 人」(個人ブログの記載のみで市の公表は「精査中」のため不採用)、OpenAI の「Dots」の Plus 提供・Copilot Fusion (集約サイトのみ)、TSUKUMO・じゃんぱら (公式ページが取得できず報道ベースのみのため本文は不採用)
- 取得失敗ソース:
  - Dark Reading の記事本文 (Cloudflare のボット確認、5KB のみ): 見出しのみ確認し採用せず
  - CISA の advisories の RSS (XML 不正) / MSRC ブログの RSS (XML 不正) / Google Threat Intelligence の RSS (HTML が返る): CISA KEV は JSON で代替、他は WebSearch と他媒体で代替
  - GitHub の global advisories API (このセッションのトークンはリポジトリ限定で 403): NVD API と各 GHSA ページで代替
  - じゃんぱらの公式ページ (404)、日経の記事本文 (会員限定、冒頭のみ)
  - 熊本市・エムスリー・オートバックス・バリュー HR・中部電力ミライズの件数は、個人ブログのまとめで候補を見つけたうえで、各社・各自治体の一次発表を curl で取得して確認した

</details>
