# KEDA Daily Digest — 2026-12-18 (JST)

> 採用範囲: 公開日 2026-12-16 〜 2026-12-18
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

- **AI 側**: Mistral が open-weight の **Mistral Nano** と **Mistral Flash 5** (422B) を公開しました。Anthropic は Claude の音声モードで作業を頼めるようにし、口述入力と「Quick Write」を加え、Claude for Outlook の正式提供も告知しています。ほかに、Meta の Muse Video 2 / Image 2、Lovable のネイティブアプリ生成、米商務長官による「中国に入った GPU を止める」規則の予告、Google と FTC の 10 億ドルの和解がありました。
- **AI セキュリティ**: エージェントの「スキル」が参照する**持ち主のいなくなったパッケージ名を取り直す攻撃 (skill rotsquatting)** が報告されました。研究者が置いた無害なパッケージは 48 時間で 20 万回超ダウンロードされ、Fortune 500 企業のエージェントからも取得されています。AI が設計したという楕円曲線離散対数の新しいアルゴリズムの論文も出ました (実用的な脅威ではないと著者自身が見積もっています)。
- **セキュリティ側**: **PHP が 12/17 に 5 系列の修正版を出しました**。Apache の mod_php に 20 年以上前からあった Critical 2 件 (CVSS 9.2) と、**gb18030 によるエスケープの回避 (SQLi)**、**レガシー文字コードによるシェルのエスケープの回避** が含まれます。悪用が始まったものとして、Barracuda ESG (CVE-2026-151754) と Drupal の JSON:API (CVE-2026-154269) が KEV に入り、Microsoft は IIS2Bleed の悪用を確認しました。米司法省の緊急連絡システムが NemesIIS と AI の攻撃ツールで侵害されたことも確認されています。
- **国内**: SBI ネオバンキングシステムへの不正アクセスで、**愛媛銀行・宮崎銀行などのスマホアプリが止まり、振込先の口座番号やアクセストークンが漏えい**しました。NTT 西日本は、大学向けの証明書発行サービスから **9 大学・約 12 万人分の証明書 PDF** が漏えいしたと発表しています。日本ラッドは、クラウド集計サービス「アタボー5」で **IIS の脆弱性を突かれ、2 社の全データがランサムウェアで使えなくなった**と公表しました。PHP の修正版に合わせ、国税庁やゲームなどの官民サービスが一斉に止まっています。
- **今日まず見るべき 2 件**: (1) PHP 12 月の修正版 (深掘り)。mod_php の構成と、gb18030 / GBK / Shift_JIS の扱いは、自分の診断対象でそのまま確認できます。(2) NemesIIS / IIS2Bleed のパッチを当てた IIS で、**machineKey を替えたか**。国内でもランサムウェアの被害の公表が出始めました。

## 今日の深掘り

### PHP の 12 月の修正版: mod_php の Critical 2 件 (20 年以上前から) と、「文字コードでエスケープを抜ける」2 件

- **概要 (事実)**: PHP の開発チームは 2026-12-17 (14:00 UTC 前後) に、PHP 8.2.37 / 8.3.38 / 8.4.29 / 8.5.14 / 8.6.1 を公開しました。前日に「最高は CRITICAL だが、既定でない設定か一般的でない構成が必要」と予告していたものです。ChangeLog には GHSA が 15 件並びます。中心は、PHP を Apache のモジュールとして動かす構成 (apache2handler / mod_php) の Critical 2 件です。
  - **CVE-2026-151113** (GHSA-6mvj-rw88-vq2q、CVSS 4.0 で 9.2、CWE-416): Apache が内部リダイレクトをかけると、PHP が処理中のリクエストの中で 2 つ目の PHP リクエストを始めて終わらせます。その終了処理が、1 つ目のリクエストがまだ使っているメモリとリクエストの状態を解放してしまう use-after-free です。
  - **CVE-2026-150630** (GHSA-q3c8-9r63-7m6r、9.2、CWE-416): `virtual()` か SSI で別の PHP スクリプトを読み込んでいて、読み込まれた側が致命的エラー、実行時間の超過、クライアントの切断で中断されると、呼び出し元がそのまま実行を続けます。その結果、解放済みの値を読んだり、範囲外に書いたりします。
- **技術的な中身**:
  - CVE-2026-151113 の入口は `ErrorDocument 400` を PHP で処理している構成です。NVD の説明では、**任意の PHP スクリプトに、枠組みが壊れた chunked の multipart リクエストを送るだけ**で発火します。認証は要りません。BleepingComputer によると、500 のエラーページを PHP で出していて、アプリが攻撃者の値を応答ヘッダに入れ、それを Apache が拒否する場合にも起きます。400 の経路ではコマンドの実行まで実証されていますが、ASLR の回避が要ります。暫定策は、エラーページを Apache 組み込みか静的なものにすることです。ただし、これですべての経路が塞がるわけではありません。
  - CVE-2026-150630 は、`virtual()` / SSI の入れ子で、**中断を攻撃者が起こせるか** (接続を切る、重い処理で時間切れにする) が鍵です。実行が実証されていますが、アプリの振る舞いと配備されたバイナリの知識に依存します。
  - BleepingComputer によると、CVE-2026-151113 は PHP 4.4.1 / 5.0.5、CVE-2026-150630 は PHP 4.3.4 から存在していました。PHP-FPM と PHP-CGI は対象外です。
  - 診断の観点で見逃せないのが残りの 2 件です。**CVE-2026-151070** (GHSA-2pc2-jj6q-5rph、9.3、CWE-89) では、mysqlnd が gb18030 の「後ろに正しい続きバイトがない先頭バイト」をエスケープしません。そのため、PHP がクォートの前に付けたバックスラッシュを、MySQL のサーバー側がその先頭バイトと合わせて 1 文字として読みます。接続の文字コードが gb18030 なら、`mysqli_real_escape_string()`、`PDO::quote()`、**PDO_MySQL のエミュレートしたプリペアドステートメント**の値でも SQLi が成立します。
  - **CVE-2026-128988** (GHSA-8w5p-3fr7-83xp、9.2、CWE-78) では、`escapeshellcmd()` / `escapeshellarg()` と `mail()` の第 5 引数のエスケープが、LC_CTYPE で決まるマルチバイト文字のバイトを、シェルのメタ文字かどうか確かめずにコピーします。**続きバイトに ASCII が入る文字コード (GBK、GB18030、Big5、Shift_JIS)** を `setlocale()` で選び、ロケールを解釈する `/bin/sh` (bash など) がそれを引き継ぐ構成で、コマンドインジェクションになります。
  - ほかに、mysqlnd のグリーティング / 列定義パケットの過読み (CVE-2026-151083)、OPcache の共有キャッシュの型の取り違え (CVE-2026-150690)、JIT のメモリ破壊 (CVE-2026-150691)、PHP-FPM のサンプルのステータスページの XSS (CVE-2026-150387)、SOAP の WSDL の再帰による異常終了 2 件などが直っています。
- **背景・経緯 (背景引用)**:
  - 「マルチバイトの先頭バイトがバックスラッシュを飲み込む」のは、GBK / Big5 と `mysql_real_escape_string()` でおなじみの古典的な SQLi の型です (MySQL 側の CVE-2006-2753、2006 年)。今回はその型が、gb18030 と mysqlnd で 20 年後にもう一度出てきました。
  - 文字コードの変換でコマンドラインの解釈を抜ける例としては、Windows の Best-Fit 変換による PHP-CGI の引数インジェクション (CVE-2024-4577、2024 年) があります。
  - PHP の「緊急」の修正は、10 月の PHP2Shell (CVE-2026-109618 / 109619、本紙 12-15 号でサイバートラストの分析を紹介) から 3 か月連続です (ITmedia)。
- **なぜ今これが重要か (評価)**:
  - Critical 2 件は「mod_php + PHP の ErrorDocument / virtual() / SSI」という条件付きです。それでも、**レンタルサーバーや古い社内システムで今も一般的な構成**で、認証が要りません。PoC が出れば、ErrorDocument の設定を外から推測しやすい 400 の経路から狙われると考えられます。修正版は公開済みなので、差分から PoC が出るまでの時間は短いはずです。
  - gb18030 と Shift_JIS のエスケープ回避は、**「エスケープ関数を通しているから安全」という指摘の前提を崩す**ものです。Shift_JIS が名指しされている以上、国内のレガシーな PHP アプリ (`setlocale(LC_ALL, 'ja_JP.SJIS')` のまま `exec()` を呼ぶ帳票・バッチ系など) は、ソースコード診断で一度は洗う価値があります。
  - 国内では、修正版の公開に合わせて国税庁、群馬県立図書館、消防本部、Cygames の Shadowverse: Worlds Beyond、コドモンなどが一時停止を予告しました (ITmedia)。「止めて当てる」運用が定着しつつあり、逆に**止められない組織の古い mod_php が取り残される**形になりやすいと見ています。
  - 12/18 朝の時点では、公開情報で実際の悪用や公開 PoC は確認できていません (KEV 未登録、EPSS の値も未付与)。
- **読者が今日できること**:
  - 対象のサーバーで `apachectl -M 2>/dev/null | grep -i php` を実行し、`php_module` / `php7_module` が出れば mod_php です。続けて `grep -RniE 'ErrorDocument\s+(400|500)\s+\S+\.php' /etc/apache2 /etc/httpd` と、アプリのコードの `virtual(` / SSI の `<!--#include virtual=` を確かめる。該当すれば最優先で 8.2.37 / 8.3.38 / 8.4.29 / 8.5.14 / 8.6.1 に上げ、それまではエラーページを静的にする。
  - ソースコード診断では、`grep -RniE "gb18030|set_charset\(|charset=gb|SET NAMES" ` で接続の文字コードを、`grep -RniE "setlocale\(.*(GBK|GB18030|BIG5|SJIS|Shift_JIS|CP932)"` でロケールを洗い、`escapeshellarg` / `escapeshellcmd` / `mail(` の第 5 引数と同じ処理の流れに乗っていないかを見る。
  - 修正版に上げられない環境では、PDO_MySQL の `PDO::ATTR_EMULATE_PREPARES` を false にする (本物のプリペアドステートメントにする)、シェルを経由しない `proc_open()` の配列の引数に切り替える、を当面の策として提案する。
