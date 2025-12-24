# LabCode ドキュメント

## 概要

LabCodeは、自動実験プロトコル言語プラットフォームです。このドキュメントでは、セットアップ、機能仕様、および運用ガイドを提供します。

## ドキュメント一覧

### 導入ガイド

| ドキュメント | 説明 |
|-------------|------|
| [00_quickstart.md](./00_quickstart.md) | **クイックスタートガイド** - 最初にお読みください |

### 仕様書

| ドキュメント | 説明 |
|-------------|------|
| [01_architecture.md](./01_architecture.md) | システムアーキテクチャ概要 |
| [02_admin_panel.md](./02_admin_panel.md) | Admin Panel 機能仕様 |
| [03_api_reference.md](./03_api_reference.md) | API リファレンス |

### セットアップガイド

| ドキュメント | 説明 |
|-------------|------|
| [04_migration_guide.md](./04_migration_guide.md) | アップグレード手順 |
| [05_s3_storage_setup.md](./05_s3_storage_setup.md) | S3ストレージ設定手順 |
| [06_db_auto_initialization.md](./06_db_auto_initialization.md) | DB自動初期化機能 |
| [07_remote_access.md](./07_remote_access.md) | リモートアクセス設定 |

## クイックスタート

### 1. 環境構築

```bash
# リポジトリをクローン
git clone --recurse-submodules <repository-url>

# サブモジュールを更新
git submodule update --init --recursive

# Docker Compose で起動
docker compose up -d
```

### 2. アクセス

- **Web UI**: http://localhost:5173
- **Admin Panel**: http://localhost:5173/admin
- **API**: http://localhost:8000

### 3. 機能確認

1. Run Listページにログイン
2. ヘッダーの「Admin」バッジをクリック
3. Admin Dashboardが表示されることを確認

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

## アーキテクチャ概要

```mermaid
graph TB
    subgraph Docker["labcode-test-environment"]
        subgraph Frontend["Web UI"]
            WebApp["labcode-web-app<br/>React + Vite<br/>Port: 5173"]
        end

        subgraph Backend["Backend API"]
            LogServer["labcode-log-server<br/>FastAPI + SQLAlchemy<br/>Port: 8000"]
        end

        subgraph Simulator["Simulator"]
            Sim["labcode-sim<br/>Port: 8888"]
        end

        subgraph Storage["Storage"]
            DB[(SQLite<br/>Database)]
            S3[(AWS S3<br/>Optional)]
        end
    end

    WebApp <--> LogServer
    LogServer <--> Sim
    LogServer --> DB
    LogServer --> S3
    Sim --> S3
```

## 推奨読み順

1. **初めての方**: [クイックスタート](./00_quickstart.md) → [システムアーキテクチャ](./01_architecture.md) → [Admin Panel仕様](./02_admin_panel.md)
2. **API利用者**: [APIリファレンス](./03_api_reference.md)
3. **S3ストレージ導入**: [S3ストレージ設定](./05_s3_storage_setup.md)
4. **既存環境からのアップグレード**: [アップグレードガイド](./04_migration_guide.md)
5. **DB自動初期化を理解したい方**: [DB自動初期化ガイド](./06_db_auto_initialization.md)
6. **他のPCからアクセスしたい方**: [リモートアクセス設定](./07_remote_access.md)

## アップグレードシナリオ

お使いの環境に応じて、適切なパスを選択してください:

| シナリオ | 説明 | マイグレーション |
|---------|------|-----------------|
| A | S3導入前 → 最新版 | 必要 |
| B | S3導入後 → 最新版（Admin Panel追加） | 不要 |

詳細は[アップグレードガイド](./04_migration_guide.md)を参照してください。
