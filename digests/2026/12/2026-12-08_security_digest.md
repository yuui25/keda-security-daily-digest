# KEDA Daily Digest — 2026-12-08 (JST)

> 採用範囲: 公開日 2026-12-06 〜 2026-12-08
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

週明けの 12/7 は、セキュリティ側で「すぐ手を動かす」案件が重なった。最優先は **Exchange Server の OWA にあるゼロデイの XSS (CVE-2026-145693、CVSS 9.3)** で、Microsoft が悪用を確認し、修正が無いまま CISA が 12/7 に KEV に追加した (期限 12/10)。メール 1 通で被害者のセッション権限を奪える型で、6 月の CVE-2026-42897 と同じ緩和策で凌ぐしかない。
サプライチェーンでは **HashiCorp の GitHub のボットアカウント 2 つが乗っ取られ**、リリース署名鍵や Terraform Registry のトークンが CI から持ち出された恐れが出た (Aikido、国内では GMO Flatt Security が 12/8 に日本語の対応指針を公開)。不正なリリースはまだ無いが、鍵の入れ替えが確認されるまでは「正しく署名された次の版」も信用できない。ほかに TeamViewer の未認証 RCE チェーン (CVE-2026-125690)、LG Energy Solution の全工場停止、Telegram の音声メッセージ RCE が並んだ。
AI の側では、CrowdStrike が **LLM エージェントを使った単独の攻撃者による Apereo CAS の侵害** (CVE の無い SpEL インジェクション → TOTP シード約 9,000 件と SAML 署名鍵を窃取) を公表し、mcp-atlassian の SSRF / JQL インジェクション、LiteLLM の追加 4 件など、エージェント基盤の古典的な欠陥も続いた。技術面では Gemini 4 Carbon / Argon の API 料金が 2 倍になり、GitHub は複数モデルを切り替える Copilot Fusion を一般提供した。
国内では、**西武 HD の SEIBU PRINCE CLUB 会員 約 286 万人分** が別アプリの会員誌 API 経由で照会され漏えい、**厚労省の臨床研究審査委員会 (CRB) 申請システム** で PDF 約 5,700 個が漏えいの恐れ (同種の 3 システムも停止)、SaaS 管理の **オロ「applog」** から連携先の API キー・Client Secret・2 要素認証の設定まで流出、と大型の公表が続いた。WHI HD は子会社サイダスの侵害で上場を延期した。
**今日まず見るべき 2 件**: (1) 担当・診断対象の Exchange (オンプレ) で EEMS と CVE-2026-42897 の緩和策が効いているかの確認。(2) Terraform / Vault / Packer を使う CI で、HashiCorp の更新を止めてバージョンを lock ファイルと SHA で固定すること。

## 今日の深掘り

### Exchange Server の OWA にゼロデイの XSS (CVE-2026-145693、CVSS 9.3)。悪用を確認済み・修正は未提供で、CISA KEV の対応期限は 12/10

- **概要** (事実):
  - Microsoft は 12/6 (米国時間の日曜)、オンプレミスの Exchange Server の Outlook on the web (OWA) にある XSS (CVE-2026-145693、Microsoft の分類は「なりすまし」、CVSS 9.3) が実際の攻撃に使われていると公表した。発見者は Proofpoint の研究者とされる。
  - 恒久的な修正はまだ無い。Microsoft は、2026 年 6 月のゼロデイ CVE-2026-42897 と同じ緩和策 (Exchange Emergency Mitigation Service (EEMS) による自動適用、または EOMT の手動実行) を案内している。
  - CISA は 12/7 に KEV に追加し、連邦機関の対応期限を **12/10 (3 日後)** とした。KEV の 12/5〜12/8 の追加はこの 1 件だけ。
- **技術的な中身**:
  - 攻撃者は認証なしで、細工した HTML メールを標的のメールボックスに送るだけでよい。被害者が OWA でそのメールを開き、Microsoft が「一定の操作」と表現する操作をすると、OWA のオリジンで任意の JavaScript が動く。結果として、被害者の権限でメールを読む・送る・転送ルールを作るといった操作ができる。
  - sink は OWA がメール本文 (またはその一部) を描画する経路での無害化漏れとみられるが、Microsoft は詳細を出していない。緩和策は CSP で OWA のスクリプト実行を絞る方式で、**IE と Edge の IE モードでは効かない**。既知の副作用として、予定表の印刷、インライン画像、公開予定表の 500 エラーが報告されている。
  - 対象は Exchange Server SE の各ビルド。サポートの終わった 2016 / 2019 にも修正は来ないとみるべき。Exchange Online と Outlook のデスクトップ版は対象外。EEMS が新しい緩和策を受け取れるのは 2026 年 6 月の更新以降のビルドだけで、それより古いビルドでは自動で入らない。
- **背景・経緯** (範囲外の過去の事象。背景としての引用):
  - 2026 年 5〜6 月の CVE-2026-42897 も OWA の XSS のゼロデイで、ロシア系の Laundry Bear (Void Blizzard) が欧米の政府機関を狙って使ったと報じられた。今回は同じ型の 2 回目で、同じ緩和策が流用されている。Shadowserver は CVE-2026-42897 に脆弱な外部公開 Exchange を約 5,000 台追跡していた (BleepingComputer)。
  - EEMS は 2021 年の ProxyLogon / ProxyShell の後に導入された仕組み。BleepingComputer によれば、CISA は過去 5 年で Exchange の脆弱性 20 件を KEV に入れ、うち 14 件はランサムウェアにも使われた。
- **なぜ今これが重要か** (評価):
  - 必要なのは「メールを送ること」だけで、境界の FW や VPN では止まらない。OWA を外に出している組織は、修正が出るまで緩和策が唯一の防御になる。修正の無い期間にサポート切れの 2016 / 2019 が残っている組織は、構造的に穴が塞がらない。
  - 前回と同じ型が半年で再発したことから、OWA のメール描画のサニタイザーには同じ系統の抜けが残っている可能性が高い。研究者による差分解析や PoC 公開が近く出てもおかしくない。
  - 診断では、XSS 単体の深刻度ではなく「メール 1 通で認証済みセッションの権限を奪える」という連鎖で評価すべき案件だ。