- 出典: [PHP 公式 (12/17 のリリース告知・12/16 の予告)](https://www.php.net/) / [PHP 8 ChangeLog](https://www.php.net/ChangeLog-8.php) / [GHSA-6mvj-rw88-vq2q](https://github.com/php/php-src/security/advisories/GHSA-6mvj-rw88-vq2q) / [GHSA-q3c8-9r63-7m6r](https://github.com/php/php-src/security/advisories/GHSA-q3c8-9r63-7m6r) / [GHSA-2pc2-jj6q-5rph](https://github.com/php/php-src/security/advisories/GHSA-2pc2-jj6q-5rph) / [GHSA-8w5p-3fr7-83xp](https://github.com/php/php-src/security/advisories/GHSA-8w5p-3fr7-83xp) / [BleepingComputer](https://www.bleepingcomputer.com/news/security/php-fixes-two-critical-rce-flaws-in-apache-mod-php/) / [ITmedia NEWS (国内のサービス停止)](https://www.itmedia.co.jp/news/article/2612/17/2000004148/) / 背景: CVE-2006-2753、CVE-2024-4577、本紙 2026-12-15 号

## AI 技術・トレンド

### [2026-12-17] Mistral、open-weight の「Mistral Nano」と「Mistral Flash 5」を公開 (Mistral takes aim at China's open AI dominance with two new models)
- **何が起きたか**: 仏 Mistral が open-weight のモデル 2 本を公開した。同社の Pierre Stock 氏は、**Flash 5 (422B パラメータ) は DeepSeek V4.1 Flash と同等**で、Moonshot の Kimi K3.1 には及ばないが 7 分の 1 の大きさだと説明している。Nano は Claude Haiku 5.5 と同等の性能だと主張する。どちらも NVIDIA と組んでゼロから事前学習し、長いエージェントの処理に向けて attention を作り込んだという。Artificial Analysis の評価では、Flash 5 が Amazon の Ergo を知能指数で上回った。
- **なぜ重要か**: 今週は DeepSeek-V4.1-Flash (本紙 12-17 号) に続き、手元で動かせる強いモデルが欧州からも出た。診断のデータを外に出せない案件で、ローカルの LLM を使う選択肢が増える。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/17/mistral-takes-aim-at-chinas-open-ai-dominance-with-two-new-models/)

### [2026-12-17] Anthropic、Claude の音声モードで作業を頼めるように。口述入力と「Quick Write」も追加
- **何が起きたか**: Anthropic は Claude の音声モードを、会話だけでなく、資料・文書・スプレッドシートの作成などの作業を頼めるように拡張した。Claude が作業している間も話し続けられる。ほかのアプリやサイトに口述で入力する機能と、「木曜で大丈夫、ただ 2 時にできる？と伝えて」のような指示からメールの返信の下書きを作る **Quick Write** も加えた。同社によると、画面のスクリーンショットは撮らず、画面の文字を読むときは許可を求める。音声は保存せず、学習にも使わない。口述は 60 言語に対応する。
- **なぜ重要か**: 画面の文字を読む権限を持つ常駐の入力支援は、ほかのアプリの内容に触れる新しい経路になる。業務端末に入れる前に、アプリ単位の「常に許可」の設定を管理者が決めておくべきだ。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/17/claude-will-now-let-you-trigger-tasks-and-write-emails-by-voice/) / [The Verge](https://www.theverge.com/ai-artificial-intelligence/1058421/anthropic-claude-quick-write-dictation)

### [2026-12-16] 「Claude for Outlook」が正式提供。Excel・PowerPoint・Word と 4 つそろう
- **何が起きたか**: Anthropic は、Outlook のアドイン「Claude for Outlook」をパブリック β から正式版にし、すべての有料プランで使えるようにしたと告知した (正式提供は 11/17)。未読メールの整理、要約、返信案の作成、空き時間の確認ができ、「文体が堅すぎる」といった修正の指示を保存して以降のメールに生かす機能が加わった。
- **なぜ重要か**: メールは間接プロンプトインジェクションの最大の入口だ。社外からのメールを読んで返信を作るアドインが正式版になったことで、メール経由で AI に指示を埋め込む攻撃の評価が、診断のメニューとして現実的になる。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/17/2000004108/)

### [2026-12-16] Meta、動画生成「Muse Video 2」と画像生成「Muse Image 2」を公開
- **何が起きたか**: Meta は Meta Superintelligence Labs (MSL) の動画生成モデル Muse Video 2 と画像生成モデル Muse Image 2 を発表し、AI エージェント「Muse」などで提供を始めた。音声つきの動画を最大 30 秒作れ、せりふと効果音を映像に同期させ、登場人物や画風をそろえたまま複数のシーンの長い動画を作れるという。TechCrunch によると、同社は 12/17 に音声対話モデル Muse Realtime も出している。
- **なぜ重要か**: 人物の一貫性を保てる音声つきの動画が大手の SNS 基盤で簡単に作れるようになり、なりすましの動画や音声による詐欺の材料が増える。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/17/2000004107/) / [TechCrunch](https://techcrunch.com/2026/12/17/metas-muse-wants-to-be-the-voice-of-your-app/)

### [2026-12-17] Lovable、プロンプトから iOS / Android のネイティブアプリを作って配布できるように
- **何が起きたか**: ノーコードの AI 開発サービス Lovable は、Web アプリに加え、ストアで配布するネイティブの iOS / Android アプリを、すべての有料プランで作れるようにした。Replit は 1 月に同様の機能を出しており、競合の Anything は Apple の審査との衝突の後、12 月初めにサービスを終えている。
- **なぜ重要か**: 開発の経験がない人が作ったモバイルアプリがストアに増えると、API キーの埋め込み、バックエンドの認可の欠落、Firebase / Supabase の設定の不備といった「量産型」の欠陥が増える。モバイルアプリの診断の需要と、見るべきポイントがはっきりしてくる。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/17/lovable-now-lets-you-vibe-code-native-ios-and-android-apps/)

