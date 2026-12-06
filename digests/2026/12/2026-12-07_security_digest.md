# KEDA Daily Digest — 2026-12-07 (JST)

> 採用範囲: 公開日 2026-12-05 〜 2026-12-07
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

採用範囲 (12/5〜12/7) は土日にあたり、JVN・JPCERT/CC・IPA・省庁の新しい公表はなく、CISA KEV も 12/4 を最後に追加がない。それでも中身は濃い。最も手を動かすべきなのは、WordPress の **ExtendThemes 製プラグイン 8 本 (Kubio ほか) を狙ったサプライチェーン攻撃** だ (Wordfence、12/6)。配布物のコードには一切手を加えず、プラグインが管理画面に出す「ベンダーからのお知らせ」の配信フィードを汚染し、管理者がダッシュボードを開いた瞬間に、見える管理者と隠し管理者を作らせた。悪用は確認済みで、WordPress のユーザー一覧からも消える隠し管理者がいるため、DB を直接見ないと気付けない。
AI の側では、**LLM・MCP のゲートウェイの認可の欠陥** が並んだ。LiteLLM プロキシ (Enterprise) の未認証のファイル読み取り (CVE-2026-145672、CVSS 10.0) で `/proc/self/environ` から全プロバイダーの鍵を取られうるほか、MCP ゲートウェイ Obot ではユーザー名を `anonymous` に変えるだけでアクセス制御を素通りできた。SiYuan ではプロンプトインジェクションから Electron の RCE まで届いた。戦略面では、DeepSeek が初の正式な安全方針で「最先端級のモデルは原則として重みを公開しない」と表明し、OpenAI は「滑らかな 4 次元ポアンカレ予想」の反証を主張した。
セキュリティの側では、米保険大手 Principal Financial Group が攻撃を受けて全システムを停止し、Mixpanel は 1 年ぶりに 2 回目の侵害を公表した (原因は Web アプリが使う OSS の脆弱性)。CVE では pnpm のパストラバーサル (CVSS 10、PoC あり)、Shibboleth SP / OpenSAML C++ の ECP 経由のアサーション偽造、Istio の約 18 件 (HTTP/2 の小文字メソッドで AuthorizationPolicy を回避ほか) がまとまって公開された。OpenSSH は開発版で `ssh-keygen` の既定の鍵を ECDSA P-384 に変えた。
国内では、109 シネマズ (東急レクリエーション) が第 2 報で **シネマポイント会員 約 170 万件 (パスワードを含む)** の漏えいの可能性を公表し、12/8〜9 も全館休館とした。日本テニス協会の登録システム (約 6,000 名)、研修 SaaS「manaable」の利用団体 (看護協会・岡山県) の公表も続いた。
**今日まず見るべき 2 件**: (1) 担当・診断対象の WordPress に Kubio / Colibri / Mesmerize などの ExtendThemes 製プラグインがあれば、DB の管理者の件数と `mu-plugins` を確認する。(2) LiteLLM・Obot など LLM / MCP のゲートウェイを運用・診断しているなら、修正版への更新と、未認証で届くパラメーターの洗い出し。

## 今日の深掘り

### WordPress の ExtendThemes 製プラグイン 8 本にサプライチェーン攻撃。コードは無改ざんのまま、「お知らせ配信フィード」を汚染して管理者を作らせる

- **概要** (事実):
  - Wordfence は 12/6、ExtendThemes のプラグインが管理画面に出す宣伝用のお知らせ (ベンダーのリモート通知 API の `message` 欄) をエスケープせずに出力しており、攻撃者がベンダー側の 2 つのフィード (kubiobuilder.com と、平文 HTTP の extendthemes.com) に悪意あるお知らせ (ID 88002 / 88003) を置いたと報告した。
  - 管理者がダッシュボードを開くと JavaScript が実行され、表から見える管理者の作成と、偽プラグイン「WP Object Cache Extension」(`wp-object-cache-ext`) の設置が並行して進む。報告者のサイトでは約 30 秒で管理者が 4 つ作られた。**悪用は確認済み**。
  - WordPress.org は 12/6 に 8 本の配布を停止した。Kubio は 2.9.5.1 で修正済み。CVE は未採番で、フィードの制御をどう奪われたかは未解明。Kubio だけで 8 万以上、旧系統の 4 本 (Colibri / Mesmerize / One Page Express / Materialis の Companion) で約 14.5 万サイトが使っている。
- **技術的な中身**:
  - sink はプラグインの `echo wpautop($params['message'])` のような無エスケープの出力。フィードの内容は transient にキャッシュされ、購読者を含むすべてのログインユーザーに表示されるが、被害が出るのは管理者が開いたとき (stored XSS → 管理者の権限で REST / admin-ajax を叩く古典的な連鎖)。
  - ペイロードは `<img src=x onerror=...>` で外部の `loader.js` を読む。副作用として `/wp-admin/x` への 404 がアクセスログに残る。
  - 永続化と隠蔽: 偽プラグイン経由で隠し管理者 (handler / support / maintenance などの名前、`@wordpress.org` / `@example.com` などのアドレス、登録日を最古のユーザーより前に偽装) を作る。`wp-content/mu-plugins/` に `class-wp-cache-xxxxxx.php` 風の XOR 暗号化 + eval のファイルを置き、mtime を `wp-config.php` に合わせる。この MU プラグインが WP のユーザークエリと Wordfence の管理者リストから隠し管理者を除くため、**管理画面や `wp user list` の結果は信用できない**。
- **背景・経緯** (範囲外の過去の事象。背景としての引用):
  - AccessPress Themes の公式サイトが侵害され、配布物にバックドアが入った件 (2022 年)。WordPress.org の開発者アカウントが乗っ取られ、Social Warfare など 5 本に管理者を作るコードが入った件 (2024 年 6 月)。Gravity Forms の公式配布物にバックドアが入った件 (2025 年 7 月)。いずれも「配布物そのもの」の改ざんだった。
  - 今回は配布物に手を加えず、**ランタイムでベンダーから取得するコンテンツ** だけを使った点が新しい。Kubio 自体にも未認証の LFI (CVE-2025-2294、CVSS 9.8) の前歴がある。
- **なぜ今これが重要か** (評価):
  - 配布物のハッシュ比較やコード署名、SCA ではまったく検知できない。「プラグインがベンダーのサーバーから取ってきた HTML を `admin_notices` で出す」実装は ExtendThemes に限らず多く、フィードを持つ別のベンダーでも同じことが起こりうる。ソースコード診断で横展開しやすいバグクラスだ。
  - 平文 HTTP のフィードが含まれており、経路上の改ざん (中間者) でも同じ結果になる。フィードの乗っ取り方が未解明である以上、再発も否定できない。
- **読者が今日できること**:
  - DB を直接見る: `SELECT u.ID,user_login,user_email,user_registered FROM wp_users u JOIN wp_usermeta m ON u.ID=m.user_id AND m.meta_key='wp_capabilities' AND m.meta_value LIKE '%administrator%';` の件数を `wp user list --role=administrator` と比べる。あわせて `ls -la wp-content/mu-plugins/`、`ls -d wp-content/plugins/wp-object-cache-ext`、`wp option list --search='_wp_*_hd'` を確認する。
  - ログ: `grep -E '/wp-admin/x |kiingxross|wp-object-cache-ext' access.log`。侵害が疑われれば、全管理者のパスワード・セッション、`wp-config.php` のソルトを変える。旧系統の 4 本は修正の有無が未確認のため無効化を検討する。
  - 横展開: `grep -rnE "echo\s+wpautop\(|wp_remote_get\(\s*['\"]http://" wp-content/plugins` で、外部から取得した HTML を無エスケープで出すプラグインを探す。
