# KEDA Daily Digest — 2026-11-29 (JST)

> 採用範囲: 公開日 2026-11-27 〜 2026-11-29
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

感謝祭の翌日 (11/27) と週末にあたり、米国の大手 AI ベンダーの公式発表は少なかった。AI 側で目立ったのは評価と統制の話。英国 AI Security Institute (AISI) は、エージェントを見張る「モニター」の評価のやり方を問題にした。攻撃を最適化すると、見逃し率は 0.5% 以下から最大 23% まで上がった。英国議会は、Anthropic が大部分を黒塗りにした METR の安全性報告の全文を出すよう求めた。重みの公開では、Ant Group の医療向け 560B MoE「LingSante-3.1-flash」(MIT ライセンス) が出た。
セキュリティ側の最大の話題は College Board (SAT / AP の運営団体) の侵害。同団体は、攻撃者が「AI ツール」で専門家向けアカウントの登録ページの脆弱性を見つけ、学生のパスワードを再設定したと説明した。今週の ARTEX 関連の報道に続く「AI を使う攻撃者が Web アプリの論理の欠陥を突く」事例になる。ほかに、Telegram の Durov CEO が古い iOS の利用者に「Web を開くだけで乗っ取られうる」と警告した。Exim 4.100 / 4.100.1 には SMTP の受信処理でヒープの範囲外に書き込む欠陥がある (CVE-2026-137702、4.100.2 で修正)。Apache Shiro では、2014 年の CVE-2014-0074 の修正が ActiveDirectoryRealm に届いていなかった (CVE-2026-137686)。
国内は週末で一次情報が少ない。三井ショッピングパークアプリの漏えいは約 311 万 9,000 人分と確定した。日立は、BladeSymphony の Virtage ファームウェアに認証の欠落など 6 件があり、修正版はなく設定で回避するよう案内した。
**今日まず見るべき 2 件**: (1) 担当する Web アプリで、アカウント登録、招待、パスワード再設定の流れに「他人のアカウントに届く」論理の欠陥がないか (College Board 型)。(2) 管理下の Exim の版が 4.100 / 4.100.1 なら 4.100.2 に上げる。

## 今日の深掘り

### College Board の侵害: 攻撃者は「AI ツール」で専門家向けの登録ページの脆弱性を見つけ、学生のパスワードを再設定した。新規登録と CSS Profile は停止中

- **概要**: College Board は 11/27 (金) にセキュリティインシデントの更新を公開し、侵害を認めた。SAT と AP の試験の運営、成績の提供、大学が使う奨学金の審査サービス CSS Profile / IDOC を持つ非営利団体である。BleepingComputer の 11/28 の記事によると、攻撃者は新規アカウントの作成と CSS Profile の申請に使うシステムに入った。一部の利用者のパスワードを再設定し、登録時の氏名やメールアドレスなどの基本情報も見られた。
- **技術的な中身** (College Board の発表と、同団体が BleepingComputer に答えた内容):
  - 入口は **専門家向け (professional) アカウントの登録ページの脆弱性**。College Board は、攻撃者が AI を使ったツールでこの欠陥を見つけて悪用したと説明している。欠陥の種類 (IDOR、登録時の権限の割り当て、再設定のトークンの扱いなど) は公表されていない。
  - 結果として攻撃者は **一部の利用者のパスワードの再設定を始められた**。学生の側から見えた最初の兆候は、感謝祭の日 (11/26) に届いた「パスワードが変更された」というメール。保護者の通報によると、変更はニュージャージー州 North Bergen の端末からだった。
  - 同団体は「最近、世界の大きな組織への侵入に使われた高度な AI ツールが関与した」との予備的な見方を示した。ツールの名前は出していない。
  - 奨学金の申請情報を保管する **外部の委託先も同じ時期に別の侵害を受けた**。College Board はこれを今回の攻撃と関係があるとみて調べている。
  - 既存の利用者はログインできる。**新規登録と CSS Profile は止めている**。試験の点数と問題のリポジトリには入られていないとしている。犯行声明や接触はない。