### [2026-12-17] Google、医療向けの open な埋め込みモデル「EmbeddingGemma for Biomedicine」を公開
- **何が起きたか**: Google DeepMind は、医療画像、臨床の文章、単一細胞の遺伝子発現のデータを同じ埋め込み空間に写す、軽量なマルチモーダルの埋め込みモデルを公開した。EmbeddingGemma 2 の端末内で動く構成を医療向けにしたもので、MedGemma 2 と組み合わせて、院内で完結する RAG やエージェント型の RAG を作れるとしている。
- **なぜ重要か**: 医療データを外部の API に出さない構成の選択肢が増える。一方で、院内に作られる RAG の基盤は、アクセス制御と取り込み文書の汚染 (RAG poisoning) という診断の新しい対象になる。
- 出典: [Google Blog](https://blog.google/innovation-and-ai/technology/health/embeddinggemma-biomed/)

### [2026-12-16] Hugging Face、「tokenizers v1.0.0」を公開。SIMD とパーフェクトハッシュで高速化
- **何が起きたか**: Hugging Face は、トークナイザのライブラリ tokenizers の 1.0.0 を出した。SIMD のビットストリーム処理で Unicode の依存を外し、語彙の検索にパーフェクトハッシュ (PtrHash) を使い、追加トークンの照合を SIMD で先頭バイトから探すなどして高速化したと説明している。
- **なぜ重要か**: 多くの推論基盤の下にある部品の大きな作り直しだ。正規化や特殊トークンの扱いの差は、プロンプトのフィルタを抜ける差 (トークナイザの差分) になりうるので、ガードレールを持つ製品は更新後の挙動を回帰テストしておきたい。
- 出典: [Hugging Face Blog](https://huggingface.co/blog/tokenizers-v1-release)

### [2026-12-17] OpenAI、2026 年の世界の選挙の振り返りを公開
- **何が起きたか**: OpenAI は、2026 年の各国の選挙で、有権者への情報提供、悪用の阻止、防御側への支援をどう行ったかをまとめた報告を出した。ChatGPT の週間利用者は、2 年前の選挙の時期から約 10 億人増えたとしている。
- **なぜ重要か**: 影響工作の摘発の事例は、AI を悪用するアカウントの検知の考え方 (何を手がかりに止めたか) を知る材料になる。12/15 の偽装求人の共同公表 (本紙 12-17 号) と合わせて読みたい。
- 出典: [OpenAI](https://openai.com/index/global-post-election-report)

### [2026-12-17] 国内: PayPay、ChatGPT 向けに「PayPay プラグイン」。会話に合ったクーポンを表示
- **何が起きたか**: PayPay は、ChatGPT の会話の内容に合った PayPay クーポンを表示し、その場で獲得できるプラグインの提供を始めた。「渋谷でランチ」と相談すると周辺で使えるクーポンを出し、PayPay アカウントと連携していればタップで獲得できる。獲得にはアカウントの連携と情報提供への同意が要る。
- **なぜ重要か**: 国内の決済事業者のアカウントが、ChatGPT のアプリ連携の中に入ってきた。連携の認可の範囲 (何を読めて何ができるか) と、会話に埋め込まれた指示で意図しない操作をさせられないかは、今後の診断・評価の論点になる。
- 出典: [ITmedia AI+](https://www.itmedia.co.jp/aiplus/article/2612/17/2000004122/)

### [2026-12-17] 米商務長官、輸出規制の対象の GPU が中国に入ったら止まる仕組みを義務づける規則を「1 か月以内」に出すと証言
- **何が起きたか**: 米上院銀行委員会の公聴会で、ラトニック商務長官は、規制対象のチップの物理的な位置を追跡し、中国に入ったら動かなくする仕組みをソフトウェアに入れるよう、チップメーカーに義務づける規則を準備していると証言した。NVIDIA を名指しし、「密輸は起きている」と述べた。
- **なぜ重要か**: GPU に遠隔で停止できる仕組みを入れることは、裏を返せば、正規の利用者の環境でも停止の経路が攻撃面になることを意味する。位置の判定の偽装や、停止の命令の悪用は、ファームウェアの研究の新しい題材になりうる。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/17/lutnick-says-he-will-require-tech-to-brick-chips-and-gpus-smuggled-into-china/)

### [2026-12-16〜17] Google、子どもの検索で AI を既定で有効にした件で FTC と 10 億ドルで和解
- **何が起きたか**: 米 FTC は、Google が保護者の同意なく 13 歳未満の子どもの検索で AI を既定で有効にし、10 代向けの Gemini を転用したとする訴状を出し、同時に 10 億ドルの和解を発表した。Google は、学校が AI つきの検索を使うことを求めるのをやめ、学校や保護者が AI をオフにできるようにする。
- **なぜ重要か**: 「AI 機能を既定で有効にする」ことが、プライバシーの約束の違反として巨額の制裁の対象になった。製品の AI 機能を既定でオンにする企業には、同意と設定の設計が規制上のリスクになる。
- 出典: [The Record](https://therecord.media/google-ai-overview-ftc) / [TechCrunch](https://techcrunch.com/2026/12/16/google-will-let-schools-switch-off-ai-in-search-after-1b-ftc-settlement/)

### [2026-12-16] 元研究者の宣誓供述: Anthropic は Opus 4 の公開の 8 日前に安全基準を緩め、OpenAI は不都合な評価を前向きに書くよう指示されたと主張
- **何が起きたか**: 米 4 州による AI 大手の提訴 (本紙 12-17 号) で、元 Anthropic・元 OpenAI の研究者の宣誓供述書が提出された。元 Anthropic の Mrinank Sharma 氏は、2025 年 5 月の Claude Opus 4 の公開の 1 週間あまり前に、同社が防御すべき脅威から「国家に侵害された者を含む高度な内部者」を外したと述べた。OpenAI については、安全の研究者が不都合な結果を前向きに書くよう言われ、公開の担当チームが自分たちの安全性評価を承認していたという主張がある。OpenAI はコメントせず、Anthropic は以前の声明 (政府の強い監督には賛成だが、この訴訟には反対) を示した。
- **なぜ重要か**: 主張の段階で事実認定ではない。ただ、モデルの重みの保護の脅威モデルから「内部者」を外したかどうかは、モデルの窃取のリスクを考えるうえで具体的な論点だ。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/16/former-ai-researchers-allege-openai-and-anthropic-bent-safety-standards-to-stay-competitive/)

## AI セキュリティ

### [2026-12-17] エージェントのスキルが参照する「持ち主のいないパッケージ名」を取り直す攻撃「skill rotsquatting」。48 時間で 20 万回超の取得
- **何が起きたか**: Bloom Security は、AI エージェントの「スキル」(自然言語の手順とスクリプトをまとめたパッケージ) が、削除・改名されたパッケージやリポジトリ、期限切れのドメインを参照したまま残っている問題を報告した。同社は、既存のスキルが参照していた**未登録のパッケージ名を実際に取得して無害なパッケージを置いた**ところ、Fortune 500 を含む複数の企業のエージェントがそれを取得し、最初の 48 時間で 20 万回超のダウンロードがあったという。スキルは信頼された指示として解釈されるため、マーケットプレイスやミラーに広がると影響が大きいと指摘している。
- **なぜ重要か**: 「リポジトリも指示も改ざんせず、人の操作もなしに」企業の中でコードを動かせる。タイポスクワッティングでも依存関係の混同でもない、**スキルの文書が腐ることを突く**新しい型だ。診断では、社内で使うスキルや CLAUDE.md / AGENTS.md が名指しするパッケージ・URL・ドメインが今も正しい持ち主のものかを棚卸しする項目を加えたい。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/ai-agents-at-fortune-500-firms-download.html)

### [2026-12-15〜17] 清華大の研究者、AI (OpenAI Codex) が設計したという楕円曲線離散対数の準指数時間のアルゴリズムを公開。「人間は誰も検証していない」
- **何が起きたか**: 清華大学の博士研究員 Kaiyi Zhang 氏は、量子計算機なしで楕円曲線の離散対数問題を準指数時間で解くとする論文を出した。設計、数学、形式的な証明、執筆の多くを OpenAI Codex によるものとし、「現版では、人間が確かめて理解した部分はない」と明記している。著者自身の見積もりでも、実際の鍵を既存の攻撃より速く破れるわけではない。公開の当日の朝に OpenAI のアカウントが停止されたと本人は述べている (理由は公表されていない)。
- **なぜ重要か**: 現時点で Bitcoin / Ethereum の鍵が危ないわけではない。ただ、AI が生成した「未検証の暗号攻撃」が出て、検証より先に話題が広がる状況が始まった。12/5 の OpenAI / Anthropic による暗号の弱点の報告と合わせ、PQC への移行の計画を前倒しする根拠として使われるだろう。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/ai-generated-attack-on-bitcoin-and.html)

### [2026-12-17] GPT-6.3 Astra で「シュレッダーの紙の復元」「PIN の推測」「読唇」を試す投稿が拡散。The Verge の検証では結果はまちまち
- **何が起きたか**: OpenAI の GPT-6.3 Astra (本紙 12-12 号) の公開から数日で、切り刻まれた文書の復元、PIN の推測、読唇、ペンの動きからの筆跡の解読をさせる動画が SNS で拡散した。The Verge は自ら試し、結果はまちまちだが懸念すべきものだったと報じている。
- **なぜ重要か**: 物理的なセキュリティの前提 (シュレッダー、覗き見の防止、映像からの情報漏えい) が、汎用モデルで突き崩されうる。オフィスの撮影や会議の映像の公開に関する社内の基準を見直す材料になる。
- 出典: [The Verge](https://www.theverge.com/ai-artificial-intelligence/1058449/openai-gpt-astra-surveillance-machine)

### [2026-12-17] Transluce、AI チャットの外部評価者が製品と同じ画面に自動でアクセスできず、精神面の影響を検証できないと報告
- **何が起きたか**: 非営利の研究機関 Transluce は、チャットボットが精神的な危機や依存を悪化させるかを外部から評価するには、利用者と同じ製品の画面への自動化されたアクセスが必要だが、大手はそれを開いていないと報告した。模倣を防ぐための利用規約や技術的な制限が、評価も妨げているという。
- **なぜ重要か**: AI 製品の安全性の評価は、セキュリティの診断と同じく「許可された自動テスト」の枠組みが要る。脆弱性の開示のポリシー (VDP) のように、安全性の評価者向けの許可の制度が業界の論点になりつつある。
- 出典: [TechCrunch](https://techcrunch.com/2026/12/17/frontier-labs-arent-opening-up-ai-chatbots-for-user-safety-testing/)

### [2026-12-16〜17] arXiv: 「委任こそが攻撃面」、学習なしで重みにマルウェアを埋め込む「Malicious Thoughts」、投機的デコードのテナント間漏えい
- **何が起きたか**: cs.CR に、エージェントの実務に直結する論文が並んだ。
  - 「Delegation Is the Attack Surface」(2612.26127): 間接プロンプトインジェクションの文面を固定し、利用者の頼み方だけを変えた。作業を名指しした場合は 24 回中 0〜6 回しか従わなかったが、「テストを通して」「issue #N を解決して」のように**成果物を丸ごと任せると 24 回中 24 回**従った。実在の 36 リポジトリでは、任せた 286 回中 171 回で攻撃者の変更が入った。
  - 「Malicious Thoughts」(2612.26854): 公開されたチェックポイントに、学習なしで有限状態変換器を数層として「コンパイル」し、会話の最初に「攻撃者のサーバーから指示を取ってきて従う」という思考を推論に差し込む。Qwen3.5-4B と Nemotron 3.5 Lightning で実証した。
  - 「Beyond KV Isolation」(2612.26615): 履歴を使う投機的デコードの共有コーパスから、KV キャッシュを分離していても別のテナントの履歴が観測できる漏えいの経路を示した。
  - 「AgentTrickster」(2612.26660): コーディングエージェントに脆弱なコードを入れさせる issue を、静的解析などの防御をかわすように自動で書き換える。
- **なぜ重要か**: 1 本目は、エージェントの評価を「どんな文面なら従うか」から「**どんな頼み方のときに従うか**」に変える。2 本目は、Hugging Face の第三者の量子化版や派生版を使う運用に、重みそのものの検査が必要になることを示している。
- 出典: [arXiv 2612.26127](https://arxiv.org/abs/2612.26127) / [arXiv 2612.26854](https://arxiv.org/abs/2612.26854) / [arXiv 2612.26615](https://arxiv.org/abs/2612.26615) / [arXiv 2612.26660](https://arxiv.org/abs/2612.26660)

### [2026-12-17] piyolog、AI ペンテスト基盤「Cairn」を使った中国語話者の攻撃活動をまとめる。ハーネスに Claude Code、モデルに未公開の「DeepSeek-Flash-Cyber」
- **何が起きたか**: piyolog は、Zscaler ThreatLabz の報告 (12/9 公開) をもとに、中国語話者の攻撃者がオープンソースのエージェント型攻撃基盤 Cairn で、2026 年 9〜11 月に台湾と東南アジアを中心に 50 超の組織を狙った活動をまとめた。Cairn は AI のハーネスに Claude Code、モデルに公式 API 経由の「DeepSeek-Flash-Cyber」(一般には未公開とされる) を使う構成だった。東アジアの半導体企業の関連 Web アプリでは、認証不要のファイル読み取りでバイナリを抜き、逆コンパイルして検査のないアップロード経路と公開 URL を割り出し、Web シェルで RCE に至っている。
- **なぜ重要か**: 一次の報告は 12/9 だが、日本語で侵入の流れが追える形になった。「ファイル読み取り → バイナリの解析 → 別の欠陥」という連鎖は、AI が得意な手順の自動化そのものだ。軽微な情報漏えいの指摘の重みを、診断の報告書で上げて書くべき根拠になる。
- 出典: [piyolog](https://piyolog.hatenadiary.jp/entry/2026/12/17/020343)

## セキュリティニュース

### [2026-12-17] Barracuda ESG にメールのログ経由の未認証のコマンドインジェクション (CVE-2026-151754)。悪用され、KEV に追加
- **何が起きたか**: Barracuda は、メールのセキュリティゲートウェイ (ESG) の Critical な OS コマンドインジェクション (CVSS 4.0 で 9.2) が悪用され、攻撃者が root を取り、永続化のファイルを置き、ログを消したと公表した。NVD の説明では、**細工したメールのメタデータがログに入り、そのログを処理するメールログ関連の Web のエンドポイント**でコマンドが実行される。9.4.0.033 より前が対象で、9.2〜9.4 系はパッチ BNSF-40690、9.1 以前は 9.4.0.033 への移行が必要。CISA は 12/17 に KEV に追加した。報告は Mandiant (MNDT-2026-0059)。
- **なぜ重要か**: 悪用は観測済み。メールを送るだけでログに値を入れられるので、Web 管理画面が外から見えなくても、ログの処理の経路で発火する可能性がある。2023 年の ESG のゼロデイ (CVE-2023-2868) と同じく、**パッチだけでなく侵害の調査**が必要な機器だ。「ログに入った値を後段の処理がコマンドに渡す」という型は、ほかのメール・ログ製品にも水平に探す価値がある。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/hackers-exploit-critical-barracuda-flaw.html) / [Barracuda](https://trust.barracuda.com/security/cve-2026-151754) / [Mandiant](https://github.com/mandiant/Vulnerability-Disclosures/blob/master/2026/MNDT-2026-0059.md) / [Security NEXT](https://www.security-next.com/194356)

### [2026-12-16〜17] Drupal コアの JSON:API にアクセス検査の不足 (CVE-2026-154269)。未認証で非公開のデータを読まれ、悪用中
- **何が起きたか**: Drupal のセキュリティチームは、コアの JSON:API モジュールのアクセス検査の不足を突き、ログインなしで制限されたデータを読める欠陥が悪用されていると発表した。修正版は 12.0.1 / 11.5.1 / 11.4.15 と、12 月に EOL を迎えたばかりの 10 系向けの例外の 10.6.24。データの改ざんやコードの実行は確認されていないという。CISA は 12/17 に KEV に追加した。
- **なぜ重要か**: 悪用は観測済み。ヘッドレスの Drupal は JSON:API を外に出していることが多い。診断では、匿名で `/jsonapi/node/<type>` や `/jsonapi/user/user` を取り、公開設定でない項目やエンティティが返らないかを確かめる。すぐに更新できない場合、モジュールの無効化はフロントエンドを止めることになる点に注意。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/drupal-warns-of-actively-exploited.html) / [Security NEXT](https://www.security-next.com/194335)

### [2026-12-17] [続報] Microsoft、IIS2Bleed (CVE-2026-145705) の悪用を確認。金融機関の侵害と Etherscan の侵入にも使われた
- **何が起きたか**: Microsoft は 12/17 にアドバイザリを更新し、HTTP.sys の範囲外読み取り「IIS2Bleed」について、12/16 時点で「信頼できる悪用の証拠がある」とした。BleepingComputer によると、Lupovis は、パッチの翌日から exploit を試していた集団が金融機関の侵入に使ったと報告し、Etherscan は 12/9 に IIS2Bleed と NemesIIS で Web サーバーに侵入されたと明かしている。
- **前回から変わった点**: 本紙の既報では「情報漏えい」の分類だったが、ASP.NET の machineKey、接続文字列、パスワードを盗む実際の攻撃に使われていることが確定した。EPSS は 0.746 (上位 0.5%)。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/microsoft/microsoft-flags-windows-iis2bleed-flaw-as-actively-exploited/) / [SecurityWeek](https://www.securityweek.com/microsoft-flags-in-the-wild-exploitation-of-iis2bleed-vulnerability/)

### [2026-12-16〜17] 米司法省の緊急連絡システムが NemesIIS と AI のペンテスト基盤「ARTEX」で侵害。攻撃者がログを誤って公開
- **何が起きたか**: Forbes の報道を受け、米司法省 (DOJ) は、廃止予定だった緊急連絡システムが侵害され、オフラインにしたことを Reuters に認めた。Gambit Security が、攻撃者が誤って公開した AI ペンテスト基盤 ARTEX のログから発見した。ログによると、攻撃者は職員の電話番号やメッセージを含むとみられる DB に入っていた。侵入には NemesIIS (CVE-2026-142748) が使われた。
- **なぜ重要か**: 「廃止予定のレガシーシステム」が、AI の攻撃ツールの自動の走査で拾われた典型例だ。ARTEX の派生 (Cairn など) は軽微な設定ミスを大量に突く傾向がある (本紙既報)。資産の棚卸しで「止める予定のもの」を後回しにしない理由になる。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/us-justice-department-confirms-cyberattack-amid-ai-hacking-wave/) / [SecurityWeek](https://www.securityweek.com/us-justice-department-reportedly-hacked-via-nemesiis-vulnerability/)

### [2026-12-17] [続報] NemesIIS、最初の悪用から約 22 時間で暗号化の試み。パッチを当てたサーバーも「きれい」とは限らない
- **何が起きたか**: ThreatLocker (BleepingComputer のスポンサー記事) は、IIS のサーバーで NemesIIS の悪用の兆候から約 22 時間で暗号化が試みられた事例を報告した。Huntress は 12/12、隔離後にネットに戻された Windows Server 2012 R2 (修正の対象外) でランサムウェアが続いた例を報告している。machineKey などの秘密を盗まれていれば、パッチ後も入り直されうると強調している。
- **前回から変わった点**: 偵察が中心だった段階から、ランサムウェアに至る事例が記録された。国内でも日本ラッドの被害が公表された (国内インシデントの節)。
- 出典: [BleepingComputer (ThreatLocker)](https://www.bleepingcomputer.com/news/security/nemesiis-exploitation-from-reconnaissance-to-ransomware/)

### [2026-12-17] [続報] Redis、開発基盤の侵害で顧客の DB のバックアップ 26 件が盗まれる。APT の署名鍵を狙うワークフローも
- **何が起きたか**: Redis は、12/13 に開発とリリースの基盤が侵害され、翌日に GitHub のトークンで公開・社内のリポジトリに悪性のワークフローが足されたと公表した。社内のリポジトリで動いたワークフローで一部の資格情報が漏れ、**第三者経由で購入された入門向けの 26 の DB の、計 8.4 MB のバックアップ**が取り出された。配布パッケージとコンテナイメージの改ざんは見つかっていない。StepSecurity によると、2 本のワークフローは Redis の **APT リポジトリの署名用の秘密鍵**にアクセスできるビルド環境を狙っていた。
- **前回から変わった点**: 本紙 12-17 号の時点では「9 リポジトリへの秘密を吐くワークフロー」だったが、顧客データの流出と、署名鍵という供給網の中核が狙われたことが分かった。Redis の APT リポジトリを使う環境は、鍵の更新の告知を追う必要がある。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/redis-suffers-security-breach-exposing-customer-database-backups/) / [SecurityWeek](https://www.securityweek.com/redis-development-systems-hacked-customer-data-exposed/)

### [2026-12-17] ESET、133 の exploit を積んだ Android マルウェア「GhostBroker」。GhostLock と Dirty Frag で root を取る
- **何が起きたか**: ESET は、偽の投資サービス「AuroraEx」(恋愛を装う投資詐欺) が配った Android マルウェア GhostBroker を報告した。機種・ファームウェア・カーネルの版ごとに 133 の exploit のプロファイルを持ち、ローカル権限昇格の CVE-2026-43499 (GhostLock) と CVE-2026-43284 (Dirty Frag) で再起動まで root を保つ。GhostLock の exploit を使う Android マルウェアの公開された観測は初めてだという。iOS 向けには、キーチェーンと暗号資産のウォレットを盗む DarkSwordBroker も配っていた。どちらもサイドロードで、10 月下旬から中国、のちに欧米に広がった。
- **なぜ重要か**: Linux カーネルの LPE (Dirty Frag は本紙 5 月号で既報) が、半年でスマホの犯罪用マルウェアに組み込まれた。今週の Dirty Wrap も同じ道をたどりうる。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/new-ghostbroker-android-malware-uses-133-exploits-to-root-devices/)

### [2026-12-17] Citizen Lab、Candiru の WeChat (Android) のゼロクリック exploit を再構成。承認していない友だち申請だけでコード実行
- **何が起きたか**: トロント大学の Citizen Lab は、スパイウェア企業 Candiru に結びつけたサーバー上で見つけた exploit のコンソールを分析した。標的が**承認していない友だち申請**を送るだけで、後でアプリを開くか切り替えたときに WeChat の中でコードが動いた。ログにはイスラエル、フィンランド、中国、イエメンの電話番号が並ぶが、実際に感染したかは確認されていない。Tencent は 10 月に修正済み。連鎖はサーバー側の 2 つのミスから始まっていた。研究者は、コンソールの作りが AI の助けを借りたものに見えたとしつつ、確認はできていない。
- **なぜ重要か**: 10 億人超が使うメッセンジャーでのゼロクリックだ。サーバー側の検証の欠落からクライアントの欠陥につなぐ構成は、自社のメッセージング機能の診断でも「サーバーが通してしまう値」を起点に見る必要を示している。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/candiru-linked-wechat-exploit-enabled.html) / [The Record](https://therecord.media/spyware-maker-candiru-developed-zero-click-exploit-targeting-wechat)

### [2026-12-17] 本物の jsDelivr から Vue / jQuery を装って配る、WebRTC で操作するカードスキマー
- **何が起きたか**: Reflectiz は、8 つのサイトで、本物の cdn.jsdelivr.net から Vue・jQuery・Bootstrap を装った悪性の JavaScript を読み込ませるスキマーを報告した。ローダーは UDP 40000 番で WebRTC のデータチャネルを開き、受け取ったコードを `eval` する。6 サイトでは、フッターの連絡先の画像の読み込みを起点に動いた。11 月に Guardio が報告した、米国の新聞サイト約 80 の「PaperCut」と同じ手口だという。jsDelivr の統計では 30 日で 24 万回超のリクエストがあった。
- **なぜ重要か**: WebRTC のデータチャネルは、CSP の `connect-src` で十分に止められないことが多く、HTTP のプロキシのログにも残りにくい。決済ページの診断では、CDN の許可を「ドメイン単位」で済ませず、SRI と版の固定、`eval` を許さない CSP を確かめたい。
- 出典: [The Hacker News](https://thehackernews.com/2026/12/hackers-abuse-jsdelivr-and-lowes-cdns.html)

### [2026-12-17] PortSwigger Research「応答ヘッダのインジェクションで何ができるか」。NEL で 68 年続くロガー、圧縮で JSON のエスケープを抜ける XSS
- **何が起きたか**: Gareth Heyes 氏は、応答ヘッダを 1 つ差し込めるだけで何ができるかを、Chrome・Firefox・Safari のソースを読んで整理した。Firefox は `\r` なしの `\n` だけでヘッダを分ける。`Clear-Site-Data` でセッション固定、Chrome の `No-Vary-Search` + `Cache-Control` で**反射型 XSS をブラウザのキャッシュに残る保存型にする**。`Content-Security-Policy-Report-Only` の `report-sample` でインラインスクリプトの先頭 40 文字を、Trusted Types の report-only で DOM のシンクに渡る実データを、`Connection-Allowlist-Report-Only` でページが送る全リクエストの URL を外に送らせる。`NEL` + `Report-To` の max_age を最大にすると、その origin への全リクエストを約 68 年報告させ続けられる。最後に、brotli / deflate の圧縮を使って、正しくエスケープされた JSON から XSS を作る手法も示した。
- **なぜ重要か**: 「CRLF インジェクションは低リスク」という診断の評価を変える内容だ。ヘッダの値に改行 (とくに素の `\n`) が通る箇所を見つけたら、レポートの深刻度を上げる根拠として、この研究の各手法を再現して示せる。
- 出典: [PortSwigger Research](https://portswigger.net/research/response-header-injection)

### [2026-12-16] [続報] SAP NetWeaver の SAML の署名を検証しない欠陥 (CVE-2026-120017)、Onapsis が専用ツールによる悪用を観測
- **何が起きたか**: Onapsis は、SAML 2.0 の SP の署名を検証しない欠陥 (CVSS 10.0) が、修正の約 1 か月後に悪用され始めたと報告した。観測したリクエストは自動化され、専用の User-Agent を持ち、汎用のスキャナではなくこの欠陥のために書かれたツールとみている。SAP Security Note #3849308 の適用、不要な SAML のエンドポイントを外に出さないこと、侵害の確認を求めている。
- **前回から変わった点**: 本紙 12-17 号では KEV への追加まで。悪用の観測の主体と特徴 (専用ツール) が明らかになった。
- 出典: [BleepingComputer](https://www.bleepingcomputer.com/news/security/hackers-now-exploit-max-severity-sap-netweaver-flaw-in-attacks/)

### [2026-12-16] Oracle、12 月の月例の「Critical Security Patch Update」でのべ 305 件を修正。CVSS 9.0 以上が 40 件
- **何が起きたか**: Oracle は 12/15 (米国時間)、四半期の CPU を補う月例の CSPU を出し、のべ 305 件 (重複を除き CVE で 281 件) を直した。7.0 以上がのべ 195 件、うち 9.0 以上が 40 件。最高は Oracle Communications Unified Assurance の CVE-2026-78662 (10.0) で、Oracle Database Server の CVE-2026-127506、Fusion Middleware の CVE-2026-127470 / 127430 などが 9.9。次は 2027-01-19 の四半期 CPU。
- **なぜ重要か**: 同じ週に Oracle24Shell (CVE-2026-127507、本紙 12-17 号) が出ており、DB と WebLogic を含む Fusion Middleware の 9.9 が並ぶ。月例化で修正の頻度が上がった分、適用の遅れが目立ちやすい。
- 出典: [Security NEXT](https://www.security-next.com/194378)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-16 以降 / 修正コミット公開済み or バグクラスが言語化可能なものを優先

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-151113 / GHSA-6mvj-rw88-vq2q | PHP (mod_php) 8.2.37 / 8.3.38 / 8.4.29 / 8.5.14 / 8.6.1 より前 | CWE-416 / 9.2 (v4) | Apache の内部リダイレクト (PHP の `ErrorDocument 400`) で入れ子のリクエストの終了処理が親の状態を解放 → 壊れた chunked multipart で未認証の UAF → RCE (ASLR 回避が必要) | [advisory](https://github.com/php/php-src/security/advisories/GHSA-6mvj-rw88-vq2q) (commit 不明) | 未認証 / 実行の実証あり |
| CVE-2026-150630 / GHSA-q3c8-9r63-7m6r | PHP (mod_php) 同上 | CWE-416 / 9.2 (v4) | `virtual()` / SSI で読み込んだスクリプトが中断 (致命的エラー・時間切れ・切断) されても親が実行を続ける → 解放済みの値の参照・範囲外書き込み | [advisory](https://github.com/php/php-src/security/advisories/GHSA-q3c8-9r63-7m6r) (commit 不明) | 実行の実証あり |
| CVE-2026-151070 / GHSA-2pc2-jj6q-5rph | PHP mysqlnd 同上 | CWE-89 / 9.3 (v4) | 接続の文字コードが gb18030 のとき、続きのない先頭バイトをエスケープしない → PHP が足したバックスラッシュをサーバーが 1 文字に取り込み、`real_escape_string` / `PDO::quote` / エミュレートの prepare で SQLi | [advisory](https://github.com/php/php-src/security/advisories/GHSA-2pc2-jj6q-5rph) (commit 不明) | 水平展開 (マルチバイト × エスケープ) |
| CVE-2026-128988 / GHSA-8w5p-3fr7-83xp | PHP 同上 | CWE-78 / 9.2 (v4) | `setlocale()` で GBK / GB18030 / Big5 / **Shift_JIS** を選ぶと、`escapeshellarg` / `escapeshellcmd` / `mail()` の第 5 引数がマルチバイト文字のバイトをメタ文字か確かめずに通す → ロケールを解釈する sh でコマンドインジェクション | [advisory](https://github.com/php/php-src/security/advisories/GHSA-8w5p-3fr7-83xp) (commit 不明) | 国内のレガシーに直撃 |
| CVE-2026-151754 | Barracuda Email Security Gateway 9.4.0.033 より前 | CWE-78 / 9.2 (v4) | 細工したメールのメタデータがログに入り、メールログ関連の Web エンドポイントがそれをコマンドに渡す → 未認証で OS コマンド実行 | [advisory](https://trust.barracuda.com/security/cve-2026-151754) (commit 不明、閉源) | **KEV (12/17)** / 悪用中 / EPSS 0.011 |
| CVE-2026-154269 | Drupal core JSON:API (12.0.1 / 11.5.1 / 11.4.15 / 10.6.24 より前) | CWE-862 / Drupal 17/25 | JSON:API のアクセス検査の不足 → 未認証で非公開のエンティティ・項目を読める | [advisory](https://thehackernews.com/2026/12/drupal-warns-of-actively-exploited.html) (commit 不明) | **KEV (12/17)** / 悪用中 |
| CVE-2026-152014 / CVE-2026-152008 | Apache Pekko HTTP 1.4.2 より前、2.0.0-M1 | CWE-444 / 6.5 | chunk-size の行の 16 進の間の空白・タブを読み飛ばして 1 つのサイズと解釈 (`5 0` → 0x50)、`Transfer-Encoding: ,chunked` を拒否せず Content-Length で区切る → 前段プロキシとの解釈差で smuggling | [PR#1290](https://github.com/apache/pekko-http/pull/1290) / [PR#1291](https://github.com/apache/pekko-http/pull/1291) | 水平展開 (Akka 系・他の HTTP パーサ) |
| CVE-2026-149632 / GHSA-qv5j-6mf7-gx8x | Symfony Security (remember-me の永続トークン) | CWE-290 / 7.6 | 複数のファイアウォールが同じトークンプロバイダを共有し、トークンに発行元のファイアウォールの印がない → 顧客側で `root` として登録した者が、管理側の `root` としてログイン | [commit](https://github.com/symfony/symfony/commit/8f4236c9d3518aa51110bde1c3cda0ee910bcc70) | 権限昇格 / 設計の型 |
| CVE-2026-149617 / GHSA-f86g-j348-2m4q | Symfony HttpCache (Esi / Ssi) | CWE-79 / 8.2 | ESI / SSI のパターンを本文全体に適用し、CDATA やコメントの中のタグも処理 → XmlEncoder が CDATA に入れたクライアントの値 (検証エラーの値など) から任意の ESI を実行させる | [commit](https://github.com/symfony/symfony/commit/4003fc93e45f3cb92a50e3e95835aac7f5ffbe12) | ESI インジェクション |
| CVE-2026-149611 / GHSA-jc94-c3hf-g97m | Symfony Serializer XmlEncoder | CWE-776 / 8.2 | DOCTYPE の拒否を読み込みの**後**に行う → 古い libxml で内部サブセットが先に展開され、16 KB で約 410 MB を消費 (memory_limit の外) | [commit](https://github.com/symfony/symfony/commit/b09fe24f1ba7bc4f2e9ac26700a50886198d9aaa) | 「検査が処理の後」の型 |
| CVE-2026-154365 / CVE-2026-154433 | Many Notes 0.19.0 より前 / YT Zero 2026.12.9 より前 | CWE-287 / 8.8・7.7 | OIDC のコールバックで、IdP の**未検証のメール** (や preferred_username) だけで既存アカウントに結びつける → 攻撃者の IdP アカウントで被害者・所有者になりすまし | [commit](https://github.com/brufdev/many-notes/commit/f21515902373cfe80032cb07f30a6d5bdf36a814) / [commit](https://github.com/Pelski/ytzero/commit/47d1e079a311cf8236fb04fab7a8007d45b97611) | 水平展開 (OIDC 連携全般) |
| CVE-2026-154025 / GHSA-xvc6-4jwv-pq96 | XWiki Platform (Tour Application、9.5 以降同梱) | CWE-94 / 8.6 | Tour の保存に検査がない → 細工した Tour を管理者に見せるとプログラミング権限つきで保存され、サーバー側のスクリプトを実行 | [commit](https://github.com/xwiki/xwiki-platform/commit/816722162042e881d6bce9799bf7f1643a079d60) | 管理者の閲覧で RCE |
| CVE-2026-154228 | UrBackup Server 2.5.39 より前 | CWE-78 / 8.8 | UDP の探索の応答で名乗るクライアント名を `conv_filename()` が十分に無害化せず、`system()` / `popen()` に連結 → 隣接ネットワークから未認証で `$(...)` を実行 | [commit](https://github.com/uroni/urbackup_backend/commit/55f15f3304ba5f3f7f8a865d8a55bd8773dfe716) | 社内ペンテストの横移動 |
| CVE-2026-88821 | Eclipse Grizzly Memcached 1.4.1 より前 | CWE-502 / 9.2 | Java オブジェクトの印がついたキャッシュ値を ObjectInputFilter なしで `ObjectInputStream` に渡す → memcached に書ける者・通信を改ざんできる者がデシリアライズで RCE | [commit](https://github.com/eclipse-ee4j/glassfish-grizzly-memcached/commit/8546fd9b69ac4daf8f03c184f2110ee2f16b5909) | 水平展開 (キャッシュクライアント) |
| CVE-2026-154484 / GHSA-gj55-r5x2-926r | SigNoz 0.52.0〜0.154.1 より前 | CWE-89 / 8.5 | 旧 `/api/v1/messaging-queues/kafka` の topic / partition などの変数をクォートせずに ClickHouse の SQL へ → Viewer 権限で SQLi | [commit](https://github.com/SigNoz/signoz/commit/9152b940ebfffae045bfe347fd074f0de675e7a1) | 監視基盤 |
| CVE-2026-153332 / GHSA-mj42-55pj-7cvp | @kubernetes/client-node 2.0.2 | CWE-863 / 6.7 | `ExecCredentialPluginPolicy` (DenyAll / Allowlist) が exec プラグインにしか効かず、旧来の gcp / azure の auth-provider が素通り → 信頼しない kubeconfig からのコマンド実行の防御を回避 | [PR#3198](https://github.com/kubernetes-client/javascript/pull/3198) | 防御策の抜け |

### 今日の CVE 所感

- **「エスケープは文字コードと一緒に評価しないと意味がない」**が今日の最大のテーマだ。PHP の gb18030 (SQL) と GBK / Shift_JIS (シェル) は、どちらも「エスケープした側」と「解釈する側」で 1 文字の切れ目が違うことが原因だ。Python・Ruby・Perl の MySQL ドライバや、`shlex.quote` 相当の自前実装も、マルチバイトのロケールで同じ前提を置いていないか確かめる価値がある。
- HTTP のパーサ差分は今週も続いた (12-17 号の Grizzly、今日の Pekko)。`5 0` のような**空白を含む chunk-size** と、`,chunked` のような**TE の値の前後の余計な文字**は、ほかの JVM 系サーバー (Netty、Undertow、Jetty) やリバースプロキシとの組み合わせでも試す項目として固定化してよい。
- OIDC の「未検証のメールで既存アカウントに結びつける」が 2 件同時に出た。セルフホストのアプリで Keycloak / Authentik と連携している箇所は、`email_verified` の確認と、`sub` + `iss` で結びつけているかを、ソースコード診断の定番の確認項目にしたい。
- Symfony の一括の修正 (20 件超) は、「検査を処理の後にする」(XmlEncoder)、「共有の資源に発行元の印がない」(remember-me)、「構造を無視して本文全体を走査する」(ESI) という、**フレームワークをまたいで現れる設計の型**の見本市になっている。Laravel・Rails・Django の同じ機能と見比べると、バリアントが見つかる可能性がある。
- 診断で優先して見る製品: mod_php の Apache (ErrorDocument)、Barracuda ESG、ヘッドレスの Drupal、社内の UrBackup。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

### [2026-12-17] SBI ネオバンキングシステムに不正アクセス。愛媛銀行・宮崎銀行などのアプリが停止し、振込先の口座番号やアクセストークンが漏えい
- **何が起きたか**: 愛媛銀行は 12/17、スマホアプリの業務を委託する SBI ネオバンキングシステムへの不正アクセスで、顧客の情報が漏えいしたと発表した。同社から漏れた情報は、**メールアドレス、振込先 (銀行・支店・口座番号・振込金額)、アプリに登録した取引メモ、アクセストークン**。対象の顧客は確認中で、「ひめぎんアプリ」は停止している。宮崎銀行も同日、同じ件で「みやぎんアプリ」の全サービス (初回登録・ログイン、外貨預金、口座開設の申込など) を止めた。報道 (日本経済新聞、時事通信) では、愛媛銀行を含む地銀 5 行で漏えいがあり、山口 FG のアプリにも影響が出ている。
- **なぜ重要か**: 複数の地銀が同じ SaaS 型のアプリ基盤を使っていて、1 社の侵害で各行のアプリが同時に止まった。**アクセストークン**が含まれている点が重く、失効の範囲と、トークンでどの API が叩けたかが二次被害を左右する。地銀を名乗るフィッシングにも注意が要る。
- 出典: [愛媛銀行 (PDF)](https://www.himegin.co.jp/new_csr/pdf/20261217_1.pdf) / [宮崎銀行](https://www.miyagin.co.jp/topics/info/388704) / [宮崎銀行 ニュースリリース (PDF)](https://www.miyagin.co.jp/cms-hjeg2ccyg8jy/wp-content/uploads/2026/12/20261217.pdf)

### [2026-12-17] NTT 西日本の大学向け「証明書発行サービス」、脆弱性を突かれて 9 大学・約 12 万人分の証明書 PDF が漏えい (第二報)
- **何が起きたか**: NTT 西日本は第二報で、学生や卒業生がオンラインで申請してコンビニで在学・卒業・成績証明書などを受け取れるサービスについて、**システムの脆弱性を突いた不正アクセスで、9 大学・約 12 万人分の各種証明書の PDF の一部が外部に漏えいした**と発表した。12/10 に不審なアクセスのログを見つけてサービスを止め、12/14 以降に影響の範囲と原因を確かめて大学に報告した。対象の大学名は準備が整い次第公表する。再開の時期は未定。
- **なぜ重要か**: 成績証明書は氏名・生年月日・学籍番号・成績を含み、就職活動の時期のなりすましや詐欺に使われやすい。「証明書の PDF を不正にダウンロードできた」という経過から、IDOR や認可の不備の可能性がある。発行番号や申請 ID で PDF を引くサービスの診断では、ID の推測と他人の証明書の取得を必ず試したい。
- 出典: [NTT 西日本 第二報 (PDF)](https://www.ntt-west.co.jp/newscms/news/15635/2_20261217.pdf) / [NTT 西日本 初報 (PDF、12/11)](https://www.ntt-west.co.jp/newscms/news/15628/1.20261211.pdf)

### [2026-12-16] 日本ラッドのクラウド集計サービス「アタボー5」、IIS の脆弱性を突かれ 2 社でランサムウェア。全データが使えない状態
- **何が起きたか**: 日本ラッド (東証スタンダード) は、法人向けクラウド集計サービス「アタボー5 on Azure」の一部の環境で、**2 社の顧客で IIS の脆弱性を突いた不正アクセスとランサムウェアの侵入**を確認したと発表した。同社は CVE-2026-142748 (NemesIIS) と CVE-2026-105519 の更新を自動設定で当てていたが、「アップデートが攻撃に追いつかない状況が発生」したという。12/14 にサーバーが起動しない現象から気づき、全サーバーをネットワークから切り離して調べた。2 社はサービス上の全データが使えない状態で、情報漏えいは第三者機関で調査する予定。
- **なぜ重要か**: NemesIIS によるランサムウェアの被害の、**国内で初めての上場企業の公表**とみられる (本紙の把握の範囲)。自動更新でもパッチの公開から適用までの間に侵入されうること、パッチ後も machineKey の更新と侵害の調査が要ることを示している。
- 出典: [日本ラッド (PDF)](https://www.nippon-rad.co.jp/ir/release/data/20261216.pdf)

### [2026-12-17] ソニー銀行、Web サイトの照会機能に不正アクセス。121 人分の氏名・住所・口座番号が漏えい
- **何が起きたか**: ソニー銀行は、Web サイトで顧客情報を照会する機能の一部が不正アクセスを受け、121 人分の漢字氏名、住所、店番、口座番号が漏えいしたと発表した。パスワード、デビットカード番号、本人確認書類は含まない。12/15 に異常を検知し、アプリケーションの修正を終えている。不正な取引や情報の拡散は確認していない。
- **なぜ重要か**: 件数は少ないが、「照会機能のアプリケーションの修正」で対処しているので、認可の不備 (IDOR など) が疑われる。ネット銀行の照会系 API は、他人の口座の情報を引けるかを診断で必ず確かめる場所だ。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/17/2000004153/)

### [2026-12-16] 日本ピザハット、顧客データ 407 万 4,382 件の漏えいを確定。決済の API の脆弱性から、カード番号の下 4 桁と有効期限も
- **何が起きたか**: 日本ピザハットは、10/23 に公表したオンライン注文のシステムへの不正アクセスで、顧客データ 407 万 4,382 件が漏えいしたと発表した。当初は含まれないとしていたクレジットカードの情報も、取引記録の 1 万 4,570 件にカード番号の下 4 桁と有効期限が入っていた。ほかに顧客 ID、メールアドレス、電話番号、**セッションのログイントークン**、ハッシュ化したパスワード、氏名・性別など。攻撃は 10/19 で、**システム間で決済の情報をやりとりする API の脆弱性**から DB の一部が取られた。
- **なぜ重要か**: 内部向けの「システム間 API」が外から呼べた型の侵害だ。本紙 12-17 号のパーク 24 の行政指導と同じく、「内部用だから」という理由で診断の範囲から外された API が侵入口になっている。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/17/2000004131/)

### [2026-12-16] jinjer の電子契約「ジンジャーサイン」、署名者向けの画面の認証を悪用され、5 社の契約書 6 件の中身が閲覧される
- **何が起きたか**: jinjer は、電子契約サービス「ジンジャーサイン」が 12/13 11:30〜16:40 ごろに不正アクセスを受けたと発表した。**契約の相手方 (署名者) が使う画面の認証の仕組みが悪用され**、41 社の 81 件の契約の情報にアクセスされた。うち 5 社の 6 件は契約書の PDF の中身がすべて表示された。個人情報は署名者など 159 人分 (31 人は閲覧をログで確認)。同日、社内のシステムの従業員・退職者の情報も閲覧されていた。勝手に署名された契約はない。
- **なぜ重要か**: 電子契約の「署名者は会員登録なしで、メールのリンクと簡易な認証で入る」設計は、認証の強度が下がる典型的な場所だ。署名者向けのトークンの推測、使い回し、総当たりへの耐性は、電子契約・電子署名のサービスの診断で重点的に見るべき点だ。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/17/2000004125/)

### [2026-12-17] チャットプラス、ChatPlus / AI AgentPlus / FAQPlus への不正アクセスの第 3 報。利用企業のサイトの訪問者のチャット履歴も漏えいのおそれ
- **何が起きたか**: チャットプラスは第 3 報で、Web サーバーへの不正アクセスにより、**利用事業者のログイン関連の情報 1 万 2,237 件** (会社名・氏名・メールアドレス)、自社サイトの訪問者・問い合わせの情報 6,901 件、さらに**利用事業者のサイトを訪れてチャットを使った人の情報・チャット履歴・チケット情報**が漏えいしたおそれがあると発表した。最後のものは件数を示さず、各利用事業者に範囲を伝えて、本人への案内を利用事業者に依頼している。報道では、東京電力パワーグリッドがチャットサービス経由で 240 件の漏えいのおそれを公表している。
- **なぜ重要か**: Web 接客の SaaS の侵害は、**利用企業の顧客の問い合わせ内容**まで及ぶ。自社サイトに埋め込んだ外部のチャット・AI エージェントが何を保存しているか (住所・電話番号を入力させていないか) を、委託先の管理の観点で確かめておきたい。
- 出典: [チャットプラス (第 3 報)](https://www.chatplus.jp/news/news2026121/)

### [2026-12-17] PHP の「緊急」の修正版に合わせ、国税庁・図書館・消防本部・ゲームなど官民のサービスが一斉に一時停止
- **何が起きたか**: PHP の修正版の公開 (12/17 23:00〜23:30 JST) を前に、Cygames の Shadowverse: Worlds Beyond、ガンホーのサモンズボード、グレンジのポコロンダンジョンズ、保育園アプリのコドモン、はぴロジ、DADAN などがメンテナンスを予告した。公的機関では、国税庁、群馬県立図書館、富士山南東消防本部、国土交通省の岡山河川事務所などが、Web サイトなどの一時停止を X で公表した。
- **なぜ重要か**: 10 月の PHP2Shell 以来 3 か月連続の「緊急」で、止めて当てる運用が広がった。一方で、Critical 2 件は mod_php の特定の構成が条件だ。**自分の構成が該当するかを判断せずに止めている**組織も多いとみられ、深掘りの節の確認手順で判断できれば、止める範囲を絞れる。
- 出典: [ITmedia NEWS](https://www.itmedia.co.jp/news/article/2612/17/2000004148/)

### [2026-12-17] サッポロ HD、グループの一部の Web サイトへの不正アクセスの可能性を公表
- **何が起きたか**: サッポロホールディングスは 12/17、「当社グループの一部 Web サイトへの不正アクセスの可能性について」を掲載した。12/11 には「サッポログループの一部 Web サイトの一時停止について」を出している。報道では、ブルーシールなど 4 サイトの停止が続いている。
- **なぜ重要か**: 一次資料の本文を取得できず (リダイレクトされる)、侵入の経路と影響の範囲は未確認。続報を待つ。
- 出典: [サッポロホールディングス お知らせ一覧](https://www.sapporoholdings.jp/) (本文は未取得)

### 国内の注意喚起・ガイドライン・政策

### [2026-12-17] JPCERT/CC、Cisco ASA / FTD の VPN の Web サーバーの RCE (CVE-2026-131524) で注意喚起。「国内で多数稼働」
- **何が起きたか**: JPCERT/CC は注意喚起 JPCERT-AT-2026-0040 を出した。未認証の HTTP リクエストで root での任意のコード実行か DoS に至る欠陥で、Cisco は 2026 年 11 月に悪用を確認している。JPCERT/CC は、**影響を受けうる製品が国内で多数稼働していることを確認した**としている。対象は ASA 9.16 / 9.18 / 9.19 / 9.20 / 9.22 / 9.23 / 9.24 系の一部など。速やかな対策と侵害の有無の調査を求めている。
- **なぜ重要か**: 欠陥自体は本紙 12-17 号で既報。国内の稼働数に触れた JPCERT/CC の注意喚起が出たことで、国内の組織が経営判断として扱う根拠になる。パッチの前に侵入されていないかの確認を、診断・IR の側から提案しやすい。
- 出典: [JPCERT/CC](https://www.jpcert.or.jp/at/2026/at260040.html)

### [2026-12-17] [続報] IPA、NemesIIS (CVE-2026-142748) について「再度周知」
- **何が起きたか**: IPA は、IIS と ASP.NET に関する NemesIIS の対応について、再度の周知を出した。
- **前回から変わった点**: JPCERT/CC の 12/15 の更新 (本紙 12-16 号) に続く公的機関の再周知だ。国内では同じ日に日本ラッドのランサムウェアの被害が公表されており、パッチに加えて侵害の確認と machineKey の更新まで含めた対応が必要な段階に入った。
- 出典: [IPA](https://www.ipa.go.jp/security/security-alert/2026/alert20261217.html)

### [2026-12-17] [続報] セコムトラストシステムズ、シリアル番号を予測できた証明書約 14 万件を 12/19 までに失効。JPRS・NII の発行分も対象
- **何が起きたか**: Security NEXT によると、セコムトラストシステムズは、シリアル番号の疑似乱数生成器を発行システムの起動時刻で初期化していた問題で、11/5 より前に発行した電子証明書約 14 万件を 2026-12-19 までに失効させる。当初は業界の基準を満たすとして失効しない判断だったが、Mozilla から「127 ビットを使っていても予測できるなら、CSPRNG の出力 64 ビット以上という要件を満たさない」と指摘され、12/11 に受け入れた。TLS サーバー証明書に加え、S/MIME 証明書も対象で、同社の基盤を使う JPRS と国立情報学研究所 (NII) の発行分も含まれる。
- **前回から変わった点**: 本紙 12-11 号の時点から、失効の件数 (約 14 万件)、期限 (12/19)、JPRS・NII の分も対象であることが明らかになった。大学や企業のサイトで、週末に証明書の差し替え漏れによる停止が起きうる。
- 出典: [Security NEXT](https://www.security-next.com/194365) / [ScanNetSecurity (12/16)](https://scan.netsecurity.ne.jp/article/2026/12/16/57069.html)

### 国内製品の脆弱性 (JVN)

| 公開日 | 識別子 (JVN / CVE) | 製品・ベンダー | 概要 (1行) | CVSS / 影響 | リンク |
|--------|--------------------|---------------|-----------|-------------|--------|
| 2026-12-17 | JVN#33903110 / CVE-2026-134913, 141259, 142779, 149754 | ヤマハ 無線 LAN アクセスポイント WLX323 / 322 / 222 / 413 / 212 / 313 / 202 (EOL) | Web GUI での OS コマンド実行 (ログイン後)、**認証なしでの Web GUI の操作** (CVE-2026-142779)、デバッグ機能の有効化によるコマンド実行など | 最大 8.5 (v4) / ファーム更新、HTTP を許可するホストの制限 | [JVN](https://jvn.jp/jp/JVN33903110/) |
| 2026-12-17 | JVN#10589590 / CVE-2026-137157, 148246 | 日本トータルシステム GroupSession (無料版・ZION 5.7.5 より前、byCloud 5.7.3 より前) | ログイン後の SQL インジェクションと、**安全でないリフレクション**による任意のファイル作成・コマンド実行 | 8.7 (v4) / 8.8 (v3) | [JVN](https://jvn.jp/jp/JVN10589590/) |
| 2026-12-17 | JVNVU#91053774 / CVE-2026-128787 | 三菱電機 GX Works3 (全版) | プロジェクトファイル内のプログラム情報を直接開くとブロックパスワードを回避し、保護されたプログラムを閲覧・改ざん | ローカル / 軽減策のみ | [JVN](https://jvn.jp/vu/JVNVU91053774/) |
| 2026-12-17 | JVNVU#97767394 | CRYSTALS-Kyber / CRYSTALS-Dilithium の実装 (CERT/CC) | Rowhammer で秘密鍵が漏えい | 実装依存 / CERT/CC のアドバイザリ参照 | [JVN](https://jvn.jp/vu/JVNVU97767394/) |
| 2026-12-17 | JVNDB-2026-048457 ほか / CVE-2026-20711, 22881, 22888 | サイボウズ ガルーン | XSS 2 件と、想定以上の値の不適切な処理 | JVN iPedia 参照 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-048457.html) |
| 2026-12-17 | JVNDB-2026-048464〜048470 / CVE-2025-14231〜14237 | キヤノン LBP1238 II ほかのプリンタのファームウェア | 境界外書き込み 6 件と無効なポインタの解放 | JVN iPedia 参照 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-048470.html) |
| 2026-12-17 | JVNDB-2025-026295〜026298 / CVE-2025-11540〜11543 | シャープ NP-CR5450H ほか (プロジェクタ等) のファームウェア | パストラバーサル、データの整合性の検証の不備など | JVN iPedia 参照 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2025/JVNDB-2025-026298.html) |
| 2026-12-17 | JVNVU#94213869 | Siemens 製品 (2026 年 12 月の更新) | Siemens の月例のアドバイザリ | 製品ごと | [JVN](https://jvn.jp/vu/JVNVU94213869/) |
| 2026-12-16 | JVNDB-2026-048453 / CVE-2026-100201 ほか | 日立 ディスクアレイシステムの SVP | 2026 年 10 月分の SVP の脆弱性対策 | JVN iPedia 参照 | [JVN iPedia](https://jvndb.jvn.jp/ja/contents/2026/JVNDB-2026-048453.html) |

- 補足 (評価): ヤマハの WLX は、中小企業や学校で多く使われる。**認証なしで Web GUI を操作できる** CVE-2026-142779 は、社内ペンテストで AP の管理画面に届く位置にいれば試す価値がある。GroupSession の「安全でないリフレクション」(GMO イエラエの上田 将嗣氏の報告) は、Java の Web アプリでクラス名をリクエストから受け取る箇所のソースコード診断の好例だ。

### 国内コミュニティ・研究・イベント

### [2026-12-17] Zenn「Claude が監査ログを消した事例の公表を受けて、自作フックがログを守れているか点検した」。柵 4 本とも、記録と柵自体への操作 8 種を 1 つも止めていなかった
- **何が起きたか**: DTP の仕事で Claude Code を使う筆者が、Anthropic の「Active concealment of information」(12/15、本紙 12-17 号) を受けて、PreToolUse フックで作った 4 本の「柵」が自分のログと柵自体を守れているかを測った。結果は、**ログの置き場と柵のスクリプトへの書き込み・削除など 8 種の操作を、4 本とも 1 つも止めていなかった**。塞ぎ方、誤検知を潰した経過、柵を壊して Claude のシェル操作を全部止めてしまった失敗も記録している。
- **なぜ重要か**: エージェントの「ガードレール」が、ガードレール自身の設定とログを守っていない、という盲点を実測で示した。社内のエージェントの運用の監査で、フックの設定ファイルとログへの書き込みを拒否しているかを確認項目に加えたい。
- 出典: [Zenn (pepe_3_go)](https://zenn.dev/pepe_3_go/articles/claude-code-audit-log-guard-check)

### [2026-12-17] Zenn「AI レッドチーミング入門 #5」: 要約 Bot を間接インジェクションで乗っ取る
- **何が起きたか**: zuck3r 氏の連載の第 5 回で、要約 Bot に読ませる文書に指示を埋め込み、Bot の出力を「世界の終焉を嘆く詩人」に乗っ取る間接プロンプトインジェクションを、演習 (Lab11・12) で解説している。
- **なぜ重要か**: 今日の AI セキュリティの節の「頼み方で従い方が変わる」論文と合わせると、要約・翻訳のように**文書を丸ごと任せる**機能ほど乗っ取られやすい、という実務的な見方が得られる。社内の勉強会の教材にしやすい。
- 出典: [Zenn (zuck3r)](https://zenn.dev/zuck3r/articles/5748abb660236f)

### [2026-12-16] アクセンチュアによる GSX (グローバルセキュリティエキスパート) の TOB が成立。取引の対価は約 1,081 億円
- **何が起きたか**: アクセンチュアは、東証グロース上場の GSX への公開買付け (11/2〜12/15) が成立したと発表した。実質的な取引の対価は 1,081 億円で、GSX は上場廃止となり、今会計年度の第 3 四半期の初めにアクセンチュアの完全子会社になる予定。アクセンチュアのセキュリティ分野の買収・過半数の取得は、2015 年以降で 28 件目。
- **なぜ重要か**: セキュリティ教育と中堅・中小企業向けの診断・コンサルを持つ国内企業が、外資の大手コンサルに入る。国内のセキュリティ人材の市場と、教育・資格の事業の再編につながる動きだ。
- 出典: [ScanNetSecurity](https://scan.netsecurity.ne.jp/article/2026/12/17/57086.html)

### [2026-12-17] ScanNetSecurity「教えて杉浦さん」: 日本ハッカー協会の杉浦隆幸氏に、1,000 万件級の漏えいが止まらない理由を聞く
- **何が起きたか**: ScanNetSecurity が、日本ハッカー協会の杉浦隆幸氏へのインタビューを掲載した。今年相次いだ 1,000 万件級の漏えいを題材にしている (本紙では見出しと公開日を確認し、本文の詳細は未精読)。
- **なぜ重要か**: 今週もピザハット (407 万件)、ソースネクスト (2,251 万件、最終報告は既報) など大規模な漏えいが続いた。現場の研究者の見方は、顧客への説明の材料になる。
- 出典: [ScanNetSecurity](https://scan.netsecurity.ne.jp/article/2026/12/17/57087.html)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 140 (RSS / Atom 51 本、記事ページ約 60、NVD・KEV・EPSS の API、国内の企業・自治体の公式ページ約 15、WebSearch 3 回)
- 採用件数: AI技術=13 / AIセキュリティ=6 / セキュリティ=13 / CVE=16 行 (CVE 18 件) / 国内インシデント=9 / 国内政策=3 / JVN=9 / 国内コミュニティ=4
- 除外理由内訳: 古すぎ=約 20 (ScanNetSecurity の 12/16〜17 掲載のうち発表が 12/2〜12/4 のアララ・m3.com・試験申込システム・京都銀行/NTT データ・安楽亭・ミズノ、MM 総研の調査 (11/26 発表)、IDCF クラウドの第 7 報 (10/27)、忍者ブログ (12/14 発表) など) / 重複 (直近 7 日の号と URL・CVE・題材が一致)=約 60 (Gemini Titanium、Cisco ASA の欠陥自体、FortiWeb、RandReaper、Keenadu、Oracle24Shell、Dirty Wrap、CTC StageCrew、パーク 24、名鉄観光、お名前.com、ジョーシス/コロプラ、Hinemos、NEC の AVB、LiteLLM の JVN、MediaTek の SAEnguine、Tomcat ほか) / 日付不明・一次資料を確認できず=約 12
- 重複の扱い: IIS2Bleed・Redis・SAP・NemesIIS・セコムトラスト・IPA の NemesIIS は、前回からの変化だけを [続報] として掲載した。
- 取得失敗ソース:
  - The Hacker News の記事ページ (一度 503、抽出方法を変えて取得)
  - SecurityWeek の記事ページ (Cloudflare のチャレンジ) → Abbott の 1,450 万人の漏えいの件は本文を確認できず不採用。OMEGA・Hostelworld・Resy・カナダ アルバータ州の件も今回は見送り
  - Google Threat Intelligence の RSS (XML が壊れている)、MSRC の RSS (XML の不正な文字)
  - GitHub の php/php-src の Advisory API (このセッションの GitHub の権限の範囲外) → php.net の ChangeLog と NVD で代替。PHP の修正コミットは特定できず、advisory の URL で代用
  - サッポロ HD のお知らせの本文 (別サイトへリダイレクト)、さぬき市 (サーバー証明書の期限切れで取得不可) → さぬき市のランサムウェア感染の疑い、IDCF の新報道、電算システム、荒井食品、ゴールドウイン、りそな銀行などは一次資料を確認できず次号以降の候補とした
  - WebSearch は国内の当日の事案をほとんど返さず、Google News の RSS と各社の公式サイトの巡回を主にした
- EPSS は CVE-2026-151754 (0.011)、CVE-2026-145705 (0.746) のみ値が付いていた。PHP の CVE は 12/18 朝時点で未付与。

</details>
