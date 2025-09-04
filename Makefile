# .envファイルが存在する場合は読み込む
ifneq (,$(wildcard ./.env))
    include .env
    export
endif

.PHONY: help build up down restart logs clean test run stop status shell-bff shell-frontend shell-ollama shell-nginx

# デフォルトターゲット
help:
	@echo "使用可能なコマンド:"
	@echo "  make build        - Dockerイメージをビルド"
	@echo "  make up           - コンテナを起動"
	@echo "  make down         - コンテナを停止・削除"
	@echo "  make restart      - コンテナを再起動"
	@echo "  make logs         - コンテナのログを表示"
	@echo "  make clean        - コンテナ、イメージ、ボリュームを削除"
	@echo "  make test         - テストを実行"
	@echo "  make run          - ビルドして起動（初回セットアップ）"
	@echo "  make stop         - コンテナを停止"
	@echo "  make status       - コンテナの状態を確認"
	@echo "  make shell-bff    - BFFコンテナにシェルアクセス"
	@echo "  make shell-frontend - フロントエンドコンテナにシェルアクセス"
	@echo "  make shell-ollama - Ollamaコンテナにシェルアクセス"
	@echo "  make shell-nginx  - Nginxコンテナにシェルアクセス"
	@echo "  make ollama-pull  - Ollamaモデルをダウンロード"
	@echo "  make env-create   - .envファイルを作成"

# ビルド
build:
	@echo "Dockerイメージをビルドしています..."
	docker-compose build --no-cache

# 起動
up:
	@if [ ! -f .env ]; then \
		echo "⚠️  .envファイルが見つかりません。作成してください:"; \
		echo "    make env-create"; \
		exit 1; \
	fi
	@echo "コンテナを起動しています..."
	docker-compose up -d --build --remove-orphans
	@echo ""
	@echo "アプリケーションが起動しました:"
	@echo "  統合アクセス: http://localhost:$${GUI_PORTNUM:-8080}"
	@echo "  ヘルスチェック: http://localhost:$${GUI_PORTNUM:-8080}/health"
	@echo ""
	@echo "初回起動の場合は、Ollamaモデルをダウンロードしてください:"
	@echo "  make ollama-pull"

# 停止・削除
down:
	@echo "コンテナを停止・削除しています..."
	docker-compose down

# 再起動
restart: down up

# ログ表示
logs:
	docker-compose logs -f

# 個別サービスのログ
logs-nginx:
	docker-compose logs -f nginx

logs-bff:
	docker-compose logs -f bff

logs-frontend:
	docker-compose logs -f frontend

logs-ollama:
	docker-compose logs -f ollama