- **背景・経緯** (過去の号で扱った事例。今回の記事の内容ではない): 11/25〜28 号では、AI を使う攻撃が続けて報じられた。Microsoft は、攻撃用の AI ペンテスト基盤「ARTEX」を国家系の集団も使っていると報告した。スイスの NCSC は、AI エージェントによる攻撃が「5 件中 4 件で侵入」と警告した。Check Point と Amazon は ARTEX の運用者の記録を分析し、エージェントが入れた場所を挙げた。SPA の JavaScript に埋め込まれた管理者のパスワード、認証のない Web API、IDOR、SSTI など、基本の欠陥ばかりだった (piyolog が 11/27 にまとめている)。米国の情報機関の非機密システム、FIFA、米空軍の Cloud One の侵害でも「AI の関与」が取り沙汰されている。ただし手口の詳細は、どれも公表されていない。
- **なぜ今これが重要か** (評価): 公表された範囲では、College Board の件はメモリ破壊や 0-day ではなく、**登録とパスワード再設定の業務の論理の欠陥** にみえる。AI のエージェントは、登録、招待、再設定のように「状態を持つ多段の手順」で、パラメーターの差し替えや手順の飛ばしを人より速く、網羅的に試せる。長年 "人手の診断でしか見つからない" とされてきた論理の欠陥を、攻撃者が自動で量産し始めた兆しとして読むべきだ。診断の側から見ると、登録の種別 (一般 / 専門家 / 管理) ごとに入口が分かれたアプリは、検査の範囲から抜けやすい。今回の入口も、利用者の少ない「専門家向け」の登録ページだった。
- **読者が今日できること**:
  - 担当のアプリで、**利用者の少ない登録の入口** (法人向け、教職員向け、パートナー向け、招待経由) を棚卸しする。そのうえで、登録の要求でメールアドレス、ユーザー ID、ロールを差し替えたときに、既存のアカウントに紐づかないかを確かめる。
  - パスワード再設定は、(a) トークンが誰の何に結びつくか、(b) 送り先のメールアドレスを要求で上書きできないか、(c) 再設定後に既存のセッションが失効するか、の 3 点を見る。ログでは「短い時間に多数のアカウントで再設定が始まり、同じ IP / ASN から完了している」パターンを探す。
  - 自社の WAF / API Gateway のログで、`/register`、`/signup`、`/password/reset` への **系統的な変異のある連続リクエスト** (同じ流れで値だけを総当たりで変えるもの) を検知のルールにする。AI のエージェントの探索は、この形で現れやすい。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/college-board-confirms-data-breach-after-unauthorized-password-changes/) / 背景: [piyolog「ARTEX を使った攻撃の観測と被害組織の公表」](https://piyolog.hatenadiary.jp/entry/2026/11/27/134842)

## AI 技術・トレンド

### [2026-11-28] 英国議会、Anthropic に METR の安全性報告の黒塗りなしの全文を 12/4 までに出すよう要求
- **何が起きたか**: 英国下院の科学技術委員会の Liam Byrne 委員長が、11/27 付の書簡で Anthropic の英国・アイルランド責任者に要求した。対象は、METR が 11/5 に出した「Anthropic 社内の AI 研究開発がどれだけ加速しているか (10 月時点)」の報告。METR は、Anthropic が公開前に、最も参考になる証拠を含む大部分を削ったと公に述べている。報告は、開発がさらに 1.3〜3 倍に加速する相当のリスクがあり、明確な制約は見当たらないとしている。
- **なぜ重要か**: 外部の評価機関の報告を、評価される側の企業が編集できる仕組みの弱さが、議会の場で問われた。各国の AI 安全の枠組みで「第三者評価」が義務に近づくなか、開示の範囲が次の論点になる。
- 出典: [The Decoder](https://the-decoder.com/uk-parliament-demands-unredacted-metr-safety-report-after-anthropic-redacts-most-of-the-evidence/)

### [2026-11-28] Google DeepMind、最高性能ではなく「何度やっても正しく解けるか」を測る「Humanity's First Exam」
- **何が起きたか**: DeepMind が、日常的で簡単な課題を、言い換えや条件の変化を加えて何度も解かせる評価を公表した。The Decoder によると、上位のモデルはほぼすべての課題の種類を少なくとも 1 回は解けた。ただし、繰り返しと変化のすべてで誤りなしだったモデルはなかった。名前は、難問で上限を測る「Humanity's Last Exam」の反対という意味。
- **なぜ重要か**: エージェントに長い手順を任せる場面では、1 回の正答率より「毎回同じに正しいか」が効く。診断の自動化でも、同じ指示で結果がぶれるかどうかは、再現性と見逃しの評価に直結する。
- 出典: [The Decoder](https://the-decoder.com/google-deepminds-humanitys-first-exam-shows-top-ai-models-still-fail-simple-everyday-tasks-under-repeated-runs/)

### [2026-11-28] Ant Group、医療向けの 560B MoE「LingSante-3.1-flash」を MIT ライセンスで公開
- **何が起きたか**: Ant Group が、健康アプリ「Afu」(利用者 1.5 億人、1 日の相談は約 2,000 万件と同社は説明) の裏側のモデル群 LingSante を公開した。旗艦の 3.1-flash は総パラメーター 560B、トークンあたり約 25B がアクティブで、コンテキストは 1M トークン。HealthBench Professional は 65.72 で、モデルカードの 9 モデルの比較で最高。一方、一般のコーディングや CLI のエージェントの作業は弱い。参考の構成は H200 × 8 か GB300 × 4 で、MXFP4 の量子化版もある。124B の VL 版も同時に出た。
- **なぜ重要か**: 中国の大手が、医療という規制の重い分野の大型モデルを、制限の少ないライセンスで出した。病院や製薬がオンプレミスで動かす事例が増えれば、推論のサーバーとツール連携が新しい診断の対象になる。
- 出典: [MarkTechPost](https://www.marktechpost.com/2026/11/28/ant-group-lingsante-3-1-flash-open-source-medical-ai/)

### [2026-11-28] Google、JAX の学習基盤 MaxText に 4 種のコンテキスト並列を入れ、TPU で最大 1,400 万トークンの学習に対応
- **何が起きたか**: Google は、OSS の学習フレームワーク MaxText に 4 つのコンテキスト並列の方式を統合した。Cloud TPU で、最大 1,400 万トークンの系列で LLM を学習できるとしている。Google の技術者は「3 年でコンテキストは 128K〜200K から 1M〜2M になり、10M に向けて学習されたモデルも出てきた。限界が出るのは推論ではなく学習の側」と説明した。
- **なぜ重要か**: 長いコンテキストの「学習」が OSS で再現できるようになると、リポジトリ全体やログ全体を丸ごと読むモデルを自社で作る敷居が下がる。ソースコード診断で、ファイルをまたぐ taint の追跡を任せる場面が広がる。
- 出典: [InfoQ](https://www.infoq.com/news/2026/11/google-long-context-training/)

### [2026-11-28] Microsoft、「Azure AI Gateway」を API Management から切り出し、単独のサービスとして一般提供
- **何が起きたか**: Microsoft が、アプリとエージェントからモデルと MCP のツールへの通信を統制するゲートウェイを一般提供 (GA) にした。8 月のプレビューは API Management の 1 層で、2 リージョンだけ、SLA なしだった。GA では AI 専用の製品になった。基盤は引き続き `Microsoft.ApiManagement` のリソースプロバイダーで、別のリソース種別になる。
- **なぜ重要か**: 「モデルと MCP の呼び出しを 1 か所で認証し、記録し、制限する」構成が主要クラウドの標準部品になりつつある。診断では、ゲートウェイを迂回してモデルや MCP サーバーに直接届く経路が残っていないかが、新しい確認項目になる。
- 出典: [InfoQ](https://www.infoq.com/news/2026/11/azure-ai-gateway-ga/)

### [2026-11-27] Mozilla と Mistral が提携。Firefox の AI アシスタント「Smart Window」の推奨モデルに Mistral Small 4
- **何が起きたか**: Mozilla は、ベータ中の Smart Window の推奨モデルに Mistral Small 4 (119B、Apache 2.0 で Hugging Face で配布) を入れた。対象は仏、米、加で、英、独にも広げる。会話は既定で Mozilla のサーバーに保存せず、Mistral はこの提携でデータを保持しない (ゼロデータ保持) ことに同意した。
- **なぜ重要か**: ブラウザーの AI 機能が、米国の 1 社に縛られない形で組まれた例。ブラウザーに入った AI アシスタントは閲覧中のページを文脈に取り込むため、間接プロンプトインジェクションの的になる。モデルの差し替えで挙動がどう変わるかは、検証の対象になる。
- 出典: [InfoQ](https://www.infoq.com/news/2026/11/mozilla-mistral-ai-smart-window/)

### [2026-11-27] Meta、PyTorch の AI レビュアー「GreenLight」が、メンテナーの PR を承認できるようにした
- **何が起きたか**: PyTorch の GreenLight は、Meta 社内で低リスクの変更を人の承認なしで取り込む「RADAR (Risk Aware Diff Auto Review)」の OSS 版。メンテナー自身の PR を AI のレビュアーが承認するようになった。RADAR の論文によると、人が取り込んだ差分あたりの有効な行数は前年比 105.9% 増、開発者あたりの月の差分数は 51% 増で、増加の 8 割超はエージェントの支援によるという。
- **なぜ重要か**: 「承認」まで自動にする動きが Meta、OpenAI、Anthropic、Sonar で同時に進んでいる。サプライチェーンの観点では、AI のレビュアーへのプロンプトインジェクションで悪意のある差分を「低リスク」に見せる攻撃が、現実の脅威のモデルに入る。
- 出典: [InfoQ](https://www.infoq.com/news/2026/11/uber-agent-spend-steady/)

### [2026-11-28] Linux Foundation の調査: OSS に届く PR の平均 25% は AI が作った低品質な「AI スロップ」
- **何が起きたか**: Linux Foundation Research が 11/27 (米国時間)、OSS のコントリビューターとメンテナー 234 人の調査 (2026 年 4〜6 月) を公開した。メンテナーの 59% (大規模なプロジェクトでは 69%) が AI による貢献の増加を感じている。PR の平均 25% (大規模では 31%) は低品質な AI 生成と推定された。大規模なプロジェクトのメンテナーの 64% でレビューの時間が増え、63% が燃え尽きを最大の懸念に挙げた。AI の利用について正式な方針を持つプロジェクトは 35% にとどまる。
- **なぜ重要か**: 「AI の PR を自動で承認する」動き (上の GreenLight) と「AI の PR に押しつぶされる」現実が同時に起きている。脆弱性の報告でも、AI が作った質の低い報告が増えている。報告の再現手順と影響の証明の質が、これまで以上に差になる。
- 出典: [CodeZine](https://codezine.jp/article/detail/30505)

### [2026-11-28] Simon Willison 氏: 画像生成モデルより、LLM に「コードで描かせた」図の方が使える
- **何が起きたか**: Willison 氏は、2026 年後半の最前線のモデルは視覚的な推論とデザインが大きく伸びたと指摘した。Gemini 4 Neon に SVG のポスターを作らせ、繰り返し直させた過程を公開した。図がコードで定義されるので、画像モデルを繰り返し使うときのような破綻なしに、部分的な修正を重ねられるという。AI Studio は SVG を描画しないため、モデルが自分の見た目の誤りに気づけないという制約も書いている。
- **なぜ重要か**: 報告書の図 (攻撃の経路図やシーケンス図) を SVG や Mermaid で生成させ、手で直す流れは、診断報告の作成にそのまま使える。
- 出典: [Simon Willison's Weblog](https://simonwillison.net/2026/Nov/28/code-driven-ai-illustrations/)

### [2026-11-28] 国内: Sakana AI の David Ha CEO、自社の基盤モデル「Sawara」は防衛とセキュリティの需要も意識すると発言
- **何が起きたか**: TechCrunch の取材で Ha 氏は、10 月に発表した自社の基盤モデル Sawara を今月から作り始めると述べた。2027 年初めに小型版、その後に大型版を出す計画。長期の狙いは製造業とフィジカル AI だが、「短期的には日本にはセキュリティ関連の能力の需要がある」と述べた。外国のモデルが使えなくなる場合に備えた国産の選択肢の必要も挙げた。
- **なぜ重要か**: 国産モデルの調達の理由に「サイバーセキュリティ」が明示されるようになった。官公庁や重要インフラで国産 LLM の導入が進めば、その推論基盤とツール連携が国内の診断案件として増える。
- 出典: [TechCrunch](https://techcrunch.com/2026/11/28/sakana-ais-ceo-says-its-homegrown-models-are-about-more-than-japans-national-security/)

### [2026-11-28] [続報] OpenAI の Apple への逆提訴: 「取引先に OpenAI と組まないよう圧力」と主張。Apple は「論点そらし」と反論
- **何が起きたか**: 前号は FT の報道で逆提訴を伝えた。Bloomberg と TechCrunch によると、訴状で OpenAI は、ハードウェア市場への参入の準備中に Apple が「取引先に OpenAI と組まないよう不当に圧力をかけ、広い雇用の制限で技術者の獲得を妨げた」と主張している。Apple は FT に「OpenAI はすでに Apple の機密情報の使用を禁じられている。訴訟の本題から目をそらす見え透いた試み」と答えた。
- **なぜ重要か**: 人材の移籍と営業秘密を巡る係争は、退職者の端末とデータの扱い (内部不正の対策) の実務に直結する論点になっている。
- 出典: [TechCrunch](https://techcrunch.com/2026/11/28/openais-new-countersuit-accuses-apple-of-unlawfully-pressuring-vendors/)

## AI セキュリティ

### [2026-11-28] 英国 AISI: エージェントを見張るモニターは、攻撃を最適化すると見逃し率が 0.5% 以下から最大 23% に
- **何が起きたか**: 英国の AI Security Institute は、OpenAI や Anthropic がエージェントの監視役 (モニター) の評価に使う「模擬の妨害テスト」が何を証明するのかを検証した。例として、OpenAI が本番で使っていた GPT-5.4 ベースのモニターを、同じ環境の同じ 30 の課題で試し、攻撃の方法だけを変えた。標準の攻撃では有害な行動の見逃しは 0.2〜0.5% だった。最適化した攻撃では最大約 23% まで上がった。
- **なぜ重要か**: 「LLM で LLM を見張る」防御は、評価に使った攻撃の強さ以上には信用できない。エージェントを入れた顧客の環境を診断するときは、ベンダーの公表する見逃し率をうのみにしない。モニターに向けた回避 (行動の分割、無害に見える言い換え) を試験の項目に入れる根拠になる。
- 出典: [The Decoder](https://the-decoder.com/new-study-casts-doubt-on-how-ai-companies-test-the-safety-systems-meant-to-keep-their-agents-in-check/)

### [2026-11-27] ThreatBook、攻撃に使われた AI の攻撃基盤「CyberStrikeAI」の OSS 版を公開停止。GitHub から削除
- **何が起きたか**: ThreatBook は 11/26、CyberStrikeAI の OSS 版の提供を直ちに終えると発表した。2025 年末に GitHub で公開され、スターは 7,000 を超えていた。理由は、攻撃者がこうしたエージェント型の攻撃基盤を使い、「最近まで考えられなかった速さと規模」で攻撃していること。検証済みの企業向けの非公開版 (RedAgents) は続ける。同社は、ほかで出回るフォークに注意するよう呼びかけた。
- **なぜ重要か**: 攻撃用のエージェントは、公開停止しても、フォークやコピーが残る。名前が挙がった ARTEX、CyberStrikeAI、PentAGI などの「AI のペンテスト基盤」は、防御側の演習にも攻撃にも使われる両用のツールで、配布の側の自主規制が始まった形。フォークのバックドアにも注意が要る。
- 出典: [Infosecurity Magazine](https://www.infosecurity-magazine.com/news/cyberstrikeai-shut-down-threatbook/)

### [2026-11-27] Google Cloud の Vertex AI Assistant、内部向けのコンソール API の認可漏れで、他人のチャットを読み書きできた (CVE-2026-85258、9.3)
- **何が起きたか**: Google が CVE を公開した。Vertex AI Assistant の非公開のコンソール API に認可の欠落があり、認証のない攻撃者が細工した API 要求で、他の利用者のチャットのセッションを一覧、閲覧、作成し、メッセージを送れた。2026-04-13 に修正済みで、利用者の対応は不要とされている。同じ日に、Application Integration の eventbus での Java デシリアライズによる RCE (CVE-2026-106169、9.4、9/22 修正) と、GKE Fleet の namespace 登録 API の禁止リストの漏れによるプロジェクトオーナーへの昇格 (CVE-2026-110739、9.0、9/25 修正) も出た。
- **なぜ重要か**: クラウドの AI アシスタントの会話には、利用者が貼った設定、資格情報、社内の情報が入る。「セッション ID だけで他人の会話に届く」型の欠陥は、自社で作る AI チャット機能でも典型的に起こる。診断では、会話とスレッドの API で IDOR を最初に確かめたい。
- 出典: [NVD CVE-2026-85258](https://nvd.nist.gov/vuln/detail/CVE-2026-85258) / [Google Cloud 公開情報 (GCP-2026-083)](https://docs.cloud.google.com/support/bulletins#gcp-2026-083)

### [2026-11-27] MCP サーバーとエージェントのアプリで、認証の抜けが続く: bigcommerce-api-mcp と Pydantic Deep の DeepResearch
- **何が起きたか**: VulnCheck が CNA として 2 件を公開した。bigcommerce-api-mcp (1.0.1 未満) は、`/sse` と `/messages` のルートだけが認証のミドルウェアを通っていなかった。誰でも `/sse` でセッション ID を取り、`/messages` に JSON-RPC のツール呼び出しを POST すると、運営者の API キーで商品、注文、顧客の情報を取れた (CVE-2026-138034、8.7)。Pydantic Deep (0.2.18〜0.4.0 未満) に同梱の DeepResearch の FastAPI アプリは、全インターフェースで待ち受けるのに認証がなかった。セッションの列挙、ワークスペースのファイルの閲覧、エージェントの操作ができた (CVE-2026-137953、8.8)。PDF の出力処理には SSRF とローカルファイルの読み取りもあった (CVE-2026-137954)。
- **なぜ重要か**: MCP の SSE トランスポートでは「HTTP の API には認証をかけたが、SSE と messages のルートを忘れた」という形が繰り返し出ている。診断では、MCP サーバーのルーティングの全一覧と、ミドルウェアがかかる範囲を突き合わせるのが近道。
- 出典: [GHSA-q9p3-23c9-686x](https://github.com/isaacgounton/bigcommerce-api-mcp/security/advisories/GHSA-q9p3-23c9-686x) / [GHSA-26gv-pq4g-6m85](https://github.com/vstorm-co/pydantic-deepagents/security/advisories/GHSA-26gv-pq4g-6m85)

### [2026-11-27〜28] モデルやデータのファイルを開くだけでコードが動く欠陥: Detoxify、HyperSpy、HCIPy、Leo
- **何が起きたか**: 有害な文章を判定するモデル Detoxify (0.5.3〜0.5.4) の `load_checkpoint` は、`torch.load(..., weights_only=False)` でチェックポイントを読むため、pickle の `__reduce__` のガジェットでコードが動いた (CVE-2026-137998)。科学計算の HyperSpy (2.6.0 未満) は、`.hspy` / `.zspy` のモデルのデータを pickle で復元していた (CVE-2026-138118)。式を `sympy.sympify()` で評価する箇所もあった (CVE-2026-138117)。HCIPy と、アウトライン型エディタの Leo にも同じ型の pickle の欠陥が出た。
- **なぜ重要か**: Hugging Face などから取ってきた重みや、共有された解析ファイルを開くだけで侵害される経路は、AI の開発環境で最も多い sink の 1 つ。ソースコード診断では、`torch.load` の `weights_only`、`pickle.load`、`joblib.load`、`sympify` / `eval` への外部の値の到達を grep の定番にしたい。
- 出典: [Detoxify の修正](https://github.com/unitaryai/detoxify/commit/4eb4af915fc47c945a9fcd776c7e8412e5b05a76) / [HyperSpy の修正](https://github.com/hyperspy/hyperspy/commit/28fdf2d0320c76c5d57a57e323ac510b2005e13d)

## セキュリティニュース

### [2026-11-27〜28] College Board、AI ツールで見つけられた登録ページの欠陥から侵入され、パスワードを再設定される
- **何が起きたか**: 詳細は「今日の深掘り」を参照。新規登録と CSS Profile を止め、委託先の別の侵害も調べている。
- **なぜ重要か**: AI を使う攻撃が、Web アプリの登録と再設定の論理の欠陥に向かっていることを示す事例。**悪用**: 実害あり (パスワードの再設定)。PoC は非公開。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/college-board-confirms-data-breach-after-unauthorized-password-changes/)

### [2026-11-27〜28] Telegram の Durov CEO、古い iOS の利用者に「Web を開くだけで乗っ取られうる」と警告を送る
- **何が起きたか**: Durov 氏は 11/27 に X で「iPhone の利用者が大規模にハッキングされている」と書き、古い iOS の利用者全員に、最新の iOS に上げるようアプリ内で警告を送っていると述べた。乗っ取られた台数、対象の iOS の版、特定の攻撃との関係は示していない。警告が届いたことは、その端末が侵害された証拠ではない。Cyber Security News は背景として、既知の iOS のエクスプロイトキット「Coruna」(iOS 13.0〜17.2.1) と「DarkSword」(6 つの欠陥を連鎖、iOS 18.4〜18.7) を挙げている。
- **なぜ重要か**: 利用者が数億人規模のアプリが OS の更新を促すのは異例。社用の iPhone の MDM で、OS の最低版を強制しているかを見直すきっかけになる。**悪用**: Coruna / DarkSword は過去に実際の攻撃で観測。今回の警告と特定のキャンペーンとの関係は不明。
- 出典: [Cyber Security News](https://cybersecuritynews.com/iphone-users-are-being-hacked/)

### [2026-11-27] Exim 4.100 / 4.100.1 に、SMTP の受信処理でのヒープの範囲外書き込み。直後に root の権限で文字列展開が走る (CVE-2026-137702)
- **何が起きたか**: Exim は 11/25 に 4.100.2 を出し、CVE は 11/27 に NVD で公開された。告知 (EXIM-Security-2026-11-19.1 / GCVE-25-2026-11-82-1) によると、領域は SMTP の受信で、ヘッダーのデコードで確保した領域の外に書き込める。その後に root の権限で展開 (expansion) の処理が行われる。対象は 4.100 と 4.100.1 だけで、回避策はない。報告の受領は 11/12。クレジットの欄には「学習用のコーパスに取り込まれた、名もなき著者たち」とあり、AI による発見を皮肉ったとみられる (これは自分の推測)。重大度の表記は、告知の本文が High、announce のメールが Medium と食い違う。
- **なぜ重要か**: Exim は過去にも SMTP の入力から RCE に至る欠陥が繰り返し悪用された (2019 年の CVE-2019-10149 など。背景として記す)。今回は対象の版が新しい 2 つに限られる。**悪用**: 観測の報告なし。PoC は非公開。
- 出典: [Exim Security Advisory](https://www.exim.org/static/doc/security/EXIM-Security-2026-11-19.1/EXIM-Security-2026-11-19.1.txt) / [exim-announce](https://lists.exim.org/lurker/message/20261125.130455.f06c6601.en.html)

### [2026-11-27] Apache Shiro、2014 年の CVE-2014-0074 の修正が ActiveDirectoryRealm に届いておらず、空の利用者名で匿名のログインができた (CVE-2026-137686)
- **何が起きたか**: Apache は、Shiro 3.0.1 までの ActiveDirectoryRealm が、空の利用者名とパスワードを LDAP の匿名バインドとして受け付けていたと公表した。認証のない利用者が、空のプリンシパルでログインできた。条件は、`principalSuffix` を設定せずに ActiveDirectoryRealm を使い、ディレクトリサーバーが匿名バインドを許すこと。3.0.2 で修正。回避策は、`principalSuffix` の設定か、ディレクトリの匿名バインドの無効化。CVSS 4.0 は 6.3。
- **なぜ重要か**: 12 年前の修正が「同じ仕組みの別の Realm」に当たっていなかった、教科書どおりのバリアント。LDAP の「空のパスワード = 匿名バインド成功」という仕様は、Java 以外の LDAP 認証の実装にも水平に広がりうる。**悪用**: 報告なし。
- 出典: [oss-security](https://seclists.org/oss-sec/2026/q4/903)

### [2026-11-28] Vim の Windows 版、`job_start()` や `system()` がカレントディレクトリの実行ファイルを先に起動する (9.2.1421 未満)
- **何が起きたか**: Vim のセキュリティの告知によると、以前の GHSA-g77q-xrww-p834 の修正 (v9.1.1947) は、シェルを通す外部コマンドにだけ `$NoDefaultCurrentDirectoryInExePath` を設定していた。`job_start()`、ConPTY での `term_start()`、v9.2.0025 以降の List 引数の `system()` / `systemlist()` は `CreateProcessW()` を直接呼ぶため、カレントディレクトリが検索されたままだった。クローンしたリポジトリに `git.exe` のような名前の偽の実行ファイルを置くと、Git 連携、LSP、リンターのプラグインが起動した時点でコードが動く。CVE は申請中。
- **なぜ重要か**: 「リポジトリを開いただけでコードが動く」型は、エディタ、IDE、AI のコーディングエージェントに共通する。Windows の `CreateProcess` の検索順は、同じ修正の漏れが他のツールにもありそうなバグクラス。
- 出典: [oss-security](https://seclists.org/oss-sec/2026/q4/914)

### [2026-11-28] 被害: ケニアの行政ポータル eCitizen から 3,212 万人分の身元情報が流出したと報道
- **何が起きたか**: ケニアの新聞 Nation が流出したファイルを調べ、攻撃者は 32,128,394 人分のデータにアクセスしていたと報じた。国民 ID の番号、パスポートの写し、生年月日、指紋、納税者番号などが含まれていたという。移民・市民サービス局は 11/24 に不正アクセスの報告を認めて調査中。ByteToBreach を名乗る者が約 740GB (うち身分証 600GB、DB 100GB、ソースコード 40GB) を盗んだと主張しているが、政府は総量を確認していない。
- **なぜ重要か**: 生体情報を含む国家規模の ID の漏えいは、パスワードと違って取り替えられない。各国の行政のデジタル ID 基盤 (日本のマイナポータルを含む) の設計を考えるうえでの事例になる。
- 出典: [Cyber Security News](https://cybersecuritynews.com/kenya-ecitizen-data-breach/)

### [2026-11-28] 被害: 香港の交通系 IC「八達通 (Octopus)」の運営会社に攻撃。顧客約 7,500 人と加盟店約 22,000 件の情報が流出
- **何が起きたか**: Octopus Cards は 11/27 (金) の朝に侵入を検知した。流出した顧客の記録には氏名と顔写真があり、一部には自動チャージの設定 (銀行のコードとチャージ額) も含まれた。カード番号や口座番号は含まれないとしている。加盟店の側は担当者の氏名、役職、メール、電話番号。侵入の経路と攻撃者は公表されていない。決済の基盤は影響を受けていないと報じられている。
- **なぜ重要か**: 加盟店の担当者の一覧は、請求書を装う BEC や標的型のなりすましにそのまま使える。決済の本体が無事でも、周辺のデータから二次被害が始まる典型。
- 出典: [GBHackers](https://gbhackers.com/hong-kongs-octopus-payment-system-cyberattack/)

### [2026-11-28] 被害: スロベニアの食肉工場で、冷凍庫の設定温度が 100°C に書き換えられ、技術者は管理画面から締め出された
- **何が起きたか**: Tolmin 農協が運営する食肉加工の Salamerija Alpija で、遠隔のコールドチェーン管理の基盤が乗っ取られた (公表は 11/26)。冷凍室の設定値が 100°C、別の食肉処理場と小売店の冷蔵庫も 2〜3°C から 20°C に書き換えられていた。技術者がログインしようとすると画面は締め出され、イタリアの政治家の画像に差し替えられていた。温度が「下がりすぎた」ときだけ鳴る警報の設計だったため、設定値の上昇は検知されなかった。警察が捜査している。
- **なぜ重要か**: 11/26 号で扱った Danfoss の冷凍・冷蔵の制御器の KEV 入りに続き、欧州の冷凍・冷蔵の設備への攻撃が続いている (今回の機器のメーカーは報じられていない)。Web の管理画面がインターネットに出た OT 機器の典型的な被害で、「設定値の変更そのもの」を監視の対象にする必要を示す。**悪用**: 実害あり。
- 出典: [GBHackers](https://gbhackers.com/hackers-set-freezer-controls-to-100c/)

### [2026-11-28] 被害: 新しいランサムウェア「Booba」、米東海岸の浄水場から、監督する自治体のネットワークにまで広がる
- **何が起きたか**: ThreatDown は、11 月に浄水場が Booba に感染し、その浄水場を監督する自治体のネットワークにも届いたと報告した。自治体は ThreatDown が監視し、浄水場は別の事業者が管理していた。暗号化は ThreatDown の EDR が入っていない浄水場側の端末から始まった。同社は 48 台を一斉に隔離し、45 台を守ったが、3 台は暗号化された。水道の運転への影響は確認されていない。Booba は今夏に現れ、同社が過去 90 日に扱ったランサムウェアの 44% を占めるという。
- **なぜ重要か**: 「監視の事業者が分かれた 2 つのネットワークの境目」から侵入される構図は、自治体と外郭団体、親会社と子会社の関係でよく見る。診断や評価の範囲を決めるときに、境界の通信を必ず含めたい。
- 出典: [Security Affairs](https://securityaffairs.com/204166/cyber-crime/booba-ransomware-attack-on-water-plant-reveals-monitoring-blind-spot.html)

### [2026-11-28] イタリアで、内務省を装う偽のアプリが難民申請者にスパイウェア「Morpheus」を入れていた。製造元は捜査機関向けの業者と報道
- **何が起きたか**: 調査報道の IrpiMedia は、Android の偽アプリ「FirmaDigitale」が保護の審査の状況を知らせると称して難民申請者に配られ、スパイウェアを入れていたと報じた。Lookout の 2024 年の発見を基に、製造元を検察や警察に納入するラティーナの業者 IPS と特定した。誰が発注し、誰が狙われたかは分かっていない。Morpheus は、マイク、ネット通話の傍受、画面の録画、位置の追跡、連絡先や SMS の取得ができ、偽の生体認証の画面で WhatsApp も乗っ取れる。
- **なぜ重要か**: 「安価なスパイウェア」を国内の業者が作り、弱い立場の人を狙う構図。偽の行政アプリは日本でも典型的な誘導の手口で、モバイルの診断で配布の経路の確認が要る事例になる。
- 出典: [Security Affairs](https://securityaffairs.com/204142/intelligence/fake-government-app-exposes-italys-expanding-spyware-surveillance-industry.html)

### [2026-11-27] Group-IB、Telegram の求人を装ったイランの工作員の勧誘 3,089 件を分析。4 割は「イラン」を名乗らない
- **何が起きたか**: Group-IB は、2024 年 8 月から 2026 年 10 月に 88 のアカウントが投稿した勧誘 3,089 件を追跡した。対象はイスラエル、湾岸諸国、英国、米国のコミュニティ。2026 年 2 月 28 日の米国の対イラン作戦の後、2 月に 91 件だった投稿が 3 月に 1,424 件に跳ね上がった。全体の約 41% はイランの名前を出さず、米国の環境コンサルの名前と社章を無断で使ったチャンネルもあった。最初は汚染の報告のような簡単な仕事から始め、次第に機微な依頼や放火のような犯罪に進む。
- **なぜ重要か**: 内部不正や物理的な破壊工作の「人の勧誘」が、普通の求人の形で SNS に流れている。社員向けのセキュリティ教育で、副業の勧誘の危険を扱う材料になる。
- 出典: [GBHackers](https://gbhackers.com/fake-telegram-job-ads/)

### [2026-11-27] 週のまとめ (SecurityWeek): ChatGPT Sites で作られた 16,666 サイトのうち 12,830 が誰でも見られる状態。27 組織で機密の露出を確認
- **何が起きたか**: SecurityWeek の週のまとめによると、研究者 (Pluto) が Web のアーカイブ、公開リポジトリ、検索エンジンなどから、ChatGPT と Codex の利用者がアプリを作って公開できる「ChatGPT Sites」のサイトを 16,666 件見つけた。うち 12,830 件は誰でも開けた。手作業の確認で、Fortune 500 企業の営業ダッシュボード、物流業者の見積もり、営業資料など 27 組織で機微なデータの露出を確かめた。サイトは既定では所有者と管理者だけが見られるが、所有者がインターネット全体に公開できる。
- **なぜ重要か**: 「AI で作って、ボタン 1 つで公開」するアプリは、シャドー IT の新しい形。外部の攻撃面の調査 (ASM) の対象に、AI のアプリ作成サービスのドメインを加える必要がある。
- 出典: [SecurityWeek](https://www.securityweek.com/in-other-news-tanker-cyberattacks-eu-quantum-act-new-virustotal-capabilities/)

### [2026-11-27] Microsoft、Windows の Telnet クライアント (telnet.exe) を非推奨の機能に追加。近い将来に削除
- **何が起きたか**: Microsoft の「非推奨の機能」の一覧に telnet.exe が加わった。削除の時期は未定。INTERNET Watch は、2023 年に一覧に入った WordPad が約 1 年で消えた経緯から、早ければ 2027 年中と見ている。
- **なぜ重要か**: ネットワーク機器の検証や、ポートの疎通の確認に telnet.exe を使っている診断の手順書は、`Test-NetConnection` や `ncat` などに置き換えを準備しておきたい。
- 出典: [INTERNET Watch](https://internet.watch.impress.co.jp/docs/yajiuma/2159849.html)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 today-2 以降 / 修正コミット公開済み or バグクラスが言語化可能なものを優先
> NVD の 11/27〜28 公開分 (409 件) から、前 7 日の号で既出の CVE (LXD の OIDC、Mitel OpenScape 4000、ToolJet の OAuth 系など) を除いて選んだ。EPSS は 11/28 時点で、いずれも 0.02 未満。KEV 入りはない。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-137702 | Exim 4.100 / 4.100.1 | CWE-787 / 8.1 | SMTP で受けたヘッダーのデコードで、確保した領域の外に書き込む → その後の文字列展開が root で走る | [advisory](https://www.exim.org/static/doc/security/EXIM-Security-2026-11-19.1/EXIM-Security-2026-11-19.1.txt) (commit 不明) | 認証なし、到達はネットワーク、root で動く |
| CVE-2026-137686 | Apache Shiro ≤ 3.0.1 (ActiveDirectoryRealm) | CWE-287 / 6.3 (v4) | `principalSuffix` なしで、空の利用者名とパスワードを LDAP の匿名バインドに渡す → 空のプリンシパルで認証が成立 | [advisory](https://lists.apache.org/thread/b3vl39boc1yq9gm3cpt8pdwjhtz62770) (commit 不明) | 不完全な修正 (CVE-2014-0074)、水平伝播の候補 |
| CVE-2026-106125 | WordPress Sneeit Framework ≤ 8.7 | CWE-94 / 9.8 | `wp_ajax_nopriv_` の AJAX で、`callback` の値を `function_exists()` の確認だけで `call_user_func()` に渡し、引数も JSON で指定できる → 認証なしの RCE | [該当コード](https://github.com/tiennguyenvan/sneeit-framework/blob/main/includes/menus/menus-compact.php#L487-L497) (commit 不明) | 認証なし、1 回のリクエスト |
| CVE-2026-115867 | WordPress「Database for Contact Form 7, WPforms, Elementor forms」≤ 1.5.5 | CWE-434 / 9.8 | `copy_files()` が攻撃者の指定するストリームラッパーの URI を元のファイルに使い、拡張子を制限しない → 任意のファイルを置いて RCE (.htaccess の対策は Nginx / LiteSpeed で効かない) | [changeset](https://plugins.trac.wordpress.org/changeset/3795781/contact-form-entries) | 認証なし |
| CVE-2026-59103 | MONEO ERP (`_slave` JSON-RPC) | CWE-288 / 9.3 | WebSocket で公開の `Ping` が、呼び出し元のアプリ名 (クライアントが送る `params.appname`) を `"_login"` と比べるだけ → 任意のテナントの任意の利用者 (管理者を含む) のセッションを作れる | [研究記事](https://offseq.com/en/research/moneo-cve-2026-59103/) (commit 不明) | 認証回避、マルチテナント |
| CVE-2026-124981 | Mendix OIDC Provider < 6.0.0 (Mendix 10 / 11) / < 4.3.0 (Mendix 9) | CWE-347 / 9.4 | トークンのイントロスペクションで JWT の署名を確かめず、`jti` だけで正規のトークンの記録に結びつける → `jti` を知ればセッションを乗っ取れる | [SSA-545865](https://cert-portal.siemens.com/productcert/html/ssa-545865.html) (commit 不明) | OIDC の検証漏れ、水平伝播の候補 |
| CVE-2026-137964 / GHSA-74h3-686h-cmvf | ToolJet < 3.21.96-LTS (GitHub Actions の release ワークフロー) | CWE-94 / 9.3 | PR のタイトルを `run:` ブロックに直接展開する → マージ後に、リポジトリをまたぐ `GITHUB_TOKEN` の権限で任意のコマンド | [advisory](https://github.com/ToolJet/ToolJet/security/advisories/GHSA-74h3-686h-cmvf) (commit 不明) | CI のインジェクション、水平伝播の候補 |
| CVE-2026-138034 / GHSA-q9p3-23c9-686x | bigcommerce-api-mcp < 1.0.1 | CWE-306 / 8.7 | `/sse` と `/messages` のルートが `authenticateRequest` を通らない → 認証なしで MCP のツールを呼び、運営者の API キーで顧客と注文の情報を取得 | [diff](https://github.com/isaacgounton/bigcommerce-api-mcp/commit/6680235dbcbf1a57cb81f0981caf519c4a38e413) | MCP の SSE ルートの認証漏れ |
| CVE-2026-137953 / GHSA-26gv-pq4g-6m85 | Pydantic Deep 0.2.18〜0.4.0 未満 (DeepResearch) | CWE-306 / 8.8 | 全インターフェースで待ち受ける FastAPI と `/ws/chat` に認証がない → セッションの列挙、ファイルの閲覧、エージェントの操作 | [diff](https://github.com/vstorm-co/pydantic-deepagents/commit/25947c1f86cb9b2362165712711b28809dfc6202) | AI エージェントの基盤 |
| CVE-2026-138119 / GHSA-j26h-55cv-c7pm | Kestra < 1.3.36 | CWE-79 / 8.7 | 実行一覧の `sort` パラメーターの不正な値を、エラーのトーストにエスケープなしで出す → 反射型 XSS で HttpOnly でない `BASIC_AUTH` の cookie を盗み、インスタンスを乗っ取る | [diff](https://github.com/kestra-io/kestra/commit/6443b7f490b123316e7a57d94e31a16a5227aa4d) | 認証なし (要クリック)、cookie の設定不備との連鎖 |
| CVE-2026-138294 | GPAC < 26.07.0 (httpout フィルター) | CWE-22 / 8.7 | 要求のパスを正規化せずに `rdirs` の下に連結する → `../` / `%2e%2e%2f` で鍵や設定のファイルを読む | [diff](https://github.com/gpac/gpac/commit/c73275d479055ba1f6bcac62d5328c7dec5209f8) | 認証なし |
| CVE-2026-138293 | emailjs 3.2.0〜5.0.4 未満 | CWE-20 / 8.3 | 自前のアドレスのパーサーが、入れ子のコメント、`;`、バックスラッシュを RFC 準拠のパーサーと違う形で解釈する → 許可リストを通った宛先の文字列から、隠れた `RCPT TO` を送る | [diff](https://github.com/eleith/emailjs/commit/d01fe2cf167eb6bbebdf578b758b8f4e450f95d1) | パーサーの差、水平伝播の候補 |
| CVE-2026-138256 | Apprise < 1.12.0 | CWE-295 / 8.3 | `NotifyEmail.send` が SMTPS / STARTTLS で `verify_certificate` を無視する → 経路上の攻撃者が SMTP の認証情報と通知の中身を盗み、書き換える | [diff](https://github.com/caronc/apprise/commit/6c9b054b3ba2ee248305a2346931740d3cc79170) | TLS の検証漏れ |
| CVE-2026-137999 | JSONSchema2PoPo2 ≤ 3.0.3 | CWE-94 / 8.5 | JSON Schema の `default` / `format` の値をエスケープせずに Python のテンプレートに埋める → 生成したモジュールの import でコードが動く | [diff](https://github.com/MikeDombo/JSONSchema2PoPo2/commit/cdb00f607a149f75b79a0f342b5881fd49ab4667) | コード生成器、水平伝播の候補 |
| CVE-2026-137998 | Detoxify 0.5.3〜0.5.4 | CWE-502 / 8.5 | `torch.load(weights_only=False)` でチェックポイントを読む → pickle のガジェットで RCE | [diff](https://github.com/unitaryai/detoxify/commit/4eb4af915fc47c945a9fcd776c7e8412e5b05a76) | モデルの供給網 |
| CVE-2026-85258 | Google Cloud Vertex AI Assistant (2026-04-13 より前) | CWE-862 / 9.3 | 非公開のコンソール API で、チャットのセッションの所有者を確かめない → 他の利用者の会話の閲覧、作成、送信 | [release notes](https://docs.cloud.google.com/vertex-ai/docs/release-notes#April_13_2026) (commit なし、SaaS) | 修正済み、利用者の対応は不要 |

**今日の CVE 所感**:
- 最も目立つのは **「認証の入口を 1 か所忘れる」** 型。bigcommerce-api-mcp (SSE のルートだけ認証なし)、Pydantic Deep (同梱のアプリが全公開)、Sneeit (`wp_ajax_nopriv_`)、MONEO ERP (`openpublic` のメソッドが、クライアントの申告するアプリ名で認可) が同じ型に入る。診断では、ルーティングの定義とミドルウェアの適用範囲の差分を取るのが最も効率がよい。
- **認証プロトコルの検証の漏れ** が続いている。Mendix の OIDC (署名を見ずに `jti` で照合) と Shiro (LDAP の匿名バインド) はどちらも「仕様上は成功に見える値」を通してしまう欠陥で、他言語の OIDC Provider や LDAP の認証モジュールにも水平に広がりうる。前号の LXD / ToolJet / Parse Server の OIDC の件と合わせ、IdP 連携の部分は今週の重点にしたい。
- **パーサーの差** (emailjs) と **テンプレートへの埋め込み** (JSONSchema2PoPo2、ToolJet の Actions) は、「入力を別の言語の文脈に入れるときのエスケープ漏れ」。GitHub Actions の `${{ github.event.pull_request.title }}` を `run:` に直に書く箇所は、診断先のリポジトリで `grep -rn 'github.event.pull_request.title' .github/workflows` で即座に洗い出せる。
- pickle 系 (Detoxify、HyperSpy、HCIPy、Leo) は、VulnCheck が CNA として同じ型を一度に出したもので、科学計算と ML のライブラリで今後も続くとみる。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

#### [2026-11-27 報道] 三井ショッピングパークアプリへの不正アクセス、漏えいは「三井ショッピングパークポイント」会員約 311 万 9,000 人分と確定。電話番号と性別も含まれていた
- **何が起きたか**: 三井不動産と三井不動産商業マネジメントは 11/26、アプリへの不正アクセスで会員約 311 万 9,000 人の個人情報が漏えいしたと発表した。11/18 に不正アクセスを確認し、11/19 に一部の会員情報の漏えいを公表していた。今回、件数のほか、電話番号と性別も漏えいしていたことが分かった。侵入の経路と手段は特定したとしているが、内容は公表していない。周辺システムへの影響、「アプリde支払い」やポイントの不正利用、商品の不正注文などの二次被害は、現時点で確認されていないという。
- **なぜ重要か**: 300 万件規模の会員アプリの漏えいで、経路が公表されていない。ショッピングセンターのアプリは決済、ポイント、会員の機能を 1 つの API にまとめることが多く、モバイル向け API の認可 (他人の会員番号での照会) は診断で必ず確かめたい箇所。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2611/27/2000003510/)

> 補足: 11/27〜29 は週末と重なり、Security NEXT と piyolog の新しいインシデントの記事は、前号で扱った GMOペパボ、東京海上ダイレクト、ヴェレダ・ジャパン、ソースネクスト以外に見当たらなかった。文部科学省の政府調達情報システムの件は、省の発表が 11/25 で範囲外のため、前号と同じく本文から外した。ITmedia は 11/27〜28 に、漏えいのリスクを理由に会員制度や自社の EC を自ら閉じた企業の取材 (アゾンインターナショナルの「AZONET」、ゆで太郎システムの「バースデークラブ」) を載せた。どちらも発表が 10〜11 月上旬で範囲外のため、見出しにはしていない。

### 国内の注意喚起・ガイドライン・政策

#### [2026-11-27] デジタル庁、マイナンバーカードとデジタル証明書 (VC) で資格試験の本人確認と結果の証明を行う実証を始める。情報処理技術者試験の IPA も助言で参加
- **何が起きたか**: デジタル庁は、日本英語検定協会と契約し、英検、日商簿記検定、統計検定を対象に、受験の申し込み、試験の当日、結果の提出と検証の 3 段階で、マイナンバーカードのデジタル認証とデジタル証明書 (Verifiable Credentials) を使う実証を行うと発表した。漢検、日本語能力試験、IPA の情報処理技術者試験はアドバイザリーとして参加する。出願や教務の基盤を提供するシステムディと三菱総研 DCS も加わる。令和 7 年度の「在学資格証明デジタル化実証」の仕組みを資格試験に広げるもの。
- **なぜ重要か**: VC の発行、提示、検証の流れが、民間の試験団体や出願のシステムに入っていく。VC の検証側の実装 (署名の検証、失効の確認、提示の再利用の防止) は新しい診断の対象になる。
- 出典: [デジタル庁](https://www.digital.go.jp/press/74923a9b-19bd-4c09-9884-2b4ac3efc3ba)

#### [2026-11-27] 総務省、「不適正利用対策に関するワーキンググループ」第 17 回を 12/1 に開催と告知。傍聴の申し込みは 11/30 15 時まで
- **何が起きたか**: 総務省は、ICT サービスの不適正な利用 (特殊詐欺などに使われる通信サービス) の対策を議論する WG の第 17 回を 12/1 (火) 15 時から Web 会議で開くと告知した。議題は事業者団体と有識者からのヒアリングと意見交換。前号では第 16 回の資料の公開を扱った。
- **なぜ重要か**: SMS、携帯電話の回線、IP 電話の本人確認と不正利用の対策は、フィッシングや SIM スワップの被害に直結する。週次で議論が進んでおり、事業者の義務の範囲が変わる可能性がある。
- 出典: [総務省](https://www.soumu.go.jp/main_sosiki/kenkyu/ICT_services/02kiban18_02000525.html)

> 補足: JPCERT/CC (注意喚起、Weekly Report)、IPA の「重要なセキュリティ情報」、個人情報保護委員会、警察庁は、11/27〜29 に新しい掲載を確認できなかった (JPCERT/CC のベストレポーター賞 2026 は前号で既報)。

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| 2026-11-27 | CVE-2026-115283〜115287 (hitachi-sec-2026-218) | 日立 BladeSymphony BS2500 (02-02〜02-76) / BS500 (01-01〜02-76) の Virtage ファームウェア | HVM の管理コマンド (HvmSh) などに認証の欠落 (2 件) と DoS (3 件)。隣接ネットワークから情報の漏えい、改ざん、停止のおそれ。**修正版のファームウェアはなく**、HvmSh の利用者認証の有効化と、HvmSh / HCSM (LPAR Migration) のセキュリティレベルを High にする設定で回避 | 最大 8.8 (AV:A) | [日立](https://www.hitachi.co.jp/products/it/server/security/info/vulnerable/hitachi_sec_2026_218_en.html) |
| 2026-11-27 | CVE-2026-115288 (hitachi-sec-2026-219) | 日立 BladeSymphony BS2500 / BS500 の Virtage ファームウェア | 別の認証の欠落。影響する版の一部に注記 (`*`) あり | 8.4 | [日立](https://www.hitachi.co.jp/products/it/server/security/info/vulnerable/hitachi_sec_2026_219_en.html) |
| 2026-11-27 | CVE-2026-105917 (hitachi-sec-2026-216) | 日立 RV3000 Log Monitor for VMware (CIM 版 98-09 未満 / 通常版 97-05 未満) | ファイルのパーミッションの不備で、ESXi ホストのアカウント情報が漏れるおそれ | 8.8 (AV:L) | [日立](https://www.hitachi.co.jp/products/it/server/security/info/vulnerable/hitachi_sec_2026_216_en.html) |

- 補足: JVN と JVN iPedia の 11/27〜29 の新着は、マイナアプリ (JVN#19729125) と EspoCRM (JVN#36592422) の 2 件だけで、いずれも前号で既報。上の表は、国内ベンダーが自社で公開し、NVD に 11/27 に載ったもの。
- 診断の観点: BladeSymphony の件は、**修正版がなく設定で回避する** 種類で、既定の設定のまま運用されている環境が残りやすい。HVM の管理用のネットワークがほかのセグメントから届くかどうかを、構成の確認で必ず見たい。RV3000 の件は ESXi の資格情報を扱う監視ツールで、ESXi を狙うランサムウェアの前段に使われうる。

### 国内コミュニティ・研究・イベント

#### [2026-11-28] Zenn: GA した「AWS Continuum for Code Vulnerabilities」を、実在の PHP リポジトリ (約 4.5 万行) で試した検証
- **何が起きたか**: 筆者は、AWS の自律型のコード脆弱性の検出サービス (2026 年 10 月 GA、旧 AWS Security Agent を統合) を、S3 連携で自前の PHP のコードにかけた。誤検知の抑制を測るため、偽の検出 2 件と修正済み 1 件を API (CreateCodeFinding) で投入した。いずれも「悪用可能」に昇格しなかった。偽の申告をきっかけに、実在しそうな別の箇所を指摘した例もあった。課題は計 22 件 (重大 5・高 7・中 6・低 4) で、全件が検証とパッチの生成まで完了した。AWS の公称値 (CyberGym-E2E で 89.0%) は C/C++ のメモリ安全性のバグだけで、評価も AWS 自身だと注意している。
- **なぜ重要か**: 「実際に動かして確かめる」型の AI 診断が、C/C++ 以外の Web アプリでどこまで効くかを、利用者側が自分の正解で測った貴重な報告。ソースコード診断の業務でこうしたツールを併用するときの評価の方法として参考になる。
- 出典: [Zenn](https://zenn.dev/mafukuda/articles/aws-continuum-code-vuln-review)

#### [2026-11-27] piyolog: 「ARTEX」を使った攻撃の観測と被害組織の公表のまとめ
- **何が起きたか**: piyolog が、Amazon (おとりのセンサー網 MadPot で捕捉した攻撃者のエージェントの記録)、Check Point (露出していた 10 の管理画面と DB)、Microsoft などの公表を日本語で整理した。エージェントが成功したのは、既定やハードコードの認証情報、公開物に残ったキー、認証のない推論のエンドポイントなど、基本の対策が欠けた所だった。狙われたのは One API、New API、LiteLLM、Dify、Langflow、RAGFlow、Ollama など、インターネットに公開された AI アプリと LLM のゲートウェイ。Anthropic の Opus 5.5 だけがガードレールで止め、運用者は中国のモデルに切り替えた、という記述もある。
- **なぜ重要か**: 英語の一次情報が分散している ARTEX の件を、日付と出典つきで追える国内の資料。顧客への説明や社内の注意喚起の根拠に使いやすい。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/11/27/134842)

#### [2026-11-28] Zenn: Discord のアカウントの乗っ取りの経路を、QR ログインとトークンの窃取の PoC で検証
- **何が起きたか**: 筆者は、自分の検証用のアカウントと端末で 2 つを実演した。(1) 攻撃者の端末に出した QR コードを「本人確認」と偽って読ませると、ID とパスワードなしでログインが成立する。(2) 情報窃取型のマルウェアが、テキストファイルを開いたように見せながら、裏でトークンやブラウザーの cookie を集める。
- **なぜ重要か**: QR ログインの悪用 (QRLjacking) は、パスキーや 2 要素認証を入れても防げない経路。QR でのログインを持つ自社のサービスは、承認の画面にログイン元の端末と場所を出しているかを確かめたい。
- 出典: [Zenn](https://zenn.dev/shizuku1984/articles/0420dd956aac80)

#### [2026-11-27] イベント: プライム・ストラテジー「KUSANAGI サミット 2026」(12/10) で AI 時代の Web セキュリティの対策を解説
- **何が起きたか**: マイナビニュースによると、高速化した WordPress の実行環境 KUSANAGI のイベントが 12/10 に開かれ、AI 時代の Web セキュリティの対策がテーマの 1 つになる。
- **なぜ重要か**: 国内では WordPress が今も多く、今日の CVE の表にも WordPress のプラグインの認証なしの RCE が 2 件ある。運用者向けの情報源として押さえておきたい。
- 出典: [マイナビニュース](https://news.mynavi.jp/techplus/article/20261127-5420307/)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-11-29] 認証 (5): 2 要素認証は「違う種類の要素が 2 つ」あって初めて効く。メールのコードと SMS のコードが弱い理由を確かめる
- **種類**: 認証 / 2 要素認証 / SIM スワップ
- **今日の範囲**: Web Security Academy「Vulnerabilities in multi-factor authentication」の冒頭と、最初の節「Two-factor authentication tokens」。
- **仕組みの肝**: 2FA は「知っているもの (パスワード)」と「持っているもの (別の機器が出す一時的なコード)」の組み合わせで、強さは実装で決まる。作りが悪ければ破られるか、丸ごと回避される。
  - **要素は別の種類でなければ意味がない**: メールでコードを送る方式は、Academy の見方では「知識の要素を 2 回確かめている」だけ。コードを受け取るのに要るのはメールのアカウントへのログインで、それはログインの資格情報にひもづいている。
  - **機器の中で作るコードが本来の形**: 専用の機器 (RSA トークン、キーパッド型の機器) や、Google Authenticator のような専用アプリは、コードを機器の中で生成する。
  - **SMS は「送られてくる」コード**: 電話を「持っている」ことの確認にはなるが、コードは機器で作られず、通信で届く。途中で傍受されうる。
  - **SIM スワップ**: 攻撃者が被害者の電話番号の SIM を手に入れると、SMS が攻撃者に届き、コードもそのまま渡る。
- **実例で見ると**:
  - **大阪府八尾市の市議の被害 (2024 年 4 月、ITmedia NEWS)**: ソフトバンクの回線が突然圏外になり、名古屋の店舗で SIM が新しい iPhone に差し替えられていた。その後 PayPay に約 5 万円がチャージされて使われ、ソフトバンクカードのオートチャージ約 13 万円も使われ、225 万円の腕時計のローンの申し込みまで通った。同社の社長は決算会見で謝罪し、店頭の本人確認 (マイナンバーカードの原本の確認と二重の確認) が一部の店で徹底されていなかったと説明した。Academy の言う SIM スワップで、電話番号にひもづく確認が丸ごと攻撃者に渡った例。
  - **国内の手口の整理 (ASCII.jp、キヤノン MJ のサイバーセキュリティ情報局)**: 国内では、店頭で SIM のサイズ変更や紛失を装って再発行させる方法と、MNP で番号を別の事業者に移す方法が挙げられている。対策として、SMS の代わりに認証アプリやハードウェアトークンを使うことを勧めている。
- **自分の診断で試すこと**:
  - **2 つ目の要素の種類を書き出す**: 認証アプリ、専用機器、SMS、メールのどれか。メールだけなら「2 要素になっていない」と報告に書く。パスワードの再設定もメールで完結するなら、メールの乗っ取り 1 つで全部が破れる。
  - **弱い方式に落とせないか見る**: 認証アプリを設定済みのアカウントで、ログイン画面から SMS やメールのコードに切り替えられるかを試す。切り替えられれば、強い方式を入れた意味が薄れる。
  - **電話番号の変更の守りを見る**: ログイン後に、コードの送り先の電話番号やメールアドレスを、パスワードや現在のコードの再入力なしで変えられないかを確かめる。
  - **通知の有無を見る**: 2FA の方式や送り先が変わったとき、元の連絡先に通知が届くか。届かなければ、乗っ取りに気づけない。
- 出典: [Web Security Academy: Vulnerabilities in multi-factor authentication](https://portswigger.net/web-security/authentication/multi-factor) / [ITmedia NEWS (房野麻子)](https://www.itmedia.co.jp/news/article/2405/30/1240530156/) / [ASCII.jp (サイバーセキュリティ情報局)](https://ascii.jp/elem/000/004/143/4143654/)

### [2026-11-29] 認証 (6): パスワードが通った時点で「ログイン済み」になっていないか。コードの画面を飛ばして中のページを直接開く
- **種類**: 認証 / 2FA の回避 / セッション管理
- **今日の範囲**: 同じページの 2 番目の節「Bypassing two-factor authentication」。
- **仕組みの肝**: パスワードの入力とコードの入力が別のページに分かれていると、1 段目が通った時点で利用者が実質「ログイン済み」の状態になっていることがある。
  - **確認が抜ける場所**: ログイン後だけ見られるページを読み込むときに、2 段目を終えたかどうかをサーバーが確かめていない。
  - **起きること**: 1 段目のあと、コードの画面を無視して中のページへ直接移動すると、そのまま使える。パスワードさえ分かれば 2FA は無いのと同じになる。
  - **先に配られたセッション**: 根は「コードの確認より前に、使えるセッションを渡している」こと。コードの画面は、見た目の関門でしかない。
- **実例で見ると**: **Drugs.com の VDP への報告 (HackerOne #2315420、2024 年 1 月報告、HackerOne のブログが解説)**: ログイン (`/account/login`) で正しい資格情報を送ると、メールで届く 6 桁のコードを求める画面 (`/account/verify-access/`) に進む。この時点で、有効なセッションの cookie がすべて発行済みだった。コードの画面を出すかどうかは `bb_refresh` という cookie 1 つで決まっていて、それを消して読み込み直すと、コードなしでログイン後の操作ができた。医療の情報を扱うため、重大度は Critical。Academy のこの節の「2 段目を終えたかを確かめずにページを出す」そのもの。
- **自分の診断で試すこと**:
  - **1 段目の直後の cookie を記録する**: パスワードを送った応答で、セッションの cookie がもう発行されていないかを見る。コードの入力の前後で cookie の値が変わらなければ疑う。
  - **中のページを直接開く**: コードの画面で止めたまま、マイページや設定の URL を直接要求する。ログイン画面に戻されず中身が返れば当たり。
  - **API も別に試す**: 画面は戻されても、裏の API (プロフィールの取得、設定の変更) が同じセッションで応答することがある。画面と API の両方で確かめる。
  - **関門を決めている値を探す**: 「2FA 未完了」を表す cookie やパラメーターがクライアント側にあれば、消す、値を変える、で挙動が変わるかを見る。変われば、判定がサーバーの側に無い証拠。
  - **2FA を有効にする前のセッション**: 2FA を有効にしたあと、別の端末に残っていた古いセッションが失効するかも合わせて見る。
- 出典: [Web Security Academy: Vulnerabilities in multi-factor authentication](https://portswigger.net/web-security/authentication/multi-factor) / [HackerOne Blog (Andrew Pratt)](https://www.hackerone.com/blog/how-inadequate-authentication-logic-led-mfa-bypass-and-account-takeover)

### [2026-11-29] 認証 (7): 2 段目で「誰のコードか」を決めている値を差し替える。4〜6 桁のコードは、失敗でログアウトさせるだけでは総当たりを防げない
- **種類**: 認証 / 2FA の論理の欠陥 / 総当たり
- **今日の範囲**: 同じページの残りの 2 節「Flawed two-factor verification logic」と「Brute-forcing 2FA verification codes」。multi-factor のページはここまでで完了。
- **仕組みの肝**: 1 段目を通った利用者と、2 段目でコードを出す利用者が同じかを確かめていないと、他人のアカウントの 2 段目だけを攻撃できる。コードが短い数字なら、総当たりと組み合わさる。
  - **Academy の例**: `POST /login-steps/first` の応答が `Set-Cookie: account=carlos` を返し、`POST /login-steps/second` はこの `account` の cookie を見て、どのアカウントのコード (`verification-code`) かを決める。
  - **差し替え**: 攻撃者は自分の資格情報で 1 段目を通り、2 段目で `account` の値を被害者の名前に変える。被害者のパスワードは 1 度も要らない。
  - **総当たりとの連鎖**: コードは 4 桁か 6 桁の数字が多い。総当たりの対策が無ければ、利用者名だけで任意のアカウントに入れる。
  - **ログアウトは対策にならない**: 何回か間違えたら自動でログアウトさせる作りはよくあるが、攻撃者は「1 段目からやり直す」手順ごと自動化できる。Academy は Burp Intruder のマクロと Turbo Intruder を挙げている。
- **実例で見ると**:
  - **GitLab への報告 (HackerOne #149598、2016 年 7 月、報告者 yaworsk)**: 2FA のコードは 10〜19 回送ると 30〜40 秒ほど制限がかかる。ただし利用者名とパスワードを送り直すと、さらに 9 回ほど試せた。コードは 6 桁で有効は約 60 秒。報告者の見積もりでは、パスワードを知る攻撃者が 3.5 日 (5,000 回) で約 9.5%、7 日 (10,000 回) で約 18% の確率で当てられる。被害者への通知は無かった。「1 段目のやり直しで回数が戻る」は、Academy の言う自動化で越えられる対策の典型。
  - **GitHub のバグバウンティの告知 (2014 年 1 月、報告者 @joernchen)**: 2 要素認証のコードの試行に、十分な回数制限がかかっていなかった。パスワードを手に入れた攻撃者は、コードを無制限に試せた。修正は、既存の回数制限を 2FA の試行にも広げること。
- **自分の診断で試すこと**:
  - **2 段目の「誰」を決める値を特定する**: 2 段目の要求から、利用者を示す cookie、隠しフィールド、JSON の項目を探す。検証用の 2 つのアカウントで、A で 1 段目を通り、その値だけ B に変えてコードの画面を要求する。B あてのコードが発行される、または B として通れば当たり。
  - **サーバー側のひもづけを確かめる**: 利用者を示す値を消したり空にしたりして、エラーになるかを見る。セッションの中の情報だけで判定していれば、差し替えは効かない。
  - **コードの回数制限を数える**: 自分のアカウントで間違ったコードを続けて送り、何回で止まるか、止まる単位 (セッション、アカウント、IP) は何かを記録する。
  - **やり直しで回数が戻るかを見る**: 制限やログアウトのあと、1 段目からやり直すと、同じコードのまま試行回数が戻るかを確かめる。戻るなら、制限は実質無い。あわせて、やり直しのたびにコードが新しくなるか、古いコードが無効になるかも見る。
  - **コードの寿命と使い回し**: 有効な時間、1 度使ったコードがもう 1 度通らないか、複数のコードが同時に有効でないかを確かめ、桁数と合わせて当たる確率を報告に書く。
- 出典: [Web Security Academy: Vulnerabilities in multi-factor authentication](https://portswigger.net/web-security/authentication/multi-factor) / [GitLab Issue #19799 (HackerOne #149598)](https://gitlab.com/gitlab-org/gitlab-ce/issues/19799) / [GitHub Bug Bounty (@joernchen)](https://bounty.github.com/2014/01/31/2fa-brute-force.html)

<!-- bounty:end -->

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 85 (RSS / Atom 約 75、NVD API、CISA KEV JSON、EPSS API、oss-security、各社の公式ページ、WebSearch)
- 採用件数: AI技術=11 / AIセキュリティ=5 / セキュリティ=13 / CVE=16 行 / 国内インシデント=1 / 国内政策=2 / JVN=3 / 国内コミュニティ=4
- 除外理由内訳: 古すぎ=約 10 / 重複=約 30 / 日付不明=2
  - 古すぎ (掲載は範囲内だが、元の発表が範囲外): 文部科学省の政府調達情報システム (11/25 発表)、Cognition の SWE-2.1 (11/24 リリース)、Microsoft の agent-framework の PyPI 改ざん (11/17)、Windows のベースライン保護 (11/17)、デロイトの生成 AI の調査 (11/24)、内部監査の AI リスク監査 5.7% (11/25)、アゾン AZONET (11/6)、ゆで太郎 (10/28)、GitHub の git push による RCE (CVE-2026-3854、3 月修正の再掲)、AI 音声による虚偽通報 (NPR の 11/11 の記事の紹介)、デジタル庁の RSS に一括で載った過去のガバメント AI の記事 (本文の公開日は 2025〜2026 年 4 月)
  - 重複: CISA KEV の 11/27 追加 (GeoServer CVE-2026-120705 / 129243、Drupal CVE-2026-136716)、Erlang/OTP ssl (CVE-2026-124286)、Hex の侵害、myColorado、Q-Dir / DesktopOK、pCloud Pass、Boston Scientific、SAP、米空軍 Cloud One、英国 DWP、Flight Centre、FIFA、ARTEX、GMOペパボ、KARTE / Peach、NFS2ROOT、Claude Ship、Skills over MCP、Google Workspace の MCP 必須化、OpenRouter / MiniMax、LXD の OIDC (CVE-2026-135384)、Mitel OpenScape 4000、ToolJet の OAuth、マイナアプリ、EspoCRM、東京消防庁アプリ、HPE AirWave / SolarWinds Serv-U / VMware (Security NEXT の 11/27 掲載だが、ベンダーの公表は 11/24 で、VMware は前号までに既報)
  - 日付不明: Zenn の MCP の filesystem サーバーの記事 (本文を取得できず)、AI×Security Conference 2026 の参加レポート (本文を取得できず)
- 取得失敗ソース:
  - ScanNetSecurity: RSS、記事一覧とも 17 バイトの空の応答。Security NEXT と ITmedia で代替
  - VentureBeat / GMO イエラエ / MBSD / ZDNet Japan / 個人情報保護委員会の feed: XML として解釈できず
  - Microsoft Security Blog の feed: XML として解釈できず (期間内の記事は他媒体でも見当たらず)
  - The Register の e-government の SQLi の記事: 404 のため不採用
  - Exim の修正コミット: code.exim.org が 404、GitHub のミラーはこのセッションの権限外のため、告知の URL で代用
  - MarkTechPost の記事ページ: 取得できず、feed の本文を使った
  - WebSearch: 11/27 以降の記事の索引が薄く、Exim / Telegram の検索では古い結果しか返らなかったため、RSS と記事本文の curl を主に使った
  - 期間内の新着なし (取得は成功): OpenAI News、Anthropic News、Google AI Blog、DeepMind、Embrace The Red、arXiv cs.CR (週末)、Krebs、Talos、Unit 42、watchTowr Labs、PortSwigger Research、Project Zero、ZDI、Trail of Bits、The DFIR Report、SentinelLabs、Elastic Security Labs、Rapid7、GitHub Security Lab、Cloudflare、JPCERT/CC Eyes、IPA の alert-rss、LAC、トレンドマイクロ、NRI セキュア、Flatt Security、JC3
- 備考: 米国の感謝祭の翌日と週末、日本の週末が重なり、一次情報が少なかった。Exim の CVE-2019-10149、Shiro の CVE-2014-0074、iOS の Coruna / DarkSword は背景として引いた過去の事例。

</details>
