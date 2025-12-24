# アップグレードガイド

## 概要

このドキュメントは、LabCodeの新バージョンへのアップグレード手順を説明します。

## 新機能サマリー

### S3ストレージ連携

- **Storage v2 API**: S3/ローカル統合ストレージ
- **storage_mode**: Run毎にS3/ローカルを自動判定
- **ファイルブラウザ**: S3上のファイルを直接閲覧・ダウンロード

### Admin Panel

- **ユーザー管理**: ユーザーの作成・削除
- **プロジェクト管理**: プロジェクトの作成・編集・削除
- **実験実行**: 4ステップウィザードで実験を実行
- **ダッシュボード**: 統計情報とクイックアクション

### その他の改善

- **Forbidden ページ**: 詳細説明とナビゲーション追加
- **ナビゲーション**: Admin ↔ Run List 相互リンク
- **Feature Flag**: 機能の有効/無効を環境変数で制御

## アップグレードシナリオ

お使いの環境に応じて、適切なアップグレードパスを選択してください。

| シナリオ | 説明 | マイグレーション | 初回ユーザー作成 |
|---------|------|-----------------|-----------------|
| A | S3導入前 → 最新版 | 必要（Step 4を実行） | 不要 |
| B | S3導入後 → 最新版（Admin Panel追加） | 不要 | 不要 |
| C | 新規インストール | 不要（自動） | 必要（Step 5を実行） |

## 共通手順

### 前提条件

- Docker と Docker Compose がインストールされていること
- 既存のLabCode環境が動作していること

### Step 1: リポジトリの更新

```bash
# labcode-test-environment ディレクトリへ移動
cd /path/to/labcode-test-environment

# 最新バージョンを取得
git pull

# サブモジュールを更新
git submodule update --init --recursive
```

### Step 2: 環境変数の設定

`.env` ファイルに以下の変数を設定してください:

```bash
# Admin Panelの有効化
VITE_FEATURE_ADMIN_PANEL=true

# S3設定（S3を使用する場合）
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=ap-northeast-1
S3_BUCKET_NAME=your-bucket-name
```

### Step 3: Docker イメージの再ビルド

```bash
# すべてのコンテナを停止
docker compose down

# イメージを再ビルド
docker compose build

# コンテナを起動
docker compose up -d
```

### Step 4: データベースマイグレーション（シナリオAのみ）

**シナリオA（S3導入前 → 最新版）の場合のみ**、以下のマイグレーションを実行してください。

**シナリオB（S3導入後 → 最新版）の場合はスキップしてください。** Admin Panelの追加によるデータベース変更はありません。

**冪等性について**: すべてのマイグレーションスクリプトは冪等性があり、何度実行しても安全です。

| スクリプト | 説明 |
|-----------|------|
| テーブル作成（create_all） | 既存テーブルはスキップ |
| add_process_type_column.py | 既存カラムはスキップ |
| migrate_ports.py | 既存ポート/接続はスキップ |

#### 4.1 テーブル作成（新規テーブル）

新しいテーブル（ports, process_operations, port_connections）が自動作成されます。
アプリケーション起動時に `Base.metadata.create_all()` により作成されます。

#### 4.2 process_typeカラムの追加

Processテーブルに `process_type` カラムを追加し、既存データを移行します:

```bash
docker exec labcode_log_server python /app/scripts/add_process_type_column.py
```

このスクリプトは:
1. `process_type` カラムを追加
2. 既存Processレコードの `process_type` を protocol.yaml から取得して設定
3. 結果を検証

#### 4.3 ポートデータの移行

既存RunのポートデータをDBに移行します:

```bash
# まずドライランで確認
docker exec labcode_log_server python /app/scripts/migrate_ports.py --dry-run

# 実行
docker exec labcode_log_server python /app/scripts/migrate_ports.py
```

**注**: 既に存在するポートはスキップされるため、何度実行しても安全です。

#### 4.4 storage_addressの移行（オプション）

Google Drive URLをS3パスに移行する場合:

```bash
# まずドライランで確認
docker exec labcode_log_server python /app/scripts/migrate_storage_address.py --dry-run

# 実行
docker exec labcode_log_server python /app/scripts/migrate_storage_address.py
```

### Step 5: 初回ユーザー作成（新規インストール時のみ）

**新規インストールの場合**、データベースにユーザーが存在しないため、最初のユーザーを作成する必要があります。

既存環境をアップグレードする場合は、ユーザーデータは保持されているためスキップしてください。

**方法1: API経由（推奨）**

```bash
curl -X POST "http://localhost:8000/api/users/" -d "email=your-email@example.com"
```

**方法2: Admin Panel経由**

1. `http://localhost:5173/admin/users` にアクセス（ログインなしでアクセス可能）
2. 「Create User」ボタンをクリック
3. メールアドレスを入力して作成

