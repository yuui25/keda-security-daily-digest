### アクセス制御 (1): 保護されていない管理機能／権限をクライアントの値で決めていないか
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/access-control) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-26_security_digest.md#バグバウンティ実践)
- **手順**: 低権限でログイン → HTTP history と `robots.txt`・`.js` から `admin`/`isAdmin`/`role` を拾う → 管理 URL を Repeater で直接開く／`role`・`isAdmin` を昇格値に書き換えて Send。プロフィール更新に `role=admin` を足すのも試す。
- **当たり**: 管理 URL が 403・ログイン転送でなく中身／業務エラーを返す。管理 API が `200`、または再ログインでロールが上がる。
- **精査**: `Render` で実画面を確認し状態変更まで通すか／効いた 1 パラメータを特定。取り違え防止に最小権限アカウントで再現を取る。

### アクセス制御 (2): 権限を確かめる層と振り分ける層で「同じ URL」の見方がずれていないか
`機能` Proxy・Repeater（Match & Replace 可） ・ [Academy](https://portswigger.net/web-security/access-control) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-26_security_digest.md#バグバウンティ実践)
- **手順**: 403 のパスを Repeater で、大文字化／拡張子付与（`.json` 等）／末尾 `/` 追加で送る。許可パスに `X-Original-URL`・`X-Rewrite-URL` で制限パスを付与。POST の操作を GET／PUT に変える。
- **当たり**: 403 が `200`・業務エラーに変わる、または制限機能の応答がそのまま返る。
- **精査**: どの変形が効いたか特定。手前のプロキシが `X-Original-URL` 等を落としていないか、同操作が実行まで至るかを確認する。

### アクセス制御 (3): ID を差し替える水平の権限昇格と IDOR。推測しにくい ID でも転送本文でも漏れていないか
`機能` Proxy・Repeater・Comparer ・ [Academy](https://portswigger.net/web-security/access-control/idor) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-26_security_digest.md#バグバウンティ実践)
- **手順**: 検証用アカウント A・B を用意し、A のリクエストの `id` を B の値に変えて読み取り・更新・削除で Send。テナント/持ち主パラメータを空にする・項目ごと消す。帳票や添付の URL が連番・日付規則でないかも見る。
- **当たり**: B のデータが返る／他社の行が変わる。`302` でも応答本文に B の情報が残る。件数が増える。
- **精査**: GUID は一覧・コメント・共有リンク・API の入れ子に他人の ID が出ていないか。`302` は Repeater で本文まで確認（ブラウザでは見えない）。

### アクセス制御 (4): 多段処理の最後の一歩・Referer・場所。「正しい道筋で来たはず」で確認を省いていないか
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/access-control) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-27_security_digest.md#バグバウンティ実践)
- **手順**: 管理者で多段操作を最後まで行い全リクエストを記録 → 低権限セッションで各段を単独 Send。低権限で通る要求の Cookie・トークンのままパスを管理操作に変える。403 の下位パスに管理画面 URL を `Referer` で付与／`X-Forwarded-For` に内部 IP を付与。
- **当たり**: 最後の「確定」だけが `200` で反映。トークンエラーにも 403 にもならず通る。`Referer`・送信元 IP の付与で応答が変わる。
- **精査**: `Referer`・`X-Forwarded-For` を外して再現性を確認。手前のプロキシが XFF を上書きしていないか。場所制御がクライアント送信の位置情報で決まっていないか。

### アクセス制御 (5): 防ぎ方の 5 原則と権限モデル。「既定が拒否か」「確認が 1 か所か」を突く
`機能` Repeater（役割マトリクスは Intruder。Community では送信が遅い点に注意） ・ [Academy](https://portswigger.net/web-security/access-control/security-models) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-27_security_digest.md#バグバウンティ実践)
- **手順**: 役割×機能の表を作り、各役割のセッションで全機能を Send。共有・招待機能で自分より上の権限や他人の資源を指定。メール・会員番号・注文番号だけで情報が返る入口を探す。
- **当たり**: 表で「不可」の組が通る。権限指定の無い入口にログインなしで到達。秘密でない値だけで個人情報が返る。
- **精査**: 既定が拒否か、確認が共通 1 か所か手書きか。あとから足された入口（一括処理・エクスポート・API・ディープリンク）を優先して試す。

### 認証 (1): 認証の欠陥は「総当たりに弱い」か「論理の誤りで丸ごと飛ばせる」か。まず後者を疑う
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/authentication) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-27_security_digest.md#バグバウンティ実践)
- **手順**: パスワード・トークン・署名を、空にする／項目ごと消す／`null` にして Send。認証方式（パスワード・公開鍵・API キー・SSO・remember me・リセット）を全部並べ、最弱を狙う。認証回避の修正が出た製品は差分の隣の条件を試す。
- **当たり**: 空・欠落でログインできる、または別のエラーに変わる（比較前の検査が抜けている）。
- **精査**: ログイン後だけ届くページ・API を洗い出して次の攻撃面に記録。ソースでは秘密未設定時の分岐（確認を飛ばす／既定値と比較）を読む。

### 認証 (2): 利用者名の列挙は、ステータス・文言・応答時間の 3 つの差で確かめる
`機能` Repeater・Comparer（応答時間は Repeater 下部の所要時間。一括は Intruder だが Community では遅い） ・ [Academy](https://portswigger.net/web-security/authentication/password-based) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-28_security_digest.md#バグバウンティ実践)
- **手順**: 実在アカウントとでたらめな名前で、パスワードを間違えて Send。ステータス・応答長・応答時間を並べる。とても長いパスワードを付けて時間差を広げる。登録・リセット・メール変更の入口でも同様に。
- **当たり**: どれか 1 つでも安定して差が出る。「使用済み／未登録」が区別できる。長いパスワード時だけ実在名の応答が遅い。
- **精査**: 文言は Comparer で応答本文をバイト単位 diff（句読点・空白 1 つでも可）。応答時間は複数回送って平均を見る。列挙名の材料（公開プロフィール・応答中のメール）も集める。

### 認証 (3): 総当たり対策の欠陥。アカウントロックも IP 制限も「何を数え、いつ戻すか」を突く
`機能` Repeater・Intruder（Community では送信が遅い。password spraying 中心に） ・ [Academy](https://portswigger.net/web-security/authentication/password-based) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-28_security_digest.md#バグバウンティ実践)
- **手順**: 制限がかかるまで失敗させた後、(a) 利用者名だけ変える (b) Cookie を捨てる (c) `X-Forwarded-For` を足す、を 1 つずつ。上限手前で自分のアカウントにログイン成功 → 再度失敗で数が戻るか。少数の定番パスワードを多数のアカウントに 1 回ずつ。
- **当たり**: どれかで再び試せる（＝それが数える鍵）。成功で失敗数が 0 に戻る。全体で止める仕組み（CAPTCHA・遅延）が出ない。ロック文言が実在名だけに出る。
- **精査**: OTP 確認・リセット・モバイル API・JSON 配列/一括入口に同じ制限がかかるか。制限の単位（セッション/アカウント/IP）を記録する。

### 認証 (4): HTTP Basic 認証。毎回固定値が流れ、総当たり・CSRF 対策が付かない
`機能` Proxy・Repeater・Decoder（Base64） ・ [Academy](https://portswigger.net/web-security/authentication/password-based) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-28_security_digest.md#バグバウンティ実践)
- **手順**: `401` と `WWW-Authenticate: Basic` を返すパスを探す（ステージング・`/admin`・監視/統計に多い）。誤った資格情報を続けて Send。`http://` で同パスを開く。内側の変更操作をトークンなし別オリジンから送る。`Authorization` は Decoder で中身を確認。
- **当たり**: 失敗を重ねても遅延・ロック・429 が出ない。平文 HTTP で資格情報を先に受け取る／`Strict-Transport-Security` が無い。状態変更に CSRF トークンが無い。
- **精査**: 得た資格情報が他サービス・FTP・別環境で使い回されていないか（合意範囲で）。ソースでは `.htpasswd`・設定 DB・分析基盤/ログに平文が流れていないか。

### 認証 (5): 2 要素認証は「違う種類の要素が 2 つ」あって初めて効く
`機能` Proxy・Repeater（観察が中心） ・ [Academy](https://portswigger.net/web-security/authentication/multi-factor) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-29_security_digest.md#バグバウンティ実践)
- **手順**: 2 つ目の要素の種類（認証アプリ・専用機器・SMS・メール）を書き出す。認証アプリ設定済みのアカウントで、ログイン画面から SMS/メールのコードに切り替えられるか。送り先の電話番号・メールを再認証なしで変えられるか。
- **当たり**: 2 つ目がメールだけ（＝実質 1 要素）。強い方式から弱い方式へ落とせる。送り先を再認証なしで変更でき、変更時に元の連絡先へ通知が無い。
- **精査**: パスワード再設定もメールで完結するなら、メール乗っ取り 1 つで全部が破れる点を併記。SMS は SIM スワップ前提のリスクとして影響を書く。

### 認証 (6): パスワードが通った時点で「ログイン済み」になっていないか。コード画面を飛ばして中を開く
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/authentication/multi-factor) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-29_security_digest.md#バグバウンティ実践)
- **手順**: パスワード送信の応答でセッション Cookie がもう発行されていないか記録。コード画面で止めたまま、マイページ・設定の URL を Repeater で直接要求。裏の API（プロフィール取得・設定変更）も別に試す。「2FA 未完了」を示す Cookie/値があれば消す・変える。
- **当たり**: コード入力の前後で Cookie が変わらない。コード画面を無視して中のページ・API が応答する。関門を示す値を消すと素通りする。
- **精査**: 画面は戻されても API が同セッションで応答することがあるので両方で確認。2FA 有効化後に古いセッションが失効するかも併せて見る。

### 認証 (7): 2 段目で「誰のコードか」を決める値を差し替える。4〜6 桁は失敗ログアウトだけでは守れない
`機能` Repeater・Intruder（Community では遅い。桁数と寿命から確率で評価） ・ [Academy](https://portswigger.net/web-security/authentication/multi-factor) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-29_security_digest.md#バグバウンティ実践)
- **手順**: 2 段目の要求から利用者を示す Cookie・hidden・JSON を探す。A で 1 段目を通し、その値だけ B に変えてコード画面を要求。誤コードを続けて送り何回で止まるか、止まる単位を記録。制限/ログアウト後に 1 段目からやり直すと回数が戻るか。
- **当たり**: B あてのコードが発行される／B として通る。やり直しで試行回数が戻る（＝実質無制限）。値を消すとエラー＝サーバー側でひもづけている。
- **精査**: コードの有効時間・使い回し（1 度使ったコードが再利用できるか・複数同時有効か）を確認し、桁数と合わせて当たる確率を報告に書く。

### 認証 (8): 「ログイン状態を保持」の cookie は、作り方が読めれば推測できる
`機能` Proxy・Decoder・Comparer・Sequencer ・ [Academy](https://portswigger.net/web-security/authentication/other-mechanisms) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-30_security_digest.md#バグバウンティ実践)
- **手順**: 「ログイン状態を保持」で増えた cookie を Decoder で Base64/16 進デコード。利用者名だけ・パスワードだけ変えた検証アカウントで取り直し、どの部分が変わるか Comparer で比較。ランダム性は Sequencer に Send to Sequencer で評価。session cookie を消し remember me だけで中を要求。
- **当たり**: 利用者名・時刻・32/40/64 文字の 16 進（ハッシュ）が見える。入力と 1 対 1 で動く部分がある（乱数でない）。壊した値を送り続けても止められない。
- **精査**: ログアウト・パスワード変更後も古い cookie が通れば失効手段が無い。ソースでは標準実装か自作か、自作なら材料と署名鍵の出どころを追う（OSS は作り方が公開）。

### 認証 (9): パスワード再設定は「新しいパスワードを送るとき」にもトークンを確かめているか
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/authentication/other-mechanisms) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-30_security_digest.md#バグバウンティ実践)
- **手順**: 再設定フォームの POST で、トークンを消す・空にする・別アカウントのものに差し替え。利用者名/ID が別項目で送られていれば一緒に差し替え。JSON API ならトークンやメールを配列/オブジェクトにして型の検査を見る。同じリンクで 2 回・数時間後に通るか。
- **当たり**: 他人のパスワードが変わる。型を変えると照合や宛先の決定が崩れる（素通り・複数宛先に送信）。リンクが使い回せる・失効しない。
- **精査**: URL に利用者名・メール・連番 ID が出ていれば値を変えて画面が出るか。トークンを並べて時刻/連番で増えていないか。状態変更後に発行済みリンクが失効するか。

### 認証 (10): パスワード変更は「もう 1 つのログイン画面」。対象を決める値と現在パスワードの試行回数を見る
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/authentication/other-mechanisms) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/11/2026-11-30_security_digest.md#バグバウンティ実践)
- **手順**: 変更要求に利用者名・ID・メールが hidden/JSON で入っていれば、A のセッションのまま値を B にして Send。現在パスワード欄を消す・空にする。存在名/非存在名、正誤の現在パスワードで文言・ステータス・時間を比較。誤りを続けて何回で止まるか。
- **当たり**: B のパスワードが変わる。現在パスワード無しで変更が通る。応答差で列挙できる。ログイン画面と別勘定で総当たりできる。
- **精査**: 未ログインで要求が処理されないか。変更後に他端末セッションが失効するか・本人に通知が届くか。CWE-620（現在パスワードを一切確かめない型）も同じ画面の隣として確認。

### OAuth 2.0 (1): ソーシャルログインを見つけたら、最初の要求と `/.well-known/` から攻撃面を洗い出す
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/oauth) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-01_security_digest.md#バグバウンティ実践)
- **手順**: 「◯◯でログイン」を押し、HTTP history で `/authorization` 宛てを探して `client_id`・`redirect_uri`・`response_type`・`scope`・`state` を控える。認可サーバーのホストで `/.well-known/openid-configuration`・`/.well-known/oauth-authorization-server` を GET。ログイン完了までの要求を並べ、ブラウザを通る値とサーバー間通信を分ける。
- **当たり**: 設定 JSON に画面で使われていない grant type・response type・エンドポイントが並ぶ。`state` が無い（後の CSRF 候補）。
- **精査**: クライアントが `/userinfo` のどの値（メール/ID）で利用者を決めているか。メールだけで既存アカウントに結ぶなら「未検証の登録」の候補。自社運用なら未使用の grant（デバイスコード等）が有効でないか。

### OAuth 2.0 (2): grant type ごとに「どの値がブラウザを通るか」を地図にし、トークン発行口の中継を見る
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/oauth/grant-types) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-01_security_digest.md#バグバウンティ実践)
- **手順**: 最初の要求の `response_type` が `code` か `token` かを見る。`code` のサイトで `token` に変えて Send。クライアント/BFF に `/token` へ中継するエンドポイントがないか探し、未認証・`client_secret` 省略・`grant_type=client_credentials`・`scope` 変更で Send。同じ `code` を 2 回 `/callback` に送る。
- **当たり**: `token` が受理され未使用の implicit が有効。中継口が未認証で通りサーバーが `client_secret` を足す。`scope` が同意画面に出ないまま広がる。`code` が 2 回通る。
- **精査**: `token` はフラグメントに出て履歴/スクリプトから読める前提で評価。中継口は confused deputy（認証なしで秘密を付け足す代理人）として影響を詰める。

### OAuth 2.0 (3): クライアント側の欠陥。implicit の「ログイン用 POST」の書き換えと `state` の無い連携
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/oauth) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-02_security_digest.md#バグバウンティ実践)
- **手順**: implicit で、トークン受領後にクライアントのサーバーへ送る POST を特定し、メール・利用者 ID を自分の別アカウントの値に変えて Send。別アプリ向けに発行されたトークンをログイン入口に送る。コールバックで `code` の代わりに `access_token` 名で送る。`state` を外す／別ブラウザの `state`・`code` 組を使う。
- **当たり**: 書き換えたアカウントのセッションが返る。別アプリ向けトークンが受理される（発行先の確認が無い）。名前違いのトークンが通る。`state` 無し・使い回しで連携やログインが完了する。
- **精査**: 「外部アカウントを連携」機能があればそこで `state` 確認を優先（通れば 1 クリックで乗っ取り）。`state` は「ある」だけでなく「始めたブラウザに結びつくか」まで見る。

### OAuth 2.0 (4): `redirect_uri` の検証を、前方一致・パーサー差・重複・localhost で崩す
`機能` Proxy・Repeater・Decoder（Collaborator は Pro。受け取り確認は自前 URL で代用） ・ [Academy](https://portswigger.net/web-security/oauth) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-02_security_digest.md#バグバウンティ実践)
- **手順**: 認可リクエスト（`/authorize`）を Repeater へ → `redirect_uri` に末尾追加（`/foo`・`?x=1`・`#x`）／別ホスト連結・`@` 混在／重複指定／`response_mode` を `query`↔`fragment`・`response_type` を `code`↔`code,token` に変えて受理と転送先を観察（完全な攻撃 URL は撃たない）。
- **当たり**: 承認済みと違う `redirect_uri` でもエラーにならず `302`（`Location`／同意後の遷移先）で飛ぶ。重複や `response_mode` 変更で塞がれた URI が通る。
- **精査**: 自前の受け口で `code`/`access_token` が実際に届くか確定（`#`=token、`?code=`=要交換）。奪った値で `/userinfo` やログインまで最小確認し、同ドメインのオープンリダイレクト（次項）との連鎖も見る。

### OAuth 2.0 (5): scope 検証不足とプロキシページ経由の窃取。token / userinfo の scope 追加を確かめる
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/oauth) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-02_security_digest.md#バグバウンティ実践)
- **手順**: `/callback` からトラバーサル（`.../callback/../../path`）で同ドメインの別パスに `redirect_uri` を向け、`code`/`token` を読める部品（オープンリダイレクト・クエリ/フラグメントを DOM に渡す JS・XSS・HTML インジェクション）を探す。自分のクライアントで `POST /token` に広い `scope` を足す／取得済みトークンで `/userinfo` に `scope` を足す。
- **当たり**: 同ドメインの部品経由で値が外へ出る。応答や `/userinfo` に、同意していない広い `scope`/項目が返る。
- **精査**: 発行トークンの実効 scope をログイン時の同意 scope と突き合わせ、差があればその分が検証漏れ。`Referer` に機微な値が載る経路も確認する。

### OAuth 2.0 (6): 提供者の未検証の登録情報を信じる欠陥と、OpenID Connect の見分け方 (scope・claim・`id_token`)
`機能` Proxy・Repeater・Decoder ・ [Academy](https://portswigger.net/web-security/oauth) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-03_security_digest.md#バグバウンティ実践)
- **手順**: 自分の提供者アカウントのメールアドレスを、対象にある自分の別アカウントの値に変えてソーシャルログインし直す。Proxy の履歴で認可リクエストに `openid` の scope があるかを見て、無ければ Repeater で `openid` を足す／`response_type` を `id_token` に変える。返った `id_token` は Decoder で base64 デコードして claim を読む。
- **当たり**: メールを変えただけで別アカウントに入れる（`sub` ではなくメールで引き当てている）。未検証のメールのソーシャルログインが既存アカウントに統合される。
- **精査**: 必ず自分の 2 アカウント間で確かめる。提供者がメールを検証済みかを示す claim を返しているか、クライアントがそれを見ているかを切り分け、先回り登録（先にメールだけで登録）側の統合も確認する。

### OAuth 2.0 (7): 認証なしの動的クライアント登録と `request_uri` で SSRF・検証回避を確かめる
`機能` Proxy・Repeater（Collaborator は Pro。外向きの確認は自前の受け口 URL で代用） ・ [Academy](https://portswigger.net/web-security/oauth/openid) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-03_security_digest.md#バグバウンティ実践)
- **手順**: Repeater で `/.well-known/openid-configuration` を取得し、`registration_endpoint` と `request_uri_parameter_supported` を控える。登録エンドポイントへ認証ヘッダー無しで最小の JSON を `POST`（許可された範囲で）。`logo_uri`・`jwks_uri` に自前の受け口 URL を入れ、`/authorize` に `request_uri` を足して受け口のログを見る。
- **当たり**: 認証なしで `client_id` が返る。登録時や同意画面の表示・トークン要求のあとに受け口へサーバーからのアクセスが来る。設定に無いのに `request_uri` が取得される。
- **精査**: 取得が来たら宛先の制限（内部アドレスやループバックの拒否）の有無を最小限で確かめ、応答が読めるか（blind か）を分ける。クエリでは拒否される `redirect_uri` が JWT の中だと通るかも見る。登録したテスト用クライアントは報告に記録する。

### OAuth 2.0 (8): 防ぎ方をチェックリストにして、完全一致・`state` の結び付け・`id_token` の署名検証を確かめる
`機能` Proxy・Repeater・Decoder（JWT の編集は手作業か無料の拡張 JWT Editor） ・ [Academy](https://portswigger.net/web-security/oauth/preventing) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-03_security_digest.md#バグバウンティ実践)
- **手順**: Repeater で (a) `redirect_uri` の変形を 1 つずつ送る (b) `state` を消す／別セッションの値に替える (c) `/token` のコード交換で `redirect_uri` を省く・変える (d) 自分の `id_token` の中身を 1 か所変え、署名はそのままでクライアントへ渡す。Proxy の履歴でコールバックページが読み込む外部リソースの `Referer` を見る。
- **当たり**: 変形した `redirect_uri` が通る。`state` 無し・別セッションの値で完了する。`/token` が `redirect_uri` 違いでもトークンを返す。改変した `id_token` でログインできる。`Referer` に `code` が載る。
- **精査**: `id_token` は自分のアカウントの claim だけを変えて確かめる（他人の値にしない）。コードは 1 回使い切りなので、試行ごとに取り直して誤検知を除く。PKCE の無いモバイルアプリは別項目として記録する。

### JWT (1): トークンの信頼は署名だけ。構造を読み、署名を見ているか一撃で確かめる
`機能` Proxy・Decoder（JWT の編集は無料拡張 JWT Editor） ・ [Academy](https://portswigger.net/web-security/jwt) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-04_security_digest.md#バグバウンティ実践)
- **手順**: Proxy の履歴で Cookie・`Authorization: Bearer`・ボディから `eyJ` で始まり `.` が 2 つある値を探し、Decoder（または JWT Editor の JSON Web Token タブ）で header と payload を base64url デコードして `alg` と `sub`・`role`・`isAdmin` を控える。payload の無害な claim を 1 文字だけ変え、署名はそのままで Repeater から送る。
- **当たり**: 署名を直さず改ざんした payload で 200 や権限のある応答が返る（署名を検証していない）。
- **精査**: 期限切れや別原因の失敗を切り分けるため、改変前後を 1 文字差で比べる。認可に効く claim（`role`/`isAdmin`）か、ただの表示用かを先に見分け、Source Map やフロント JS に鍵が出ていないかも確認する。

### JWT (2): 署名検証の不備。`alg:none` と「署名を見ない」実装を確かめる
`機能` Proxy・Repeater・JWT Editor（無料拡張。Remove signature と alg 編集） ・ [Academy](https://portswigger.net/web-security/jwt#exploiting-flawed-jwt-signature-verification) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-04_security_digest.md#バグバウンティ実践)
- **手順**: JWT Editor で (a) payload を昇格方向に変え、署名部を適当な値や元のままにして送る (b) header の `alg` を `none` にして署名を空にし、末尾の `.` を残して送る（Remove signature）。弾かれたら `None`・`NONE`・`nOnE` と大文字小文字を変えて再送する。
- **当たり**: 任意の署名や無署名のトークンが受理され、変えた `role`/`isAdmin` が効く。
- **精査**: `none` が通る場合、サーバーが期待 `alg` を固定していないということ。受理される `alg` の幅を記録し、対称鍵への混同（(4)）に備える。自分のアカウントの claim だけを変え、他人の値は入れない。

### JWT (3): 弱い HMAC 秘密鍵を hashcat でオフライン総当たり
`機能` Decoder・JWT Editor（対称鍵の登録と再署名）＋手元の hashcat（Burp 外） ・ [Academy](https://portswigger.net/web-security/jwt#brute-forcing-secret-keys) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-04_security_digest.md#バグバウンティ実践)
- **手順**: header の `alg` が `HS256`/`HS384`/`HS512` か確認し、有効なトークン 1 本をファイルに保存する。Burp の外で `hashcat -a 0 -m 16500 <jwt> <wordlist>` を、弱い鍵の一覧（Wallarm `jwt.secrets.list`）や `rockyou.txt` に対して流す（サーバーへは送らないので安全・高速）。
- **当たり**: hashcat が `<jwt>:<秘密鍵>` の形で鍵を表示する（再実行時は `--show`）。
- **精査**: 出た鍵を JWT Editor に対称鍵として登録し、`role`/`isAdmin` を 1 つだけ変えて再署名し、権限差が出るかを 1 回だけ確認する。認可に使われない claim や短命な値を変えても無意味なので、効く claim を先に特定して誤検知を除く。

### JWT (4): ヘッダーの `jwk` / `jku` で「検証に使う鍵」を攻撃者が差し出せるかを確かめる
`機能` Proxy・Repeater・JWT Editor（無料拡張。JWT Editor Keys と Attack →「Embedded JWK」）＋自分が管理する Web サーバー（Collaborator は Pro のため代用） ・ [Academy](https://portswigger.net/web-security/jwt#jwt-header-parameter-injections) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-05_security_digest.md#バグバウンティ実践)
- **手順**: JWT Editor Keys で RSA 鍵を新規に作る。JWT 付きのリクエストを Repeater に送り、JSON Web Token タブで自分のアカウントの無害な claim を 1 つ変え、(a) Attack →「Embedded JWK」でその鍵を選んで署名して Send (b) 自分のサーバーに自作の JWK Set（`keys` 配列）を置き、header の `jku` をその URL にして同じ鍵で署名して Send。あわせて `/.well-known/jwks.json` と `/jwks.json` を開いて公開鍵セットを保存しておく。
- **当たり**: 自分の鍵で署名したトークンが受理される（埋め込み鍵、または外部の鍵セットを信頼している）。(b) では自分のサーバーのアクセスログに対象サーバーからの取得が残る。
- **精査**: 「取りに来たが拒否」は偽造不成立でも SSRF の入口として別に記録する。ドメイン制限で弾かれたら、正規ドメインを含む URL の書き方を変えて判定と実際の取得先のずれを見る。`kid` の不一致で落ちていないか（手組みの場合は埋め込んだ鍵の `kid` に合わせる）を切り分け、他人の claim は入れない。

### JWT (5): `kid` がファイルパスや SQL に流れていないか、`cty` / `x5c` も併せて見る
`機能` Proxy・Repeater・JWT Editor（header の編集と対称鍵での署名） ・ [Academy](https://portswigger.net/web-security/jwt#injecting-self-signed-jwts-via-the-kid-parameter) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-05_security_digest.md#バグバウンティ実践)
- **手順**: header の `kid` の形（UUID・連番・ファイル名風・パス風）を控える。Repeater で `kid` を存在しない値に変えて Send し、エラー文言と応答時間を見る。次に JWT Editor Keys で対称鍵を作り、`alg` を HS 系にして、`kid` を上位ディレクトリをさかのぼって中身が空のファイルを指す値にし、空の鍵で署名して Send。DB 参照が疑わしければ `kid` に引用符を 1 つ足して応答差を見る。
- **当たり**: 空の鍵で署名したトークンが受理される（`kid` をファイルパスとして読んでいる）。引用符で SQL エラーや真偽による応答差が出る。ファイルが無い旨のエラーやスタックトレースが出る。
- **精査**: 拡張が空の鍵を登録できない場合は代わりの入れ方を拡張の説明で確認する（失敗を「脆弱でない」と早合点しない）。SQL は破壊的な文を送らず、真偽での応答差までで止める。`cty` の変更は署名検証を越えられた場合だけ試し、応答が変われば XXE・デシリアライズの確認に引き継ぐ。`x5c` 付きのトークンは証明書の発行者・チェーンを検証しているかを観点に入れる。

### JWT (6): アルゴリズム混同。公開鍵を HMAC の秘密鍵にした HS256 が通るかを確かめる
`機能` Repeater・Decoder・JWT Editor（New RSA Key → PEM、New Symmetric Key）＋手元の Docker（`portswigger/sig2n`、Burp 外） ・ [Academy](https://portswigger.net/web-security/jwt/algorithm-confusion) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-05_security_digest.md#バグバウンティ実践)
- **手順**: `alg` が RS / ES 系なら対象。`/jwks.json`・`/.well-known/jwks.json` から JWK を取り、JWT Editor Keys の「New RSA Key」に貼って PEM で写す → Decoder で Base64 にする →「New Symmetric Key」で Generate した鍵の `k` をその値に置き換えて保存。Repeater で `alg` を HS256 にし、自分のアカウントの無害な claim を 1 つ変え、この対称鍵で署名して Send。公開鍵が見つからなければ、ログインし直して得たトークン 2 本を手元の `docker run --rm -it portswigger/sig2n <token1> <token2>` に渡して候補を得る（オフライン。初回はイメージの取得に数分）。
- **当たり**: 公開鍵で HS256 署名したトークンが受理される。`sig2n` の場合は、候補ごとに出る確認用トークンを Repeater で順に送り、受理された 1 つが正しい鍵。
- **精査**: 通らないときは鍵の形式を疑い、X.509 PEM と PKCS1、末尾の改行の有無を変えて数通り試す（1 バイトでも違うと通らない）。全部駄目なら不成立として記録する。成立したら、変える claim は自分のアカウントの 1 つにとどめ、報告には「受け付ける `alg` を明示して固定していない」ことを原因として書く。

### JWT (7): 期限切れ・ログアウト後・宛先違いのトークンが通らないか、URL に載っていないかを確かめる
`機能` Proxy（HTTP history の検索）・Repeater・JWT Editor（無料拡張。payload の確認） ・ [Academy](https://portswigger.net/web-security/jwt#how-to-prevent-jwt-attacks) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-06_security_digest.md#バグバウンティ実践)
- **手順**: ログイン直後の JWT 付きリクエストを Repeater に送って控え、JSON Web Token タブで `exp` と `aud` の有無と値を見る。(a) ログアウト（またはパスワード変更）してから、控えたリクエストをそのまま Send (b) `exp` を過ぎるまで待てる長さなら、過ぎてから Send (c) 同じ発行者を使う別サービスや検証環境で得た自分のトークンに差し替えて Send。あわせて HTTP history を `eyJ` で検索し、URL のクエリやリダイレクト先にトークンが出ていないかを見る。
- **当たり**: ログアウト後・期限切れのトークンで 200 が返る（失効・期限の検証が無い）。別サービス向けのトークンが通る（`aud` を見ていない）。トークンが URL に載っている。payload に `exp` が無い、または期限が極端に長い。
- **精査**: キャッシュされた応答でないことを、内容が変わる API（自分のプロフィール取得など）で確かめる。「ログアウトで失効しない」は設計上の仕様のこともあるので、期限の長さと合わせて影響を書く。宛先違いは自分のアカウントのトークンだけで試し、他人のトークンは使わない。

### ビジネスロジック (1): 機能ごとに「開発者の思い込み」を書き出し、1 つずつ破る要求を作る
`機能` Proxy（HTTP history・Target の Site map）・Repeater（タブを並べて順序や回数を変える） ・ [Academy](https://portswigger.net/web-security/logic-flaws) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-06_security_digest.md#バグバウンティ実践)
- **手順**: まず画面を通常どおり一通り操作して Proxy に記録し、ヘルプや利用規約で料金・割引・ポイント・承認の規則を読む。Site map を見ながら、機能ごとに「1 回しか押さない」「順番どおり進む」「画面にある値しか送らない」などの仮定を 1 行ずつメモする。該当のリクエストを Repeater に送り、仮定を 1 つだけ破った形（同じ要求をもう一度送る、前の段階を飛ばす、値を変える）で Send する。Community 版に自動の検出機能は無いので、すべて手作業で 1 つずつ行う。
- **当たり**: 1 回限りの操作が 2 回目も成立する。飛ばした段階の検査なしに処理が完了する。合計や残高が規則と合わない値になる。エラーが出たのに処理が進んでいる。
- **精査**: 自分のアカウント・自分の注文の範囲で、金銭が実際に動く確定の手前で止める。悪用に結びつかない不整合も記録し、同じ値を触る別の機能と組み合わせて再確認する。報告は「どの仮定をサーバーが確かめていないか」を原因として書く。同時に多数送る確認は、競合状態の回で扱う。

### ビジネスロジック (2): 画面の制約を外した値と、負の数・巨大な数・別の型をサーバーが受け取るかを確かめる
`機能` Proxy（Intercept または HTTP history）・Repeater（必要なら Intruder。Community 版は送信が遅いので数個の値だけ） ・ [Academy](https://portswigger.net/web-security/logic-flaws/examples) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-06_security_digest.md#バグバウンティ実践)
- **手順**: 入力欄の最大長・選択肢・無効化されたボタン・hidden の値を控える。カートの追加や数量の変更など数値を送るリクエストを Repeater に送り、(a) 画面では選べない値 (b) 価格・割引・通貨など本来サーバーが持つはずの値が要求にあれば小さく変えた値 (c) 数量や金額に負の値・0・小数・非常に大きい値 (d) 数値の欄に文字列、文字列の欄に極端に長い値、を 1 回に 1 つずつ入れて Send し、続けてカートや確認画面を開いて合計を見る。
- **当たり**: 画面が止めるはずの値をサーバーが受理する。合計が減る・負になる・大きな値が小さな値や負に回り込む。入力が切り詰め・丸め・型の変換をされて返る（検査の前後で値が食い違う箇所）。
- **精査**: 表示だけが変わったのか、サーバー側の合計が変わったのかを、確認画面や注文の取得 API で確かめる。決済の確定までは進めない。1 か所で当たったら、同じ値を扱う他の入口（数量変更、API、スマホ向け API）にも同じ値を送り、範囲を確定する。上限・下限に達したときの動きと、変換の有無を報告に書く。

### ビジネスロジック (3): パラメータを名前ごと消す・手順の順番を崩す、でサーバーの検査が抜けないかを確かめる
`機能` Proxy（HTTP history）・Repeater（タブを段階ごとに並べる） ・ [Academy](https://portswigger.net/web-security/logic-flaws/examples) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-07_security_digest.md#バグバウンティ実践)
- **手順**: 対象の機能を通常どおり最後まで操作して Proxy に記録し、各段階のリクエストを Repeater に送る。(a) パラメータを 1 回に 1 つだけ、名前ごと消して Send。次に値だけ空にして Send し、応答を比べる (b) 役割や段階を表す Cookie も同じように 1 つずつ消す (c) 段階を飛ばす・同じ段階を 2 回送る・前の段階に戻る、の順で Send (d) 2 要素認証があれば、自分のアカウントでパスワードだけ通した状態のまま、ログイン後のページのリクエストを Send する。Community 版に自動で順番を入れ替える機能は無いので、タブを並べて手で送る。
- **当たり**: 消したのに処理が進む、別の機能の応答が返る、既定値で完了する。飛ばした段階の検査なしに完了する。コードを入れていないのにログイン後の中身が返る。順番を崩したときのエラーに内部の情報が出る。
- **精査**: 途中の段階で消した影響は後の段階に出るので、確認・完了の段階まで進めて結果を見る。「空の値」と「項目なし」で動きが違う箇所を記録する。試すのは自分のアカウントだけにし、金銭や登録が確定する手前で止める。報告は「どの項目・どの段階の済みをサーバーが確かめていないか」で書く。

### ビジネスロジック (4): 割引や特典を適用したあとに条件を崩し、割引が残らないか・2 回目が成立しないかを確かめる
`機能` Proxy（HTTP history）・Repeater ・ [Academy](https://portswigger.net/web-security/logic-flaws/examples) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-07_security_digest.md#バグバウンティ実践)
- **手順**: ヘルプや利用規約から割引・送料無料・特典の条件 (金額のしきい値、回数、期限) を控える。条件を満たして割引を付け、そのときのリクエストを HTTP history で確かめる。続けて (a) 商品を外す・数量を減らすリクエストを送り、カートや合計を取り直す (b) 特典の受け取りやクーポン適用のリクエストを Repeater でもう一度 Send (c) 同じ操作を別の入口 (注文の編集、API) でも行う。同時に多数送る確認は Community 版では手間がかかるので、競合状態の回でまとめて扱う。
- **当たり**: 条件を満たさなくなったのに割引が残る。1 回限りの受け取りが 2 回目も成立する。片方の入口だけ検査が無い。
- **精査**: 画面の表示だけでなく、サーバー側の合計を確認画面や注文の取得 API で確かめる。決済の確定までは進めず、自分のアカウントと自分の注文の範囲で行う。割引が「いつ計算され、いつ使われるか」を報告に書き、同じ規則を持つ他の特典にも同じ確認をする。

### ビジネスロジック (5): 暗号文を返す入力を別の入口に使い回せないか、メールアドレスの解釈が部品ごとに割れないかを確かめる
`機能` Proxy（HTTP history の検索）・Repeater・Decoder ・ [Academy](https://portswigger.net/web-security/logic-flaws/examples) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-07_security_digest.md#バグバウンティ実践)
- **手順**: (暗号化オラクル) 自分の入力が暗号化されて Cookie やパラメータで戻る箇所を HTTP history で探し、入力を 1 文字変えて暗号文の変わり方を見る。得た暗号文を、暗号化された値を待つ別の Cookie やパラメータに入れて Repeater で Send する。(メールアドレス) ドメインで登録可否や権限が決まる機能を一覧にし、自分が管理する 2 つのドメインを使って、encoded-word の形や `xn--` のラベルを含むアドレスで登録を試す。Collaborator は Community 版で使えないので、確認メールは自分のメールサーバーや受信箱で見る。
- **当たり**: 別の入口が暗号文を受理する、またはエラーに復号結果が出る (同じ鍵を共有している)。確認メールが届いた先と、アプリが判定・表示に使うドメインが食い違う。登録したアドレスが一覧でエスケープされずに出る。
- **精査**: 暗号化オラクルは、同じ鍵を共有していると分かった時点で止めて報告し、他人の値は作らない。メールアドレスは自分のドメインだけで試し、他組織のドメインを名乗る登録はしない。どの部品 (検証・メール送信・表示) で解釈が割れたかを報告に書き、SSO から受け取るアドレスも同じ扱いかを確認項目に加える。

### 競合状態 (1): 「1 回限り」の処理に同時に 2 通送り、上限を超えて通らないか確かめる
`機能` Proxy（HTTP history）・Repeater（Send group in parallel） ・ [Academy](https://portswigger.net/web-security/race-conditions) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-08_security_digest.md#バグバウンティ実践)
- **手順**: クーポン適用・ギフト券・紹介/招待・ポイントや残高の消費・いいね/投票など「1 回限り」「上限がある」「数が減る」要求を 1 つ Repeater へ送り、まず少し間を空けて 2 回送り、2 回目が弾かれる基準を取る。次に同じ要求をタブグループにまとめ、Send group in parallel（HTTP/2 なら単一パケット、HTTP/1 なら last-byte 同期が自動で選ばれる）で一斉送信する。
- **当たり**: 2 回分を超えて成立する（割引が二重に付く、残高・回数・付与数が基準より増える、使用済みのはずの券が再び通る）。
- **精査**: 自分のアカウント・自分のクーポン/残高だけで試し、金銭が確定する手前で止める。応答だけでなく残高や履歴で実際に増えたかを確かめ、報告は「調べる処理と記録する処理の間にロックが無い（非アトミック）」で書く。Community 版でも Repeater の並列送信は使える。

### 競合状態 (2): リクエストをミリ秒でそろえる — Repeater の並列送信と Turbo Intruder
`機能` Repeater（グループ化・Send group in sequence/parallel）・Turbo Intruder（BApp。Collaborator と Scanner は Community では不可） ・ [Academy](https://portswigger.net/web-security/race-conditions) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-08_security_digest.md#バグバウンティ実践)
- **手順**: まず対象が HTTP/2 を話すか確かめる（単一パケット攻撃は HTTP/2 のみ、HTTP/1 は last-byte 同期）。対象要求をグループにまとめ、Send group in sequence (separate connections) で普通の応答を基準として記録し、次に Send group in parallel で一斉送信して差を見る。ゆらぎが大きければグループ先頭にトップページへの GET を足して接続を温める。大量送信や時間差が要る場面だけ Turbo Intruder のテンプレート race-single-packet-attack.py を使う（engine=Engine.BURP2、concurrentConnections=1、同じ gate に貯めて openGate）。
- **当たり**: parallel のときだけ、応答コード・本文・エラー・回数が sequence の基準からずれる。
- **精査**: 2 件で再現すれば十分だが、探索時は 20〜30 件送るとサーバー側のゆらぎを相殺できる。先頭だけ遅く残りがそろうなら接続の温めの遅れなので無視する。Community 版は自動の順番入れ替えが無いのでタブを手で並べる。自分の資産の範囲で試す。

### 競合状態 (3): 1 つの要求の「隠れた途中状態」を突く — predict / probe / prove
`機能` Proxy・Repeater（グループの parallel 送信）・別セッションのトークン ・ [Academy](https://portswigger.net/web-security/race-conditions) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-08_security_digest.md#バグバウンティ実践)
- **手順**: (predict) user / session / order など制御の対象になるオブジェクトに触れる要求を列挙し、2 つ以上の要求が同じレコードを触る所だけ残す。(probe) sequence で基準を取り、parallel で一斉送信して、応答・確認メールの宛先と中身・後の画面の状態・処理時間のずれ（速すぎる=途中状態、遅すぎる=ロック/制限）を見る。(prove) 要求を 2 件ほどに削って再現を確かめる。メール変更・確認の型は自分が管理する 2 つのアドレス/ドメインで試す。
- **当たり**: 想定より速すぎる/遅すぎる応答、確認トークンが別の宛先に届く、MFA 未強制のセッションで認証後ページが返る、など基準からのずれ。
- **精査**: PHP など 1 セッション 1 要求に直列化する実装では、順番に処理されるように見えたら各要求に別のセッショントークンを付ける。他人の値は作らず、トークンが別宛先に届くかの確認に留める。報告は「どの検査を通らない状態を作れたか（構造的な弱さ）」で書く。

### 競合状態 (4): 別々のエンドポイントを同時にぶつけ、検証と確定の隙間にかごを書き換える
`機能` Proxy・Repeater（グループ化・Send group in sequence (single connection)/parallel）・Turbo Intruder（温め要求。Collaborator と Scanner は Community では不可） ・ [Academy](https://portswigger.net/web-security/race-conditions) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-09_security_digest.md#バグバウンティ実践)
- **手順**: 「検査してから確定する」要求（注文確定・申請承認・プラン変更）と、その検査対象を書き換える要求（かご追加・数量/宛先/金額変更）を 1 つのグループにまとめる。先頭にトップページへの GET を足し、Send group in sequence (single connection) で接続を温めつつ各エンドポイントの処理時間を記録。次に Send group in parallel で一斉送信し、遅い側を先・速い側を後に並べ替えて窓をそろえる。
- **当たり**: 注文の中身や請求額が食い違う（払った額より多い商品が確定、検証されていない項目が注文に入る）。成功は確率的なので数回くり返す。
- **精査**: 自分のアカウント・自分のかご・テスト用の支払い手段だけで試し、確定した注文は取り消す。先頭だけ遅く残りがそろうなら接続の温めの遅れなので無視。429 や遅延が出る対象では、ダミー要求で制限に当てるとサーバー側遅延で窓がそろうことがある。報告は「決済額の検査と注文確定が 1 トランザクションになっていない」で書く。

### 競合状態 (5): 同じエンドポイントに値違いの 2 通を並列送信（パスワードリセット・メール確認の取り違え）
`機能` Proxy・Repeater（グループの parallel 送信・別セッションの Cookie）・受信箱（自分の 2 アドレス） ・ [Academy](https://portswigger.net/web-security/race-conditions) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-09_security_digest.md#バグバウンティ実践)
- **手順**: パスワードリセット・メールアドレス変更・確認コード再送など「誰の・どのトークンか」をサーバーが途中でセッションに覚える処理を選ぶ。自分のアカウント A と B を用意し、同じセッションから A 宛てと B 宛ての要求をグループ化して Send group in parallel で送る。2 通目の応答が 1 通目の分だけ後ろへずれるなら（セッションロックの気配）、要求ごとに別のセッション Cookie を付けて送り直す。
- **当たり**: 届いたメールの宛先・本文中のアドレス・トークンが A と B で入れ違う、同じトークンが 2 通に入る。応答は 2 通とも正常に見えることが多いので、判定は受信箱で行う。
- **精査**: 宛先は自分が管理するアドレスだけにし、入れ違いが 1 回確認できたら止める。メールは裏のスレッドで遅れて届くので数分待って全部読む。報告は「セッション変数を 1 つずつ更新しており、並列の要求で値が混ざる」で書く。

### 競合状態 (6): 作りかけのオブジェクトと時刻だけのトークン（partial construction / time-sensitive）
`機能` Proxy・Repeater（作成要求と認証要求を parallel・値を空/null/配列に編集）・受信箱 ・ [Academy](https://portswigger.net/web-security/race-conditions) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-09_security_digest.md#バグバウンティ実践)
- **手順**: 登録・招待・API キー発行など、オブジェクトを作る要求と、その秘密の値（キー・トークン）で認証する要求を組にする。認証側の値をフレームワークに合わせて空文字・空配列（PHP は `api-key[]`、Rails は値なしの `key[x]`）・JSON の null に編集し、まず競合なしで送って「弾かれる」基準を取る。次に作成要求と認証要求を Send group in parallel で送り、作りかけの間だけ通らないか見る。時刻由来トークンの確認は、自分の 2 アカウントでリセットを並列要求し、届いた 2 トークンを比べる。
- **当たり**: 作成直後の一瞬だけ空/null の値で認証が通る、2 ユーザーのリセットトークンが同じ・連番・時刻に見える、1 回限りのトークンを同値で 2 通送ると両方成功しセッションが 2 つできる。
- **精査**: 自分で作るアカウント・自分宛てのトークンだけを対象にする。報告は「検査を足す」ではなく「検査と更新を 1 つの条件付き更新・1 トランザクションにする」「一意制約を張る」と書き、再診断では修正後も並列送信で通らないことを確かめる。

### SSRF (1): サーバー自身への SSRF。URL を受け取る機能で `http://localhost/admin` に届くか
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/ssrf) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-10_security_digest.md#バグバウンティ実践)
- **手順**: Proxy で、パラメータに URL やホスト名が入る機能（webhook・画像/PDF 取り込み・プレビュー・在庫/配送連携）を拾い、その 1 本を Repeater へ。値を `http://127.0.0.1/` や `http://localhost/`、続けて `http://127.0.0.1/admin` 等の管理パスに書き換えて Send（実在の第三者ホストは撃たない。自前の検証環境か自社許可範囲で）。
- **当たり**: アプリのバリデーションエラーでなく、何らかの HTTP 応答・リダイレクト・タイムアウトの差が返る。外からは 403/ログイン要求のパスが、この経路だと中身を返す。
- **精査**: Intruder は Community だと遅いので、ポート総当たりはせず 80/8080/8000/443 と既知の管理パスに絞り、Repeater で応答長・応答時間の差を手で比べる。到達を 1 本確定したら止める。

### SSRF (2): 別のバックエンドへの SSRF。内部 IP と認証のない内部サービス
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/ssrf) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-10_security_digest.md#バグバウンティ実践)
- **手順**: SSRF が成立する入口から、`192.168.x.x`・`10.x.x.x` や、クラウドなら `http://169.254.169.254/` を指して Send。無認証になりがちな内部サービス（`:6379` Redis・`:9200` Elasticsearch・`:8500` Consul 等）のポート/パスにも当てる。値はプレースホルダに留め、完全な攻撃手順は組まない。
- **当たり**: 私用 IP で応答長・ステータス・時間の差が出て『生きているホスト』が絞れる。メタデータ宛てで何か返る（IMDSv2 ならトークン要求で差が出る）。内部サービス特有の応答が返る。
- **精査**: 応答が返らない型（ブラインド）は、自分の管理する DNS/HTTP ログに着信があるかで判定。Burp Community は Collaborator が無いので自前ログで受ける。到達範囲は読み取り確認までにし、内部の書き込み操作はしない。

### SSRF (3): 防御の回避。ブラックリスト別表記・ホワイトリストの解析ずれ・オープンリダイレクト
`機能` Proxy・Repeater・Decoder ・ [Academy](https://portswigger.net/web-security/ssrf) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-10_security_digest.md#バグバウンティ実践)
- **手順**: `127.0.0.1` が弾かれたら Repeater で別表記を順に（`2130706433`・`017700000001`・`127.1`・`127.0.01`）。ホワイトリストには `@`（`https://allowed:x@evil.example`）・`#`（`https://evil.example#allowed`）・サブドメイン前置き（`allowed.evil.example`）を試す。Decoder でブロック語を 1 回/2 回 URL エンコードして送る。許可ドメイン上のリダイレクト機能に内部 URL を載せる。
- **当たり**: 別表記の 1 つでフィルタをすり抜けて内部に到達する。エラー文言・応答長が『弾かれた』と変わる。リダイレクトを追って内部の応答が返る。
- **精査**: どの文字列を『ホスト』と見ているかの食い違いを文言差から特定。リダイレクト経由は Repeater の『Follow redirects』で追って内部応答を確認。報告は「文字列一致のフィルタ／解析のずれ」で書き、修正案は「解決後の IP で判定・内部帯の遮断・リダイレクト追従の停止」と添える。

### SSRF (4): ブラインド SSRF。応答が返らない SSRF を帯域外 (OAST) の着信で検知する
`機能` Proxy・Repeater（Collaborator は Pro。Community は自前 DNS/HTTP ログで代用） ・ [Academy](https://portswigger.net/web-security/ssrf/blind) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-11_security_digest.md#バグバウンティ実践)
- **手順**: URL を後から取得する機能（webhook・PDF/画像取り込み・リンクプレビュー・`Referer` を保存/取得する処理）を Proxy で拾い、1 本を Repeater へ。自分の管理する検証用ドメインを値に入れて Send し、着信を待つ（Pro は Collaborator の `Insert Collaborator payload`+`Poll now`、Community は自前の DNS/HTTP ログ）。撃つ先は自前資産だけ。
- **当たり**: 挿した自前ドメインへ着信がある（接続が来た事実で判定、応答本文は見ない）。DNS だけ来て HTTP が来ないなら、外向き HTTP が遮断されつつサーバーが名前解決した合図。
- **精査**: DNS のみか HTTP まで来るかを分けて記録し、外向き遮断の有無を見極める。着信を 1 回確認したら止め、内部の書き込み系には向けない。

### SSRF (5): ブラインド SSRF の悪用。内部 IP の掃き出しと、攻撃者サーバーへの誘導
`機能` Proxy・Repeater（自前 DNS/HTTP ログ・Follow redirects） ・ [Academy](https://portswigger.net/web-security/ssrf/blind) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-11_security_digest.md#バグバウンティ実践)
- **手順**: 成立した入口から `192.168.x.x`・`10.x.x.x` やクラウドのメタデータ (`169.254.169.254`) を順に指して Send し、応答長・ステータス・応答時間の差で『生きているホスト』を絞る。別手として自前サーバー URL を入れ、アプリが接続しに来るか・`302` を追うかを着信ログで確認する（境界機器は繰り返すと再起動/停止を招くので最小限に）。
- **当たり**: 私用 IP ごとに応答の差が出てホストが絞れる。メタデータ宛てで何か返る（IMDSv2 はトークン要求で差が出る）。自前サーバーへ実際に接続が来る／リダイレクトを追う。
- **精査**: ブラインドなので読み取りはあくまで差分で判断し、資格情報の悪用・内部の書き込みには踏み込まない。到達の確認までで止め、許可範囲の資産にだけ当てる。

### SSRF (6): URL 検証の回避。検証器と実行器の『解析のずれ』を突く
`機能` Proxy・Repeater・Decoder ・ [Academy](https://portswigger.net/research/introducing-the-url-validation-bypass-cheat-sheet) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-11_security_digest.md#バグバウンティ実践)
- **手順**: `127.0.0.1` が弾かれたら Repeater で別表記を 1 つずつ（DWORD `2130706433`・8 進 `0177.0000.0000.0001`・16 進 `0x7F.0x00.0x00.0x01`・部分 10 進 `127.0.1`・IPv6 マップ `[::FFFF:7F00:0001]`）。許可リストには `@`（`https://allowed:x@evil.example`）・`#`（`https://evil.example#allowed`）・サブドメイン前置き・行区切り `U+2028` を挟む。Decoder でブロック語を 1 回/2 回 URL エンコード。撃つ先は自前資産のみ。
- **当たり**: 別表記の 1 つがフィルタを抜けて内部に到達する。エラー文言・応答長が『弾かれた』と変わる。許可リストが『どこをホストと見たか』食い違う。
- **精査**: ガードが `IsPrivate()` 等の代表的な私用帯だけなら CGNAT (`100.64.0.0/10`)・リンクローカル (`169.254.0.0/16`)・IPv6 の 6to4/NAT64/Teredo の抜けを試す。報告は『文字列/表記一致の検証の不足・解析のずれ』で書き、修正案は『解決後の IP で判定・内部帯の遮断』を添える。

### パストラバーサル (1): ファイル読み取りの入口。`filename=` 系に `../` を入れて任意ファイルを読む
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/file-path-traversal) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-12_security_digest.md#バグバウンティ実践)
- **手順**: Proxy でファイル名/パスを受ける箇所（`filename`・`file`・`path`・`doc`・`template`・画像/PDF/添付のダウンロード）を拾い、1 本を Repeater へ。値を `../`・`../../`・…と段数を増やして `/etc/passwd`（Linux）や `..\..\..\windows\win.ini`（Windows）を狙う。認証後の管理・設定画面のパス指定も必ず試す（FortiWeb CVE-2025-53609 は認証後の機能だった）。対象は許可範囲のみ。
- **当たり**: 応答に `root:x:0:0:`（passwd）や `[fonts]`/`[extensions]`（win.ini）が返る。エラーが『入力不正』から『ファイルなし』へ変わるのも、パスが連結されている傍証。
- **精査**: 読めたファイル名と先頭数行を証跡にする。基点ディレクトリを応答やエラーから推定し、段数の根拠を書く。読み取り専用か、書き込み系にも波及しうるかを分けて評価する。

### パストラバーサル (2): `../` が弾かれても通す。入れ子・URL エンコード・二重エンコード
`機能` Proxy・Repeater・Decoder ・ [Academy](https://portswigger.net/web-security/file-path-traversal) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-12_security_digest.md#バグバウンティ実践)
- **手順**: 素の `../` が弾かれたら Repeater で段階を上げる。入れ子 `....//`・`....\/` → URL エンコード `%2e%2e%2f` → 二重エンコード `%252e%252e%252f` → 非標準 `..%c0%af`・`..%ef%bc%8f`。Decoder で包む範囲（スラッシュだけ `..%2f`・ドットだけ `%2e%2e/`・全部）を作り分けて 1 本ずつ送る（Intruder のリスト『Fuzzing - path traversal』は Pro 専用。Community は候補を絞って手で）。
- **当たり**: いずれかの表記で目的ファイルの中身（`root:x:0:0:` など）が返る。エラー文言が『拒否』から『ファイルなし』へ変わる。Apache CVE-2021-41773/42013 は `.%2e/`・`%%32%65` のデコード回数のずれが抜け道だった。
- **精査**: 通った表記（どのエンコード・どの段数）を記録する。防御が見ている文字がどれか（`.`・`/`・組み合わせ）を、通った形から推定して報告に書く。

### パストラバーサル (3): 先頭パス要求・拡張子チェックの回避と、正しい塞ぎ方
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/file-path-traversal) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-12_security_digest.md#バグバウンティ実践)
- **手順**: 素の `../` が『パス不正』で弾かれたら、応答やドキュメントから推測した基点（`/var/www/images/`・`C:\inetpub\...`）を頭に付け、その後ろに `../` を続ける（`/var/www/images/../../../etc/passwd`）。末尾拡張子が `.png`/`.pdf` に固定されそうなら、`%00.png` や `?.png`・`/.png` で拡張子条件を満たしつつパスを通せないか試す。対象は許可範囲のみ。
- **当たり**: 基点を付けた途端に読めるようになる。拡張子エラーが消えて成功/別エラーへ変わる。null バイトが効くのは主に古い処理系。
- **精査**: 回避できた表記と読めたファイルを証跡にする。修正案は『正規化（`getCanonicalPath` 等）してから基点配下で始まるか確認する順序』『ファイルシステム API へ生入力を渡さない／許可リスト』を具体に書く。

### ファイルアップロード (1): Web シェルで RCE に至る道。Content-Type だけの検証と保存先の実行可否
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/file-upload) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-13_security_digest.md#バグバウンティ実践)
- **手順**: 画像アップロードを Repeater に送り、multipart の part 単位 `Content-Type` を `image/png` のまま中身を別種類に差し替えて Send。応答や画面から保存 URL (ディレクトリ・ファイル名の付け方) を割り出し、無害なファイルを置いて取得できるか・拡張子ごとに実行されるかを見る。実行確認は時刻表示など無害な 1 行で足り、完全な Web シェルは置かない。
- **当たり**: 中身を変えても受理される (中身未検証)。置いたファイルが実際に取得でき、`.php` 等が plain text でなく実行される。別ホスト名/別パスから同じファイルに到達できる。
- **精査**: 保存先と公開先の実行設定の差 (`X-Cache` やヘッダーで前段プロキシを確認)。名前が無害化・改名されているか。影響は「置けた」でなく「実行された/公開された」で詰める。

### ファイルアップロード (2): 拡張子ブラックリストとマジックバイト検証のすり抜け
`機能` Proxy・Repeater・Decoder（二重エンコードの生成に使う） ・ [Academy](https://portswigger.net/web-security/file-upload) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-13_security_digest.md#バグバウンティ実践)
- **手順**: 実行拡張子を的を絞って試す（`.php5`・`.phtml`・`.shtml`・`.jsp`・`.aspx`）。難読化を順に（大文字 `pHp`・多重 `x.php.jpg`・末尾ドット/空白 `x.php.`・URL/二重エンコード `%2Ephp`/`%252Ephp`・`x.asp;.jpg`・`x.asp%00.jpg`）。無害な 1 行スクリプトの先頭に `GIF89a` や JPEG の `FF D8 FF` を付けて `image/*` 判定を通す。`.htaccess`/`web.config` 自体を上げられるかも試す。
- **当たり**: 検証をすり抜け、かつ保存名に実行拡張子が残って実行される。magic byte で MIME チェックが通る。設定ファイルを置けて任意拡張子が実行に化ける。
- **精査**: 「検証通過」と「実行拡張子の保持」は別。保存名を必ず確認する。Intruder のパストラバーサル/拡張子リストは Pro 専用で Community は送信が遅いので、候補を絞って Repeater で手打ちする。

### ファイルアップロード (3): 保存先の制御・競合状態・RCE 以外の悪用 (XSS/XXE/PUT)
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/file-upload) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-13_security_digest.md#バグバウンティ実践)
- **手順**: ファイル名に `../` を混ぜ、想定外の（実行可能な）ディレクトリに着地しないか見る。アップロード直後に同じパスへ素早く取りに行き、検証で消される前に取得/実行できるか（競合）を試す。HTML/SVG が許可され同一オリジン配信ならストアド XSS、`.doc`/`.xls` 等が解析されるなら XXE。`OPTIONS` で PUT を受ける口を探し、通れば無害なファイルで可否を確認。
- **当たり**: 名前のパス区切りで別ディレクトリに着地する。競合の窓で消される前に取得/実行できる。SVG の `<script>` が発火する。`PUT /x.php` が 201/200 で置ける。
- **精査**: 一時名が `uniqid()` 等で推測可能か、大きいファイルで窓が広がるか。XSS は配信オリジンと `Content-Type`/`Content-Disposition` で発火条件を確定。Community は Collaborator/Scanner 無しなので、XXE の外部通信確認は自前の受け口で代用する。

### OS コマンドインジェクション (1): アプリがシェルに丸投げする入口を見つける
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/os-command-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-14_security_digest.md#バグバウンティ実践)
- **手順**: 裏で外部プログラムを呼びそうな機能 (ping・変換・PDF 生成・バックアップ・メール) のパラメータ (ホスト名/ファイル名/宛先) を Repeater に送り、値の末尾に `& echo <一意文字列> &` を足して Send。`&`・`&&`・`|`・`||` を順に試す。引用符内なら先に `"`/`'` で閉じる。
- **当たり**: 応答本文にその一意文字列がそのまま出る (in-band で実行された)。当たったら `whoami`/`id`/`uname -a` (Win は `ver`) で実行ユーザーと環境だけ確認する。
- **精査**: エラー文から引用符の有無や元コマンドの形を推測。無害な `echo`/`whoami` で止め、本物のシェルや攻撃コードは置かない。誤検知は、文字列が入力の反射 (エコーバック) でないかを別の無害値で確かめる。

### OS コマンドインジェクション (2): 出力が返らない blind を時間遅延・書き出し・OAST で検出する
`機能` Proxy・Repeater (Collaborator は Pro。受け取り確認は自前 DNS/HTTP で代用) ・ [Academy](https://portswigger.net/web-security/os-command-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-14_security_digest.md#バグバウンティ実践)
- **手順**: `echo` で反応が無い入口に、まず遅延を仕込む (`& ping -c 10 127.0.0.1 &`、Win は `ping -n`)。回数を変えて応答時間の相関を見る。次に OAST は、自前で立てた DNS/HTTP の受け口へ `nslookup <一意>.自分のドメイン` 相当で着信させる。書ける場所があれば出力を Web ルートへリダイレクトして URL で取得。
- **当たり**: ping の回数に比例して応答が遅れる／自前サーバーのログに着信が出る／書き出した URL に出力が返る。サムネイル・変換など非同期処理は遅れて着信することがある。
- **精査**: 遅延は回線の揺れと切り分け (素の要求を複数回測って基準化)。Collaborator が無いので、着信の送信元 IP・時刻・一意トークンで必ず自分の試行と紐づける。出力の持ち出しは最小限 (`whoami` 程度) に留める。

### OS コマンドインジェクション (3): 注入に使えるメタ文字を一通り試し、防御がエスケープ任せかを見る
`機能` Proxy・Repeater・Decoder ・ [Academy](https://portswigger.net/web-security/os-command-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-14_security_digest.md#バグバウンティ実践)
- **手順**: 区切り `&`・`&&`・`|`・`||`・`;`・改行 (`0x0a`) を順に入れる。引数の中に値が入る型は、区切りが効かなくても `$(...)` やバッククォートのインライン実行を試す。全角・二重エンコード (Decoder で生成) で除去をすり抜けるかも見る。
- **当たり**: いずれかのメタ文字で注入が通る (応答や OAST で確認)。ブロックリストが `$()`・バッククォート・改行を消し漏らしていれば防御の穴。
- **精査**: コードレビューでは `system`/`exec`/`shell_exec`/`popen`/バッククォートへ入力が流れていないかを追う。引数配列で起動 (`proc_open` の配列形) か OS コマンド不使用の標準 API に置換済みかを確認し、許可リスト (英数字/数値のみ) でなければ指摘する。

### SQL インジェクション (1): 隠れデータの取得とログイン回避。入力が WHERE 句や論理に混ざる崩れ方
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/sql-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-15_security_digest.md#バグバウンティ実践)
- **手順**: 疑う入力を Repeater へ送り、まず `'` を 1 個だけ入れて 500・DB エラー・表示崩れを見る。反応があれば、一覧系は `category` 等に `Gifts'--` を入れて後続の `AND released=1` をコメント化し、ログイン欄はユーザー名に `administrator'--` を入れてパスワード検証を切り落とす（Community 版の Intruder は送信が遅いので、少数の確認は Repeater で手で回す）。
- **当たり**: 隠し項目や未公開データが一覧に増える。`--` 以降が無効化されて件数が変わる。ログインがパスワード無しで特定アカウントのセッションを返す。
- **精査**: `' OR 1=1` は同じ入力が UPDATE / DELETE に届くと破壊的なので非破壊で確かめる。常に偽の `' AND 1=2--` との差で確証を取り、WHERE 以外（`ORDER BY` やテーブル・カラム名を受けるパラメータ）も同じく Repeater で試す。

### SQL インジェクション (2): UNION で別テーブルを読む。まず列数を測る
`機能` Repeater・Comparer ・ [Academy](https://portswigger.net/web-security/sql-injection/union-attacks) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-15_security_digest.md#バグバウンティ実践)
- **手順**: 結果が返る一覧・検索を Repeater へ。`' ORDER BY 1--`、`2--`、`3--` と番号を上げてエラーの境目を探し、確証は `' UNION SELECT NULL--` に NULL を足して数が合う点で取る。Oracle は `' UNION SELECT NULL FROM DUAL--`、MySQL は `--` の後ろに空白を付ける。
- **当たり**: `ORDER BY N` が範囲外エラーに変わる手前が列数。NULL の数が合うとエラーが止まり、NULL だけの行が 1 行増える。
- **精査**: DB の作法（Oracle の `FROM DUAL`、MySQL の末尾空白）を付け忘れると構文で弾かれ「注入不可」と誤判定する。応答の差は Comparer で見る。Collaborator と Scanner は Community 版で使えないので、列数の判定はこの手動の往復で行う。

### SQL インジェクション (3): 文字列が返る列を探し、1 列に複数値を詰める
`機能` Repeater・Decoder ・ [Academy](https://portswigger.net/web-security/sql-injection/union-attacks) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-15_security_digest.md#バグバウンティ実践)
- **手順**: 列数を確定したら、各列位置に順に `'a'` を置き（他は NULL）、Repeater で反映か型エラーを見て文字列を返せる列を特定する。表・列名は `information_schema.tables` / `columns`（非 Oracle）や `all_tables`（Oracle）で集め、`' UNION SELECT username, password FROM users--` で読む。使える列が 1 つなら連結演算子（Oracle は `||`）と区切り文字で 1 セルに詰める。
- **当たり**: `'a'` を置いた位置が応答に出れば文字列可。`Conversion failed ... varchar ... to ... int` が出た列は不可。連結した複数の値が 1 セルに並んで返る。
- **精査**: 連結構文は DB ごとに違うので、まず種類とバージョンを特定してから。`SELECT` をフィルタで弾くサイトは Decoder で XML 文字参照（`&#x53;ELECT` 等）やエンコードを組み立てて素通りの入口を探す。ラボの解答手順そのものは残さない。

### SQL インジェクション (4): DB の種類とバージョンを先に特定する
`機能` Repeater ・ [Academy](https://portswigger.net/web-security/sql-injection/examining-the-database) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-16_security_digest.md#バグバウンティ実践)
- **手順**: 文字列を返せる列が分かっている UNION 型なら、その列へ順に `@@version`（MS/MySQL）・`version()`（PostgreSQL）・`v$version`（Oracle は `SELECT banner FROM ...` ではなく `SELECT * FROM v$version`）を Repeater で当て、返った文字列で型と版を確定する。blind なら後続の時間遅延で 1 文字ずつ確かめる。
- **当たり**: 版の文字列（`Microsoft SQL Server ...` / `PostgreSQL ...` / `Oracle Database ...`）が応答に出る。構文の反応（`--` の末尾空白が要る＝MySQL、`FROM DUAL` が要る＝Oracle）も型の手がかり。
- **精査**: 型を取り違えると後続の列挙クエリが全滅して「注入不可」と誤判定する。版を控えてから列挙へ進む。Community 版は Collaborator が無いので、確認はこの Repeater の手往復で行う。

### SQL インジェクション (5): テーブルとカラムを information_schema で列挙する
`機能` Repeater・Comparer ・ [Academy](https://portswigger.net/web-security/sql-injection/examining-the-database) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-16_security_digest.md#バグバウンティ実践)
- **手順**: 版を確定したら、文字列列に `(SELECT ... FROM information_schema.tables)`（非 Oracle）／`all_tables`（Oracle）を載せて表を一覧し、目当ての表の列は `information_schema.columns WHERE table_name='Users'`（Oracle は `all_tab_columns`、表名は大文字）で引く。並び替えパラメータ（`sort=` / `sortf=`）が `ORDER BY` に直結する実装（JoomSport 型）も注入点として Repeater で試す。
- **当たり**: `TABLE_NAME` / `COLUMN_NAME` / `DATA_TYPE` が応答に並ぶ。狙う表（`users` / `options` など）と、文字列で抜ける列が見える。
- **精査**: `ORDER BY` 文脈はパラメータ化で守りきれないため、許可リスト化されているかを必ず見る。応答差は Comparer で読む。抽出は構造の確認に留め、全量ダンプはしない。

### SQL インジェクション (6): blind の入口。応答の真偽でデータを 1 ビットずつ引く
`機能` Repeater・Comparer ・ [Academy](https://portswigger.net/web-security/sql-injection/blind) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-16_security_digest.md#バグバウンティ実践)
- **手順**: 結果が返らない入口で、`AND '1'='1`（真）と `AND '1'='2`（偽）相当を Repeater で送り、「表示の有無・応答長・ステータス」に差が出るか見る。差があれば `SUBSTRING(...,位置,1)`（一部 DB は `SUBSTR`）＋比較で 1 文字ずつ推測。表示差が無ければ `CASE WHEN <条件> THEN 1/0 ...` で真のときだけエラーを誘発、冗長エラーが出る実装は `CAST` で型不整合エラーに値を載せる。
- **当たり**: 真と偽で応答が明確に分かれる（Welcome 表示の有無・長さ・500）。`CAST` ならエラー文に値そのものが出る。
- **精査**: 破壊的操作（UPDATE/DELETE に届く入力）には撃たない。1 文字ずつの抽出は数文字の成立確認までに留める。Community 版は Collaborator が無く OAST（`xp_dirtree` で DNS 着信）は使えないので、時間遅延（MSSQL は `WAITFOR DELAY`）は Repeater の応答時間を手で測る。遅延・OAST の DB 別構文は Academy の cheat sheet を参照。

### SQL インジェクション (7): time-based blind。応答も変化も返らない型は、わざと遅らせて真偽を測る
`機能` Repeater ・ [Academy](https://portswigger.net/web-security/sql-injection/blind) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-17_security_digest.md#バグバウンティ実践)
- **手順**: 結果もエラー差も出ない入口を Repeater へ。DB 種別を当たりで決め、真条件のときだけ遅延する形（MSSQL は `IF(...) WAITFOR DELAY '0:0:10'`、PostgreSQL `pg_sleep(10)`、MySQL `SLEEP(10)`、Oracle `dbms_pipe.receive_message(('a'),10)`）を 1 回入れ、応答時間を手で測る。`SUBSTRING`（一部 DB は `SUBSTR`）＋比較で 1 文字ずつ。
- **当たり**: 真条件のときだけ応答が狙った秒数ぶん遅れ、偽条件は即返る。この差が条件に連動して再現すれば注入成立。
- **精査**: ネットワーク揺らぎと区別するため真偽を交互に複数回。`UPDATE`/`DELETE` に届く入力には撃たない。Community 版は Collaborator が無いので判定はこの Repeater の手往復で行い、抽出は数文字の確認までに留める。ラボの解答そのものは残さない。

### SQL インジェクション (8): OAST。時間差も使えない非同期処理は DNS 着信で引き出す
`機能` Repeater（受け口は自前の DNS/サーバー。Collaborator は Pro） ・ [Academy](https://portswigger.net/web-security/sql-injection/blind) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-17_security_digest.md#バグバウンティ実践)
- **手順**: まず値を載せず、着信だけ起こす（MSSQL `exec master..xp_dirtree '//<自前サブドメイン>/a'`、Oracle `UTL_INADDR.get_host_address`／未修正機は `EXTRACTVALUE(xmltype(...))`、PostgreSQL `copy (SELECT '') to program 'nslookup ...'`、MySQL は Windows 限定 `LOAD_FILE('\\\\...\\a')`）。通れば抽出値を部分クエリで作り、ホスト名の先頭ラベルに連結して名前解決させる。
- **当たり**: 自前 DNS/受け口に名前解決の着信が立つ。ラベルに載せた `DB_NAME()`・`@@VERSION` 等の値が着信ログに現れる。
- **精査**: 1 ラベル 63 文字・英数字ハイフンのみ（RFC 1035）の制約を `SUBSTRING` の分割と `REPLACE` で回避。`xp_dirtree` 等は高権限が要る場合があるので実行可否を記録。網が DNS を外へ通すかも併記。Community 版は Collaborator が無いので自前の受け口で代用し、確認は数文字だけ抜く。

### SQL インジェクション (9): blind の防御。結局はプレースホルダ、ソート句・INTERVAL の数値文脈に注意
`機能` Repeater・Comparer ・ [Academy](https://portswigger.net/web-security/sql-injection/blind) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-17_security_digest.md#バグバウンティ実践)
- **手順**: 対策の確認として、値のバインドが効く箇所と、`ORDER BY` の列名・方向や `INTERVAL`/`LIMIT` のように**バインドできず allowlist が要る**箇所を分けて Repeater で突く。クォートの外（数値・識別子）に入る入力に、エスケープが効いていないかを試す。
- **当たり**: 「エスケープ済み」でも、数値・識別子文脈では注入が通る（ITFlow の `INTERVAL` 型）。ORDER BY 文脈で列名・方向を差し替えられる。
- **精査**: 応答差は Comparer で読む。指摘は「どの文脈が allowlist か・どの文脈が parameterize 済みか」を分けて書く。成立を示したら全量ダンプや破壊操作はせず、抽出可能性と到達範囲の記述に留める。

### NoSQL インジェクション (1): 構文注入。クエリを壊して条件を上書き、$where の JS を見る
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/nosql-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-25_security_digest.md#バグバウンティ実践)
- **手順**: 文字列が入る各入口を Repeater へ。まず `'` を 1 つ入れてエラー・応答長・ステータスの変化を見て、`\'` でエスケープし差が消えるかで確証。`' && 0 && 'x` と `' && 1 && 'x` を交互に送り条件連動を確認。`$where`/`mapReduce` が走る口では、`()=>{throw ...}` 相当で例外メッセージが応答に出ないか（Rocket.Chat 型の直読み）を見る。
- **当たり**: `'` で崩れて `\'` で戻る＝注入可能。真偽の対で応答が条件に連動して変わる。`$where` の例外本文に DB の値が載って返る。
- **精査**: 常に真（`'||'1'=='1`）や `%00` 切り捨ては、同じ入力が update/delete に回る画面だと全件改変・削除になるので検索系の入口に限る。成立確認までに留め、全量ダンプはしない。Community 版は Collaborator 無しなので判定はこの Repeater の手往復で行う。

### NoSQL インジェクション (2): オペレータ注入。文字列をオブジェクトに変えて認証回避
`機能` Proxy・Repeater（JSON 化は Content Type Converter 拡張） ・ [Academy](https://portswigger.net/web-security/nosql-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-25_security_digest.md#バグバウンティ実践)
- **手順**: ログイン・検索・リセットのフィールドで、値を `{"$ne":"x"}` や `{"$in":["admin",...]}` に置き換える。URL パラメータなら `param[$ne]=x` の配列記法、通らなければ GET→POST にし `Content-Type: application/json` とボディに変換（Content Type Converter）してから注入。未認証で DB を引く token/reset 系の入口を優先して試す。
- **当たり**: `{$ne}` で認証が通る・件数が全件に変わる。`{$in:[admin...]}` で管理者として入れる。token をオブジェクト化して応答が真偽で分かれれば、オペレータが素通りしている。
- **精査**: トークン・ハッシュの復元は先頭数文字で成立を示し、アカウント再設定や乗っ取りには踏み込まない。所見は「キーの allowlist があるか・型チェックしているか」で書く。破壊操作に撃たない。

### NoSQL インジェクション (3): データ抽出とブラインド。$regex/$where で 1 文字ずつ、時間ベースで測る
`機能` Repeater・Comparer・Intruder（Community は Intruder が低速。抽出は数文字で確認） ・ [Academy](https://portswigger.net/web-security/nosql-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-25_security_digest.md#バグバウンティ実践)
- **手順**: まず `{"$regex":"^.*"}` と誤った値の応答差を Comparer で見て真偽が出るか確認。出れば `^a.*` と前方一致を伸ばして数文字だけ復元。`$where` が評価されるかは `"$where":"0"` と `"1"` の応答差で判定。差が全く出ない型は `{"$where":"sleep(5000)"}` で遅延を確認し、条件付き遅延を真偽交互に送る。
- **当たり**: `^a.*` 等で応答が一致側に変わる。`$where:0/1` で差が出れば JS 評価あり。条件付き `sleep` で真のときだけ応答が狙った秒数遅れる。
- **精査**: 時間差はベースラインを数回取りネットワーク揺らぎと区別。演算子のブロックリストがあっても `$or`/`$and` の中に入れ子にして浅いチェックを抜けないか試す（Mongoose CVE-2025-23061 型）。抽出は数文字の確認までに留める。

### XXE (1): 入口の見分けと基礎。外部実体の SYSTEM で file:// を読む
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/xxe) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-26_security_digest.md#バグバウンティ実践)
- **手順**: XML を受ける口を Repeater へ。まず正規 XML が通るか確認し、応答に反射される値の位置に無害な内部実体（`<!ENTITY x "test">` を `&x;` で参照）を入れて `test` に化けるか見る。化けたら外部実体を `SYSTEM "file:///etc/passwd"` に向け、同じ反射位置に参照を置く。JSON/form の口は `Content-Type: text/xml` に変えてから試す。
- **当たり**: 内部実体が展開されて返る＝DTD 処理あり。外部実体でファイル内容（`root:x:0:0:` 等）が応答に出れば取得成立。
- **精査**: 読めても全量ダンプせず数行で確認に留める。DOCTYPE を足せない反射点は XInclude（`xmlns:xi`＋`xi:include href="file://..."`）に切り替える。破壊的な書き込み系の口には撃たない。

### XXE (2): SSRF 型とアップロード経由。内部 URL を向ける／SVG など隠れた XML パーサに届かせる
`機能` Proxy・Repeater・Collaborator は Community 版に無いので自前の受け口 ・ [Academy](https://portswigger.net/web-security/xxe) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-26_security_digest.md#バグバウンティ実践)
- **手順**: SVG・DOCX・XLSX を受けるアップロード口に、DOCTYPE＋外部実体を仕込んだファイルを上げ、変換処理のタイミングで自前サーバー（`SYSTEM "http://自前/ping"`）に着信が立つか見る。反射がある口では `SYSTEM` を内部用 URL やループバックに向けて応答差（長さ・エラー・時間）を比べる。Collaborator が無いので着信は VPS 等の自前 HTTP/DNS 受け口で待つ。
- **当たり**: アップロード後に自前受け口へ着信＝外部実体が解決されている。内部 URL で応答や挙動が変われば XXE 起点の SSRF が通っている。
- **精査**: 到達確認までに留め内部探索に踏み込まない。着信はネットワーク揺らぎと区別するためベースラインを取る。アップロード検証の所見は「XML パーサで外部実体・DTD が有効か」で書く。

### XXE (3): ブラインド。パラメータ実体と外部 DTD で OOB／エラー抽出、外部通信が無いなら local DTD
`機能` Repeater・自前の HTTP/DNS 受け口（Community は Collaborator 無し） ・ [Academy](https://portswigger.net/web-security/xxe/blind) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-26_security_digest.md#バグバウンティ実践)
- **手順**: 値が返らない口は、まず外部実体を自前ドメインに向けて DNS/HTTP 着信だけ確認。一般実体が弾かれたらパラメータ実体（`<!ENTITY % 名 SYSTEM ...>`＋`%名;`）に替える。成立したら本文から外部 DTD を読み込ませ、DTD 側で file 読み→動的宣言→自前 URL へ連結の順に組む（改行を含むなら 1 行ファイルを対象に）。外向きが塞がれていそうなら、ファイル内容を存在しないパスに連結してエラー本文に載せる。
- **当たり**: 自前受け口に着信、または FileNotFound 系のエラー本文にファイル内容が載って返る。DTD 禁止設定でも SharePoint 型（チェック順の穴）で着信することがある。
- **精査**: 設定の有無でなく実際に自前サーバーへ着信するかで判断する。抽出は 1 行ファイルの成立確認に留める。egress が無い環境では `/usr/share/yelp/dtd/docbookx.dtd` など既存 DTD を file URL で当て、存在すれば流用を試す。

### SSTI (1): その入力は「データ」か「テンプレの一部」か — 連結している瞬間を見分ける
`機能` Proxy・Repeater ・ [Academy](https://portswigger.net/web-security/server-side-template-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-27_security_digest.md#バグバウンティ実践)
- **手順**: 文面の雛形を扱う入口（メール本文・PDF/帳票・差し込み文書・ウェルカム文・レポート名・管理画面のテーマ/メールテンプレ編集）を列挙し、各入力を Repeater へ。`{{7*7}}` を 1 つ入れ、出力に文字列のまま出るか、計算結果 `49` が出るかを見る。入れた場所と出る場所が別のことが多いので、生成物（メール・PDF）まで追う。
- **当たり**: 出力のどこかに `49` が現れれば、入力がテンプレに連結され評価されている＝SSTI の疑い。文字列のまま `{{7*7}}` と出れば（当面）データ扱い。
- **精査**: 編集者がテンプレを直接書ける機能は正常系でも式が評価されるので、低権限や招待経由で届くかまで確認し、届けば権限相当の影響として報告する。破壊的な関数呼び出しには踏み込まず、評価の成立確認までに留める。

### SSTI (2): 検出の 2 文脈とエンジン特定 — XSS に見える式を数式で炙り出す
`機能` Proxy・Repeater・Comparer ・ [Academy](https://portswigger.net/web-security/server-side-template-injection) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-27_security_digest.md#バグバウンティ実践)
- **手順**: 各入力に `${{<%[%'"}}%\` を 1 発入れて 500・例外・文字欠け・描画崩れを見る。反映される plaintext 文脈では `${7*7}`・`{{7*7}}`・`<%= 7*7 %>` を順に送り `49` が出るものを探す。式の中に入る code 文脈では `}}` や `%>` で式を閉じてから `<tag>` を足し、描画されるかを見る。登録名やプロフィールを再発行メール・通知・PDF に差し込む経路は、同じ値を全フィールドに入れて Comparer で追う。
- **当たり**: 数式が `49` 等に化ければ評価あり。`}}<tag>` が素の HTML として描画されれば式の中に入っている。無効式のエラー文（`<%=foobar%>`→ERB の NameError）でエンジンが割れる。
- **精査**: 1 つ通っても断定しない。`{{7*'7'}}` が `49`（Twig）か `7777777`（Jinja2）かで PHP 系か Python 系かを分ける。XSS との区別は「数式が計算されるか」で付ける。Community 版は外部受信確認が無いので判定はこの Repeater の往復で行う。

### SSTI (3): 悪用の読み筋 — ドキュメント・到達オブジェクト・サンドボックスの弱点
`機能` Repeater（判定）＋特定エンジンの公式ドキュメント ・ [Academy](https://portswigger.net/web-security/server-side-template-injection/exploiting) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-27_security_digest.md#バグバウンティ実践)
- **手順**: 特定したエンジンの公式ドキュメントの「Security」節と危険な組み込みを控える。`self`/環境オブジェクトや、コンテキストに見えるキーを列挙して何が参照できるか（返り値）だけを確認。アプリ固有の独自オブジェクト（設定・secrets・ファイル系ヘルパー）の有無とメソッドを調べる。出力が返らない型は sleep や外部通信で「評価されたか」だけを許可済み演習環境のダミー値で確かめる。
- **当たり**: ドキュメントで危険とされる組み込みに届く、`self`/環境経由でモジュールや任意クラスに到達できる、独自オブジェクトが機密やファイル系メソッドを露出している、のいずれかが見えれば高深刻度の芽。
- **精査**: RCE が塞がれていてもファイル読取り・パストラバーサル・SSRF・機密露出で影響を詰める。完全なコマンド実行チェーンは撃たず、「到達できること」の最小確認に留める。所見は「どの組み込み/オブジェクトが露出し、何の制限が無かったか」で書く。

### 安全でないデシリアライズ (1): ユーザーが触れる入力を復元している入口を疑う
`機能` Proxy（履歴）・Decoder ・ [Academy](https://portswigger.net/web-security/deserialization) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-28_security_digest.md#バグバウンティ実践)
- **手順**: Proxy の履歴から、長い base64 やバイト列を運ぶ値（cookie・hidden フィールド・キャッシュ・ジョブ・トークン風の値）を拾い、Decoder でエンコードを剥がす。言語の目印で復元入力を見分ける（PHP は `O:`/`a:`、Java は `rO0`（生バイト `ac ed`）、.NET は ViewState）。その値を少しだけ壊して Repeater で送り返し、型エラーやクラス不明のエラーに変わるかを見る。
- **当たり**: 壊した入力で「復元に失敗した」系のエラー（型不一致・クラス不明・`unserialize`/`readObject` のスタック）が出れば、サーバー側で復元している証拠。
- **精査**: 復元しているだけでは影響にならない。その値が認可・ファイル・コマンドのどれに使われるかを先に見立て、撃つのは次項以降。Collaborator の無い Community 版では、外部通信に頼らず Repeater の往復で成立を確かめる方針にする。

### 安全でないデシリアライズ (2): 属性の書き換えと型の混同（復元だから型を送り込める）
`機能` Repeater・Decoder・Comparer ・ [Academy](https://portswigger.net/web-security/deserialization/exploiting) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-28_security_digest.md#バグバウンティ実践)
- **手順**: エンコードを剥がして形式を確定（PHP `O:4:"User":...` / Java `ac ed`）。PHP なら認可に効く属性（`isAdmin`・`role`・`uid`）を 1 つだけ書き換え、文字列は長さ `s:N:` も必ず合わせて Repeater で送る。型の混同は、比較に使われていそうな値を文字列から整数 `i:0;` や真偽 `b:1;` に差し替えて送り、Comparer で応答差を見る。
- **当たり**: 属性を変えた版だけ権限や応答が変わる、または `==` 判定の箇所で型を変えた瞬間に認証・チェックが通る（例: 真偽 TRUE が非空文字列と等しく評価される）＝型の混同が成立。
- **精査**: PHP 8 以降は文字列→0 変換が無く挙動が違うので、効かなくてもバージョン差として切り分ける。整合性チェック（署名/MAC）があると書き換えは拒否される。バイナリの型・長さ調整が辛いときは Hackvertor 拡張でオフセットを自動調整。

### 安全でないデシリアライズ (3): マジックメソッドとガジェットチェーン（ysoserial / PHPGGC・PHAR）
`機能` Repeater（判定）＋ ysoserial / PHPGGC（外部）・Proxy ・ [Academy](https://portswigger.net/web-security/deserialization/exploiting) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-28_security_digest.md#バグバウンティ実践)
- **手順**: まず復元の成立だけを非侵襲で確認する。Java は ysoserial の `URLDNS`（ライブラリ非依存で DNS を引かせるだけ）、外向き通信が塞がれていそうなら `JRMPClient`（生 IP への TCP）で Repeater の応答時間差を測る。使っていそうなライブラリを推定し、対応チェーンが ysoserial / PHPGGC にあるかを見る。PHP は、ユーザー値がファイルパスとして `file_exists`/`is_file` 等に届く入口（画像・添付・URL 取り込み）を洗い、`phar://` が刺さるかを確認する。
- **当たり**: URLDNS 相当で自前ドメインに DNS/HTTP の着信があれば復元が起きている確証。ファイル操作に `phar://` パスを渡せて、拡張子検証だけなら polyglot（画像偽装 PHAR）が通る前提が立つ。
- **精査**: Collaborator が無い Community 版では、自前の DNS/HTTP ログや応答時間差で着信を代替確認する。実環境ではそのまま動く完全なチェーン・コマンド列は撃たず、到達性と復元の成立までに留める。所見は「どの入口が・どの関数で復元し・どのマジックメソッド（`__wakeup`/`__destruct`/`readObject`）が発火しうるか」で書く。撃ち込み検証は許可を得た演習環境のダミー値で。

### 情報の露出 (1): 漏れた情報で何ができるかで重大度を決める
`機能` Proxy（履歴）・Repeater・Comparer ・ [Academy](https://portswigger.net/web-security/information-disclosure) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-29_security_digest.md#バグバウンティ実践)
- **手順**: Proxy の履歴で見つけた漏れを「他人のデータ」「業務データ」「技術情報」に仕分ける。技術情報（フレームワークやサーバーの版、テーブル名、内部パス）は控えて、既知の脆弱性があるかを調べる。Repeater で存在する ID と存在しない ID、正しいユーザー名と誤ったユーザー名を送り、Comparer で文言・ステータス・長さの差を見る。
- **当たり**: 古い版で既知の脆弱性がある、応答の差でユーザー名やリソースの有無を列挙できる、鍵・cookie・カード情報・個人情報のように単体で機微な値が出ている。
- **精査**: パッチ済みの最新版が見えるだけなら情報提供レベルに留める。所見は「版が見える」で止めず、「この情報で次に何ができ、どの入口から届くか」まで確かめて書く。確認は許可を得た範囲で、取得した他人のデータは最小限にする。

### 情報の露出 (2): ファジングと Engagement tools でリンクの無い中身を掘る
`機能` Intruder（Community 版は低速）・Proxy の検索とフィルタ・Repeater・Logger++ 拡張 ・ [Academy](https://portswigger.net/web-security/information-disclosure/exploiting) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-29_security_digest.md#バグバウンティ実践)
- **手順**: 気になるパラメータに型違い（文字列・配列・空・長い値）を Intruder で数十件だけ流し、ステータス・長さ・時間の列と、`error`・`invalid`・`SELECT`・`SQL` の grep 一致列を見る。Academy が挙げる Engagement tools（`Search`・`Find comments`・`Discover content`）のうち Community 版で使えないものは、Proxy 履歴の検索・フィルタ、Logger++ 拡張、短い語彙リストの Intruder で代用する。Scanner は Professional 専用なので使わない前提で進める。
- **当たり**: 1 件だけ長さや時間が違う行、スタックトレースやクエリを含むエラー、サイトマップに無いパスが 200・302・403 を返す。リダイレクトの応答本文に中身が載っていることもある。
- **精査**: 302 や 403 は「守られている」と決めつけず、Repeater で応答本文と、認証なしの場合の差を確かめる。エラーに元のデータが載るなら、無効な値を変えて欲しい情報を出させられるかを最小限の回数で確認する。語彙リストの総当たりは対象と合意した範囲と速度で行う。

### 情報の露出 (3): よくある出どころ・前半（robots.txt・ディレクトリ一覧・コメント・エラー・デバッグ）
`機能` Repeater・Proxy（履歴の検索）・ブラウザの開発者ツール ・ [Academy](https://portswigger.net/web-security/information-disclosure/exploiting) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-29_security_digest.md#バグバウンティ実践)
- **手順**: Repeater で `/robots.txt` と `/sitemap.xml` を手で要求し、Disallow のパスを 1 つずつ開く。画像・アップロード・静的ファイルの親ディレクトリを末尾スラッシュ付きで要求して一覧が返るかを見る。Proxy 履歴の応答を `<!--` で検索してコメントを読む。型違い・存在しない ID・壊れた JSON を送ってエラーをわざと出す。
- **当たり**: Disallow のパスが認証なしで開く、ディレクトリ一覧に一時ファイルやダンプが並ぶ、コメントに内部パスや無効化した機能が残る、エラーにフレームワーク名・版・クエリ・ファイルパスが出る、デバッグ画面に環境変数・資格情報・セッション変数・鍵が出る（Laravel なら `APP_DEBUG` が有効な状態）。
- **精査**: ディレクトリ一覧は、それだけでは必ずしも脆弱性ではないので、中身が機微か・認証なしで取れるかで判定する。デバッグ出力は、載っている項目を資格情報・ホスト名・セッション値・鍵・パスに分類し、資格情報や鍵があれば単体で重大として報告する。出てきた資格情報は使わず、存在の証跡だけを残す。

### 情報の露出 (4): アカウントページの項目単位の確認漏れと、バックアップファイルからのソース露出
`機能` Proxy（履歴）・Repeater ・ [Academy](https://portswigger.net/web-security/information-disclosure/exploiting) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-30_security_digest.md#バグバウンティ実践)
- **手順**: 検証用の 2 アカウントを用意する。A でアカウント画面を開き、Proxy の履歴から項目（メール・API キーなど）を取りに行くリクエストを見つけ、Repeater でユーザーを指す値（`user`・`id` など）だけ B のものに替えて送る。次に、履歴に出た `.php` や `.jsp` などのファイル名に、末尾の `~` や `.bak`・`.old` を付けた名前を Repeater で数個だけ要求する（Community 版の Intruder は遅いので、候補は絞って手で送る）。
- **当たり**: ページ全体は拒否されるのに、項目の応答に B の値が返る。控えの名前の要求に、HTML ではなくコードの本文が `200` で返る。
- **精査**: B の値が本当に B のものかを B の画面で突き合わせる。ソースが返ったら、直書きの鍵・接続情報、認証とセッションの処理、内部のエンドポイント名の順に読む。資格情報は使わず、ファイル名と該当行があることだけを証跡にする。

### 情報の露出 (5): HTTP TRACE の応答で、プロキシが足した内部ヘッダーを見つける
`機能` Repeater・Comparer ・ [Academy](https://portswigger.net/web-security/information-disclosure/exploiting) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-30_security_digest.md#バグバウンティ実践)
- **手順**: Repeater で通常の `GET` のメソッドだけを `TRACE` に替えて送る。応答の本文に写ったリクエストと、自分が送ったリクエストを Comparer に入れて差分を見る。CDN や WAF 経由のホスト名と、直接届くホスト名や別の vhost でも同じことをする（Scanner は Professional 専用なので、検出は手で行う）。
- **当たり**: `200` で本文に送ったリクエストが写り、`X-Forwarded-*`・`X-Original-Host`・認証やユーザーを表す独自ヘッダーなど、自分が送っていない行が差分に出る。
- **精査**: `405` や `501` は無効なので所見にしない。送った内容が返るだけなら Information 相当に留める。足されたヘッダー名を外から自分で付けて送り、アプリの挙動が変わるなら、アクセス制御の所見として重大度を上げる（許可された範囲で）。対処は本番での `TRACE` の無効化（Apache なら各 vhost に `TraceEnable off`）。

### 情報の露出 (6): 本番に残った /.git と、差分に書かれた秘密
`機能` Repeater・Proxy（履歴） ・ [Academy](https://portswigger.net/web-security/information-disclosure/exploiting) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-30_security_digest.md#バグバウンティ実践)
- **手順**: Repeater で `/.git/config` と `/.git/HEAD` を要求する。`/.git/` が `403` や `404` でも、配下のファイルは別に確かめる。ルートだけでなく、Proxy の履歴に出たアプリ・テーマ・プラグインのディレクトリ直下でも同じ 2 ファイルを要求する。全体の取得は対象と合意してから行い、手元の Git で履歴と差分を読む。
- **当たり**: `HEAD` がブランチを指す 1 行、`config` が設定の節の並びで返る。履歴の差分に、直書きの鍵・パスワード・接続情報がある。`config` のリモート URL に資格情報が埋まっている。
- **精査**: トップページやエラーページが `200` で返っているだけの誤検知を、応答の中身で除く。後のコミットで消された値も履歴に残るので、設定ファイルと認証まわりのコミットを優先して読む。秘密は使わず、パス・コミットの識別子・該当行の存在だけを記録し、鍵の失効と再発行を勧める。

### API のテスト (1): 公開された OpenAPI/Swagger からエンドポイントを洗い出す
`機能` Proxy（履歴）・Repeater・OpenAPI Parser BApp ・ [Academy](https://portswigger.net/web-security/api-testing) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-31_security_digest.md#バグバウンティ実践)
- **手順**: Repeater で `/openapi.json`・`/swagger/index.html`・`/swagger/v1/swagger.json`・`/api-docs` を要求し、スキーマや Swagger UI が返るか見る。見つけた資源の入口はパスを 1 段ずつ削って（`/api/v1/...`→`/api/v1`→`/api`）親も要求する。Proxy の JS ファイルから `/api/` を含む URL を拾う。取れた OpenAPI は OpenAPI Parser BApp で取り込み、各入口の最小リクエストを手で組む（Community 版では Scanner の自動監査は使えないので手で確認）。
- **当たり**: `200` で JSON/YAML のスキーマや Swagger UI が返る。親パスで一覧やドキュメントが出る。スキーマ記載の入口が、認証なしで `401`/`403` 以外を返す。
- **精査**: トップページやエラーが `200` で返るだけの誤検知を応答の中身で除く。露出した入口に機微データ（個人情報・資格情報）が返るかまで確かめ、内部用のつもりの API かどうかを報告に書く。値は取得せず存在だけを証跡にする。

### API のテスト (2): メソッドとコンテンツタイプを替えて隠れた動作を暴く
`機能` Repeater・Intruder（HTTP verbs）・Content type converter BApp ・ [Academy](https://portswigger.net/web-security/api-testing) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-31_security_digest.md#バグバウンティ実践)
- **手順**: `GET` が `403`/`404` の入口に、Repeater で `POST`・`PUT`・`PATCH`・`DELETE`・`OPTIONS` を順に送る（Intruder の組み込み HTTP verbs でも可。Community 版は送信が遅いので手で数個）。JSON の入口に `Content-Type: application/xml` と XML 本文（Content type converter BApp で変換）を送り、処理差を見る。`.../update` の末尾語を Intruder の位置にし `delete`/`add`/`create` を当てる。
- **当たり**: `OPTIONS` の `Allow` に想定外のメソッド、または `GET` は拒否なのに `DELETE`/`POST` が `200` で通る。コンテンツタイプを替えるとエラーで情報が漏れる、または挙動が変わる。兄弟の動詞で別入口が応答する。
- **精査**: 試験と破壊操作は、本番データではなく自分で作ったテスト資源に対してだけ行う。`DELETE`/`POST` が通ったら、応答コードと副作用の有無を証跡にし、実際の他人のデータは消さない。

### API のテスト (3): 隠しパラメータとマスアサインメントで権限を上げられないか確かめる
`機能` Repeater・Intruder・Param miner BApp ・ [Academy](https://portswigger.net/web-security/api-testing) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2026/12/2026-12-31_security_digest.md#バグバウンティ実践)
- **手順**: 更新系の入口（`PATCH`/`PUT`/`POST`）と対になる `GET` の応答を並べ、更新本文には無いが応答にある項目（`isAdmin`・`role`・`id`・`verified`）を控える。Repeater で本文にその項目を足し、まず無効値（`"isAdmin": "foo"`）→ 応答が変わるか → 検証用アカウントで `"isAdmin": true`/`"role": "admin"` の順に送る。Param miner BApp や Intruder で `role`・`is_admin`・`user_id` などの名前も掘る。
- **当たり**: 無効値で応答やエラーが変わる（値が処理に効いている）。`true`/`admin` を送った後、自分の検証用アカウントで管理機能にアクセスできる。掘った名前で応答が変わる。
- **精査**: 権限昇格の確認は必ず自分の検証用アカウントで行い、本番の他人のアカウントは対象にしない。束ねられた項目名と、昇格できた事実だけを証跡にし、報告では受け付け項目の allowlist 化とクライアント指定の `role` を受け取らないことを勧める。

### サーバーサイドパラメータ汚染 (1): クエリ文字列に # と & を注入して内部 API の条件を書き換える
`機能` Repeater・Intruder（区切り文字のファジング） ・ [Academy](https://portswigger.net/web-security/api-testing/server-side-parameter-pollution) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2027/01/2027-01-01_security_digest.md#バグバウンティ実践)
- **手順**: 検索や絞り込みの入力値に `%23`(#)・`%26`(&)・`%3d`(=) を 1 つずつ混ぜて Repeater で送り、応答差を見る。末尾に `%23目印` を付けて切り詰め（内部の絞り込み条件が落ちるか）、`key=A%26key=B` で同名二重送信してどちらが勝つか（PHP=最後 / ASP.NET=連結 / Node=最初）を確かめる。Community 版は Scanner が無いので手で数パターン。
- **当たり**: 非公開のはずのデータが返る、別ユーザーとして扱われる、件数やエラー文言が変わる。`%23` で目印が無視され元の値だけで処理されれば切り詰め成立。
- **精査**: ネットワーク揺らぎでなく区切り文字に連動した変化か、同じ入力を複数回送って確認する。検証は自分の検証用アカウントと公開済み資源に限り、値の取得は存在確認までに留める。

### サーバーサイドパラメータ汚染 (2): REST のパスに ../ を注入して内部 API の別パスへ回り込む
`機能` Repeater・Intruder（../ の段数） ・ [Academy](https://portswigger.net/web-security/api-testing/server-side-parameter-pollution) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2027/01/2027-01-01_security_digest.md#バグバウンティ実践)
- **手順**: 自分の ID や名前しか指定できない入口の値に、まず `/`・`%2f`・`.`・`#`・`?` を 1 つずつ付けてエラーや内部 URL 漏れを誘い、連結先の形をつかむ。次に `<値>%2f..%2f<別資源>` の形で `..` の段数を増やし、`/admin` や一覧へ回り込めるか Repeater で確かめる。
- **当たり**: 自分の ID のはずが他人・管理用・一覧の応答が返る、内部ホストのルート(`/`)が応答する、エラーに内部の完全な URL（ホスト名・フルパス・メソッド）が出る。
- **精査**: 正規化が表・内部クライアント・内部 API のどこで起きるかを切り分け、到達した内部パスの範囲を存在確認までで証跡化する。破壊操作はせず、内部データの中身取得は最小限に。

### サーバーサイドパラメータ汚染 (3): 内部リクエストの JSON にキーを注入できないか確かめる
`機能` Repeater・Content type converter BApp・Param miner BApp ・ [Academy](https://portswigger.net/web-security/api-testing/server-side-parameter-pollution) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2027/01/2027-01-01_security_digest.md#バグバウンティ実践)
- **手順**: プロフィール更新など裏で JSON 化していそうな入口の値に、まずクォート `"` や `}` を 1 つ入れて 500 やパースエラー・応答差を誘う。崩れたら、検証用アカウントで `","<応答に出る項目>":"<値>` の形（例 `isAdmin`・`role`）を足し、無効値→効く値の順に送って束ねられるか見る。応答側の JSON に保存値が素で混ざらないかも確認。
- **当たり**: クォートを入れると JSON が崩れてエラー/応答が変わる。足したキー（`isAdmin`・`role` 等）が処理に効き、権限や挙動が変わる。
- **精査**: 入った項目名と、権限・処理が変わった事実だけを証跡にし、本番の他人のアカウントは対象にしない。対策は入力の allowlist 化とエンコード、裏リクエストは値をバインド/パラメータで組むことを勧める。

### GraphQL (1): エンドポイントを見つけ、引数経由の IDOR を疑う
`機能` Repeater（universal query）・Intruder（候補パス・メソッド） ・ [Academy](https://portswigger.net/web-security/graphql) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2027/01/2027-01-03_security_digest.md#バグバウンティ実践)
- **手順**: `/graphql`・`/api`・`/api/graphql`・`/graphql/api`・`/graphql/graphql`（反応無ければ `/v1` 追加）へ `query{__typename}` を POST し、GraphQL の入口を確定。見つけた入口に GET や `x-www-form-urlencoded` でも同じ query を送り受けるメソッドを記録。次に一覧に出ない ID・欠番を単体取得クエリの引数に入れる。Community 版は Scanner が無いので手で数パターン。
- **当たり**: `__typename` が返ればそこは GraphQL。UI で見えないはずのオブジェクト（未公開・下書き・他人の資源）が単体取得で返れば引数 IDOR。
- **精査**: ID を総当たりせず存在確認できる最小値だけで証跡化。検証は自分の検証用アカウントと許可範囲の資源に限る。

### GraphQL (2): イントロスペクションでスキーマ全体を引き出し、隠れた mutation を洗う
`機能` Repeater・Burp の GraphQL クエリ生成・InQL 系 BApp ・ [Academy](https://portswigger.net/web-security/graphql) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2027/01/2027-01-03_security_digest.md#バグバウンティ実践)
- **手順**: まず `{__schema{queryType{name}}}` を送り有効か判定。有効なら `IntrospectionQuery` でフル取得（通らなければ `onOperation`/`onFragment`/`onField` の directive 行を消す）。出力を nathanrandal の visualizer に貼って mutation 一覧を洗い、`Register`・`CreateAdminUser` 等の UI に無い操作を探す。切られていても綴り違いの `Did you mean?` 応答から型名を拾う。
- **当たり**: query/mutation 一覧や型の description（内部チケット番号・将来フィールド名）が返る。本来 UI に無い mutation が一覧に出る。
- **精査**: 一覧取得と存在確認に留め、未公開 mutation を実行して状態を変えない。影響は「呼べる経路がある」提示まで。

### GraphQL (3): イントロスペクション封じ・レート制限・CSRF をまとめて崩せないか見る
`機能` Repeater・Intruder（alias 展開） ・ [Academy](https://portswigger.net/web-security/graphql) ・ [日報](https://github.com/yuui25/keda-security-daily-digest/blob/main/digests/2027/01/2027-01-03_security_digest.md#バグバウンティ実践)
- **手順**: introspection が弾かれる入口で `__schema` の直後に空白/改行/カンマを 1 つ挟んで再送（POST 不可なら GET でも）。コード検証系の入口では alias を 2〜3 個だけ並べた 1 リクエストを送りカウンタの増え方を見る。query の Content-Type を `text/plain`・`x-www-form-urlencoded` に替えて受理されるか確認。
- **当たり**: 字を挟むと introspection が通る（フィルタが文字列一致止まり）。alias で複数判定が 1 応答・制限カウンタが 1 しか増えない。JSON 以外の Content-Type が受理されトークンも無い（CSRF 下地）。
- **精査**: 総当たりや大量送信で本番に負荷をかけず、成立の確認に留める。報告には JSON POST のみ受理+Content-Type 検証+CSRF トークン、深さ/operation/alias 上限を改善案に添える。