- 出典: [Wordfence](https://www.wordfence.com/blog/2026/12/extendthemes-supply-chain-compromise/) / [SecurityOnline](https://securityonline.info/extendthemes-supply-chain-compromise-kubio/)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-07] ビジネスロジック (3): 「利用者はこう動くはず」の 3 つの思い込み (信頼の持ち越し・必須項目・手順の順番) を、パラメータの削除と順番の入れ替えで確かめる
- **種類**: ビジネスロジック / 手順の飛ばし / 必須パラメータ
- **今日の範囲**: Examples of business logic vulnerabilities の 3 番目の節 Making flawed assumptions about user behavior と、その 3 小節 (Trusted users won't always remain trustworthy / Users won't always supply mandatory input / Users won't always follow the intended sequence)。
- **仕組みの肝**: Academy は、利用者の行動への誤った思い込みを、ロジックの欠陥の最もよくある根本原因の 1 つとしている。確かめる相手は「値」ではなく「ある・なし」と「順番」。
  - **信頼の持ち越し**: ログインの時点では厳しく確かめるのに、通過したあとは利用者とそのデータをずっと信頼して検査を緩める作り。業務の規則が場所によって違う強さで適用されると、そこが抜け穴になる。
  - **必須項目は必ず来るとは限らない**: 必須の検査はブラウザーがしているだけで、送信中に値もパラメータそのものも消せる。1 つのサーバー側の処理が複数の機能を受け持つ場合、パラメータの有無で通る分岐が変わるので、消すことで本来届かない分岐に入れる。
  - **手順は順番どおりとは限らない**: 例は 2 要素認証。ログイン画面のあとに別の画面でコードを入れる作りで、サーバーが 2 段階目を済ませたかを確かめていなければ、コードの画面を飛ばして先のページを直接開ける (forced browsing)。
  - **名前ごと消す**: Academy は、値を空にするだけでなく名前も消すように勧める。サーバーは「空の値」と「項目なし」を別に扱うことがあるため。対象は URL と POST のパラメータに加えて Cookie も。
- **自分の診断で試すこと**:
  - **パラメータを 1 つずつ消す**: 対象の要求を Repeater に送り、1 回に 1 つだけ、名前ごと消して送る。次に値だけ空にして送り、応答の違いを比べる。検査が省かれる、別の機能の応答が返る、既定値で処理が進む、のどれかなら当たり。
  - **Cookie も同じに扱う**: 役割や段階を表す Cookie を 1 つずつ消して送る。消したのに処理が進めば、その検査は「あるときだけ」動いている。
  - **多段の処理は最後まで進める**: 途中の段階で消した・変えた影響は、後の段階で出ることがある。1 段階目を変えたら、確認や完了の段階まで進めて結果を見る。
  - **順番を崩す**: 段階を飛ばす、同じ段階を 2 回送る、前の段階に戻る、同じ URL に別の段階のパラメータの組を送る。2 要素認証では、パスワードだけ通した状態でログイン後のページを直接開き、中身が返るかを見る。
  - **エラーを読む**: 順番を崩したときのエラーやデバッグ出力は、裏側の作りを教えてくれる。メッセージの違いを控え、次に崩す場所を決める材料にする。
- 出典: [Web Security Academy: Examples of business logic vulnerabilities](https://portswigger.net/web-security/logic-flaws/examples)

### [2026-12-07] ビジネスロジック (4): 業務ごとの規則 (割引・特典) は「条件を満たした瞬間」しか検査されていないかを、適用後に状態を変えて確かめる
- **種類**: ビジネスロジック / 割引・クーポン / 業務知識
- **今日の範囲**: Examples of business logic vulnerabilities の 4 番目の節 Domain-specific flaws。
- **仕組みの肝**: 割引のような「利用者の操作で価格や大事な値が変わる処理」は、条件を調べる時点と、結果を使う時点がずれやすい。Academy は、オンラインショップの割引をロジックの欠陥を探す定番の場所としている。
  - **Academy の例**: 1,000 ドルを超える注文は 10% 引き、という店。割引を適用したあとに注文を調べ直さない作りだと、商品を足して 1,000 ドルに届かせ、割引が付いてから商品を外しても割引が残る。
  - **見る場所**: 利用者の操作に応じて価格などの値が調整される箇所。どんな計算で、処理のどの時点で調整されるのかを先に突き止める。
  - **狙う状態**: 調整は済んでいるのに、元の条件はもう満たしていない状態を作る。条件の再検査が無ければ、その状態のまま確定まで進める。
  - **業務を知る**: 攻撃者がその業務で何を得たいかを考える (Academy の例: SNS なら大量の利用者に自分をフォローさせる)。資料を読み、詳しい人に聞く。なじみの薄い業務ほど、試されていない見込みが高い。
- **実例で見ると**: Stripe では、サポートが口座に付けた手数料割引の申し出を、ダッシュボードの「受け取る」操作で何度でも適用できた (HackerOne の解説、報告者 @ian)。報告者は自分の口座で受け取りの要求を短時間に並べて送り、30 回とも割引が付くことを示した。2 万ドル分の割引が 30 回で 60 万ドル分になる計算で、報奨金は 5,000 ドル。最初の修正で検査が入ったあとも同時送信ではまだ通り、2 回目の修正で直った。「1 回限りの特典を、受け取り済みかどうか確かめずに適用する」という、今日の範囲の「適用後に条件を調べ直さない」の典型で、同時送信の部分は次回からの競合状態につながる。
- **自分の診断で試すこと**:
  - **規則を書き出す**: ヘルプや利用規約から、割引・送料無料・ポイント・特典の条件 (金額のしきい値、回数、期限、対象) を控える。条件ごとに「いつ検査され、いつ結果が使われるか」を Proxy の履歴で追う。
  - **適用してから条件を崩す**: 条件を満たして割引を付けたあと、商品を外す、数量を減らす、対象外の商品に替える。合計を取り直して割引が残っていれば当たり (決済の確定までは進めない)。
  - **1 回限りを 2 回送る**: 特典の受け取りやクーポンの適用の要求を Repeater でもう一度送る。2 回目も成立すれば、受け取り済みの記録を見ていない。
  - **別の入口で同じ規則を試す**: カートの変更、注文の編集、API、スマホ向けの API で同じ操作をする。規則の検査が片方にしか無いことがある。
  - **攻撃者の得を考える**: その業務で得になる値 (残高、フォロー数、順位、在庫の確保) を挙げ、それを増やす操作に回数や条件の検査があるかを 1 つずつ見る。
- 出典: [Web Security Academy: Examples of business logic vulnerabilities](https://portswigger.net/web-security/logic-flaws/examples) / [HackerOne (Sandeep Singh): How a Business Logic Vulnerability Led to Unlimited Discount Redemption](https://www.hackerone.com/blog/how-business-logic-vulnerability-led-unlimited-discount-redemption)

### [2026-12-07] ビジネスロジック (5): 暗号化して返す入力 (暗号化オラクル) と、メールアドレスの解釈の食い違いによるドメイン制限の回避を確かめる
- **種類**: ビジネスロジック / 暗号化オラクル / メールアドレスの解析
- **今日の範囲**: Examples of business logic vulnerabilities の最後の 2 節 Providing an encryption oracle / Email address parser discrepancies。ビジネスロジックはここまでで完了。
- **仕組みの肝**: どちらも「サーバーの中の 2 つの部品が、同じものを別の前提で扱う」ことから起きる。
  - **暗号化オラクル**: 利用者が決められる入力を暗号化し、その暗号文を利用者に返す機能のこと。同じ方式・同じ鍵で暗号化された値を待っている別の入力があると、攻撃者はこの機能で「正しく暗号化された好きな値」を作って渡せる。
  - **復号する側もあると重い**: 暗号文を入れると平文が分かる入力 (エラー文に復号結果が出るなど) がもう 1 つあれば、待たれている値の形が読める。必須ではないが、深刻さが上がる。深刻さは、同じ方式を共有している機能が何かで決まる。
  - **メールアドレスの解釈の食い違い**: サイトはアドレスからドメインを取り出して所属を決めることがある。RFC に沿ったアドレスでも解析は複雑で、検証する部品と、実際に使う部品 (メール送信など) が違う読み方をすると食い違う。
  - **何が起きるか**: 符号化でアドレスの一部を隠すと、検証は通るのに別のアドレスとして解釈される。制限されたドメインのアドレスとして登録し、管理画面や限定の機能に入れる。Academy は詳細を PortSwigger Research の「Splitting the Email Atom」に委ねている。
- **実例で見ると**:
  - **GitHub・Zendesk・GitLab** (PortSwigger Research、Gareth Heyes、2024/8): メールの検証や「このドメインだけ登録可」の制限が、RFC 2047 の encoded-word (`=?charset?q?...?=` の形) を復号するメール側の処理と食い違った。GitHub では持っていないドメインのアドレスを検証済みにでき、Zendesk と自前運用の GitLab ではドメイン制限付きの登録を通れた。GitHub は Cloudflare Zero Trust の IdP になるので、ドメインで入場を決める設定に波及しうる、と記事は述べる。
  - **Joomla** (同じ記事): 不正な Punycode (`xn--`) のアドレスが復号後に HTML の記号になり、利用者一覧で CSS を差し込めた。そこから管理者の CSRF トークンを抜き、テンプレートの編集でコード実行まで届いた。記事の結論は「メールのドメインだけを認可の根拠にしない」「不要なら encoded-word の復号を切る」。
- **自分の診断で試すこと**:
  - **暗号文を返す場所を探す**: 自分の入力が暗号化されて Cookie やパラメータに入って戻る箇所 (通知の文言、remember-me、戻り先の URL など) を HTTP history で探す。入力を 1 文字変えて暗号文の変わり方を見る。
  - **暗号文を別の入口に入れる**: 得た暗号文を、暗号化された値を待つ別の Cookie やパラメータに入れて送る。エラーに復号結果が出る、値として受理される、のどちらかなら同じ鍵を共有している。そこで止めて報告する (他人の値は作らない)。
  - **ドメインで決まる機能を洗う**: 「社内ドメインなら自動で組織に参加」「特定ドメインだけ登録可」「ドメインで権限が付く」機能を一覧にする。SSO から受け取ったアドレスをそのまま信じる箇所も対象。
  - **解釈が割れるかを自分のドメインで確かめる**: 自分が管理する 2 つのドメインを使い、encoded-word の形や `xn--` のラベルを含むアドレスで登録を試す。確認メールが届く先と、アプリが表示・判定に使うドメインが食い違えば当たり。
  - **表示側も見る**: 登録したアドレスが管理画面や一覧にどう出るかを見る。復号後の記号がエスケープされずに出ていれば、別の欠陥 (HTML の差し込み) として報告する。
- 出典: [Web Security Academy: Examples of business logic vulnerabilities](https://portswigger.net/web-security/logic-flaws/examples) / [PortSwigger Research (Gareth Heyes): Splitting the email atom](https://portswigger.net/research/splitting-the-email-atom)

<!-- bounty:end -->

## AI 技術・トレンド

### [2026-12-07] DeepSeek、初の正式な安全方針。最先端級のモデルは原則として重みを公開しない (DeepSeek may stop releasing its most powerful AI models as open weights)
- **何が起きたか**: DeepSeek は「サイバー攻撃」「化学・生物」「有害な操作」「人間の制御からの逸脱」の 4 分野でモデルを 3 段階に分ける安全方針を公開した。1 分野でも最先端に達したモデルは、十分な安全マージンを文書で示せない限り重みを公開しない。公開候補はサーバー側の安全フィルターを外した状態で試験し、7 人以上の倫理委員会が承認する。既存モデルの公開は取り下げない。SCMP は中国の AI 開発元で初の正式な枠組みと評している。
- **なぜ重要か**: 最先端級の重みを MIT ライセンスで出してきた DeepSeek が、サイバー攻撃の能力を公開判断の基準に入れた。攻撃者がローカルで安全策を外して使える重みの供給が細る可能性があり、脅威モデルの前提に関わる。記事は Moonshot や Alibaba (Qwen4-Max は非公開) も同じ方向だとしている。
- 出典: [The Next Web](https://thenextweb.com/news/deepseek-open-weights-safety-policy-frontier-models)

### [2026-12-06] OpenAI のモデル、「滑らかな 4 次元ポアンカレ予想」の反証を主張。Clay 研究所はリーマン予想の証明に「人間が理解するまで賞金は出さない」
- **何が起きたか**: OpenAI は、自社モデルが位相幾何学の未解決問題「滑らかな 4 次元ポアンカレ予想」を反証したと主張し、原稿 6 本を公開した。Nature によると 2 つの論証のうち 1 つは Lean で検証済みとみられるが、独立した査読は終わっていない。同日、Clay 数学研究所は Anthropic の Levent Alpöge 氏による Lean で形式検証済みのリーマン予想の証明を「歴史的な瞬間」と評価しつつ、100 万ドルの賞金は数学者が理解し受け入れるまで払わないとした。
- **なぜ重要か**: 「AI の長い証明を形式検証で担保する」流れが定着しつつある。12/5 の OpenAI と Anthropic の暗号に関する声明 (掲載済み) と同じく、最先端モデルが数学の未解決問題を扱える水準にあることの目安で、プロトコルやコードの形式検証にも直結する。
- 出典: [The Decoder (Poincaré)](https://the-decoder.com/an-openai-model-could-close-a-chapter-in-mathematics-spanning-more-than-a-century-if-its-claimed-proof-holds-up/) / [The Decoder (Clay)](https://the-decoder.com/clay-mathematics-institute-calls-the-riemann-proof-a-moment-of-enormous-historic-significance-but-wont-pay-until-humans-understand-it/)

### [2026-12-07] Apple、アプリに AI エージェントを同梱させる「エージェント版 App Store」を検討か (Apple could build an App Store for AI agents)
- **何が起きたか**: Bloomberg の Mark Gurman 氏によると、Apple は Siri のエージェント化の一環で、サードパーティーのアプリに独自の AI エージェントを同梱させ、Siri がそこへつなぐ方式を検討している。Gurman 氏自身は「旧来型のソフトウェアの発想」と批判している。
- **なぜ重要か**: 実現すれば、iOS 上でアプリ間を中継するエージェントのエコシステムができ、サードパーティーのエージェントを経由したプロンプトインジェクションや権限の委譲がモバイル診断の新しい攻撃面になる。現時点では報道ベースの観測。
- 出典: [The Verge](https://www.theverge.com/ai-artificial-intelligence/1051081/apple-ai-agent-app-store)

### [2026-12-05] Amazon、自然言語で予測を調整できる時系列の基盤モデル「Chronos-3」を公開
- **何が起きたか**: Amazon は、祝日・政策変更・運用メモなどのテキストをテキストエンコーダー経由で予測に取り込める Chronos-3 を公開した。Tiny〜Large の 5 サイズ (二次報道では 2,500 万〜15 億パラメーター) で、重みは Hugging Face にある。Amazon は Large が fev-bench・GIFT-Eval・TIME で 1 位、テキストの文脈で誤差が平均約 30% 減ったと主張している。
- **なぜ重要か**: 予測モデルが自由記述のテキストを入力に取るようになった。外部から書き換えられるチケットやメモを文脈として流し込む運用では、間接プロンプトインジェクションと同種の操作で需要予測や異常検知の結果をゆがめられる可能性がある。
- 出典: [Amazon Science](https://amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language)

### [2026-12-05] 埋め込みモデルの一貫性を測る「AI Reproducibility Index」: Cohere Embed V4.0 は 16.9%、自前運用でも BF16 ではほぼ 0%
- **何が起きたか**: SEMQ Group は、同じ入力に同じ出力を返すかを測る ARI の初回結果を公開した。埋め込みモデル 14 種のうちクラウド提供で 100% だったのは Gemini Embedding 001 だけで、OpenAI Text Embedding 3 Large は 84.5%、Mistral Embed は 69.9%、Voyage 4 Large は 50%、Cohere Embed V4.0 は 16.9%。自前運用の 9 種は FP32 では 100% だったが、BF16 では一致率がほぼ 0% に落ちた。
- **なぜ重要か**: RAG の検索結果や類似度のしきい値に頼るフィルター・検知は、提供元の変更や精度設定で黙って挙動が変わる。防御の再現性評価や、ポイズニング検知の誤検知を調べるときの前提として押さえておきたい。
- 出典: [The Register](https://www.theregister.com/ai-and-ml/2026/12/04/researchers-try-and-pin-down-exactly-how-fickle-ai-is-with-its-changing-answers/5314777)

### [2026-12-06] Simon Willison 氏、SQLite を分析する「Datasette Agent」を紹介。datasette-llm 0.2a0 も公開
- **何が起きたか**: Datasette の AI アシスタント「Datasette Agent」の紹介動画が公開された。SQLite のデータベースを探索・分析し、Datasette Charts と連携してグラフに注釈を付けられる。agent.datasette.io のプレビュー環境に GitHub でログインして試せる。同日に LLM 連携プラグイン datasette-llm 0.2a0 も出た。
- **なぜ重要か**: DB に SQL を組み立てて実行するエージェントは、データに仕込んだ指示による間接プロンプトインジェクションと、読み取り範囲の制御が典型的な検証点になる。プロンプトインジェクションの論者として知られる作者の実装上の対策は、診断の観点の参考になる。
- 出典: [Simon Willison's Weblog](https://simonwillison.net/2026/Dec/5/datasette-agent/)

### [2026-12-06] eBay、子ども向けの「AI チャットボット搭載玩具」の出品を全世界で禁止
- **何が起きたか**: eBay はポリシーを改定し、子ども向けに設計・宣伝された、対話型の AI チャットボットにつながる玩具の販売を全世界で禁止し、出品者への取り下げ通知を始めた。会話をしない AI 機能の玩具は引き続き販売できる。Amazon の事前承認制 (掲載済み) に続く措置。
- **なぜ重要か**: AI 玩具は安全策の回避 (危険・性的な応答) とプライバシーの問題で流通から締め出され始めた。IoT と LLM を組み合わせた製品の評価では、ジェイルブレイク耐性とデータの送信先が規制対応の論点になる。
- 出典: [GIGAZINE](https://gigazine.net/news/20261206-ebay-removes-ai-chatbot-toys/)

### [2026-12-05] Sabi の「Brain-LLM」、頭皮の EEG 10 秒から思い浮かべた概念を 40 分類で当てる (1 回 36%、12 回合算 76%)
- **何が起きたか**: スタートアップの Sabi は、6 万時間の EEG で学習した基盤モデルに基づく Brain-LLM を発表した。インプラントを使わず、頭皮の電極の 10 秒間の記録を 4 kbps に圧縮して入力する。40 カテゴリーの概念を 1 回で約 36%、12 回合算で約 76% の精度で当てると同社は主張する (査読なし)。
- **なぜ重要か**: 脳波という生体データを LLM で解釈する製品は、プライバシー侵害の度合いが極めて大きい。思考でエージェントを操作する機器の構想もあり、入力の改ざんやデータの扱いが将来の評価対象になる。
- 出典: [The Register](https://www.theregister.com/ai-and-ml/2026/12/04/latest-brain-reading-llm-can-see-into-your-minds-eye-with-startling-accuracy/5314721)

### [2026-12-05] 英国下院、AI 向け大規模データセンターの国家計画方針について意見募集。100 MW 超を国の許認可に
- **何が起きたか**: 下院の委員会 (委員長: Toby Perkins 議員) は、イングランドで 100 MW 超のデータセンターの許認可を自治体から担当大臣に移す草案について証拠の提出を募り始めた。論点はしきい値、電力網と電気料金、水、廃熱、グリーンベルトで、締め切りは委員会が 12/21、政府の協議が 2027/1/8。
- **なぜ重要か**: AI インフラが国家の重要インフラとして扱われ始めている。重要インフラになれば、データセンターの OT や電力連携の部分が攻撃と規制の両面で注目される。
- 出典: [The Register](https://www.theregister.com/on-prem/2026/12/05/mps-probe-the-price-of-britains-ai-infrastructure-ambitions/5314647)

### [2026-12-06] 国内: Vercel「AI SDK 7.1」が実行中のエージェントへの介入と大規模ツールセットに対応。Next.js 16.5 は Go のルートを実験サポート
- **何が起きたか**: CodeZine によると、Vercel は 12/3 (現地) に AI SDK 7.1 を公開し、実行中のターンへの介入、大規模なツールセット、ストリーム途中のエラーからの復旧、プロセスをまたぐワークフローの単一トレース化を加えた。AI SDK 5 のサポートは 2026 年末、6 は 2027/6/1 に終わる。Publickey によると Next.js 16.5 では `route.go` で App Router のルートを書ける実験機能と、CI でのエージェントによる定期アップグレードが入った。
- **なぜ重要か**: 広く使われる SDK にエージェントへの介入とツールの大量登録が標準で入り、ツールの権限設計と介入 API の認可が検証対象に加わる。AI SDK 5 のアプリはサポート終了が近い。
- 出典: [CodeZine](https://codezine.jp/article/detail/30588) / [Publickey](https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html)

### [2026-12-06] 14 歳の開発者、RTX 3060 Ti 1 枚で一から学習した 3 億 2,600 万パラメーターの「Lyra-326M」を公開
- **何が起きたか**: セルビアの 14 歳の Luka 氏が、デコーダーのみの Transformer「Lyra-326M」(コンテキスト 1,024 トークン) を FineWeb-Edu などの 64 億トークンで一から学習し、base と Instruct を CC BY-NC 4.0 で公開した。事前学習から SFT、推論までのパイプラインも GitHub にある。
- **なぜ重要か**: 消費者向け GPU 1 枚で一から学習できる時代になり、出所の不明な小型モデルが大量に出回る。Hugging Face から取り込むときの重みの形式・付属コード・チャットテンプレートの確認は引き続き必要。
- 出典: [GIGAZINE](https://gigazine.net/news/20261206-lyra-326m/)

## AI セキュリティ

### [2026-12-06] LiteLLM プロキシ (Enterprise) に未認証のファイル読み取り (CVE-2026-145672、CVSS 10.0)。`/proc/self/environ` からマスターキーを取られる
- **何が起きたか**: LiteLLM の Enterprise ライセンスのプロキシでは、LLM ルートへのリクエストに含まれる `gcs_path_service_account` などのコールバックのパラメーターでローカルのファイルパスを指定でき、プロキシがそのファイルを読んで攻撃者の URL に送っていた。未認証で `LITELLM_MASTER_KEY` と各プロバイダーの API キーを抜ける。修正版は 1.103.10 / 1.104.8 / 1.105.6 / 1.106.5 (GHSA の公開は 10/27、CVE の採番が 12/6)。別件の CVE-2026-145673 (8.6) は、認証済みユーザーが `/utils/transform_request` に Vertex AI の `external_account` 認証情報を渡してファイルを読める欠陥。
- **なぜ重要か**: LiteLLM は LLM の API キーを集約するゲートウェイとして広く使われ、1 回のリクエストで全プロバイダーの鍵を失う。OSS 版 (ライセンスなし) は対象外だが、診断対象にあれば最優先で版数を確認したい。悪用の報告は現時点でない。
- 出典: [NVD CVE-2026-145672](https://nvd.nist.gov/vuln/detail/CVE-2026-145672) / [GHSA-w4c7-34wj-hqm8](https://github.com/BerriAI/litellm/security/advisories/GHSA-w4c7-34wj-hqm8) / [GHSA-g5ff-637f-6q2m](https://github.com/BerriAI/litellm/security/advisories/GHSA-g5ff-637f-6q2m)

### [2026-12-06] MCP ゲートウェイ「Obot」に 4 件 (最大 9.3): ユーザー名を「anonymous」にすると MCP サーバーのアクセス制御を素通り、OAuth 連携の乗っ取りも
- **何が起きたか**: Obot 0.28.2 未満で 4 件が公開された。CVE-2026-145654 (9.3) はユーザー名を `anonymous` に変えるだけで所有権・アクセス規則・API キーのスコープを無視して任意の MCP サーバーのツールを呼べる。CVE-2026-145653 (9.3) はリモート MCP サーバーへの OAuth の開始者と完了者を照合せず、攻撃者が始めた認可リンクを被害者に踏ませると被害者の権限で上流のツールを呼べる。CVE-2026-145652 は URL テンプレートへの注入で接続先を差し替え、管理者が設定した静的ヘッダー (共有 API キー) を盗める。CVE-2026-145651 は同一サイトからの CSRF。
- **なぜ重要か**: 認可を一元化するはずの MCP ゲートウェイが、特別扱いの名前の比較や OAuth の state とユーザーの結び付けといった古典的な欠陥で崩れている。MCP ゲートウェイの診断の確認項目としてそのまま使える。
- 出典: [GHSA-cp2w-pc8v-r54p](https://github.com/obot-platform/obot/security/advisories/GHSA-cp2w-pc8v-r54p) / [GHSA-gjv5-3gxw-g748](https://github.com/obot-platform/obot/security/advisories/GHSA-gjv5-3gxw-g748) / [NVD CVE-2026-145654](https://nvd.nist.gov/vuln/detail/CVE-2026-145654)

### [2026-12-06] SiYuan の AI 機能: 文書に仕込んだプロンプトインジェクション → セッション名の XSS → デスクトップ版で OS コード実行 (CVE-2026-145602)。MCP の OAuth には mix-up (CVE-2026-145600)
- **何が起きたか**: SiYuan 3.8.10〜3.8.11 の AgentSessionPanel は、モデルが生成したセッションのタイトルを二重引用符をエスケープせずに `aria-label` に入れていた。文書に仕込んだ指示でイベントハンドラー入りのタイトルを返させると、マウスオーバーでスクリプトが動き、デスクトップ版では Node.js 経由で OS のコードまで実行される (7.7)。CVE-2026-145600 (8.8) は MCP の OAuth コールバックが `iss` のない認可応答を受け入れ、悪意のある MCP 運営者が正規の発行元の認可コードと PKCE verifier を自分のトークンエンドポイントへ送らせられた。いずれも 3.8.12 で修正。
- **なぜ重要か**: 「LLM の出力を HTML 属性に入れる」落とし穴が Electron では RCE になる好例で、LLM 出力を信頼境界の外と見る診断の根拠になる。MCP クライアントの OAuth mix-up (RFC 9207 の `iss` 検証漏れ) の実例でもある。
- 出典: [GHSA-w76m-fh7h-34m6](https://github.com/siyuan-note/siyuan/security/advisories/GHSA-w76m-fh7h-34m6) / [GHSA-gh54-3mj7-84w5](https://github.com/siyuan-note/siyuan/security/advisories/GHSA-gh54-3mj7-84w5)

### [2026-12-05] vLLM の `/v1/systemone` が chat_template の検証を素通り。運用者が固定したシステムブロックを外から置き換えられる (CVE-2026-145037)
- **何が起きたか**: vLLM 0.32.0rc0〜0.34.0 未満では、`/v1/systemone` の `chat_template_kwargs` を通じてリモートの呼び出し元が任意の chat template を渡せ、`validate_chat_template()` を通らなかった。既定の設定のまま、固定したシステムブロックの置き換えや、特殊トークン・ターン境界の注入ができる (7.1)。0.34.0 で修正。
- **なぜ重要か**: 推論サーバーの層でシステムプロンプトやガードレールを丸ごと上書きできるため、アプリ側の対策が意味を失う。vLLM の OpenAI 互換 API を直接公開している環境は露出確認が必要。
- 出典: [GHSA-xgh8-qwjh-q853](https://github.com/vllm-project/vllm/security/advisories/GHSA-xgh8-qwjh-q853) / [NVD CVE-2026-145037](https://nvd.nist.gov/vuln/detail/CVE-2026-145037)

### [2026-12-07] Tencent の RAG 基盤「WeKnora」、エージェントの `database_query` ツールで `TABLESAMPLE` を使うとテナント分離を回避 (CVE-2026-145812)
- **何が起きたか**: WeKnora 0.9.1 以前では、`database_query` ツールがテーブルを `TABLESAMPLE` 句で包むとテナント条件の自動注入を飛ばしてしまう。テナント管理者が自前のチャットモデルとカスタムエージェントを設定すると、他テナントの文書チャンクを読める (7.1)。修正コミットが公開されている。
- **なぜ重要か**: 「LLM に SQL を書かせ、テナント条件を後から自動注入する」型の RAG は、SQL 構文の網羅漏れで分離が破れる。マルチテナント RAG の診断では `TABLESAMPLE`・CTE・サブクエリ・`UNION` などの変種を試す価値がある。
- 出典: [NVD CVE-2026-145812](https://nvd.nist.gov/vuln/detail/CVE-2026-145812) / [修正コミット](https://github.com/Tencent/WeKnora/commit/98e920f8be1011df4c95ce4b6f8d2520aa9fbd69)

### [2026-12-05] MCP・エージェントの OSS に CVE 4 件: symlink によるサンドボックス脱出、プロトタイプ汚染、OAuth リダイレクトでの流出、注入による DoS
- **何が起きたか**: open-multi-agent 1.5.0〜1.27.0 未満 (CVE-2026-145356) は、リポジトリに `.agent-workspace` をルートへの symlink としてコミットしておくと、プロンプトインジェクションで `file_read` に `.env` や SSH 鍵を読ませられる。n8n-mcp 2.98.1 未満 (CVE-2026-144960) は `__proto__` をノード名などに使うとプロトタイプ汚染でき、マルチテナントの HTTP モードで他テナントに影響する。Metorial (CVE-2026-145357) は OAuth クライアントがトークン更新時と 307/308 リダイレクト時に許可リストを適用せず、リフレッシュトークンやクライアントシークレットが流出する。markdownify-mcp 2.0.0 未満 (CVE-2026-145358) は巨大・低速な URL を取得させてメモリを枯渇させられる。
- **なぜ重要か**: いずれも同じ研究者の PoC リポジトリが参照に付いている。パス正規化、OAuth リダイレクト、プロトタイプ汚染という Web の古典的な欠陥がエージェントの文脈で再発しており、診断のチェックリストをそのまま流用できる。
- 出典: [NVD CVE-2026-145356](https://nvd.nist.gov/vuln/detail/CVE-2026-145356) / [NVD CVE-2026-144960](https://nvd.nist.gov/vuln/detail/CVE-2026-144960) / [NVD CVE-2026-145357](https://nvd.nist.gov/vuln/detail/CVE-2026-145357) / [NVD CVE-2026-145358](https://nvd.nist.gov/vuln/detail/CVE-2026-145358)

### [2026-12-06] [続報] 攻撃側の AI エージェント「ARTEX」に CVE 2 件: 悪意のある MCP SSE サーバーが API キーを抜く SSRF ほか
- **前回 (12/1 号) からの変化**: 「攻撃側の ARTEX は狙った先のシステムに乗っ取られうる」という指摘に、具体的な CVE が付いた。CVE-2026-145660 (6.9) は旧来の MCP SSE クライアントがサーバーから通知された任意の絶対 URL を JSON-RPC のエンドポイントとして受け入れ、設定済みの Authorization ヘッダーと API キーを攻撃者指定の先へ送ってしまう。CVE-2026-145658 (7.1) は資産 DSL の OR 式にかっこが付かず、タスクごとの範囲の AND 条件が効かない。どちらも 0.7.0 で修正。
- **なぜ重要か**: 攻撃ツールが MCP 経由で逆に乗っ取られうる具体例で、囮の MCP サーバーで攻撃側の認証情報を回収するといった防御側の逆用の余地を示す。MCP SSE の endpoint イベントの検証漏れは他の MCP クライアントにも横展開できる。
- 出典: [GHSA-wmcc-wqq5-h7m8](https://github.com/BaaRai/ARTEX/security/advisories/GHSA-wmcc-wqq5-h7m8) / [GHSA-fjhc-prxm-c237](https://github.com/BaaRai/ARTEX/security/advisories/GHSA-fjhc-prxm-c237)

### [2026-12-06] 中国の AI 開発者、Claude と GPT の対策強化を受けて Gemini 4 の「蒸留」に矛先 (The Information 報道)
- **何が起きたか**: The Information によると、中国の AI 開発者は Gemini 4 Carbon / Neon の出力を使ってモデルを模倣しようとしており、Google DeepMind は企業アカウントを含めて遮断している。The Decoder によると、Anthropic は Claude からの内部の推論トークンの抽出を 90〜99% 減らし数万アカウントを停止した。OpenAI の社内試験では、保護された推論の抽出成功率が GPT-6 Astra の 54% から GPT-6.2 Astra で 0.2% に下がったという。
- **なぜ重要か**: モデル抽出・蒸留への対策の効果を各社が数字で示し始めた。API 悪用の検知 (アクセスパターン、アカウントの連携) がモデルの供給網防御の主戦場になっており、推論トークンを漏らすプロンプトは診断で試す価値のある項目だ。
- 出典: [The Decoder](https://the-decoder.com/chinese-ai-developers-target-googles-gemini-4-for-distillation-after-anthropic-and-openai-lock-down-their-models/)

### [2026-12-05] Bill Gates 氏「AI のコードが安全をもたらす前に、銀行や病院への AI サイバー攻撃の波が来る」。最大のリスクは重み公開モデル
- **何が起きたか**: Gates 氏は The Economist のインタビューで、AI が書くコードが 5〜6 年で人間の安全でないコードを置き換えると予想する一方、それまでは AI エージェントによる攻撃の成功が毎週ニュースになると述べた。安全策を外せる重み公開モデルを最大のリスクとし、悪用を監視できる基盤での実行を条件にすべきだと主張、米中共通の監督基準を求めた。
- **なぜ重要か**: 自律型攻撃が相次ぐ中で重み公開モデルへの規制論が強まる兆しで、上記の DeepSeek の方針転換とも呼応する。発言は予測で、具体的なデータは示されていない。
- 出典: [The Decoder](https://the-decoder.com/bill-gates-warns-an-unprecedented-wave-of-ai-cyberattacks-will-hit-banks-and-hospitals-before-ai-code-secures-them/)

## セキュリティニュース

> CISA KEV は 12/5・12/6 の追加なし (最終更新 2026-12-04T18:49Z、1,814 件)。

### [2026-12-07] 米保険大手 Principal Financial Group、サイバー攻撃で全システムを停止
- **何が起きたか**: Principal は BleepingComputer に、12/2 深夜に環境内で不審な活動を検知し、予防のため全システムをオフラインにしたと説明した。Web サイト、顧客ポータル、モバイルアプリ、コールセンターが数日使えなかった。同社は「顧客データや口座への影響は見つかっていない」とし、攻撃の種類や侵入経路は明かしていない。
- **なぜ重要か**: 顧客は約 8,300 万人 (BleepingComputer)。犯行声明は未確認で、全停止に至った理由 (ランサムウェアの横展開の阻止か) が今後の焦点。悪用された脆弱性は不明。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/principal-financial-group-cyberattack-forces-systems-offline/)

### [2026-12-06] Mixpanel が 1 年ぶりに 2 回目の侵害を公表。原因は Web アプリが使う OSS の脆弱性
- **何が起きたか**: 分析基盤の Mixpanel は、今週始まったインシデントで一部の顧客が影響を受けたと公表した。原因は Web アプリが使うサードパーティの OSS の脆弱性だという。全ユーザーのサインアウト、内部の認証情報のローテーション、OAuth 連携アプリのアクセス取り消しを行い、export / query API の「プロジェクト API シークレット」での認証を廃止してサービスアカウントに一本化した。どの OSS のどの脆弱性か、影響範囲は明かしていない。
- **なぜ重要か**: 2025 年 11 月のスミッシング起点の侵害 (OpenAI などが影響) に続く 2 回目。Mixpanel を組み込む SaaS は、プロジェクト API シークレットに依存する連携の停止と、Mixpanel を装うフィッシングに注意が必要。悪用された CVE は不明。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/mixpanel-discloses-new-security-breach-impacting-customers/)

### [2026-12-07] 豪不妊治療大手 Monash IVF が侵害され、治療情報を含む患者データが持ち出される
- **何が起きたか**: Monash IVF によると、12/1〜2 に侵入を確認した。攻撃者は Web サイトの脆弱性とソーシャルエンジニアリングを組み合わせて侵入し、一部の患者の健康情報と治療情報をコピーした。人数は未確定で、OAIC と ACSC に報告済み。診療は通常どおり。
- **なぜ重要か**: 要配慮性の極めて高いデータで、豪州では Woolworths (掲載済み) に続く大型の侵害。悪用された Web の脆弱性は特定されておらず、犯行声明も未確認。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/monash-ivf-data-breach-exposes-fertility-patient-data/)

### [2026-12-06] ギリシャ政府のデジタル基盤が攻撃を受け、税務ポータルを一時停止
- **何が起きたか**: ギリシャのデジタル政策の事務局が 12/5 に政府の中核システムへの攻撃を公表し、同日午後、税務ポータルを「アップグレード」のため約 3 時間止めた (BBC 報道を Security Affairs が引用)。侵入は検知の数日前とされ、現時点で個人情報流出の証拠はないとしている。帰属は未確定。
- **なぜ重要か**: 侵入から検知まで数日の空白がある。税務ポータルは多くの政府サービスとつながっており、横展開の起点になりうる。
- 出典: [Security Affairs](https://securityaffairs.com/204752/intelligence/greece-takes-tax-portal-offline-after-cyberattack-on-government-systems.html)

### [2026-12-06] 恐喝グループ Inception、KFC / Taco Bell / AstraZeneca / AbbVie をリークサイトに掲載。Roche は調査中
- **何が起きたか**: Ransomnews によると、Inception は 12/4 に 4 社をリークサイトに載せた。KFC と Taco Bell は、Ransomnews が 12/3 に「命名パターンに沿ったフィッシング用ドメイン (kfc-legal.com など) があり、まだ掲載されていない企業」として挙げた 24 社に含まれていた。今週の 9 件 (Delta、Hilton、Roche など) は期限後もデータが公開されていない。Roche は BankInfoSecurity に調査中と答えた。
- **なぜ重要か**: 「おとりドメインの登録から中央値 7 日で掲載」のパターンが繰り返されており、ドメイン監視が事前検知に使える可能性がある。各社とも侵害は未確認で、主張の真偽は不明。
- 出典: [Ransomnews](https://ransomnews.com/inception-kfc-taco-bell-astrazeneca-abbvie-2026/)

### [2026-12-05] 12/1 に流出した BreachForums の DB、盗まれたのは 11 月ではなく 8/11 の運営交代の日 (Ransomnews の分析)
- **何が起きたか**: 競合フォーラム Breached の運営者「diencracked」(KELA によれば TeamPCP の一味) は 11/29 に bf.st へ侵入したと主張し DB を公開した。Ransomnews の分析では、管理操作・セッション・エラーログなどの記録はすべて 8/11 で止まっており、旧管理者がサイトを引き渡した日のコピーとみられる。中身は MyBB 1.8.40 で、ユーザー 342,808 件、投稿 130 万件。
- **なぜ重要か**: 犯罪フォーラムのリーク DB は利用者の特定に使われるが、データの時点を誤ると誤った帰属につながる。TeamPCP の主張の信頼性を測る材料でもある。
- 出典: [Security Affairs](https://securityaffairs.com/204734/security/breachforums-leak-was-copied-on-handover-day-in-august-not-stolen-in-november.html)

### [2026-12-06] Daixin、米ホスピス大手 Empath Health の患者記録とされる約 19 万 1,000 件を公開
- **何が起きたか**: DataBreaches.net が Daixin の公開データを確認したところ、患者記録とみられるものが約 19 万 1,000 件 (重複のない SSN は約 17 万 3,000 件) あった。Empath Health は 11/9 の攻撃について沈黙を続けている。
- **なぜ重要か**: Daixin は医療機関を狙い続けている (CISA などの共同勧告あり)。被害組織が公表しないまま、データだけが先に出回っている。
- 出典: [DataBreaches.net](https://databreaches.net/2026/12/05/empath-health-remains-silent-after-daixin-leaks-191000-purported-patient-records/) (本文は Cloudflare で遮断、RSS の抜粋で確認)

### [2026-12-06] 独バイエルンの診療所ネットワークにランサムウェア攻撃。最大 22 万 5,000 人の患者データ
- **何が起きたか**: バイエルン州のサイバー犯罪担当検察が 12/4 に、診療所ネットワーク「Sonnen-Gesundheitszentrum」へのランサムウェア攻撃と恐喝の試みを発表した (dpa 報道を DataBreaches.net が引用)。攻撃者は特定されておらず、データ公開の有無も不明。
- **なぜ重要か**: 欧州の医療機関へのランサムウェアの 1 件。犯行声明は未確認。
- 出典: [DataBreaches.net](https://databreaches.net/2026/12/06/medical-practice-network-hit-by-ransomware-data-of-up-to-225000-patients-affected/)

### [2026-12-06] 香港で侵害 2 件: 公認会計士協会 (HKICPA) の約 11 万人分が 300 ドルで売りに出され、香港浸信会医院も Web サイトへの不正アクセス
- **何が起きたか**: HKICPA は現会員と元会員の約 11 万人分 (氏名、身分証番号、連絡先) の侵害を認めた。データは管理者の認証情報とみられるものと一緒に 300 ドルで売られているという。別件で、香港の衛生署は 12/6、香港浸信会医院が 12/4 に報告した Web サイト上の個人データへの不正アクセスを調査中と発表した。
- **なぜ重要か**: 管理者の認証情報が売られていれば再侵入のリスクがある。いずれも侵入経路は未公表。
- 出典: [DataBreaches.net (HKICPA)](https://databreaches.net/2026/12/05/hong-kong-accounting-body-data-breach-exposes-110000-peoples-records/) / [DataBreaches.net (浸信会医院)](https://databreaches.net/2026/12/06/hk-hong-kong-baptist-hospital-data-breaches-under-investigation/)

### [2026-12-06] 伊フィンテック Mooney、恐喝グループ「h4x0r LAaB」の攻撃を認める。身代金は払わず
- **何が起きたか**: h4x0r LAaB は 12/4、約 66GB を盗んだと主張し、10 万人以上分の納税者番号、IBAN、マネーロンダリング対策の書類を含むとするサンプルを公開した。Mooney は攻撃を認め、身代金は払っていないと表明した。
- **なぜ重要か**: 新しい恐喝グループが金融データを狙っている。侵入経路は不明。
- 出典: [DataBreaches.net](https://databreaches.net/2026/12/06/it-mooney-confirms-hacker-attack-says-no-ransom-was-paid/)

### [2026-12-06] 韓国の検察庁、職員向け福利厚生サイトから現職・元職員 1 万 3,927 人分が流出
- **何が起きたか**: 検事を含む現職・元職員の個人情報が、職員専用の福利厚生サイトへの外部からの不正アクセスで漏れたと、検察庁が 12/6 に発表した (韓国報道を DataBreaches.net が引用)。
- **なぜ重要か**: 捜査機関の職員名簿は標的型攻撃や脅迫に悪用されやすい。福利厚生のような周辺の委託サイトが入口になる典型例で、診断範囲の設定で漏れやすい資産だ。
- 出典: [DataBreaches.net](https://databreaches.net/2026/12/06/kr-personal-data-of-nearly-14000-prosecution-employees-leaked-through-welfare-website-breach/)

### [2026-12-05〜06] OpenSSH、開発版で `ssh-keygen` の既定の鍵を Ed25519 から ECDSA P-384 に変更。ML-DSA-87 + P-384 の複合署名も追加
- **何が起きたか**: openssh-portable の master に 12/5、「既定で生成する鍵を ECDSA NISTP384 に変更」「署名アルゴリズムの優先順位の変更」「ML-DSA-87 / ECDSA P-384 の複合署名への対応」のコミットが入り、12/6 には ES384 の FIDO / WebAuthn 鍵への対応も入った。安定版には未収録で、既存の Ed25519 鍵はそのまま使える。
- **なぜ重要か**: NSA の勧告や OpenAI / Anthropic の暗号に関する声明 (掲載済み) を受けた動きとみられる (評価)。オプションなしの `ssh-keygen` や `id_ed25519` を前提にした手順・スクリプトは次のリリースで影響を受けうる。SSH の設定診断で「Ed25519 だけに依存していないか」を見る根拠が増えた。
- 出典: [openssh-portable のコミット履歴](https://github.com/openssh/openssh-portable/commits/master) / [SecurityOnline](https://securityonline.info/openssh-default-key-ecdsa-p384/)

### [2026-12-05] Huntress: インターネットに公開された GeoVision のカメラ管理ソフトから XMRig。カーネルドライバーと IFEO で Defender を妨害
- **何が起きたか**: Huntress は 10 顧客 (13 組織) で、主に 11/8〜10 に、GeoVision のサービス `GeoStartupAgentService.exe` が SYSTEM 権限で `cmd.exe` → PowerShell を起動するのを観測した。攻撃は WMI 経由で脆弱なドライバー (`kvckiller.sys`、実体は `wsftprm.sys`) を取得し、IFEO のデバッガー設定で `MsMpEng.exe` などの起動を乗っ取ってから XMRig を入れていた。
- **なぜ重要か**: **悪用を観測済み**。初期侵入に使われた脆弱性は特定されていない (GeoVision は RCE の修正版を出している)。監視カメラ管理ソフトのインターネット公開は外部診断でよく見つかる指摘で、BYOVD による EDR 妨害まで含めて報告の根拠にできる。
- 出典: [GBHackers](https://gbhackers.com/exploit-geovision-camera-software/) (Huntress の原文は Cloudflare で遮断され日付を確認できず)

### [2026-12-05] [続報] MIOU の公表から 8 日後もローダー入りのリポジトリが 910 件。偽の MCP サーバーが Glama で 1 位に戻る (StepSecurity)
- **前回 (12/4 号) からの変化**: StepSecurity の計測では、公表後もローダーを含む GitHub リポジトリが 910 件残り、うち 621 件は削除済みリポジトリのフォークだった。偽の MCP サーバーが MCP ディレクトリの Glama で再び 1 位になり、LobeHub への掲載も残っていた。クリッパーへの最大の支払いは 27,170 USDT。
- **なぜ重要か**: 元のリポジトリを消してもフォークが残り続け、MCP ディレクトリには審査がない。MCP サーバーの導入経路を管理していない組織は、clone して設定に加えるだけで感染しうる。
- 出典: [StepSecurity](https://www.stepsecurity.io/blog/miou-malicious-mcp-servers-after-disclosure) (RSS の pubDate は 2026-12-05T11:06Z、ページの表記は 12/4)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-05 (JST) 以降 (NVD / GHSA の published が 2026-12-04T15:00Z 以降) / 修正コミット公開済み or バグクラスが言語化可能なものを優先。CISA KEV は 12/5・12/6 の追加なし。EPSS は公開直後のため多くが未算出。pnpm・LiteLLM・Shibboleth・Istio は、アドバイザリー自体は範囲より前で、CVE / GHSA の登録が範囲内。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-145650 (GHSA-jg5c-8mvg-5wph) | pnpm 12.0.0〜12.9.x | CWE-22, CWE-73 / 10.0 | `enable-global-virtual-store=true` でロックファイルなしの install / add / update 時、依存の package.json の `version` (`..` を含む) がそのまま global virtual store のパスに連結 → ストア外に任意ファイルを書き込み (`.git/hooks` 上書きで RCE) | [advisory](https://github.com/pnpm/pnpm/security/advisories/GHSA-jg5c-8mvg-5wph) (commit 不明、12.10.0 で修正) | **PoC あり** (アドバイザリー内) / 既定は無効の設定 |
| CVE-2026-145755 | OpenSAML C++ 3.3.2 未満 (Shibboleth SP、Windows 版 3.6.1 未満) | CWE-347 / 9.1 (v4) | 既定で有効の SAML 2 ECP エンドポイントで、メッセージ処理とセキュリティ機能の組み合わせ誤り → 未認証で偽造アサーションを受理し、任意の IdP・任意属性でセッション作成 | [ba8fb40](https://codeberg.org/Shibboleth/cpp-opensaml/commit/ba8fb40945176567b50a01c77787f432ddb662cf) | Shibboleth 判定 critical / 大学・研究機関の SSO |
| CVE-2026-144419 (GHSA-w44g-8m76-8gc5) | Istio 1.29.9 / 1.30.6 / 1.31.2 未満 | CWE-178 / 7.4 | `methods` の DENY (`notMethods` の ALLOW) が大文字小文字を区別する `:method` マッチャーにコンパイル → HTTP/2 で小文字の `post` を送ると DENY に当たらずワークロードに到達 (認可回避) | [fd5cd63](https://github.com/istio/istio/commit/fd5cd63c869d8d122fd25e167b3aa5cf58c2b9cf) | PoC 自明 / 同日 Istio の GHSA 約 18 件 |
| CVE-2026-145366 (GHSA-jjv7-h974-mjch) | Istio (外部の証明書署名者を使う構成) | CWE-436, CWE-863 / 8.2 | `ExtractIDsFromSAN` が ASN.1 のクラス・構造化ビットを見ずタグ番号 6 だけで URI SAN と判定 → 別クラスや dNSName に入れた `spiffe://` が ID として扱われ、istiod の CA / XDS mTLS で別 SA になりすまし | [6e4ddf6](https://github.com/istio/istio/commit/6e4ddf6a3be305a4962b044d44ed496ac9c8f6c5) | ASN.1 パーサの水平展開候補 |
| CVE-2026-145240 (GHSA-cxwg-46mx-q8hf) | Istio サイドカー (TPROXY モード) | CWE-288, CWE-863 / 7.4 | `ISTIO_INBOUND` の `--ctstate RELATED,ESTABLISHED -j ISTIO_DIVERT` が閉じた接続の conntrack エントリ (既定 10 秒) にも一致 → 送信元ポートを再利用した SYN が Envoy を通らずアプリに平文で届き、STRICT mTLS と AuthorizationPolicy を回避 | [2c421b9](https://github.com/istio/istio/commit/2c421b93f73e4c4dad2257ef012b0eb8096ec3cd) | AC:H / メッシュ全般の iptables 設計 |
| CVE-2026-145672 (GHSA-w4c7-34wj-hqm8) | LiteLLM プロキシ (Enterprise) 1.103.10 / 1.104.8 / 1.105.6 / 1.106.5 未満 | CWE-73, CWE-306, CWE-918 / 10.0 | 未認証の LLM ルートのコールバック用パラメーター (`gcs_path_service_account` 等) でローカルパスを指定 → プロキシがファイルを読んで攻撃者 URL へ POST → `/proc/self/environ` からマスターキー窃取で管理者奪取 | [advisory](https://github.com/BerriAI/litellm/security/advisories/GHSA-w4c7-34wj-hqm8) (commit 不明) | 未認証 / 全プロバイダーの鍵 |
| CVE-2026-145654 / 145653 | Obot (MCP ゲートウェイ) 0.28.2 未満 | CWE-863 ほか / 9.3 | ① ユーザー名を `anonymous` に変更するとアクセス規則・所有権・API キーのスコープの判定を素通り → 任意の MCP サーバーのツール実行 ② OAuth の開始者と完了者を照合せず → 被害者の上流連携を乗っ取り | [advisory](https://github.com/obot-platform/obot/security/advisories/GHSA-cp2w-pc8v-r54p) (commit 不明) | 特別扱いの名前 / MCP ゲートウェイ全般へ展開 |
| CVE-2026-145602 (GHSA-w76m-fh7h-34m6) | SiYuan 3.8.10〜3.8.11 | CWE-79 / 7.7 | 文書のプロンプトインジェクションで LLM が生成したセッション名を、二重引用符を未エスケープで `aria-label` に挿入 → イベントハンドラー注入 → Electron の Node.js で OS コード実行 | [advisory](https://github.com/siyuan-note/siyuan/security/advisories/GHSA-w76m-fh7h-34m6) (commit 不明、3.8.12) | LLM 出力 → DOM の sink |
| CVE-2026-145812 | Tencent WeKnora 0.9.1 以前 | CWE-863 / 7.1 | エージェントの `database_query` でテーブルを `TABLESAMPLE` で包むとテナント条件の自動注入をスキップ → 他テナントの文書チャンクを読み取り | [98e920f](https://github.com/Tencent/WeKnora/commit/98e920f8be1011df4c95ce4b6f8d2520aa9fbd69) | SQL 書き換え型のテナント分離 |
| CVE-2026-144969 (GHSA-8cr2-7rvm-hxq5) | ZITADEL 4.0.0〜4.20.7 (Login V2) | CWE-601 / 8.6 (v4) | 外部 IdP のサインイン URL を偽装可能な `x-forwarded-host` から組み立て → 細工リンクで intent ID とトークンを攻撃者ホストへ送らせ、管理者を含むアカウントを乗っ取り | [847de13](https://github.com/zitadel/zitadel/commit/847de13b11f45e609ff6fd6da77461ba5d0fd48a) | Host ヘッダー信頼 / IdP 製品全般へ展開 |
| CVE-2026-145814 | MeterSphere 3.6.4-lts〜3.6.10-lts | CWE-287 / 9.2 (v4) | `ApiKeyHandler.getUser` で署名ヘッダーに区切り文字 `\|` がないと secretKey・accessKey の一致・タイムスタンプの検証をすべて省略 → 有効な accessKey 1 つで所有者 (管理者含む) としてログイン | [aa51942](https://github.com/metersphere/metersphere/commit/aa51942bcc47af68d387f83a708c0c505c0bd2d8) | 例外パスでの検証スキップ |
| CVE-2026-68548 (GHSA-vm84-8c4p-64hx) | Algernon (Go の Web サーバー) 1.17.10 未満 | CWE-178, CWE-863 / 約 9.4 | 大文字小文字を区別しない FS (Windows / macOS) で `/admin`・`/data` の保護を `strings.HasPrefix` で判定 → `/Admin/secret.lua` が保護に当たらずディスク上の `admin/` に解決、未認証で読み出し・Lua 実行 | [a94f4e3](https://github.com/xyproto/algernon/commit/a94f4e37831073fe9872e6f4510d5ac16f4aa7da) | EPSS 0.0075 / 既定構成で再現 |
| CVE-2026-145797 (GHSA-pj9m-9623-2g75) | Pi-hole FTL 6.8 + Core 6.6 未満 | CWE-89 / 8.6 (v4) | 管理者が `PATCH /api/config` で `files.gravity` に `'` を含む値を設定 → gravity 更新時に SQL へ連結 → sqlite3 の `edit()` 経由で pihole ユーザーとして OS コマンド実行 | [FTL 8687f0a](https://github.com/pi-hole/FTL/commit/8687f0af86e0bc1e0f825a39a929f07a83f8bdac) / [pi-hole 63a1e2f](https://github.com/pi-hole/pi-hole/commit/63a1e2f31fea48f8fc3b21fdf98f44390fbba9a7) | 要管理者 / sqlite3 CLI の sink |
| CVE-2026-144407 (GHSA-7356-3q55-jvxm) | vue-i18n (`escapeParameter` / `escapeParameterHtml` 有効時) | CWE-79 / 約 7.2 | `sanitizeTranslatedHtml()` が正規表現で属性を探すため、`x=y"z="q` のような値で HTML トークナイザーと解釈がずれる → `href="javascript:..."` が検査を素通りし DOM XSS | [addbc3a](https://github.com/intlify/vue-i18n/commit/addbc3aa1bebb5542541c4ef08968e2cd0ea2d71) | EPSS 0.0032 / 正規表現サニタイザ全般へ展開 |
| CVE-2026-144463 (GHSA-w9wq-g358-3x8g) | Graylog 7.0.13 / 7.1.9 未満 | CWE-269 / 8.6 (v4) | `UsersResource` が `users:create` 等の操作権限だけを確認し、付与する権限を自分が持つかを確認しない → 委任されたユーザー管理者が `*` 権限や管理者ロールのアカウントを作成 | [12bbfc0](https://github.com/Graylog2/graylog2-server/commit/12bbfc0d12e99a1baab1af4b635f095967c781cf) | 権限委任の上限チェック欠落 |
| CVE-2026-141547 (GHSA-fv38-chg5-6pg2) | PDM 2.27.0〜2.29.7 | CWE-94 / 7.0 | 前回修正 (GHSA-qq6c-99pv-prvf) のバイパス。リポジトリにコミットされた `pdm.toml` の `cache_dir` でプラグインディレクトリをリポジトリ内に向け、同梱の `.pth` を起動時に読ませる → `pdm --version` だけでコード実行 | [8cfea30](https://github.com/pdm-project/pdm/commit/8cfea30571b0694dacbc7c5e4459527f83a4c4cc) | EPSS 0.0047 / CI で現実的 |
| CVE-2026-144489 | Teleport 15.4.0〜17.7.29 / 18.11.3 未満 | CWE-789 / 8.7 (v4) | 未認証の `/webapi/connectionupgrade` (WebSocket) で `gobwas/ws` の ReadFrame がヘッダー宣言のペイロード長を先に確保 → 巨大な長さの宣言だけで Proxy Service がメモリ枯渇・panic | [0ca5538](https://github.com/gravitational/teleport/commit/0ca5538d9a6d74cef7854307fd80fa697286da3f) | 未認証のリモート DoS / gobwas/ws 利用者へ展開 |

**今日の CVE 所感**
- **「大文字小文字」と「パーサの解釈差」** が目立つ。Istio の小文字の HTTP/2 メソッド (CVE-2026-144419) と `:authority` (CVE-2026-145236)、Algernon の `HasPrefix` (CVE-2026-68548) は、HTTP/2 がヘッダー名を小文字に強制する一方で値やパスの正規化は実装任せ、という仕様上の隙間に起因する。Envoy を使う他のメッシュ・API ゲートウェイ、Go / Node の自前ルーターでの「認可判定とディスパッチで比較方法が違う」箇所は水平展開しやすい。
- **ASN.1 / SAML の署名・ID の扱い**: Istio の SAN 判定 (タグ番号だけを見る) と Shibboleth の ECP は、前回の dotCMS の SAML (署名検証の既定値「None」) と同じく、ID 連携の受け入れ側の欠陥だ。SAML SP / SPIFFE の検証で「どのフィールドをどの型として読んでいるか」を diff から追う価値がある。
- **LLM / MCP のゲートウェイ**: LiteLLM、Obot、WeKnora、SiYuan はいずれも、特別扱いの名前、後付けのテナント条件、LLM 出力の未エスケープという Web の古典的な欠陥だ。AI 基盤の診断では従来の認可・注入のチェックリストがそのまま当たる。
- **権限委任の上限** (Graylog) と **例外パスでの検証スキップ** (MeterSphere) は、ソースコード診断で `if (!header.contains("|"))` のような早期 return を探すと見つかりやすい型。
- 優先して見るべき製品: pnpm 12 系を使う CI、Shibboleth SP (ECP を使っていなければ無効化)、Istio のメッシュ、LiteLLM Enterprise。

## 日本国内のセキュリティ動向

> 12/5 (土)・12/6 (日) のため、JVN・JPCERT/CC・IPA・省庁の新規の公表はなかった。Security NEXT と ScanNetSecurity も 12/4 (金) で更新が止まっている。

### 国内インシデント・事故

### [2026-12-05] [続報] 109 シネマズ (東急レクリエーション)、第 2 報で「シネマポイント会員」約 170 万件の漏えいの可能性を公表。パスワードも対象。12/8〜9 も全館休館
- **前回 (12/5 号) からの変化**: 12/2 公表のキャンペーン応募者 最大 91,364 件とは別に、シネマポイント会員の会員番号・ログイン ID・氏名・生年月日・性別・住所・電話・メールアドレス・**パスワード** が外部に漏えいした可能性が高いと判明した (約 170 万件)。カード等の決済情報は含まない。不正アクセスの検知は 12/1 未明で、原因は調査中。個人情報保護委員会と警察に報告済み。12/7 に続き 12/8〜9 も全館休館とした。
- **なぜ重要か**: パスワードがハッシュ化されていたかの説明がなく、リスト型攻撃に使われる前提で考える必要がある。映画館の会員は他の EC と同じメールアドレス・パスワードで登録されることが多く、他サービスの不正ログインの監視を強める時期だ。
- 出典: [東急レクリエーション 第 2 報](https://www.tokyu-rec.co.jp/news/6102/) / [東急レクリエーション お知らせ一覧](https://www.tokyu-rec.co.jp/news/)

### [2026-12-05] 日本テニス協会、登録システム「JTA-membership」で第三者の不正操作。登録者約 6,000 名の個人情報が閲覧・漏えい
- **何が起きたか**: 12/1 夜に不正な操作の疑いを把握し、12/2 に外部ベンダーから「登録者の個人情報の一部が第三者に閲覧された可能性が高い」と報告を受け、対象の機能を停止した。漏えいしたのは JTA メンバーズ ID・氏名・生年月日・性別・メールアドレス・電話番号で、パスワードとカード情報は含まない。対象は大会主催者の管理者、認定トレーナー、コーチ、審判員など。メールの認証コードによる二要素認証を必須にし、個人情報保護委員会に報告した。
- **なぜ重要か** (評価): 「不正操作」で「特定の機能」を止めたという説明から、ログイン後の検索・一覧・エクスポートなどで他人の情報を見られる認可の不備 (IDOR など) が疑われる。競技団体の会員システムは小規模ベンダーへの委託が多く、管理者向け機能の権限設計が診断から漏れやすい。
- 出典: [JTA-membership お知らせ](https://jta-membership.jp/news/51) / [tennis365.net (Yahoo!ニュース)](https://news.yahoo.co.jp/articles/4683ae97280f529eaa638d21eda3b195abfd2a6b)

### [2026-12-05] 研修管理 SaaS「manaable」への不正アクセス、利用団体の公表が続く。埼玉県看護協会・大分県看護協会 (第 2 報)・岡山県が掲載
- **何が起きたか**: manaable 株式会社 (IBJ グループ) が 12/2 に公表した研修の申込・受講管理プラットフォーム「manaable」への不正アクセスで、利用 43 団体の会員・受講者の氏名・メールアドレス・電話番号・生年月日・性別・住所が漏えいした可能性がある。12/5 には埼玉県看護協会、大分県看護協会 (第 2 報)、岡山県 (県の看護職員研修の委託先が岡山県看護協会) が相次いで案内を出した。パスワード・支払い情報・受講情報は含まないとされ、人数は精査中。埼玉県看護協会は、協会が代理登録した会員にはメールの案内が届かないと注記している。
- **なぜ重要か**: 1 つの SaaS の侵害が、看護協会 → 県の委託研修という形で自治体の公表まで広がる典型例。SaaS の診断では、テナント (団体) 間の分離と、代理登録アカウントの扱いを確認したい。
- 出典: [埼玉県看護協会](https://www.nurse-saitama.jp/topics/33751) / [大分県看護協会 第 2 報](https://www.oita-kango.com/news/news-3521/) / [岡山県 医療政策課](https://www.pref.okayama.lg.jp/page/1069436.html) / [manaable 初報 (12/2、背景)](https://corp.manaable.com/news/2026/news20261202.html)

### [2026-12-05] [続報] ミズノの施設運営管理システム「BIZ MANAGER」への不正アクセス、岸和田市が利用者 1,118 人分の漏えいの可能性を公表
- **前回 (12/4 号) からの変化**: ミズノの発表 (対象 80 施設・約 5.5 万件) を受け、自治体側の公表が出始めた。岸和田市は 12/5、市総合体育館などの指定管理者が使う BIZ MANAGER への不正アクセスで、利用者 1,118 人の氏名・生年月日・電話・住所・メールアドレス・保護者氏名・教室やイベントの申込情報が漏えいした可能性があると第一報を出した。原因の詳細はミズノ等が今後公表するとしている。
- **なぜ重要か**: 指定管理者制度では自治体施設の利用者情報が民間の SaaS に入り、自治体の管理が委託先の委託先まで届きにくい。他の自治体からも同様の公表が続く可能性がある。
- 出典: [岸和田市](https://www.city.kishiwada.lg.jp/page/20261204-soutai.html)

### [2026-12-05] [続報] アララ「アララメッセージ」の最終調査結果: 起点は SQL インジェクション。持ち出しはメールアドレス 8,203 万件、契約企業 369 社で確定
- **前回 (12/2 号) からの変化**: ペイクラウド HD とアララが 12/4 に公表した最終報告を、12/5 に cybersecurity-jp、12/6 に日経が報じた。侵入の起点は SQL インジェクションで、サーバーの接続情報を奪われ、契約企業の専用環境にも侵入された。持ち出しはメールアドレス 82,035,384 件 (うち 47,044,397 件は属性情報付き)、契約企業 369 社で確定した。SQLi の兆候は検知していたが確認に時間がかかったとしている。12/8 から新しい環境で提供を再開する。
- **なぜ重要か**: 「検知はしていたが対応が遅れた SQLi」から、接続情報の窃取を経て、契約企業の環境へ横展開した。マルチテナント SaaS で 1 つの注入が全顧客に波及する構造の典型で、DB 接続情報をアプリサーバーに平文で置く設計の危うさを示す。
- 出典: [cybersecurity-jp](https://cybersecurity-jp.com/news/119850) / [日経](https://www.nikkei.com/article/DGXZQOUC060210W6A201C2000000/) / [TDnet 開示資料 (12/4)](https://www.release.tdnet.info/inbs/140120261106568143.pdf)

### [2026-12-05] ミンカブ「みんかぶアセットプランナー」第 2 報: 会員 152,924 人の漏えいを確定。外部事業者が開発したソフトの脆弱性を悪用
- **何が起きたか**: ミンカブ・ジ・インフォノイドが 12/4 に出した第 2 報を 12/5 に cybersecurity-jp が報じた。会員 152,924 人の漏えいを確定し、金融機関連携の管理番号は約 1.9 万件から 48,867 件に拡大した。外部事業者が開発したソフトウェアの脆弱性を悪用され、11/25〜26 に DB から持ち出された。
- **なぜ重要か**: 金融機関との連携情報が含まれ、フィッシングやなりすましの材料になりうる。「外部事業者が開発したソフト」が具体的に何かは明かされておらず、同じ製品を使う他社への波及が気になる。
- 出典: [cybersecurity-jp](https://cybersecurity-jp.com/news/119849) / [ミンカブ (12/4)](https://minkabu.jp/announcement/1104)

### 国内の注意喚起・ガイドライン・政策

> 直近2日間に該当する新規ニュースは確認できませんでした。

(JPCERT/CC・IPA・国家サイバー統括室・警察庁・総務省・経済産業省・金融庁・個人情報保護委員会・フィッシング対策協議会のトップと RSS を確認。JPCERT/CC の最新は 12/4 の CJDoor、IPA は 12/1 の Movable Type、フィッシング対策協議会は 12/4 で、いずれも掲載済み。)

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| — | — | — | 直近2日間に新規公開なし | — | [JVN](https://jvn.jp/) |

> 直近2日間に該当する新規ニュースは確認できませんでした。jvn.jp の RSS の最新は 12/4 の JVNVU#93684101 (TP-Link Deco BE68、12/5 号で掲載済み)。JVNDB 新着 RSS は 12/6 に再生成されているが、収録の最新は 12/4 の海外製品の一括登録 (12/6 号で主なものを掲載済み)。

### 国内コミュニティ・研究・イベント

### [2026-12-06] piyolog「AI 企業が開示した暗号解析進展と耐量子暗号への移行前倒しについてまとめてみた」
- **何が起きたか**: 12/5 の OpenAI と Anthropic の共同声明、12/2 の NSA の勧告と ONCD・NSA・CISA の共同声明、NIST の 12/3 の声明、英 NCSC の見解、Mozilla の評価、ブラウザや認証局の前倒しを、出典付きで時系列に整理した。NSA の勧告にある 6 つの行動 (暗号の利用箇所の棚卸し、TLS 1.3 と PQC の有効化、証明書とコード署名の差し替え、更新できないシステムの隔離など) も日本語でまとめている。
- **なぜ重要か**: 一次情報が米政府・AI 企業・標準化団体に散らばる話題の日本語のまとめとして、社内共有や顧客への説明に使いやすい。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/06/182337)

### [2026-12-07] NTT DATA TECH「『パッチが出てから守る』では遅い。フロンティア AI 時代のセキュリティ設計を考える」
- **何が起きたか**: AI エージェントで脆弱性の探索とエクスプロイト作成が安くなり、「パッチ公開が攻撃の始まり」という前提が崩れたとして、SDLC の設計を Harden / Adapt / Minimize の 3 つに整理した。根拠に、10 月の PHP2Shell で公開の 4 日前から悪用の試みが観測されたことや、M-Trends 2026 の悪用までの平均時間「推定マイナス 7 日」を挙げている。
- **なぜ重要か**: 国内大手 SIer が「重大な脆弱性は公開前から悪用されている前提」を設計原則として打ち出した。パッチ適用の速さだけでなく、侵入後の被害を抑える設計 (最小権限、分離、検知) を評価軸に入れる根拠になる。
- 出典: [Zenn (NTT DATA TECH)](https://zenn.dev/nttdata_tech/articles/4df5c4e7577f64)

### [2026-12-06] kinmemodoki「フィッシング耐性のあるアカウントリカバリー手段の現状」(Digital Identity 技術勉強会 Advent Calendar 2026)
- **何が起きたか**: パスキーにフィッシング耐性があっても、紛失時の復旧手段が弱ければ全体の耐性はない、という問題意識から、スマホのマイナンバーカードを Digital Credentials API で検証する方式、Chrome の Email Verification Protocol、Firebase の Phone Number Verification、FIDO Alliance が標準化を始めた Phone Number Possession Verification を比較した。
- **なぜ重要か**: 認証の診断では、ログインよりリカバリーが最も弱い経路になりやすい。SMS や確認コードでの復旧が残っていれば、パスキーを導入していても AiTM や SIM スワップの対象になる。
- 出典: [Zenn](https://zenn.dev/kinmemodoki/articles/0dcd4ac8188ed9)

### [2026-12-06] 「自宅 Wi-Fi に deauth を撃ったら、PMF に負けた」(Justin)
- **何が起きたか**: Kali と aircrack-ng で、自宅のルーターと自分の端末だけを対象に deauthentication 攻撃を検証した。WPA2 の SSID でも PMF (802.11w) が交渉されていて、偽の切断フレームは無視された。撃つ前の確認として、`iw dev wlan0 station dump | grep -i mfp` や、ビーコンの RSN Capabilities (MFPC / MFPR) を接続せずに読む手順をまとめている。
- **なぜ重要か**: 無線診断では deauth が効くかどうかは PMF が「必須」か「任意」かで決まり、ビーコンから受動的に判定できる。報告書で「PMF 任意の SSID」を指摘し、WPA3 移行や PMF 必須化を推奨する根拠にできる。
- 出典: [Zenn](https://zenn.dev/justin66/articles/83af19fc18a705)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 120 (RSS / Atom / HTML / API。調査は 3 系統 (AI、セキュリティ・CVE、国内) に分担)
- 採用件数: AI技術=11 / AIセキュリティ=9 / セキュリティ=15 / CVE=17 / 国内インシデント=6 / 国内政策=0 / JVN=0 / 国内コミュニティ=4
- 除外理由内訳: 古すぎ=約 47 (AI 14、セキュリティ 8、国内 25) / 重複=約 69 (AI 24、セキュリティ 25、国内 20) / 日付不明=約 6 (Sakana AI HilbNets、Tencent HY Math、Dark Reading の記事本文、第一生命の「Mythos 導入」、ダークウェブの楽天会員情報、熊本県 teket)
- 取得失敗ソース: VentureBeat (接続リセット)、`gh api /advisories` と github.com/advisories の HTML (403。OSV のエコシステム別 `modified_id.csv` と NVD API、WebFetch で代替)、huntress.com・databreaches.net の記事本文 (Cloudflare。RSS の抜粋と GBHackers で代替)、MarkTechPost・Dark Reading の記事ページ (ブロック)、Socket / VulnCheck / Huntress の RSS (XML の解析に失敗)、shonanjin.com (403)、岸和田市 (curl はエラー、WebFetch で取得)
- 期間内の新着なし: CISA KEV (最終 12/4)、JVN / JVNDB、JPCERT/CC、IPA、Security NEXT、ScanNetSecurity、arXiv (週末で新着一覧なし)、Embrace The Red、Project Zero、ZDI、PortSwigger、Trail of Bits、DFIR Report 等
- 採用範囲の境界付近の扱い: アララ最終報告・ミンカブ第 2 報は企業の公表が 12/4 で、報道 (12/5〜6) を基準に採用。pnpm・LiteLLM・Shibboleth・Istio はアドバイザリーが範囲前で、CVE / GHSA の登録日が範囲内。MIOU の続報は RSS の日付 (12/5) を採用。
- 予備候補 (未掲載): Hugging Face Transformers `serve` の `/load_model` (CVE-2026-145808)、Mycodo の認証なし Pyro5 RPC (CVE-2026-145811)、node-tar の展開比判定の遅れ (CVE-2026-140229)、MONAI の eval 4 件、gensio の整数アンダーフロー (CVE-2026-145801)、WuKongIM のハードコード JWT シークレット (CVE-2026-145558)

</details>