### Step 6: 動作確認

1. ブラウザで `http://localhost:5173` にアクセス
2. ログイン後、Run Listページが表示されることを確認
3. ヘッダーの「Admin」バッジをクリックしてAdmin Panelにアクセス
4. S3連携が有効な場合、Run詳細でファイルブラウザが表示されることを確認

## シナリオ別チェックリスト

### シナリオA: S3導入前 → 最新版

- [ ] Step 1: リポジトリの更新
- [ ] Step 2: 環境変数の設定（S3設定 + Admin Panel設定）
- [ ] Step 3: Dockerイメージの再ビルド
- [ ] Step 4.1: 新規テーブル作成（自動）
- [ ] Step 4.2: process_typeカラム追加スクリプト実行
- [ ] Step 4.3: ポートデータ移行スクリプト実行
- [ ] Step 4.4: storage_address移行（オプション）
- [ ] Step 6: 動作確認

### シナリオB: S3導入後 → 最新版（Admin Panel追加）

- [ ] Step 1: リポジトリの更新
- [ ] Step 2: 環境変数の設定（`VITE_FEATURE_ADMIN_PANEL=true`のみ）
- [ ] Step 3: Dockerイメージの再ビルド
- [ ] Step 6: 動作確認

### シナリオC: 新規インストール

- [ ] Step 1: リポジトリの取得
- [ ] Step 2: 環境変数の設定（S3設定 + Admin Panel設定）
- [ ] Step 3: Dockerイメージのビルド・起動
- [ ] Step 5: 初回ユーザー作成
- [ ] Step 6: 動作確認

**注意**: シナリオBではデータベースマイグレーションは不要です。Admin Panelは既存のテーブルに対するAPI操作（SELECT/JOIN）のみを追加しています。

## トラブルシューティング

### 新規インストール後に「Internal Error」が表示される

**原因**: データベースにユーザーが存在しない

新規インストールではテーブルは自動作成されますが、初期ユーザーは作成されません。
ログインに使用するメールアドレスに対応するユーザーが存在しないため、エラーが発生します。

**解決策**:
1. Step 5の手順に従って初回ユーザーを作成してください:
   ```bash
   curl -X POST "http://localhost:8000/api/users/" -d "email=your-email@example.com"
   ```

### マイグレーションスクリプトが失敗する

**原因**: データベースに接続できない

**解決策**:
1. PostgreSQLコンテナが起動していることを確認:
   ```bash
   docker compose ps
   ```
2. log_serverコンテナ内から実行:
   ```bash
   docker exec -it labcode_log_server bash
   python scripts/add_process_type_column.py
   ```

### Admin ボタンが表示されない

**原因**: Feature Flag が無効になっている

**解決策**:
1. `.env` ファイルに `VITE_FEATURE_ADMIN_PANEL=true` を追加
2. コンテナを再ビルド:
   ```bash
   docker compose build webapp
   docker compose up -d webapp
   ```

### S3からファイルが取得できない

**原因**: AWS認証情報が設定されていない

**解決策**:
1. `.env` ファイルにAWS認証情報を設定
2. S3バケットのCORS設定を確認
3. コンテナを再起動:
   ```bash
   docker compose restart
   ```

### process_typeがNULLのまま

**原因**: protocol.yamlにアクセスできない

これは以下の場合に発生します:
- storage_addressがリモートURL
- protocol.yamlが存在しない
- Process名がYAML内のoperations.idと一致しない

新しく作成されるRunでは自動的に設定されるため、既存データについては対応不要です。

## ロールバック手順

問題が発生した場合、以前のバージョンに戻すには：

```bash
# 以前のバージョンに戻す
git checkout <以前のタグまたはブランチ>
git submodule update --init --recursive

# コンテナを再ビルド
docker compose build
docker compose up -d
```

**注意**: データベースマイグレーションを実行した場合、追加されたカラムやテーブルはそのまま残りますが、アプリケーションの動作には影響しません。

## 互換性

| 項目 | 互換性 |
|-----|-------|
| API | 完全互換（新エンドポイント追加のみ） |
| データベース | 下位互換（新カラム/テーブル追加） |
| 既存機能 | Feature Flagで制御可能 |

## 次のステップ

アップグレード完了後：

1. Admin Panelでユーザーとプロジェクトを管理
2. 実験実行ウィザードでプロトコルをアップロードして実行
3. Run Listで結果を確認
4. S3を使用している場合、ファイルブラウザでデータを確認

詳細な使用方法は [Admin Panel仕様](./02_admin_panel.md) を参照してください。

---

## 関連ドキュメント

- [データベース自動初期化ガイド](./06_db_auto_initialization.md) - 起動時の自動DB初期化機能