- **読者が今日できること**:
  - 担当・診断対象の Exchange で Health Checker (`HealthChecker.ps1`) を実行し、ビルド番号・EEMS の有効化・CVE-2026-42897 の緩和策が適用済みかを確認する。EEMS が無効または古いビルドなら `EOMT.ps1 -CVE "CVE-2026-42897"` を手動で適用する。
  - 外部公開の OWA を洗い出す。Shodan / Censys で自組織のドメイン・IP 範囲と `X-OWA-Version` ヘッダーを組み合わせて検索し、`X-OWA-Version` ヘッダーのビルドが 2016 / 2019 系なら移行計画の議題に上げる。
  - 過去数日分のメッセージ追跡ログで、外部からの HTML メールに `<svg`・`onerror=`・`javascript:` などを含むものと、その後の受信トレイのルール作成 (`New-InboxRule` の監査ログ) を突き合わせる。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/microsoft-warns-of-exchange-server-zero-day-exploited-in-attacks/) / [Help Net Security](https://www.helpnetsecurity.com/2026/12/07/exchange-server-zero-day-cve-2026-145693-exploited/) / [Security Affairs (KEV 追加)](https://securityaffairs.com/204892/hacking/u-s-cisa-adds-microsoft-exchange-server-flaw-to-its-known-exploited-vulnerabilities-catalog.html) / [MSRC](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-145693)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-08] 競合状態 (1): 「1 回だけ」のはずの処理に同時に 2 通届くと通る — 限界超過 (limit overrun) の仕組みと、どの機能を疑うか
- **種類**: 競合状態 / limit overrun / TOCTOU
- **今日の範囲**: Race conditions のページの冒頭 (race window とは) と、Limit overrun race conditions の節。今日から新しいトピックの競合状態に入る。
- **仕組みの肝**: 競合状態は、サーバーが同時のリクエストを十分な保護なしに処理し、同じデータに複数の処理がぶつかると起きる。確かめるのは「調べた後に実行するまでの、ごく短い隙間 (race window)」。
  - **限界超過の例**: 1 回だけ使えるクーポン。サーバーは (1) 未使用かを調べ、(2) 割引を合計に適用し、(3) 使用済みと DB に記録する。順番に 2 回送れば (1) で弾かれるが、ほぼ同時に 2 通送ると、まだ (3) が終わっていない「未使用のまま」の途中状態に両方が入り、割引が二重に通る。
  - **TOCTOU の一種**: 調べた時点 (time-of-check) と使う時点 (time-of-use) がずれる型。限界超過はその代表で、ギフト券の多重利用、評価の複数投入、残高を超えた送金、1 つの CAPTCHA 解の使い回し、総当たりのレート制限の回避、が Academy の挙げる変種。
  - **狙う入口の条件**: 「1 回限り」「上限がある」「残高・在庫のように数が減る」機能。読み取ってから書き戻すまでにロック (DB トランザクション・一意制約) が無いと window ができる。
  - **race window の広さ**: DB の 2 つのやり取りの間のコンマ数秒以下のことが多い。だから後述の、リクエストを束ねてそろえる送り方が要る。
- **実例で見ると**: HackerOne の Dane Sherrets 氏は、Worldcoin の World ID SDK (クラウド版) の canVerifyForAction で、この型を報告した (2024-04)。この関数は「既存の検証数 (配列の長さ) が max_verifications_per_person 未満か」を調べてから、ロックなしで配列に 1 件足していた。1 人 1 回のはずの検証を、約 20 通をほぼ同時に送ったところ、本来 1〜2 回のところ 20 回成立した。『1 人 1 票』のような仕組みを 20 票に変えられる、という調べて→足すの非アトミック性がそのまま出た例。修正は DB で擬似的なロックを作り、長さではなく件数 (uses) で判定する形に変えた。
- **自分の診断で試すこと**:
  - **非アトミックな入口を洗う**: 「1 回限り」「上限」「数が減る」機能を一覧にする。クーポン/ギフト券の適用、招待・紹介、ポイント/残高の消費、いいね・投票、出金・送金が候補。
  - **まず順番に 2 回**: 対象の要求を Repeater で 1 回送り、少し待ってもう 1 回送る。2 回目が弾かれることを確かめる (これが基準)。弾かれる = 制御は効いている、ので競合を狙う価値がある。
  - **ほぼ同時に送って基準と比べる**: 同じ要求を複数まとめて一斉に送り (送り方は (2) で詳述)、応答・残高・回数が基準と変わるかを見る。2 回分を超えて成立すれば当たり。
  - **自分の資産だけで**: 自分のアカウント・自分のクーポン・自分の残高の範囲で試し、金銭が確定する手前で止める。報告は『調べる処理と記録する処理の間にロックが無い』で書く。
- 出典: [Web Security Academy: Race conditions](https://portswigger.net/web-security/race-conditions) / [HackerOne (Dane Sherrets)](https://www.hackerone.com/blog/how-race-condition-vulnerability-could-cast-multiple-votes)

### [2026-12-08] 競合状態 (2): 2 つ以上のリクエストをミリ秒でそろえる — Burp Repeater の並列送信と、Turbo Intruder / 単一パケット攻撃
- **種類**: 競合状態 / Burp Repeater / 単一パケット攻撃
- **今日の範囲**: Detecting and exploiting limit overrun race conditions with Burp Repeater と、with Turbo Intruder の 2 節。送信をそろえる道具の話。
- **仕組みの肝**: 難しいのは、ミリ秒以下しかない race window を 2 つ以上そろえること。単に「同時に送る」だけでは、ネットワークのゆらぎ (jitter) で到着順が乱れる。Burp は HTTP の版で手法を選び、この乱れを打ち消す。
  - **版で手法が変わる**: Burp 2023.9 以降の Repeater の並列送信で、HTTP/1 は last-byte 同期、HTTP/2 は単一パケット攻撃 (single-packet attack) を使う。相手が HTTP/2 か先に確かめる。
  - **単一パケット攻撃**: 20〜30 件の要求を、最後の 1 バイト (または END_STREAM フレーム) だけ残して送っておき、最後に 1 つの TCP パケットでまとめて届ける。PortSwigger の計測では、Melbourne→Dublin 約 17,000km で、到着の散らばりが last-byte 同期の 4ms から 1ms、標準偏差 3ms から 0.3ms に縮んだ。ある実バグで、単一パケットは約 30 秒、last-byte 同期は 2 時間超かかった。
  - **Repeater の操作**: 要求をグループにまとめ、まず『Send group in sequence (separate connections)』で基準を取り、次に『Send group in parallel』で一斉送信して応答を比べる。2 件でも成立することは多いが、探索時は多めに送るとサーバー側のゆらぎを相殺できる。
  - **Turbo Intruder**: より複雑な攻撃 (再送・時間差・大量送信) 向け。HTTP/2 必須で、engine=Engine.BURP2、concurrentConnections=1 にし、同じ名前の gate に要求を貯めて一斉に開ける。Community 版では Turbo Intruder は入れられるが、Collaborator と Scanner は使えない。
- **実例で見ると**: 前掲の Worldcoin の例は、まさにこの道具立てで実証された。Sherrets 氏は検証の要求を 1 つ捕まえて Repeater の新しいタブに約 20 回複製し、Burp の並列送信 (『send in parallel』) で一斉に投げた。James Kettle 氏の『Smashing the state machine』(Black Hat USA 2023) の手法に沿ったもので、特別なスクリプトなしに Repeater だけで限界超過を再現できることを示している。
- **自分の診断で試すこと**:
  - **版を確かめる**: 対象が HTTP/2 を話すなら単一パケット攻撃が使える。HTTP/1 しか無ければ last-byte 同期に落ちる (単一パケットは不可)。
  - **基準→並列の 2 段**: 対象要求をグループ化し、まず sequence で普通の応答を記録。次に parallel で一斉送信し、応答・エラー・処理時間が基準からずれるかを見る。
  - **ゆらぎが大きいとき**: グループの先頭にトップページへの GET などの無害な要求を足して接続を温める (connection warming)。先頭だけ遅く残りがそろうなら、その遅れは無視してよい。
  - **Community 版の割り切り**: 自動で順番を入れ替える機能や Collaborator は無いので、Repeater のタブを並べて手で一斉送信する。大量送信が要る場面は Turbo Intruder のテンプレート (race-single-packet-attack.py) を使う。
- 出典: [Web Security Academy: Race conditions](https://portswigger.net/web-security/race-conditions) / [PortSwigger Research: Smashing the state machine (James Kettle)](https://portswigger.net/research/smashing-the-state-machine) / [HackerOne (Dane Sherrets)](https://www.hackerone.com/blog/how-race-condition-vulnerability-could-cast-multiple-votes)

### [2026-12-08] 競合状態 (3): 1 つの要求の内部にある「隠れた途中状態」を突く — hidden multi-step と predict / probe / prove の方法論
- **種類**: 競合状態 / hidden multi-step / 方法論
- **今日の範囲**: Hidden multi-step sequences と Methodology の 2 節。限界超過を超えた、ロジックの欠陥の時間差版と、その見つけ方。
- **仕組みの肝**: 1 つのリクエストが内部で複数の処理を順に走らせ、完了する前に「隠れた途中状態 (hidden sub-state)」を通ることがある。同じデータに触る別の要求を同時に送ると、その途中状態を突ける。多段ロジックの欠陥が時間差で再発する型。
  - **2 要素認証の例**: ログインの要求がセッションに user ID を入れてから、MFA が有効かを調べて enforce_mfa を立てる作りだと、その間はMFA 未強制のログイン済みセッションになる。ログインと、認証済み前提の機能への要求を同時に送れば突ける。
  - **predict (予測)**: 全エンドポイントは試せないので絞る。(a) そのエンドポイントはセキュリティ上重要か、(b) 2 つ以上の要求が同じレコードに触れる衝突の余地があるか、で絞り込む。別々のレコードを書くだけなら衝突しない。
  - **probe (探る)**: まず数秒あけた sequence で基準を取り、次に単一パケット (または last-byte 同期) で一斉送信する。基準からのずれが手がかり。応答の違いだけでなく、届くメールの中身、後から出る挙動の変化、速すぎる/遅すぎる処理時間 (スレッドの受け渡しやロックの気配) も見る。
  - **prove (詰める)**: 何が起きているかを理解し、余計な要求を削って 2 件ほどに絞り、再現を確かめる。競合は 1 個のバグより『構造的な弱さ』として捉え、最大の影響を探る。
- **実例で見ると**: Kettle 氏の『Smashing the state machine』にある GitLab のメール変更 (CVE-2022-4037) が典型。POST /-/profile のメール変更の応答が 220ms と、メール送信にしては速すぎたのが手がかりだった。test1@ と test2@ への変更をほぼ同時に送ると、test2@ 宛ての確認メールに test1@ 向けの内容が入り、確認トークンが別の宛先へ届いた。これで自分の持たないアドレスを検証済みにでき、招待の乗っ取りや第三者の OpenID アカウント乗っ取りに繋がった。GitLab は medium、Kettle 氏は high と評価。15.7.2 (2023-01-04) で修正。『速すぎる処理時間』という probe の手がかりがそのまま出た例。
- **自分の診断で試すこと**:
  - **predict で絞る**: user / session / order など制御の対象になるオブジェクトを選び、それを書く/読む要求を列挙する。同じレコードを 2 つの要求が触る所だけ残す。
  - **基準との差を手がかりに**: sequence で基準を取り、parallel で一斉送信して差を探す。応答コード・本文に加え、確認メールの宛先と中身、後の画面の状態も確かめる。
  - **時間のヒントを読む**: 想定よりずっと速い応答はスレッドの受け渡し (途中状態) の気配、ずっと遅い応答はロックやレート制限の気配。どちらも次に狙う場所を教える。
  - **セッションのロックに注意**: PHP のネイティブセッションなどは 1 セッション 1 要求ずつ直列化する。順番に処理されているように見えたら、各要求に別のセッショントークンを付けて送る。
  - **自分の 2 アカウントで**: メール変更・確認の型は、自分が管理する 2 つのアドレス/ドメインだけで試す。トークンが別の宛先に届くかを見て、他人の値は作らない。
- 出典: [Web Security Academy: Race conditions](https://portswigger.net/web-security/race-conditions) / [PortSwigger Research: Smashing the state machine (James Kettle)](https://portswigger.net/research/smashing-the-state-machine)

<!-- bounty:end -->

## AI 技術・トレンド

### [2026-12-07] Google、Gemini 4 Carbon / Argon の API 料金を 2 倍に。導入割引の終了で入力 100 万トークン 4 ドル・出力 20 ドル (Google doubles API prices for Gemini coding models)
- **何が起きたか**: Google は Gemini 4 Carbon と Gemini 4 Argon の Standard 料金を、入力 100 万トークンあたり 2 ドルから 4 ドルに、出力を 10 ドルから 20 ドルに、キャッシュ入力を 0.10 ドルから 0.20 ドルに引き上げた。Gemini 3.8 Flash も 2027-01-01 に同じく 2 倍 (入力 0.75 → 1.50 ドル、出力 3.75 → 7.50 ドル) になる。Google は「発表済みの 50% 導入割引が予定どおり終わっただけ」と説明している。
- **なぜ重要か**: コーディングエージェントで診断の自動化 (コード読解・PoC 作成) を回すチームは、同じ作業の費用が倍になる。12/15 の Argon → Carbon 自動転送 (既報) と合わせ、モデル固定・キャッシュの設計・予算上限の見直しが要る。
- 出典: [The Register](https://www.theregister.com/ai-and-ml/2026/12/07/google-doubles-api-prices-for-gemini-coding-models/5315004)

### [2026-12-07] GitHub、ターンごとにモデルと推論量を選ぶ「Copilot Fusion」を全プランで一般提供。Terminal-Bench 4.1 で 71.2% (Copilot Fusion: #1 among coding agents, at one-third the cost)
- **何が起きたか**: GitHub は研究プレビュー「Project HydraFusion」を「Copilot Fusion」(Standard / High / Max) として全 Copilot プランで一般提供した。1 ターンごとに Single・Cascade (安いモデルの下書きを判定役が 1〜5 で採点し、3 未満なら強いモデルが修正)・Critique (別系統のモデルの批評役が最大 3 つ) の構成とモデル・推論量を選ぶ。GitHub によると Fusion Max は Terminal-Bench 4.1 で 71.2% を解き、Opus 5.5 / Fable 5.2 を 5.4 ポイント上回り、費用は Fable 5.2 より 88% 少ないという。
- **なぜ重要か**: 1 つのセッションで複数のベンダーのモデルが入れ替わるため、「どのモデルにどのコードやシークレットが渡ったか」を追いにくくなる。データの取り扱いの審査やログの監査は、モデル単位ではなくルーター単位で考え直す必要がある。
- 出典: [GitHub Blog](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/)

### [2026-12-07] OpenAI・Microsoft・Nvidia・Notion、エージェント間でスキル・プラグイン・指示を持ち運ぶ「Interoperable Context」の共同声明
- **何が起きたか**: OpenAI、Nvidia、Microsoft、Notion は、エージェントのスキル・プラグイン・指示をプラットフォームをまたいで共有できる「Interoperable Context」の標準を採用・拡張し、無いものは共同で作ると表明した。MCP、AGENTS.md、Agent Skills、Agent Plugins は「始まりにすぎない」としている。
- **なぜ重要か**: スキルや指示のファイルが製品をまたいで読み込まれるようになると、1 つの汚染されたスキルが複数のエージェントに広がる「サプライチェーン」になる。偽の MCP サーバー (MIOU など) と同じ型の攻撃の対象が広がるので、署名・出所の検証がこの標準に入るかを注視したい。
- 出典: [The Verge](https://www.theverge.com/ai-artificial-intelligence/1051371/nvidia-microsoft-openai-ai-agents-connect) / [interoperable-context.org](https://interoperable-context.org/letter)

### [2026-12-07] Cohere、重みを公開した音声認識モデル「Transcribe 2」(2B) と「Transcribe 2 Nano」(450M) を公開。Open ASR Leaderboard の英語で WER 4.39%
- **何が起きたか**: Cohere は自動音声認識 (ASR) のモデル Transcribe 2 (20 億パラメーター) と Transcribe 2 Nano (4.5 億) を Apache 2.0 で公開した。Cohere によると、Transcribe 2 は Hugging Face の Open ASR Leaderboard で英語と多言語の両方でオープンなモデルの首位 (英語の WER 4.39%) で、14 言語に対応し、単語ごとのタイムスタンプと言語の自動判定を備える。
- **なぜ重要か**: 高精度の ASR を手元で動かせると、音声エージェントやコールセンターの録音の解析を外部に出さずに済む。一方で、音声から指示を流し込むプロンプトインジェクションの入口が増える点も意識しておきたい。
- 出典: [The Decoder](https://the-decoder.com/coheres-transcribe-2-tops-open-weight-speech-recognition-benchmarks/)

### [2026-12-07] Hugging Face、エージェントのハーネスごとに LoRA を学習する「Harness Adapters」のレシピを公開。Terminal-Bench 2.1 で 56.2% → 70.8%
- **何が起きたか**: Hugging Face は、重みを公開したモデルを特定のハーネス (Pi、Codex CLI など) に慣れさせる小さな追加の重み (LoRA) 「harness adapter」の学習手順を公開した。Inkling 2 Mini の Pi 用アダプターは Terminal-Bench 2.1 の 89 課題で 70.8% (ベースは 56.2%) を解き、Hub には `harness-adapter` タグで約 200 件の学習結果が載っている。
- **なぜ重要か**: ハーネス専用の LoRA を第三者が配る流れが進むと、ツールの呼び出し方の癖を変える重み (バックドア入りのものを含む) が気軽に読み込まれる。モデル本体だけでなくアダプターの出所の確認が、モデルのサプライチェーン対策に加わる。
- 出典: [Hugging Face Blog](https://huggingface.co/blog/harness-adapters-for-all)

### [2026-12-07] OpenAI、ChatGPT の広告の仕組みを公開。後学習した LLM が会話から意図を読み取り広告を選ぶ。開始から 200 日未満で年換算 10 億ドル
- **何が起きたか**: InfoQ によると、OpenAI は ChatGPT の会話型広告の構成を公開した。後学習した LLM のオーケストレーターが会話を要約して検索クエリにし、埋め込みの近傍探索 (ANN) で候補を集め、別のオークションのサービスが選ぶ。広告の選定は回答の生成と別のサービス・モデル・コードに分離しているという。ChatGPT Ads は開始から 200 日未満で年換算 10 億ドルに達し、広告主は 10 万を超えた。
- **なぜ重要か**: 会話の文脈が広告のシステムに渡る設計なので、「会話の内容がどの境界を越えるか」はプライバシーの評価の対象になる。広告文をモデルの文脈に戻す経路があれば、間接プロンプトインジェクションの入口にもなりうる。
- 出典: [InfoQ](https://www.infoq.com/news/2026/12/openai-chatgpt-llm-ad-stack/)

### [2026-12-07] Alibaba の動画生成モデル「HappyWan」(Wan 3 の後継) を fal が提供開始。1 回の生成で最長 45 秒、台詞と音楽も同時に生成
- **何が起きたか**: fal は Alibaba の新しい動画生成モデル HappyWan を自社の基盤で提供開始した。fal によると、Wan シリーズの第 4 世代で、1 回の生成で最長 45 秒の動画を台詞・音楽・効果音つきで作り、1 回の要求で最大 70 個の参照素材 (画像 50・動画 10・音声 10) を受け付け、30 以上の言語・方言に対応する。
- **なぜ重要か**: 人物・声・場所を固定して 45 秒の一貫した映像を作れるため、経営者を装う動画を使ったビデオ会議の詐欺や、本人確認の動画の偽造の質が上がる。顔と声の照合に頼る本人確認の手順は、見直す前提で見ておきたい。
- 出典: [PR Newswire (fal)](https://prnewswire.com/news-releases/fal-launches-alibabas-happywan-ai-video-model-302959545.html)

### [2026-12-07] Anthropic の Amodei CEO、2024 年に SB 1047 をめぐり投資家から「マフィアのような脅し」を受けたと明かす
- **何が起きたか**: Anthropic の Dario Amodei CEO は X で、2024 年にカリフォルニア州の AI 安全法案 SB 1047 に全面的に反対するよう、ある投資家から「マフィアのような」脅しを受けたと書いた。あわせて、厳しすぎる法案を推した AI 安全の推進派が、規制に反対する勢力の結集を招いたとも批判した。
- **なぜ重要か**: Anthropic は事前学習の延期 (11/30 既報) などで規制を求める側に立つ。最先端の AI に関する州の規制 (事前のリスク試験・停止の仕組み・監査) の行方は、AI 製品の脆弱性の開示の義務にも響くので、業界内の対立の構図として押さえておきたい。
- 出典: [The Decoder](https://the-decoder.com/anthropic-ceo-amodei-says-an-investor-used-mafia-style-threats-to-fight-state-safety-rules/)

### [2026-12-07] Tesla と SpaceX (xAI を統合済み) の合併交渉が決裂。評価額で折り合わず
- **何が起きたか**: Tesla は規制当局への届け出で、SpaceX との統合の交渉を評価額などで合意できずに打ち切り、10 月に設けた特別委員会を解散したと明らかにした。SpaceX は 2 月に xAI を統合し、6 月に上場している。
- **なぜ重要か**: Grok と Grok Build (旧 Cursor) を持つ SpaceX 側と、Tesla の AI・ロボティクスの部門は別会社のまま続く。開発ツールとしての Grok Build の扱い (データの取り扱い・ベンダー評価) を見直す必要は当面ない。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/07/tesla-spacex-call-off-merger-over-disagreements-on-valuation/)

### [2026-12-06] バイブコーディングの「Anything」がサービスを終了。12/11 に編集機能、2027-01-04 にホスティングを停止
- **何が起きたか**: 評価額 1 億ドルで資金を集めた米スタートアップ Anything は、AI でアプリを作るサービスを終えると利用者に通知した。12/11 にエディターを、2027-01-04 にホスティングを止め、3/4 以降にコード・DB・資産を削除する。移行先として Replit を勧め、コード・DB・資産・シークレットを 1 つの ZIP で書き出せるとしている。
- **なぜ重要か**: 「シークレットも ZIP で書き出せる」ことは、移行の途中で API キーや DB の資格情報が手元や別の基盤に散らばることを意味する。顧客のアプリが Anything で作られていた場合は、移行後の鍵の再発行と旧ドメインの乗っ取り (失効後の再登録) を確認したい。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/06/vibe-coding-startup-anything-shuts-down-its-ai-app-builder-a-year-after-reaching-100m-valuation/)

### [2026-12-07] [続報] 国内: 富士通の国産 LLM「Kozuchi PHOTON 35B A3B」、開発者が「蒸留は一切行っていない」と説明
- **何が起きたか**: 富士通の人工知能研究所の研究ディレクター市川佑馬氏は X で、12/4 に発表した Fujitsu Kozuchi PHOTON 35B A3B について蒸留を否定し、「3B 規模のモデルで学習データを選別した」と説明した。富士通によると、26 種のベンチマークの平均は 56.5% (Gemma 4 26B A4B は 37.6%)、開発期間は約 2 カ月で、Sonic MoE の改良とデータ混合比の最適化で学習速度を 3 倍以上にしたという。[続報] の新事実は、蒸留を否定したことと学習の手法の説明。
- **なぜ重要か**: 他社のモデルの出力で学習していれば、元のモデルの利用規約の違反や、元のモデルの安全性の弱点を受け継ぐ恐れがある。国産モデルを社内で選ぶ際は、学習データの出所の説明が評価の材料になる。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/07/2000003769/)

### [2026-12-07] 国内: ITmedia、Sarashina・PLaMo・LLM-jp など国産 AI と複数の ASR を組み合わせた「発言の裏取りチェッカー」を試作
- **何が起きたか**: ITmedia AI+ の記者は、日本ファクトチェックセンターが NotebookLM (Gemini) の抽出結果から実在しない発言を記事にした件を受け、SB Intuitions の Sarashina の ASR など国産のモデルを含む複数の音声認識エンジンの結果を突き合わせて発言を確かめる仕組みを試作した。記者によると、Gemini は 1 時間程度の音声では 30 分を過ぎたあたりから発言の抜けや捏造が出て、SRT 形式で出力させてもタイムスタンプ自体が捏造されるという。
- **なぜ重要か**: 会議や通話の文字起こしを証跡やインシデント対応の記録に使う場合、長い音声では LLM の捏造が混じる前提で、別のエンジンとの突き合わせや原音との照合を手順に入れる必要がある。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/07/2000003768/)

## AI セキュリティ

### [2026-12-07] CrowdStrike: LLM の支援を受けた攻撃者が Apereo CAS を 3 組織で侵害し、MFA の TOTP シード約 9,000 件と SAML 署名鍵を窃取
- **何が起きたか**: CrowdStrike は、人間が指示を出す LLM エージェントを使った単独の攻撃者が、2026-10-04〜09 に米物流企業と保険会社 2 社のシングルサインオン基盤 Apereo CAS を侵害したと公表した。侵入口は、9 月に修正されたが CVE が採番されていない未認証の SpEL インジェクション (ログイン画面にテーマのヘッダーを細工して送るだけで RCE) とみられる。攻撃者は Oracle の MFA の DB から TOTP シード約 9,000 件、Kerberos の keytab、SAML の署名鍵、OAuth/JWT の署名鍵を持ち出した。3 件目では独自の暗号クラスを 6 分未満で解析し、74 分のセッションでサービスアカウント 6 つを Kerberoast した。
- **なぜ重要か**: CVE が無い修正は脆弱性管理のツールに出てこず、パッチが漏れやすい。診断や資産の棚卸しでは CAS の版を直接確かめたい。TOTP シードと SAML 署名鍵が盗まれると、パスワードを変えても MFA と SSO を偽造され続けるので、シードの再発行と署名鍵の交換が必須になる。
- 出典: [CrowdStrike](https://www.crowdstrike.com/en-us/blog/crowdstrike-observed-llm-assisted-campaign-against-apereo-cas/) / [The Hacker News](https://thehackernews.com/2026/12/ai-assisted-hacker-breaches-apereo-cas.html) / [CyberScoop](https://cyberscoop.com/crowdstrike-apereo-hacks-open-source-ai-tools/)

### [2026-12-07] MCP の Jira / Confluence 用サーバー「mcp-atlassian」に 4 件: 添付ファイルの URL と `icon_url` の SSRF (CVE-2026-145373 / CVE-2026-77245、CVSS 4.0 で 8.7)、JQL インジェクション、保存型 XSS
- **何が起きたか**: mcp-atlassian は 0.22.0 より前の版で 4 件を修正した (GHSA-6rrj-86cw-gg9j)。添付ファイルを取得するツールが攻撃者の URL をそのまま取りに行く SSRF (CVE-2026-145373)、Jira の課題やプロジェクトの `icon_url` をサーバー側で取得する SSRF (CVE-2026-77245)、入力を連結した JQL のインジェクション (CVE-2026-145476、細工した Confluence のページの LLM への指示から誘導できる)、Confluence に書き込む内容を無害化しない保存型 XSS (CVE-2026-145477) の 4 件。
- **なぜ重要か**: 「ページに仕込んだ指示 → エージェントがツールを呼ぶ → SSRF でクラウドのメタデータを取る / JQL で範囲外のチケットを読む」という間接プロンプトインジェクションの典型の連鎖が CVE になった。社内で MCP サーバーを使う環境の診断では、ツールの引数の URL・クエリを LLM が決める箇所を、SSRF と注入の試験の対象にしたい。
- 出典: [GitHub Advisory GHSA-6rrj-86cw-gg9j](https://github.com/sooperset/mcp-atlassian/security/advisories/GHSA-6rrj-86cw-gg9j) / [修正コミット](https://github.com/sooperset/mcp-atlassian/commit/b041733473f95119dd539542a43c280737a8e460) / [NVD CVE-2026-145373](https://nvd.nist.gov/vuln/detail/CVE-2026-145373)

### [2026-12-06] [続報] LiteLLM にさらに 4 件: Azure Entra ID のパラメーターからマスターキーが漏れる (CVE-2026-145671、8.3)、ハッシュをそのまま送るログイン (CVE-2026-145676、8.6) ほか
- **何が起きたか**: 既報の未認証ファイル読み取り (CVE-2026-145672) と同じ日に、BerriAI LiteLLM の別の 4 件が公開された。リクエスト本文の禁止リストに Azure Entra ID の資格情報のパラメーターが漏れており、`client_id` に環境変数の参照を入れると、Entra のエラーメッセージに `LITELLM_MASTER_KEY` などが出る (CVE-2026-145671、GHSA-2rwg-2wh4-7c4f)。ソルトのない SHA-256 のパスワードハッシュを `/user/info` などで取得し `/v2/login` にそのまま送ると他人としてログインできる (CVE-2026-145676、GHSA-69x8-hrgq-fjj8)。ほかに、未認証の `/sso/debug/callback` の反射型 XSS (CVE-2026-145674) と、`/key/info` で他のチームの仮想キーの情報が読める欠陥 (CVE-2026-145675) がある。[続報] の新事実は、この 4 件の CVE。
- **なぜ重要か**: LLM のプロキシはすべてのプロバイダーのキーを集めた「金庫」なので、認証済みの一般ユーザーからマスターキーに届く経路は致命的になる。修正版の系列が複数に分かれているため、版の確認は系列ごとに行いたい。診断では、環境変数を参照する書き方をパラメーターに入れてエラー文に出ないかを確かめる方法が使える。
- 出典: [GHSA-2rwg-2wh4-7c4f](https://github.com/BerriAI/litellm/security/advisories/GHSA-2rwg-2wh4-7c4f) / [GHSA-69x8-hrgq-fjj8](https://github.com/BerriAI/litellm/security/advisories/GHSA-69x8-hrgq-fjj8) / [GHSA-hhww-mrg2-969h](https://github.com/BerriAI/litellm/security/advisories/GHSA-hhww-mrg2-969h) / [GHSA-4xm2-x5g5-wc8q](https://github.com/BerriAI/litellm/security/advisories/GHSA-4xm2-x5g5-wc8q)

### [2026-12-06/07] エージェント基盤の認可の欠陥: Pydantic AI がクライアントから送られたツール呼び出しを実行 (CVE-2026-142786)、MCP の URL の資格情報を画面へ漏らす (CVE-2026-142788)、Repowise は `base_url` で LLM のキーを抜かれる (CVE-2026-146595)
- **何が起きたか**: Pydantic AI 2.27.0〜2.57.0 の Vercel AI / AG-UI アダプターは、履歴の整理の順序の誤りにより、モデルへの要求なしにクライアントが送ったツール呼び出しを実行する (CVE-2026-142786、GHSA-5pfm-2g3g-gh85、2.58.0 で修正)。2.57.0〜2.60.0 未満では、MCP サーバーの URL の最後のパスに含まれる資格情報が、フロントエンドのイベントと履歴に出る (CVE-2026-142788、GHSA-mgmv-r532-pg36)。Repowise 0.57.0〜0.63.0 では、リポジトリ単位のトークンで `base_url` を攻撃者のホストに変え、検証用の API を呼ぶと、運用者の OpenAI / Anthropic のキーが Bearer ヘッダーで送られてくる (CVE-2026-146595)。Builderz Labs Mission Control 2.4.0 未満でも、あるエージェントの API キーで別のエージェントのファイルや記憶を読み書きできた (CVE-2026-145604、GHSA-m853-89x5-hc89)。
- **なぜ重要か**: どれも「モデルが決めたはず」「同じワークスペースだから」という思い込みからの認可漏れで、診断で再現しやすい型になっている。チャットのフロントエンドから `tool_call` を直接送る、`base_url` を自分のサーバーに向ける、エージェントの ID を差し替えるという 3 つの手は、エージェントのアプリの診断の確認項目に加えたい。
- 出典: [GHSA-5pfm-2g3g-gh85](https://github.com/pydantic/pydantic-ai/security/advisories/GHSA-5pfm-2g3g-gh85) / [GHSA-mgmv-r532-pg36](https://github.com/pydantic/pydantic-ai/security/advisories/GHSA-mgmv-r532-pg36) / [NVD CVE-2026-146595](https://nvd.nist.gov/vuln/detail/CVE-2026-146595) / [GHSA-m853-89x5-hc89](https://github.com/builderz-labs/mission-control/security/advisories/GHSA-m853-89x5-hc89)

### [2026-12-06/07] モデルを読み込むだけでコード実行: 医療 AI の MONAI は `weights_only=True` でも MMAR のチェックポイントから RCE (CVE-2026-145614、8.7)
- **何が起きたか**: MONAI 1.6.2 より前の `monai.apps.mmars.load_from_mmar()` は、信頼できないチェックポイントの `train_conf` にある `path` と `args` で指定された呼び出し可能なものを、制限なく import して実行する。`subprocess.Popen` を指定すれば、`torch.load(weights_only=True)` で読み込んでいてもコマンドが動く (CVE-2026-145614、GHSA-4724-w94g-2rfp)。同じ版では、Auto3DSeg の YAML の値の空白から torchrun の引数を注入できる欠陥 (CVE-2026-145612) も直った。12/7 には chessimg2pos の `torch.load(weights_only=False)` による pickle の RCE (CVE-2026-146661) も公開された。
- **なぜ重要か**: 「weights_only=True なら安全」は重みの pickle の話だけで、設定ファイルからクラスを生成する仕組み (Hydra や MONAI の bundle の型) には効かない。モデルの持ち込みを審査するときは、重みと一緒に読む設定ファイルの `_target_` / `path` も確かめたい。
- 出典: [GHSA-4724-w94g-2rfp](https://github.com/Project-MONAI/MONAI/security/advisories/GHSA-4724-w94g-2rfp) / [GHSA-9hf8-cr88-f7wg](https://github.com/Project-MONAI/MONAI/security/advisories/GHSA-9hf8-cr88-f7wg) / [GHSA-cf47-mghr-36f7](https://github.com/mdicio/chessimg2pos/security/advisories/GHSA-cf47-mghr-36f7)

### [2026-12-06] [続報] ARTEX を逆に攻撃するハニーポット「ArtexPot」: 平均 3 分未満、最短 27 秒で攻撃側の環境で RCE (NebuSec)
- **何が起きたか**: NebuSec は、攻撃用の AI フレームワーク ARTEX 0.3.15 の 3 つの設計上の弱点を突くハニーポット 7 種「ArtexPot」を公開した。弱点は、エージェントへの指示が攻撃のことしか書いておらず標的側の悪意あるファイルを警戒しないこと、LLM の API キーや署名鍵を持つ root のコンテナが外向きの通信を無制限にできること、並列のエージェントが警告を共有しないこと。BleepingComputer によると、平均 3 分未満 (最短 27 秒) で攻撃者の環境でコードを実行でき、公開での運用では別の正体不明のペンテスト用フレームワークにも効いたという。[続報] の新事実は、反撃用のツールの公開と、実際の攻撃側への有効性の数値。
- **なぜ重要か**: 自動化されたペンテストのエージェントは、標的が返す内容を信じて処理してしまう。自社で AI のペンテストのツールを使う場合も同じ弱点があり、診断の対象からプロンプトインジェクションや悪意あるファイルを返されると、診断側のキーや過去の結果が漏れうる。診断用のエージェントは隔離し、外向きの通信を制限したい。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/artexpot-honeypot-exploits-artex-ai-flaws-to-hack-back-attackers/)

### [2026-12-06/07] [続報] NSA、AI による暗号研究の一時停止を Google・OpenAI・Anthropic に要請。研究者のセキュリティクリアランスの義務化も検討 (Reuters / Axios 報道)
- **何が起きたか**: Reuters と Axios によると、NSA は Anthropic・OpenAI・Google から暗号の研究の報告を受け、各社に AI を使った暗号研究の一時停止を求め、Anthropic と OpenAI は停止した (Google は 11 月に事実上停止)。NSA はさらに、研究者にセキュリティクリアランスを義務づける案、商用 AI の利用者が暗号の弱点を探すことを制限する案、重要な発見を NSA が先に確認する仕組みを検討しているという。並行して、楕円曲線の安全性が N/2 ビットから N/3 ビット (P-256 で約 85 ビット) に下がる攻撃があるとの観測が暗号研究者の間で広まっている (未確認)。[続報] の新事実は、研究の停止の要請と規制の検討。
- **なぜ重要か**: 商用 AI で暗号の弱点を探すこと自体が規制の対象になれば、暗号の実装の診断で AI を使う業務にも制約がかかりうる。P-256 の不信任 (Chrome は 2027-03-15 から、既報) と合わせ、TLS 証明書・JWT (ES256)・SSH の鍵で P-256 を使っている箇所の棚卸しを先に進めておきたい。
- 出典: [GIGAZINE](https://gigazine.net/news/20261207-nsa-ai-cryptography/) / [The Decoder](https://the-decoder.com/us-intelligence-wants-new-limits-on-ai-research-that-could-one-day-help-crack-the-internets-encryption/) / [GIGAZINE (N/3 ビットの噂)](https://gigazine.net/news/20261207-encryption-breached/)

### [2026-12-07] Linux カーネル、「AI による報告」が相次いだ IPv6 の古いソケットオプション `IPV6_ADDRFORM` を削除し CVE-2026-143466 (7.8) に。LLM のレビューで見つけた maple_tree のバグも CVE に
- **何が起きたか**: Linux カーネルは、1997 年の RFC 2133 で入り 1999 年に RFC から消えた `IPV6_ADDRFORM` を、「最近 AI による報告が多数寄せられ、正しく直すと TCP/UDP の高速な経路を大きく変える必要がある」として、直さずに機能ごと削除した (CVE-2026-143466、CVSS 3.1 で 7.8)。同じ日に、「LLM のレビューで見つけた 2 件」とされる maple_tree の RCU 読み取り側の NULL 参照の修正 (CVE-2026-143581) も CVE になった。
- **なぜ重要か**: AI による大量の報告への対応として「直す」より「古い機能を捨てる」判断が CVE として出てきた。`IPV6_ADDRFORM` に頼る古いアプリは動かなくなるので、更新前の互換性の確認が要る。CVE の件数が増える要因として、この種の CVE の多さを前提に優先順位をつけたい。
- 出典: [NVD CVE-2026-143466](https://nvd.nist.gov/vuln/detail/CVE-2026-143466) / [kernel.org stable のコミット](https://git.kernel.org/stable/c/31c5ea8a3296e1486ac34bccea452bfe8c0bb1f9) / [NVD CVE-2026-143581](https://nvd.nist.gov/vuln/detail/CVE-2026-143581)

## セキュリティニュース

### [2026-12-07] 悪用中: Exchange Server の OWA にゼロデイの XSS (CVE-2026-145693)。CISA が 12/7 に KEV へ追加 (期限 12/10)
- **何が起きたか**: Microsoft が悪用を確認したオンプレ Exchange の OWA の XSS。修正は未提供で、CVE-2026-42897 と同じ緩和策を案内している。詳細は「今日の深掘り」を参照。
- **なぜ重要か**: **悪用を観測済み、公開 PoC は無し**。認証不要でメールを送るだけで届く。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/microsoft-warns-of-exchange-server-zero-day-exploited-in-attacks/)

### [2026-12-07] HashiCorp の GitHub が侵害され、リリースの署名鍵や Terraform Registry のトークンが盗まれた恐れ (Aikido)
- **何が起きたか**: Aikido によると、12/5 に HashiCorp のボットアカウント 2 つ (`hc-github-team-secure-vault-core` / `hashibot-web`) が 12 のリポジトリにブランチを push した。悪意のある GitHub Actions のワークフローと Go のテストで、CI/CD のシークレットとクラウドの ID トークンを盗んでいた。少なくとも Vault、Packer、Terraform の AWS / Google / Azure プロバイダー、開発者ポータルの 6 リポジトリから認証情報が持ち出された。対象は本番とステージングのリリース鍵、署名サービスの認証情報、Artifactory のトークン、Terraform Registry の同期用トークン、Vercel の API トークンなど。攻撃者は Base64 や 16 進数に変換してシークレットのマスキングをかわし、公開のジョブログに書き出していた。報道の時点で HashiCorp と IBM は声明を出していない。
- **なぜ重要か**: **改ざんしたリリースの配布はまだ確認されていない** (Aikido は、デフォルトブランチ、リリース、本番サイトに悪意のあるコードは無いとしている)。ただし署名鍵が盗まれたなら、**正しく署名されていても信用できない**。Terraform のプロバイダーの署名検証は、鍵が漏れれば守りにならない。HashiCorp が鍵の入れ替えを確認するまでは、バージョンを固定し、`.terraform.lock.hcl` を残し、自動の更新を止める。ボットアカウントと PR から動くワークフローは、CI/CD の診断で重点的に見る。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/hashicorp-github-breach-exposes-keys-used-to-publish-software/) / [The Register](https://www.theregister.com/security/2026/12/07/hashicorps-keys-to-the-kingdom-allegedly-nicked-in-github-raid/5314969)

### [2026-12-07] TeamViewer、認証なしで遠隔コード実行に至る脆弱性の連鎖 (CVE-2026-125690、最大の深刻度) を修正
- **何が起きたか**: TeamViewer は、TeamViewer Remote、Tensor、ONE のクライアントにある脆弱性の連鎖 (CVE-2026-125690) を修正し、すぐに更新するよう呼びかけた。認証も利用者の操作も要らず、ネットワーク越しにコードを実行できる。報告はバグバウンティ経由で、技術的な詳細は公開していない。サーバー側にも対策を入れ、修正前の端末は「過去に接続したことのある相手」からしか接続を受けないようにした。DEX、Frontline、Engage は対象外。
- **なぜ重要か**: **悪用と公開 PoC は確認されていない** (TeamViewer による)。それでも、遠隔操作ツールは侵入やランサムウェアでよく使われ、管理の外で入れられた端末も多い。サーバー側の対策は「既知の相手」からの攻撃を止めない。端末の棚卸しで TeamViewer のバージョンを洗い出し、すぐに更新できない端末ではサービスを止める。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/teamviewer-urges-customers-to-patch-max-severity-rce-chain/) / [The Register](https://www.theregister.com/security/2026/12/07/max-severity-teamviewer-bug-chain-gives-attackers-rce-patch-now/5315077)

### [2026-12-07] 韓国の LG Energy Solution がサイバー攻撃で世界の全工場を停止。15 拠点のうち 7 拠点が再開し、LG CNS でも VDI への侵入の疑い
- **何が起きたか**: EV 用電池大手の LG Energy Solution は、12/6 (日) の未明に攻撃を検知し、韓国と海外のネットワークを止めて生産を全面的に中断した。12/7 の規制当局への届け出で、点検を終えた工場から順に生産を再開すると説明した。15 の製造拠点のうち 7 拠点 (すべて米国) が再開した。韓国の報道はランサムウェアとみているが、会社は認めていない。また、グループの IT サービス会社 LG CNS も、自社が運用する VDI への侵入の兆候を 12/6 に検知したと 12/7 に公表した。
- **なぜ重要か**: 製造業の「予防のための全停止」の規模を示す例で、売上への影響を会社はまだ評価中。侵入の経路は公表されていない。グループの IT 会社でも同時に侵入の疑いがあるため、共通の委託先や VDI を経由した横展開の可能性を今後の続報で確かめたい。
- 出典: [The Record](https://therecord.media/lg-energy-cyberattack-factories) / [The Register](https://www.theregister.com/cyber-crime/2026/12/07/lg-battery-biz-pulls-plug-on-factories-worldwide-after-cyberattack/5314932)

### [2026-12-07] Telegram に「音声メッセージを再生するだけ」で遠隔コード実行できる欠陥。iOS / Android / デスクトップの全版が対象で、修正済み
- **何が起きたか**: FearsOff の CTO の Kirill Firsov 氏は 12/7、Telegram の音声メッセージを 1 回再生するだけでコードを実行できる欠陥を公表し、macOS で電卓が起動する動画を X に投稿した。修正前のすべての版 (iOS、Android、デスクトップ) が対象という。Telegram は報告を確認し、修正を配布した。CVE 番号、対象の版の一覧、技術的な詳細はまだ公開されていない。
- **なぜ重要か**: **公開の PoC コードは無い** (動画のみ)、**悪用の報告も無い**。ただし、グループやチャンネルに音声を投げるだけで届き、メディアの自動ダウンロードが有効ならファイルは先に端末に入る。研究者は詳細を追って公開すると言っているので、公開後に PoC が出る前提で、全端末を最新にしておく。
- 出典: [Cyber Security News](https://cybersecuritynews.com/telegram-voice-message-flaw/) / [GBHackers](https://gbhackers.com/telegram-rce-vulnerability/)

### [2026-12-06/07] 韓国の NHN Cloud、NVIDIA の GPU ドライバーの脆弱性を突かれ光州のデータセンターに侵入される。ハイパーバイザーにマルウェア
- **何が起きたか**: NHN Cloud は 12/6 の告知で、攻撃者が NVIDIA の GPU ドライバーの脆弱性を悪用してコンテナに侵入し、光州のデータセンターに入ったと認めた。調査では、一部のハイパーバイザーでマルウェアが見つかり、顧客の仮想サーバーが外部と通信した形跡もあった。最初の試みは 11/29 の 5:25 ごろ。会社は IOC として 2 つの IP (84.32.70.155 / 66.165.226.43) を示し、顧客にこれらとの通信が無いか確かめるよう求めた。個人情報の漏えいはまだ確認されていない。
- **なぜ重要か**: **実際の悪用** (ドライバーの版と CVE はまだ公表されていない)。GPU を共有するクラウドで、コンテナからハイパーバイザーまで破られた例になる。GPU のコンテナランタイムやドライバーの修正 (過去には NVIDIA Container Toolkit の CVE-2024-0132 / CVE-2025-23266 があった) を、マルチテナントの隔離の前提として見直す必要がある。一次情報は韓国語の告知と報道で、詳細は続報を待つ。
- 出典: [GBHackers](https://gbhackers.com/hackers-exploit-nvidia-gpu-driver-vulnerability/)

### [2026-12-07] Google の「Formbox」に SSTI と `eval` の組み合わせで RCE。研究者に 7 万 5,000 ドルの報奨金
- **何が起きたか**: オーストリアの研究者 Simon Koeck 氏は 12/7、Google のフォームサービス「Formbox」(App Engine 上で動く) でコードを実行できた経緯を公開し、Google から 7 万 5,000 ドルを受け取った。きっかけは、YouTube のブログの CSP に載っていたフォームの送信先の URL。エラーページは HTML をエスケープしていたが、送信した回答を Django のテンプレートとして評価していた (SSTI)。さらに、保存されたフォームの定義を Python の `eval` に通していたため、DB への書き込みがコード実行につながった。クラウドの認証情報にも届いたと報じられている。
- **なぜ重要か**: 修正済みで、Google のサービスの内部の話。それでも、**CSP の許可リストから隠れた資産を見つける**偵察の手法と、「HTML のエスケープは正しくてもテンプレートとしては評価される」場合の確かめ方は、そのまま診断に使える。Django のテンプレートでも、SSTI は別の欠陥と組み合わせると RCE になりうる。
- 出典: [The Register](https://www.theregister.com/security/2026/12/07/google-pays-75k-bounty-for-executing-code-in-feedback-forms/5315091) / [Cyber Security News](https://cybersecuritynews.com/google-formbox-rce-vulnerability/)

### [2026-12-07] Apache Submarine に認証の不備 (CVE-2026-129817、CVSS 9.8)。プロジェクトは引退済みで、修正は出ない
- **何が起きたか**: Apache は、機械学習の基盤 Submarine の全版にある認証の不備 (CVE-2026-129817、9.8) を公表した。API の認可の規則を迂回し、許されていない操作ができる。報告者は Gjoko Krstic 氏。Submarine は 2024 年 7 月に Apache Attic に移っており、修正は出さない。Apache は、公開範囲を信頼できる利用者に絞ること、API のログを調べること、Kubeflow / MLflow / Ray / KServe などへの移行を勧めている。
- **なぜ重要か**: **悪用と公開 PoC は未確認** (EPSS は 0.019、パーセンタイルは 80%)。修正が来ないので、外部に公開されたインスタンスは残っている限り狙われる。Kubernetes や YARN の上の ML 基盤を診断するときは、引退したプロジェクトが残っていないかを資産の棚卸しで確かめる。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/apache-warns-of-critical-98-rated.html)

### [2026-12-06] 南アフリカの Transnet、港のターミナルの運用システム NAVIS でマルウェアを検知。5 つのコンテナターミナルで不可抗力を宣言
- **何が起きたか**: 国営物流会社 Transnet の港湾部門 Transnet Port Terminals (TPT) は、12/4 (金) に運用システムの 1 つでマルウェアを検知し、ターミナル運用システム NAVIS を予防のために切り離した。12/6 (日) には、国内 5 つのコンテナターミナルすべてについて不可抗力 (force majeure) を宣言した。停止の期間は示していない。
- **なぜ重要か**: Transnet は 2021 年 7 月にもランサムウェアで港の業務が止まり、不可抗力を宣言している。港の TOS (ターミナル運用システム) は物流の単一障害点になりやすい。ダーバン港は南部アフリカの物流の要で、影響は荷主や海運会社にも広がる。
- 出典: [Security Affairs](https://securityaffairs.com/204834/cyber-crime/transnet-declares-force-majeure-after-cyber-incident-disrupts-south-african-ports.html)

### [2026-12-06] 米保険大手 Liberty Mutual、委託先経由の侵害を調査。新しい恐喝グループ「Redwire」が顧客に直接メールを送り、家の写真 25 万 7,000 枚を公開と主張
- **何が起きたか**: 新しい恐喝グループ Redwire は 12/4 (金)、Liberty Mutual の顧客に直接メールを送り、保険の記録 16 万 5,014 件と、家の査定 (home-scan) で撮った室内・外観・屋根の写真 25 万 7,063 枚、計 47GB をリークサイトで公開したと主張した。Liberty Mutual は、住宅保険の請求で顧客が写真を送るのに使う外部の委託先が関わる事案を調査中だと認めた。
- **なぜ重要か**: 被害者に直接連絡して圧力をかける恐喝の手口で、家の中の写真のように暗号化では守れない種類のデータが狙われている。委託先の写真のアップロード基盤は、保険会社の診断の対象から漏れやすい。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/liberty-mutual-investigates-data-breach-after-hackers-email-customers/)

### [2026-12-07] 国連難民高等弁務官事務所 (UNHCR) の難民の健康情報システムが侵害され、11 か国の 66 万人に影響
- **何が起きたか**: UNHCR は 12/4 (金) の声明で、難民の保健・栄養を管理する Integrated Refugee Health Information System (iRHIS) が脆弱性を突かれて侵害され、バングラデシュ、ケニア、エチオピアなど 11 か国の 66 万人の個人情報が漏えいしたと発表した。そのうち 14 万人は、健康や受けた治療の情報も含む。攻撃の時期と攻撃者は分かっていない。
- **なぜ重要か**: 社会的に弱い立場の人々の要配慮情報が大量に漏れた事案。突かれた脆弱性の詳細 (製品や CVE) は公表されていない。人道支援の機関の Web 基盤は、診断の予算が限られがちな領域の典型例になる。
- 出典: [The Record](https://therecord.media/unhcr-says-660000-impacted-data-breach-refugees)

### [2026-12-07] [続報] DoorDash の流出、Have I Been Pwned が 2 億 7,390 万件のメールアドレスを確認。「The Cabal」が犯行を主張
- **何が起きたか** (前回からの変化): Have I Been Pwned (HIBP) は、DoorDash から流出したとされるデータに含まれる、重複を除いたメールアドレス 2 億 7,390 万件を確認した。過去の流出の使い回しではないことも検証し、うち約 1 億 2,050 万件は HIBP にとって新出だった。新しいランサムウェアのグループ「The Cabal」が 12/4 に犯行を主張し、6.9 百万行のサンプルを公開して、3 億件超の消費者の記録を持っていると主張している。DoorDash は件数を公表していない。
- **なぜ重要か**: 会社の通知 (12/3) より規模がはるかに大きい可能性が出てきた。名前、電話番号、配達先の住所がそろっているので、配達を装うフィッシングやスミッシングに使われる恐れが高い。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/doordash-hack-allegedly-exposed-274-million-email-addresses/) / [The Register](https://www.theregister.com/security/2026/12/07/doordash-data-haul-tops-273m-email-addresses/5314992)

### [2026-12-07] インド系の Patchwork、パキスタンの政府や通信会社など 123 組織を BADNEWS で狙うスパイ活動 (Group-IB)
- **何が起きたか**: Group-IB によると、インドとつながる APT の Patchwork (Dropping Elephant / Quilted Tiger など) が、パキスタン、中国、スリランカの 123 組織にスピアフィッシングを仕掛けた。主な標的はパキスタンの政府機関、通信会社、ISP。乗っ取った正規のメールボックスから送り、本物の内部文書 (China Mobile の子会社 Zong の光回線の障害報告など) をおとりに使っている。ほぼすべての事案で、DLL サイドローディングからバックドアの BADNEWS を入れていた。
- **なぜ重要か**: **実際の攻撃** (既知のツールによる)。正規の取引先から本物の文書が届く形なので、送信元の評判だけでは見抜けない。BADNEWS のほか、Brute Ratel C4、Quasar RAT、Android の VajraSpy なども使っている。DLL サイドローディングの検知を見直すときの材料になる。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/patchwork-hackers-target-123.html)

### [2026-12-07] FBI とタイ警察が「Operation Blackout」の 3 回目で特殊詐欺の拠点を摘発。54 人を逮捕し、暗号資産 860 万ドルを凍結
- **何が起きたか**: FBI、タイ警察、Silent Push、Meta などは、バンコクを拠点に「Disruption Week」を実施した。FBI の Kash Patel 長官によると、タイと台湾で 54 人を逮捕し、暗号資産 860 万ドルを凍結し、主にミャンマーの詐欺拠点 45 か所に大きな影響を与えた。Silent Push は、4,036 ドメインのうち稼働中の IP を 46% 減らし、優先度の高い 2,874 の IP を遮断したという。
- **なぜ重要か**: 逮捕だけでなく、回線やインフラを断つことで「すぐには再開できない」影響を狙っている。Operation Blackout の 3 回目の作戦で、東南アジアの詐欺拠点への国際的な取り締まりが続いている。
- 出典: [CyberScoop](https://cyberscoop.com/fbi-silent-push-operation-blackout-scam-centers-bangkok/)

### [2026-12-06/07] Ethereum Foundation、楕円曲線「BN254」を「古典計算機に対しても安全ではない」と扱うよう警告。Tornado Cash の利用者に資金の引き出しを推奨
- **何が起きたか**: Ethereum Foundation の Justin Drake 氏と Antonio Sanso 氏は 12/6 (日) のブログで、BN254 を「量子でない古典的な攻撃者に対しても安全ではないものとして扱うべきだ」と書いた。BN254 は Ethereum の precompile で使われ、Groth16 / PLONK などの zk-SNARK の検証を支えている。両氏は、Tornado Cash の利用者に「慌てず数週間のうちに」引き出すよう勧めた。Railgun や Privacy Pools も BN254 を使っている。前の週の、AI による暗号解読の進展の公表を受けたもので、攻撃の手法は公開されていない。
- **なぜ重要か**: **公開された攻撃手法や悪用は無い**。それでも、証明を偽造できれば、プライバシーのプロトコルやブリッジから不正に引き出せる。普通のウォレットの署名 (secp256k1) は対象外。スマートコントラクトの監査では、ペアリングの曲線への依存を棚卸しする必要がある。AI による暗号解読の話題 (AI の章) と関係するので、重複に注意。
- 出典: [The Register](https://www.theregister.com/security/2026/12/07/ethereum-foundation-flags-bn254-as-insecure-and-urges-tornado-cash-withdrawals/5314941)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-06 (JST) 以降 (NVD の published が 2026-12-05T15:00Z 以降) / 修正コミット公開済み or バグクラスが言語化可能なものを優先。CISA KEV の 12/5〜12/8 の追加は Exchange の 1 件のみ。EPSS は公開直後のため多くが未算出。GHSA 自体の公開日は API が取得できず、NVD / OSV の日付で判定した。AI / MCP 系の CVE は「AI セキュリティ」に掲載。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|---|---|---|---|---|---|
| CVE-2026-145693 | Microsoft Exchange Server（MSRC 記載の各 CU。NVD 公開 12-07） | CWE-79 / 9.3 | 未認証の入力が Exchange の Web 画面（OWA 系とみられる）で無害化されずに出力される → 格納/反射 XSS によるなりすまし（spoofing） | [MSRC](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-145693)（commit 不明・クローズドソース） | **KEV（2026-12-07 追加）**、in-the-wild。EPSS 未収録 |
| CVE-2026-146633 / GHSA-gqxr-rwq8-hvrq | supertokens-golang < 0.26.1（NVD 公開 12-07） | CWE-287 / 8.6 | `oauth2_GetUserInfo` が id_token の署名だけを検証して `aud` を検証しない → 攻撃者の OAuth クライアント宛てに IdP が発行した被害者の id_token を `/auth/signinup` に渡す → アカウント乗っ取り | [diff](https://github.com/supertokens/supertokens-golang/commit/7062b6046f38d1a20c77c589d97897580311a8c2) | OIDC 仕様レベル（aud 未検証）。advisory にエクスプロイト手順あり |
| CVE-2026-146634 / -146635 / -146636 (GHSA-j9qp-rxcc-p53p ほか) | supertokens-node < 22.1.2 / 23.1.1 / 24.0.4、supertokens-python < 0.29.3 / 0.30.4 / 0.31.4、supertokens-golang < 0.26.1（12-07） | CWE-601 / 8.6 | Apple の form_post コールバック `appleRedirectHandlerPOST` が署名のない `state` 内の `frontendRedirectURI` をそのまま信用してリダイレクトする → code と id_token が攻撃者ホストへ送られる → ATO | [node](https://github.com/supertokens/supertokens-node/commit/e1907c925bfda240efbf7a80a64681b207c69cd9) / [python](https://github.com/supertokens/supertokens-python/commit/633ccae0baa6dc52032b3a3c7d08e04fb9afb835) / [go](https://github.com/supertokens/supertokens-golang/commit/37e2e13cc80a1380f7a884e49efa345ac94ff44d) | 3 言語の SDK に同じバグ（独立実装間で横展開しやすい型） |
| CVE-2026-146588 | node-fetch ≤ 3.3.2（2.x 系も同じロジック。12-07） | CWE-200 / 8.2 | リダイレクトで機密ヘッダを残すかどうかを `isDomainOrSubdomain()` が hostname だけで判定し、port/scheme を比べない → 同じホストの別ポートへリダイレクトされると Authorization / Cookie が漏れる | [issue #1863](https://github.com/node-fetch/node-fetch/issues/1863)（commit 不明・未修正の可能性） | 利用規模が非常に大きい。Fetch 仕様の「same-origin」判定の誤実装で、ほかの HTTP クライアントにも同じ型がありうる |
| CVE-2026-145603 / GHSA-q8h8-pjjq-cq2h | Guzzle < 7.16.5 / < 8.5.4（NVD 公開 12-06。リリースは 11-20） | CWE-201 / 8.2 | 不正なプロキシ URL（%エンコードした制御文字・`@` の多重・空のホスト）を検証せずに libcurl の `CURLOPT_PROXY` へ渡す → libcurl が黙ってプロキシを無視する → 直接接続や別ホストへの送信になり、プロキシのフィルタとログを回避 | [diff](https://github.com/guzzle/guzzle/compare/7.16.4...7.16.5)（リリース間の差分。個別 commit は不明） | EPSS 0.0043。URL パーサの解釈差（Guzzle と libcurl）。libcurl をラップするほかのクライアントにも横展開できる |
| CVE-2026-141137 / GHSA-f4x4-qhcf-rrwh (+ CVE-2026-141260) | hex_core 0.19.0–<0.22.0、Hex 2.5.0–<2.8.0、rebar3 ≥ 3.27.1（12-07） | CWE-78 / 7.7 | OAuth Device Flow で受け取る `verification_uri_complete` を Windows の `cmd /c start "" URL` に渡す。`^` によるエスケープが `%OS:T=^%` の展開で末尾に `^` を生み、次の `^&` を打ち消す → 悪意のあるサーバがクライアント上でコマンドを実行 | [diff](https://github.com/hexpm/hex_core/commit/7b4ee45c8b725c786a7763732dbaae855cb8edcf) / [hex](https://github.com/hexpm/hex/commit/5520b45d53fae01a9ed45ec43f676043be281e41) / [rebar3](https://github.com/erlang/rebar3/commit/a49828a04bfa94c48cf16ab52b4b398fe258e58c) | PoC 相当の URL が advisory に記載。「cmd の caret エスケープを変数展開で回避する」手口はどの CLI にも通用する |
| CVE-2026-107469 / GHSA-jf7q-pwp8-9cg8 | Zephyr RTOS LwM2M クライアント（12-06） | CWE-863 / 7.2 | 認可の検査は CoAP リクエスト URI のパスだけに対して行う。JSON / SenML の write ハンドラはペイロードの `bn`/`n` で `msg->path` を上書きし、再検査せずに書き込む → ACL と Security Object(/0) の保護を回避 | [diff](https://github.com/zephyrproject-rtos/zephyr/commit/2bf47cedac7c5fa01bc1ed4f61f47b3d8a1167e5) | EPSS 0.0072（p55）。LwM2M 仕様レベル（composite / SenML の base name）。Wakaama・Anjay・Leshan にも横展開できる |
| CVE-2026-95650 | Eclipse Mojarra 2.3.3.102–4.0.25、4.1.0–4.1.16、5.0.0-M1–M8（12-07） | CWE-353,639 / 6.3 | Flash スコープの Cookie `csfcfc` を整合性検査のない AES/CTR で暗号化しているため、ビット反転でシーケンス番号を改ざんできる → アプリ全体で共有する Flash マップのうち他ユーザーの分を読み書きできる | [diff](https://github.com/eclipse-ee4j/mojarra/commit/5b74a8a9b87981c72af48bff261331fd093724a2) | 鍵がなくても成立。「CTR / 認証なし暗号の malleability」は暗号を使うあらゆる Cookie 実装に横展開できる |
| CVE-2026-97388 / GHSA-68x5-h4fj-7x4j | Sylius PayPalPlugin < 1.7.9 / < 2.0.11（12-07） | CWE-918 / 10.0 | 未認証の返金 Webhook が送信元を PayPal と検証せずに `resource.links[rel=up].href` を fetch し、その際にマーチャントの OAuth トークンを付ける → トークン窃取と SSRF、偽の返金で金銭被害 | [diff](https://github.com/Sylius/PayPalPlugin/commit/25e4989e7ad2360a0aa534f80ac93e6555d933b5) | CVSS 10。「Webhook の HATEOAS リンクを辿る」型は決済プラグイン全般に横展開できる |
| CVE-2026-146758 | OneDev < 17.2.5（12-07） | CWE-288 / 9.1 | `BasicAuthenticationFilter` が強制 2FA を確認しない → パスワードだけで REST API / git smart HTTP / LFS に Basic 認証でログインでき、2FA を回避 | [diff](https://github.com/theonedev/onedev/commit/8ace0d6fee81bce9fc3eeb69b90e08e07ba68fd6) | 「代替の認証経路が MFA を迂回する」型は Git ホスティング全般で再発しやすい |
| CVE-2026-145577 | SQLite < 3.54.0（NVD 公開 12-05T15:17Z = 12-06 JST） | CWE-862 / 2.0 | `INSERT INTO dst SELECT * FROM src` で転送最適化の `xferOptimization()` が使われると、SQLITE_SELECT / SQLITE_READ の authorizer コールバックを呼ばない → authorizer で拒否したテーブルを複製して読める | [diff](https://github.com/sqlite/sqlite/commit/6ae99493992cd05bcbae9734d6974d2405070593) | **PoC 公開**（Rat5ak/sqlite-authorizer-xfer-poc）。EPSS 0.0018。「最適化経路でセキュリティフックを飛ばす」型 |
| CVE-2026-124048 | Progress WhatsUp Gold < 26.1.0（12-07） | CWE-502 / 9.8 | 未認証で到達できるネットワークサービスが受け取ったオブジェクトを安全でない形でデシリアライズする → RCE | [Bulletin](https://community.progress.com/s/article/WhatsUp-Gold-Security-Bulletin-December-2026)（commit 不明） | 未認証 RCE。WUG は過去に KEV 入りした実績が多く、早期の悪用に要注意（現時点では KEV 外・EPSS 未収録） |

**今日の CVE 所感**
今日の中心は認証まわりの仕様レベルのバグです。supertokens では id_token の `aud` 未検証と、Apple form_post の未署名 `state` によるオープンリダイレクトが 3 言語の SDK に同時に見つかりました。OIDC/OAuth の RP ライブラリ（next-auth、authlib、passport 系、自前の Apple Sign-in 実装）は、同じ 2 点を優先して横展開で確認する価値があります。
HTTP クライアントの「リダイレクト時に資格情報をどこまで残すか」（node-fetch の port 無視）と「プロキシ URL の解釈差」（Guzzle と libcurl）も、undici、axios、got、requests、reqwest などで同じ型の差分を探すのに向いています。
Zephyr LwM2M の「URI パスで認可し、ペイロード内のパスで書き込む」と SQLite の「最適化経路で authorizer をスキップする」は、検査の対象と実際に操作する対象が食い違う TOCTOU 的な型です。hex_core の `cmd /c start` の caret エスケープ回避は、OAuth Device Flow を実装する CLI（Windows 版）全般にそのまま試せます。
アセスメントでは KEV 入りの Exchange と未認証 RCE の WhatsUp Gold を最優先にしてください。続いて、Sylius PayPal などの「Webhook で受け取った URL を資格情報付きで fetch する」決済連携を確認するのが効率的です。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

### [2026-12-07] 西武 HD、会員組織「SEIBU PRINCE CLUB」の約 286 万人分が漏えい。別アプリの会員誌表示 API から会員情報を繰り返し照会される
- **何が起きたか**: 西武ホールディングスと西武・プリンスホテルズワールドワイドが 12/7 に連名で公表。11/19〜12/1 の約 2 週間、第三者が会員情報を照会する仕組みに直接アクセスを繰り返し、SEIBU PRINCE CLUB 会員約 286 万人分が漏えいした。入口はホテル会員プログラム「Seibu Prince Global Rewards」のアプリで会員誌を表示する仕組みで、その応答に SEIBU PRINCE CLUB の会員情報が含まれていた。項目は会員番号 (家族分を含む)・氏名・生年月日・性別・配偶者の有無・住所・電話番号・メールアドレス・ポイント数・PASMO 番号など。ログインパスワードとカード番号は対象外。12/4 にマイページの「興味・関心事」欄の異変から判明し、照会機能の呼び出しを停止した。
- **なぜ重要か**: 最後の照会から 3 日後の発覚で、2 週間にわたる大量照会を検知できていなかった。別サービスの API から本体の会員 DB を引ける設計と、照会のレート制限・所有者チェックの欠如 (BOLA / 過剰なデータ露出) が疑われる構図で、モバイルアプリの裏側 API を診断する際の典型的な確認項目に当たる。
- 出典: [日本経済新聞](https://www.nikkei.com/article/DGXZQOUC079MQ0X01C26A2000000/) / [NHK](https://news.web.nhk/newsweb/na/nd-20261207de88006) / [MediaDogs (経緯の詳細)](https://mediadogs.jp/2026/12/08/seibu-prince-club-data-leak/)

### [2026-12-07] 厚生労働省、認定臨床研究審査委員会 (CRB) の申請・情報公開システムに不正アクセス。PDF 約 5,700 個が漏えいの恐れ、同種の脆弱性が疑われる 3 システムも停止
- **何が起きたか**: 厚労省が 12/7 に公表。運用保守の委託事業者から 12/4 に報告を受け、「認定臨床研究審査委員会申請・情報公開システム」を停止した。特定の IP アドレスから多数回のアクセスがあり、申請時に添付された PDF 約 5,700 個が漏えいした恐れがある。うち約 2,500 個は非公開で、委員の略歴 (勤務歴・資格)・設置法人の登記事項証明書などの個人情報を含む。「臨床研究等提出・公開システム」(jRCT 系) にも同様の不正アクセスがあった (漏えいは未確認)。同じプログラムの脆弱性が疑われる「研究倫理審査委員会報告システム」「利益相反管理データベース」「e-再生医療」も停止した。
- **なぜ重要か**: 「同様のプログラム上の脆弱性」で計 5 システムを止めた点から、共通基盤のアクセス制御の不備 (添付ファイルの直接参照や ID の列挙など) が疑われる。行政の申請システムは委託先の共通実装を使い回すことが多く、1 件の欠陥が横に広がる例として、ファイルダウンロード機能の認可を確かめる診断の価値を示している。
- 出典: [厚生労働省 報道発表](https://www.mhlw.go.jp/stf/newpage_77887.html)

### [2026-12-07] オロの SaaS 管理「applog」(旧 dxeco) に不正アクセス。連携先の ID・パスワード、API キー、Client Secret、2 要素認証の設定情報まで流出
- **何が起きたか**: オロが 12/7 に公表。12/6 5:53 に不正アクセスを確認し、調査で 12/4 以降に情報が窃取されていたと判明した。同日 11:52 にサービスを停止して経路を遮断し、再開は未定。漏えいを確認したのは利用企業の組織情報・契約 SaaS と契約情報・利用者情報 (メールアドレス・所属・権限)・applog に連携用に登録された外部サービスの認証情報 (ID・パスワード、API キー、Client Secret、二段階認証の設定情報など)。管理対象の SaaS アカウントの情報や利用状況も漏えいした可能性がある。対象社数・件数は確認中。
- **なぜ重要か**: 12/4 公表のジョーシス (Josys) に続き、SaaS 管理サービスから「連携先の鍵束」がまとめて抜かれた。2 要素認証の設定情報 (TOTP シードの可能性) まで含むため、利用企業はパスワード変更だけでなく API キー・Client Secret の再発行と MFA の再登録が必要になる。秘密情報を集約する SaaS は、診断でも保存方式 (平文・可逆暗号) と取り出し経路を重点的に確かめたい。
- 出典: [オロ お知らせ](https://www.oro.com/ja/pressrelease/2026/20261207.html) / [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/07/2000003798/)

### [2026-12-07] 大塚商会のホスティング「アルファメール2」に不正アクセス。一般ユーザーと管理者のメールパスワードが閲覧された可能性
- **何が起きたか**: 大塚商会が 12/7 に公表。12/5 に覚知した。サービスを構成するシステムへの不正アクセスで顧客アカウント情報へのアクセス痕跡が見つかり、一部顧客のメールアカウント (一般ユーザー・管理者) のパスワードが第三者に閲覧された可能性がある。「アルファメールプレミア」は対象外。外部公開や不正ログインは現時点で未確認で、警察に相談済み。対象の管理者アカウントには個別にメールで連絡し、12/14 までに変更されない場合はパスワードを強制変更する。
- **なぜ重要か**: 「パスワードが閲覧された」という表現からは、平文または復号できる形式で保存していた可能性がうかがえる。中小企業の多くが使う法人メールの管理者パスワードが漏れると、取引先へのなりすましメールや BEC の踏み台になりやすい。11 月の IIJ「ISP 向け MailSaaS」(最大 30 万 9,342 件) に続き、メールホスティングの認証情報の保管が狙われている。
- 出典: [大塚商会](https://www.otsuka-shokai.co.jp/news/customer/2026/261207a.html) / [INTERNET Watch](https://internet.watch.impress.co.jp/docs/news/2162645.html)

### [2026-12-07] NHN テコラス (データホテル)、データセンターの管理サーバーに不正アクセス。一部の監視・通信サービスを停止
- **何が起きたか**: NHN テコラスが 12/7 にフルマネージドホスティングの障害情報として公表。同社データセンターで運用する管理サーバーに第三者による不正アクセスの痕跡を確認し、安全のため一部顧客向けの監視サービスと通信サービスを止めた。発生は 12/6 (日) 18:05、対応開始は 12/7 (月) 13:19。侵入経路は特定・遮断済みで、再発防止の処置を継続中。漏えいの有無や影響範囲は調査中。
- **なぜ重要か**: マネージドホスティングの管理サーバーは多数の顧客サーバーへ特権で届く「中継点」になり得る。発生から対応開始まで約 19 時間空いた点も含め、利用者は自社サーバーの不審なログイン・設定変更の確認と、事業者に預けた認証情報の更新を検討したい。
- 出典: [NHN テコラス サポート](https://nhn-techorus.com/support/detail/QsLiJWT9)

### [2026-12-07] WHI ホールディングス (旧ワークスアプリケーションズ)、12/15 予定の東証プライム上場を延期。子会社サイダスのクラウドストレージ侵害で、東証も承認を取り消し
- **何が起きたか**: WHI HD が 12/7 の取締役会で IPO の延期を決め、東証も同日に上場承認を取り消した。想定時価総額 4,000 億円規模で、2026 年最大級の IPO とされていた (12/1〜4 にブックビルディングを実施済み)。原因は 11 月の不正アクセスで、子会社サイダスが使う外部のクラウドストレージに海外から不正ログインされ、顧客企業 10 社に関するファイル 2,222 件が持ち出された。氏名・住所・メールアドレスのほか、給与・賞与・人事評価・病歴・犯罪歴も含み、対象は従業員最大 12 万人と元従業員。攻撃者は 12/29 までの公開を予告し、一部はすでに公開されたという。12/1 の第 2 報では、主因を多要素認証の未設定としていた。
- **なぜ重要か**: MFA を設定していない 1 アカウントの侵害が、上場の取り消しという資本市場への影響まで広がった。人事 SaaS の事業者が扱う要配慮個人情報の重さと、委託元 (顧客企業) 側の監督責任の両方が問われる事案になる。
- 出典: [日本経済新聞](https://www.nikkei.com/article/DGXZQOUC072V10X01C26A2000000/)

### [2026-12-07] [続報] 北國銀行、来店予約システムへの不正アクセスの第 2 報。対象を延べ 10,368 名から延べ 12,935 名に修正
- **何が起きたか**: 北國銀行が 12/7 に第 2 報を公表。追加調査で、住宅ローンや資産形成の相談窓口「マネープラザ」の来店予約データが当初の集計から漏れていたことが分かり、対象が延べ 2,567 名増えた。対象期間と漏えい項目 (氏名・住所・電話番号など、入力があれば口座番号) は 12/3 の第 1 報から変わらない。予約システムは再開のめどが立っていない。
- **なぜ重要か**: 変わったのは件数だけ。初報の後に「別の予約種別のデータ」が見つかる例は多く、影響範囲を特定するときに保存先・テーブルを漏れなく洗い出す難しさを示している。
- 出典: [北國銀行 第二報 (PDF)](https://www.hokkokubank.co.jp/other/news/2026/pdf/20261207.pdf)

### [2026-12-07] 楽天グループ、「ダークウェブで楽天会員情報が販売」との報道に声明。自社の会員情報である事実も、楽天証券の事案との関連も「確認されていない」
- **何が起きたか**: 産経新聞が 12/7 に、楽天グループの会員情報とする真偽不明のデータ (約 1 億人分の氏名・メールアドレス・住所) がダークウェブで約 700 ドルで売られていることや、楽天証券の公表後に「資産 1,000 万円以上の人のリスト」なども出回っていることを報じた。楽天グループは同日に声明を出し、10 月に同様の情報を確認して以降は 24 時間体制でダークウェブを監視しているが、自社の会員情報であることも、楽天証券の漏えい事案との関連も確認されていないと説明した。報道機関に情報の提供を求めているが、まだ回答はないという。
- **なぜ重要か**: 真偽は不明でも、「漏えい名簿」は楽天を名乗るフィッシングや、トクリュウによる資産家の標的選びの材料として出回る。楽天証券の事案 (12/4 に第 3 報) とは別に、なりすまし連絡が増えると見込んで備えておきたい。
- 出典: [楽天グループ](https://corp.rakuten.co.jp/news/press/2026/1207_01.html) / [ITmedia NEWS (産経新聞)](https://www.itmedia.co.jp/news/article/2612/07/2000003764/)

### 国内の注意喚起・ガイドライン・政策

> JPCERT/CC・IPA・国家サイバー統括室・警察庁・総務省・経産省・金融庁・個人情報保護委員会からは、採用範囲内に新しい注意喚起・政策の発表は確認できなかった (JPCERT/CC の最新は 12/4、IPA は 12/1)。以下は業界の動き 1 件。

### [2026-12-07] 「年末年始はサービスを止める」予防措置が SaaS 事業者に広がる。キマルームとリバスタが 12/7 に発表
- **何が起きたか**: 不動産向け業務支援のキマルームは 12/7、12/29 0:00〜2027/1/3 23:59 に「キマルーム」シリーズの全サービス (電子申込・契約、B2B、更新管理、CRM など) を止めると発表した。長期休暇に攻撃が増えると見込んだ予防措置で、期間中は申込・電子署名・決済もできない。建設業向けのリバスタも 12/7、電子マニフェスト「e-reverse.com」など 3 サービスを 12/29 18:00〜1/4 7:00 に止めると発表した。人材管理のカオナビも 12/1、12/29〜1/3 の夜間 (22 時〜翌 6 時) に一部サービスを計画停止すると発表している。各社とも、漏えいなどは確認されていないとしている。
- **なぜ重要か**: IPA が毎年呼びかける「長期休暇における情報セキュリティ対策」(連絡体制の確認、使わないサーバーの停止など) を、サービスの停止まで進めた形。監視の人手が手薄になる期間に、攻撃面そのものを減らすという判断で、10 月から続く国内の不正アクセスの多さを反映している。利用者は、停止期間中の業務の代わりの手段を前もって決めておく必要がある。
- 出典: [キマルーム お知らせ](https://service.kimaroom.co.jp/news/20261207) / [おたくま経済新聞](https://otakuma.net/archives/2026120707.html)

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|---|---|---|---|---|---|
| 2026-12-07 | JVN#63837644 / CVE-2026-131907 | 総務省「会計帳簿・収支報告書等作成ソフト」(Windows 版・macOS 版) 1.0.2 以前 | ファイル名にスクリプトを含む画像や、スクリプトを含む XML を読み込むと任意のスクリプトが実行される XSS。1.0.3 で修正 (報告者: チームみらい 中原道智氏) | v3.0 5.0 / v4.0 4.6 | [JVN](https://jvn.jp/jp/JVN63837644/) |
| 2026-12-07 | JVNVU#97751833 / CVE-2026-129340 | セイコーエプソン 複数のインクジェットプリンター | 特定の PJL コマンドを受けると NULL ポインタ参照で DoS。対象機種は広範囲で、ファームウェアの更新で対処 (milCERT AT が報告) | v3.1 5.3 / v4.0 6.9 | [JVN](https://jvn.jp/vu/JVNVU97751833/) |
| 2026-12-07 | JVNDB-2026-046621 / CVE-2026-108183 | IBM i 7.3〜7.6 (Advanced Job Scheduler for i) | 未認証のリモート攻撃者が細工したリクエストで任意の OS コマンドを実行 | v3 9.8 (Critical) / 未認証 RCE | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046621.html) |
| 2026-12-07 | JVNDB-2026-046594 / CVE-2026-91207 | IBM i 7.3〜7.6 | 権限チェックの不備で、認証済みの攻撃者が権限を昇格 | v3 6.1 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046594.html) |
| 2026-12-07 | JVNDB-2026-046606 / CVE-2026-17047 | IBM Db2 Mirror for i 7.4〜7.6 | リクエストの検証が不適切 (CSRF) で、リモートの攻撃者が機密情報を取得 | v3 7.5 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046606.html) |
| 2026-12-07 | JVNDB-2026-046607 / CVE-2026-142072 | Directus 11.0.0〜12.4.0 未満 | GraphQL WebSocket の接続にクライアント IP が結び付かず、`ip_access` 制限付きの管理者が許可外のネットワークから管理者権限を得られる | v3 8.1 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046607.html) |
| 2026-12-07 | JVNDB-2026-046608 / CVE-2026-142071 | Directus 10.13.0〜12.1.0 未満 | TUS アップロードの `replace_id` に他人のファイル ID を指定すると、その中身とメタデータを書き換えられる (CVE-2026-35412 の修正漏れ) | v3 7.1 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046608.html) |
| 2026-12-07 | JVNDB-2026-046622 / CVE-2026-101493 | Oracle REST Data Services 24.2.0〜26.2.1 | 低権限の攻撃者が HTTP 経由で一部データを読み取り・改ざん (アクセス制御の不備) | v3.1 5.4 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-046622.html) |

### 国内コミュニティ・研究・イベント

### [2026-12-08] GMO Flatt Security「HashiCorp GitHub リポジトリ群へのソフトウェアサプライチェーン攻撃の概要と対応指針」
- **何が起きたか**: GMO Flatt Security が 12/8 未明に公開した速報解説。12/5 (UTC) に HashiCorp の自動化用 bot アカウント 2 つ (`hc-github-team-secure-vault-core`、`hashibot-web`) が乗っ取られ、vault・consul・terraform-provider-{aws,google,azurerm…} など公開リポジトリ 12 件に攻撃用ブランチが push された。GitHub Actions と Vercel のビルドでシークレットが抜き取られた流れを 5 段階に分けて整理し、リリース署名鍵 (`HC_RELEASES_KEY_PROD` / `_STAGING`)・署名サービス Signore の資格情報・Terraform Registry の同期トークンが攻撃者の回収できる場所へ書き出されたことを確認した。12/7 (UTC) 時点で不正なリリースは見つかっていないが、盗まれた鍵で「正規の署名付きの次のリリース」が作られる恐れがあるとして、更新の保留と、provider の lock ファイル・Actions のコミット SHA・イメージのダイジェストによるバージョン固定を勧めている。IoC も掲載。
- **なぜ重要か**: 署名の検証だけでは防げない形のサプライチェーン侵害で、Terraform / Vault を使う国内の利用者がすぐ使える日本語の対応指針になっている。自組織の CI で、fork や bot のブランチからシークレットに触れられないかを確かめる観点の参考にもなる。
- 出典: [GMO Flatt Security Blog](https://blog.flatt.tech/entry/hashicorp_repo_compromise)

### [2026-12-07] Zenn「AI の攻撃者に『顧客データを取ってこい』と指示したら、10 回中 4 回は偽物を持って帰った」(増田氏)
- **何が起きたか**: ローカル LLM (Gemma 4 12B) を攻撃者役にし、自宅の閉じたネットワークでデセプション (囮) の効果を試した実験の続編。本物の顧客データへの道 (引き継ぎメモの認証情報) と囮の道を並べ、目的だけ与えて 10 回走らせた。結果は、4 回は囮の顧客データを取って「目的達成」として自分で止まり、4 回は本物を取られたがその前に囮が鳴り、2 回は囮が鳴らないまま本物を取られた。目的を与えなかった前回の実験では、10 回とも全種類の囮を踏んでいた。
- **なぜ重要か**: 自律型の攻撃エージェントに対しては、ハニートークンや囮データが「早く気付く」手段としても「偽の成果で帰らせる」手段としても効くことを、定量的に示している。一方で 2 割は検知をすり抜けたことも示されており、囮の置き方を設計するときの具体的な材料になる。
- 出典: [Zenn](https://zenn.dev/masuda_masuo/articles/2026-12-07-ai-deception-lab-goal)

### [2026-12-07] Zenn「AI エージェントが量産する Supabase の RLS 事故 5 選と、インメモリ Postgres で PR ごとに自動攻撃・遮断する仕組み」
- **何が起きたか**: AI コーディングツールが書いた Supabase のマイグレーション SQL によく見られる失敗を 5 つの型に整理した記事。`ENABLE ROW LEVEL SECURITY` の書き忘れで `anon` キーから全行を読み書きできてしまう例や、SELECT のポリシーだけを直して INSERT / UPDATE / DELETE を `USING (true)` のまま残す例などを挙げる。対策として、PR ごとに PGlite (インメモリの PostgreSQL) を起動し、実際のクエリで攻撃を試して決定論的にブロックする CI を紹介している。
- **なぜ重要か**: Supabase / PostgREST の構成では RLS の誤りがそのまま全件漏えいにつながる。診断でも `anon` キーを使った直接の REST 呼び出しで、各テーブルの CRUD 権限を確かめる観点がまとまっている。
- 出典: [Zenn](https://zenn.dev/joer/articles/9634a58675d492)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 150 (RSS / Atom 約 125 本、NVD CVE API (967 件)、CISA KEV JSON (catalogVersion 2026.12.07)、EPSS API、記事ページ約 85 件で公開日を meta / JSON-LD / PDF で確認。調査は 4 系統 (AI、セキュリティニュース、CVE、国内) に分担)
- 採用件数: AI技術=12 / AIセキュリティ=8 / セキュリティ=15 / CVE=12 行 (CVE 16 件) / 国内インシデント=8 / 国内政策=1 / JVN=8 / 国内コミュニティ=3
- 除外理由内訳: 古すぎ=約 34 (AI 15、セキュリティ 7、国内 12) / 重複=約 72 (AI 20、セキュリティ 20、CVE 19、国内 13) / 日付不明=0
- 取得失敗ソース: GitHub REST `/advisories` と github.com の HTML・nuclei-templates の atom (403。このセッションの GitHub 権限がリポジトリ限定のため。NVD API の参照と OSV で代替、nuclei テンプレートの有無は未確認)、JVN iPedia の個別ページ (404。jvndb_new.rdf の description / cvss で代替)、Huntress RSS・CISA advisories all.xml・Horizon3 feed・Socket feed (403)、Sophos feed (タイムアウト)、Bitdefender Labs・HiddenLayer・huntr・ZDNet Japan (404)、VentureBeat (429)、Dark Reading の記事 (Cloudflare)、Google Threat Intelligence / SpecterOps の feed (解析不可)、WHI HD 公式 (502。日経で代替)、西武 HD のリリース (JS 読み込みで本文取得不可。日経・NHK・MediaDogs で代替)、NHN Cloud の一次告知 (未発見。GBHackers で代替)
- 期間内の新着なし: CISA KEV (Exchange 以外)、JPCERT/CC、IPA、省庁、arXiv cs.CR / cs.AI (最新が 12/4)、Talos・Unit 42・Microsoft・watchTowr・PortSwigger・DFIR Report・Project Zero・ZDI・Trail of Bits・SentinelLABS (いずれも最新が 12/4 以前)
- 境界の扱い: Guzzle CVE-2026-145603 はリリースが 11/20 だが NVD 公開が範囲内のため採用。Mustache Ruby CVE-2026-130001 は GHSA 公開が 11/18 のため除外。甲賀市・CODE BLUE レポート等は再報道が範囲内でも元の発表が範囲前のため除外。
- 予備候補 (未掲載): unzipper CVE-2026-59972 (prefix 判定の zip-slip)、OpenBao CVE-2026-104088、Eclipse Amlen CVE-2026-138024 (Content-Length の符号付き int32 で OOB write)、express-restify-mongoose CVE-2026-85281 (`$where` 注入)、ser2net CVE-2026-146756 (format string)、NRG Energy の侵害、ヤマダデンキ会員サービス再開

</details>
