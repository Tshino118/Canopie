# ドキュメント要約システム v2.0

## 概要

このアプリケーションは、アップロードされたドキュメント（PDF、Word、テキストファイル）を複数のLLMプロバイダー（Gemini、OpenAI、Ollama）を使用して自動的に要約し、更新があれば差分を追跡するシステムです。

## 主な機能

- **ドキュメントアップロード**: PDF、Word（.docx、.doc）、テキストファイルに対応
- **マルチLLMサポート**: Gemini、OpenAI、Ollamaから選択可能
- **自動要約生成**: 選択したLLMモデルによる高精度な要約生成
- **差分追跡**: ドキュメントの更新を検出し、変更履歴を管理
- **バッチ処理**: 複数ファイルの一括処理
- **個別選択処理**: チェックボックスによる任意ファイルの選択処理
- **履歴管理**: 処理済みドキュメントと要約の履歴表示

## システムアーキテクチャ

```
┌─────────────────┐
│                 │
│     Nginx       │ ◀── Port 8080
│  (Reverse Proxy)│
│                 │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌──────────┐  ┌──────────┐
│          │  │          │
│ Frontend │  │   BFF    │
│(Streamlit)│  │(FastAPI) │
│          │  │          │
└──────────┘  └────┬─────┘
                   │
              ┌────┴────┐
              │         │
              ▼         ▼
        ┌──────────┐ ┌──────────┐
        │          │ │          │
        │  Ollama  │ │ External │
        │  (Local) │ │   APIs   │
        │          │ │ (Gemini/ │
        └──────────┘ │  OpenAI) │
                     └──────────┘
```

## 技術スタック

### リバースプロキシ
- Nginx 1.21 - リバースプロキシ、負荷分散

### BFF (Backend for Frontend)
- Python 3.11
- FastAPI - 高性能WebAPI フレームワーク
- Uvicorn - ASGIサーバー
- マルチLLMサポート:
  - Google Gemini API
  - OpenAI API
  - Ollama (ローカルLLM)

### バックエンド処理
- PyPDF2 - PDF処理
- python-docx - Word文書処理
- LangChain - LLM連携フレームワーク

### フロントエンド
- Python 3.11
- Streamlit - WebUI フレームワーク
- Requests - HTTP通信
- Pandas - データ処理

### コンテナ化
- Docker & Docker Compose
- Ollama - ローカルLLMコンテナ

## セットアップ

### 前提条件
- Docker及びDocker Composeがインストールされていること
- 必要に応じてLLM APIキー

### 環境変数
`.env`ファイルをプロジェクトルートに作成：

```bash
# ポート設定
GUI_PORTNUM=8080

# LLMプロバイダー選択 (gemini/openai/ollama)
LLM_PROVIDER=ollama

# Gemini設定
GEMINI_API_KEY=your-gemini-api-key-here

# OpenAI設定
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-3.5-turbo

# Ollama設定（ローカルLLM）
OLLAMA_MODEL=llama2

# セッション設定
SESSION_SECRET_KEY=your-secret-key-here
```

## 使用方法

### 1. Dockerを使用した起動

```bash
# ビルドと起動
make build
make up

# または一括実行
make run
```

### 2. Ollamaモデルの準備（初回のみ）

```bash
# Ollamaコンテナにアクセス
docker exec -it doc_summarizer_ollama bash

# モデルをダウンロード（例：llama2）
ollama pull llama2
```

### 3. アプリケーションへのアクセス

- 統合アクセス（Nginx経由）: http://localhost:8080
- APIドキュメント: http://localhost:8080/api/docs

### 4. 基本的な使用フロー

1. **ドキュメントアップロード**
   - 「アップロード」タブからファイルを選択
   - 対応形式：PDF、Word、テキスト
   - 最大ファイルサイズ：10MB

2. **処理モードの選択**
   - バッチ処理：すべてのファイルを一括処理
   - 個別選択：チェックボックスで選択したファイルのみ処理

3. **要約の生成**
   - 「処理」タブで処理を実行
   - 選択されたLLMプロバイダーで要約生成
   - 処理状況がプログレスバーで表示

4. **結果の確認**
   - 「結果」タブで生成された要約を確認
   - 差分がある場合は変更点も表示

5. **履歴管理**
   - 「履歴」タブで過去の処理結果を確認
   - 不要なファイルの削除

## API エンドポイント

| メソッド | エンドポイント | 説明 |
|---------|---------------|------|
| GET | `/health` | ヘルスチェック |
| POST | `/api/v1/upload` | ドキュメントアップロード |
| POST | `/api/v1/process/{file_name}` | 単一ドキュメント処理 |
| POST | `/api/v1/batch-process` | バッチ処理 |
| GET | `/api/v1/documents` | ドキュメント一覧取得 |
| GET | `/api/v1/summaries` | 要約一覧取得 |
| DELETE | `/api/v1/document/{file_name}` | ドキュメント削除 |
| GET | `/api/v1/llm-status` | LLMプロバイダーステータス |

## ディレクトリ構成

```
.
├── nginx/
│   └── nginx.conf     # Nginx設定
├── bff/
│   ├── config.py      # BFF設定
│   ├── main.py        # BFFエントリポイント
│   └── services/      # LLMサービス
├── backend/
│   ├── models/        # データモデル
│   └── services/      # ドキュメント処理
├── frontend/
│   ├── app.py         # Streamlitアプリ
│   └── api_client.py  # API通信
├── uploads/           # アップロードファイル保存
├── summaries/         # 要約データ保存
├── docker-compose.yml # Docker設定
├── Makefile          # ビルド・実行コマンド
└── README.md         # このファイル
```

## 開発

### サービス個別の操作

```bash
# Nginxログ確認
docker-compose logs -f nginx

# BFFログ確認
docker-compose logs -f bff

# Ollamaログ確認
docker-compose logs -f ollama

# フロントエンドログ確認
docker-compose logs -f frontend
```

### LLMプロバイダーの切り替え

`.env`ファイルの`LLM_PROVIDER`を変更：
- `gemini` - Google Gemini APIを使用
- `openai` - OpenAI APIを使用
- `ollama` - ローカルOllamaを使用

変更後、コンテナを再起動：
```bash
make restart
```

### テスト実行

```bash
# APIテスト
python test_api.py

# ヘルスチェック
curl http://localhost:8080/health
```

## トラブルシューティング

### Nginxに接続できない場合
- ポート8080が他のプロセスで使用されていないか確認
- `docker-compose ps`でコンテナの状態を確認

### LLM要約が生成されない場合
- 選択したプロバイダーのAPIキーが正しく設定されているか確認
- Ollamaの場合、モデルがダウンロードされているか確認
- BFFのログを確認: `docker-compose logs bff`

### Ollamaが起動しない場合
```bash
# Ollamaコンテナを再起動
docker-compose restart ollama

# モデルを手動でダウンロード
docker exec -it doc_summarizer_ollama ollama pull llama2
```

### ファイルアップロードエラー
- ファイルサイズが10MB以下であることを確認
- 対応ファイル形式であることを確認
- アップロードディレクトリの権限を確認

## パフォーマンス最適化

- Nginx: 静的ファイルのキャッシュ、Gzip圧縮有効
- BFF: 非同期処理、コネクションプーリング
- Ollama: ローカル実行による低レイテンシー

## セキュリティ

- APIキーは環境変数で管理
- .gitignoreで機密情報を除外
- Nginxでリバースプロキシによる内部サービスの保護

## ライセンス

MIT License

## サポート

問題が発生した場合は、GitHubのIssueページで報告してください。