# プライバシーポリシー / Privacy Policy

最終更新日 / Last updated: 2026-12-04

## 日本語

本アプリケーション（以下「本ツール」）は、個人が自分自身のために、セキュリティ
関連ニュースの解説動画を自動生成し、**自分の YouTube チャンネルへ「非公開」で
アップロードする**ことだけを目的とした、個人利用のツールです。

- **収集する情報**: 本ツールは、利用者（開発者本人）が明示的に発行した Google
  OAuth のアクセストークン／リフレッシュトークンのみを、GitHub Actions の
  暗号化シークレットとして保管し、YouTube へのアップロードに使用します。
- **利用目的**: 取得した権限は、`https://www.googleapis.com/auth/youtube`
  （自分のチャンネルへの動画アップロードと再生リスト整理）に限定して使用します。
- **第三者提供**: 本ツールは、いかなる情報も第三者に販売・共有・提供しません。
- **対象ユーザー**: 本ツールは開発者本人のみが利用します。外部の一般ユーザーの
  データを収集・処理することはありません。
- **データの削除**: トークンは GitHub のシークレット設定からいつでも削除でき、
  Google アカウントの「サードパーティ アクセス」からアクセス権を取り消せます。

お問い合わせは、本リポジトリの Issue までお願いします。

## English

This application ("the Tool") is a personal-use tool whose only purpose is to let
an individual automatically generate security-news explainer videos and upload
them **as "private"** to that individual's own YouTube channel.

- **Information collected**: The Tool stores only the Google OAuth access/refresh
  token that the user (the developer themselves) explicitly issued, kept as an
  encrypted GitHub Actions secret, and uses it solely to upload to YouTube.
- **Purpose**: The granted scope `https://www.googleapis.com/auth/youtube` is used
  only to upload videos to, and organize playlists on, the user's own channel.
- **Third parties**: The Tool does not sell, share, or disclose any information to
  any third party.
- **Audience**: The Tool is used only by its developer. It does not collect or
  process data from any external end users.
- **Deletion**: The token can be removed at any time from the GitHub secret
  settings, and access can be revoked from the Google Account "Third-party access"
  page.

For inquiries, please open an Issue in this repository.