# クリーンアップ
clean:
	@echo "すべてのコンテナ、イメージ、ボリュームを削除しています..."
	docker-compose down -v --rmi all
	@echo "アップロードディレクトリをクリーンアップしています..."
	rm -rf uploads/* summaries/*
	@echo "クリーンアップが完了しました"

# テスト実行
test:
	@echo "API疎通確認を実行しています..."
	@sleep 3
	@curl -s http://localhost:$${GUI_PORTNUM:-8080}/health | python -m json.tool || echo "ヘルスチェックに失敗しました"
	@echo ""
	@if [ -f test_api.py ]; then \
		echo "APIテストを実行しています..."; \
		python test_api.py; \
	else \
		echo "test_api.pyが見つかりません"; \
	fi

# 初回セットアップ（ビルド＋起動＋モデルダウンロード）
run: env-check build up
	@echo ""
	@echo "初回セットアップを実行しています..."
	@sleep 5
	@make ollama-pull
	@echo "セットアップが完了しました！"

# コンテナ停止（削除しない）
stop:
	@echo "コンテナを停止しています..."
	docker-compose stop

# ステータス確認
status:
	@echo "コンテナの状態:"
	@docker-compose ps
	@echo ""
	@echo "ポート使用状況:"
	@netstat -tulpn 2>/dev/null | grep -E "$${GUI_PORTNUM:-8080}" || lsof -i :$${GUI_PORTNUM:-8080} 2>/dev/null || echo "ポート情報を取得できません"

# BFFコンテナにシェルアクセス
shell-bff:
	docker-compose exec bff /bin/bash

# フロントエンドコンテナにシェルアクセス
shell-frontend:
	docker-compose exec frontend /bin/bash

# Ollamaコンテナにシェルアクセス
shell-ollama:
	docker-compose exec ollama /bin/bash

# Nginxコンテナにシェルアクセス
shell-nginx:
	docker-compose exec nginx /bin/sh

# Ollamaモデルをダウンロード
ollama-pull:
	@echo "Ollamaモデル ($${OLLAMA_MODEL:-llama2}) をダウンロードしています..."
	docker-compose exec ollama ollama pull $${OLLAMA_MODEL:-llama2}
	@echo "モデルのダウンロードが完了しました"

# Ollamaモデル一覧
ollama-list:
	@echo "インストール済みのOllamaモデル:"
	docker-compose exec ollama ollama list

# 開発用：BFFのみ再起動
restart-bff:
	docker-compose restart bff

# 開発用：フロントエンドのみ再起動
restart-frontend:
	docker-compose restart frontend

# 開発用：Nginxのみ再起動
restart-nginx:
	docker-compose restart nginx

# Docker環境のヘルスチェック
health:
	@echo "ヘルスチェックを実行しています..."
	@curl -s http://localhost:$${GUI_PORTNUM:-8080}/health > /dev/null && echo "✓ BFF API: 正常" || echo "✗ BFF API: 応答なし"
	@curl -s http://localhost:$${GUI_PORTNUM:-8080}/ > /dev/null && echo "✓ フロントエンド: 正常" || echo "✗ フロントエンド: 応答なし"
	@docker-compose exec ollama ollama list > /dev/null 2>&1 && echo "✓ Ollama: 正常" || echo "✗ Ollama: 応答なし"

# 環境変数の確認
env:
	@echo "現在の環境変数設定:"
	@echo "GUI_PORTNUM: $${GUI_PORTNUM:-8080}"
	@echo "LLM_PROVIDER: $${LLM_PROVIDER:-ollama}"
	@echo "OLLAMA_MODEL: $${OLLAMA_MODEL:-llama2}"
	@echo ""
	@if [ -f .env ]; then \
		echo ".envファイルの内容:"; \
		cat .env; \
	else \
		echo ".envファイルが見つかりません"; \
		echo "'make env-create' を実行して作成してください"; \
	fi

# .envファイルの作成
env-create:
	@if [ -f .env ]; then \
		echo ".envファイルは既に存在します"; \
		read -p "上書きしますか？ [y/N]: " confirm; \
		if [ "$${confirm}" != "y" ] && [ "$${confirm}" != "Y" ]; then \
			echo "キャンセルしました"; \
			exit 0; \
		fi; \
	fi
	@if [ -f .env.example ]; then \
		cp .env.example .env; \
		echo ".envファイルを作成しました"; \
		echo ".envファイルを編集して設定を完了してください"; \
	else \
		echo ".env.exampleが見つかりません"; \
		echo "以下の内容で.envファイルを手動で作成してください:"; \
		echo ""; \
		echo "GUI_PORTNUM=8080"; \
		echo "LLM_PROVIDER=ollama"; \
		echo "OLLAMA_MODEL=llama2"; \
		echo "SESSION_SECRET_KEY=your-secret-key-here"; \
	fi

# 環境変数チェック
env-check:
	@if [ ! -f .env ]; then \
		echo "⚠️  .envファイルが見つかりません"; \
		echo "作成しています..."; \
		make env-create; \
	fi

# LLMプロバイダーの切り替え
switch-llm:
	@if [ ! -f .env ]; then \
		echo ".envファイルが見つかりません"; \
		echo "'make env-create' を実行してください"; \
		exit 1; \
	fi
	@echo "LLMプロバイダーを選択してください:"
	@echo "1) Ollama (ローカル)"
	@echo "2) Gemini"
	@echo "3) OpenAI"
	@read -p "選択 [1-3]: " choice; \
	case $$choice in \
		1) sed -i 's/^LLM_PROVIDER=.*/LLM_PROVIDER=ollama/' .env ;; \
		2) sed -i 's/^LLM_PROVIDER=.*/LLM_PROVIDER=gemini/' .env ;; \
		3) sed -i 's/^LLM_PROVIDER=.*/LLM_PROVIDER=openai/' .env ;; \
		*) echo "無効な選択です" ;; \
	esac
	@echo "設定を反映するには 'make restart' を実行してください"

# プロジェクト情報
info:
	@echo "==============================================="
	@echo "  Document Summarizer v2.0"
	@echo "==============================================="
	@echo "  Nginx + BFF + Frontend + Ollama"
	@echo "  Multi-LLM Support (Gemini/OpenAI/Ollama)"
	@echo "==============================================="
	@echo ""
	@echo "現在の設定:"
	@echo "  ポート: $${GUI_PORTNUM:-8080}"
	@echo "  LLMプロバイダー: $${LLM_PROVIDER:-ollama}"
	@echo "  Ollamaモデル: $${OLLAMA_MODEL:-llama2}"