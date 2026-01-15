# セットアップガイド

このガイドでは、他の人がこのプロジェクトを初めて使用する際の手順を説明します。

## 前提条件

- Python 3.8以上がインストールされていること
- pipがインストールされていること
- GitHubアカウント（APIキーを取得するため）

## セットアップ手順

### 1. リポジトリのクローン

```bash
git clone https://github.com/chomiyabi/ScraperUpdated.git
cd ScraperUpdated
```

### 2. 仮想環境の作成（推奨）

```bash
# 仮想環境を作成
python3 -m venv venv

# 仮想環境を有効化
# macOS/Linuxの場合:
source venv/bin/activate
# Windowsの場合:
# venv\Scripts\activate
```

### 3. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 4. 環境変数の設定

#### 4.1 .envファイルの作成

プロジェクトルートに`.env`ファイルを作成します：

```bash
touch .env
```

#### 4.2 必要なAPIキーの取得

以下のAPIキーを取得する必要があります：

##### Google Search API（オプション）
1. https://console.cloud.google.com/ にアクセス
2. プロジェクトを作成または選択
3. 「APIとサービス」→「ライブラリ」から「Custom Search API」を有効化
4. 「認証情報」→「認証情報を作成」→「APIキー」でキーを取得
5. https://programmablesearchengine.google.com/ で検索エンジンを作成し、検索エンジンIDを取得

##### Gemini API（AIメール生成機能用）
1. https://aistudio.google.com/app/apikey にアクセス
2. 「APIキーを作成」をクリック
3. 生成されたAPIキーをコピー

##### OpenAI API（フォールバック用、オプション）
1. https://platform.openai.com/api-keys にアクセス
2. 「Create new secret key」をクリック
3. 生成されたAPIキーをコピー

#### 4.3 .envファイルの編集

`.env`ファイルを開いて、以下の形式でAPIキーを設定します：

```bash
# Google Search API 設定（オプション）
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here

# Gemini API 設定（AIメール生成機能用）
GEMINI_API_KEY=your_gemini_api_key_here

# OpenAI API 設定（フォールバック用、オプション）
OPENAI_API_KEY=your_openai_api_key_here

# ログレベル設定（オプション）
# 設定可能な値: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL=INFO
```

**重要**: `.env`ファイルは機密情報を含むため、GitHubにアップロードされません。各ユーザーが自分で作成する必要があります。

### 5. 設定ファイルの確認

`config.yaml`ファイルを確認し、必要に応じて編集します：

- `target.base_url`: スクレイピング対象のURL
- `target.wait_time`: リクエスト間隔（秒）
- `app.batch_size`: 処理単位件数

### 6. 動作確認

#### 6.1 設定のテスト

```bash
python main.py --test-config
```

#### 6.2 ドライラン（テスト実行）

```bash
python main.py --dry-run
```

#### 6.3 ヘルプの表示

```bash
python main.py --help
```

## 基本的な使用方法

### 基本的なスクレイピング

```bash
# デフォルト設定でスクレイピング実行
python main.py

# 特定のURLから開始
python main.py --url https://biz-maps.com/s/b-inds

# 特定のページから開始
python main.py --start-page 5
```

### API連携を有効化したスクレイピング

```bash
# AIメール生成機能を含むスクレイピング
python main.py --enable-api

# 最大1000件を1つのCSVファイルに出力
python main.py --enable-api --max-items 1000
```

### メールテンプレートの選択

```bash
# 業務自動化提案メール（デフォルト）
python main.py --enable-api --max-items 100

# 無料診断案内メール
python main.py --enable-api --max-items 100 --template assessment
```

## 出力ファイル

スクレイピング結果は`output/`ディレクトリにCSV形式で保存されます：

- デフォルト: `output_1.csv`, `output_2.csv`, ...（100件ごと）
- 一括出力モード: `output_1000items_20250115_123456.csv`（指定件数を1ファイルに）

## トラブルシューティング

### よくある問題

#### 1. モジュールが見つからないエラー

```bash
# 仮想環境が有効化されているか確認
which python  # macOS/Linux
where python  # Windows

# 依存関係が正しくインストールされているか確認
pip list
pip install -r requirements.txt
```

#### 2. APIキーが認識されない

```bash
# .envファイルが正しい場所にあるか確認
ls -la .env  # macOS/Linux
dir .env     # Windows

# 環境変数が読み込まれているか確認
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('GEMINI_API_KEY'))"
```

#### 3. 権限エラー

```bash
# ログディレクトリと出力ディレクトリの権限を確認
mkdir -p logs output
chmod 755 logs output
```

#### 4. ネットワークエラー

- インターネット接続を確認
- ファイアウォール設定を確認
- プロキシ設定が必要な場合は、環境変数で設定：
  ```bash
  export HTTP_PROXY=http://proxy.example.com:8080
  export HTTPS_PROXY=http://proxy.example.com:8080
  ```

### ログの確認

問題が発生した場合は、ログファイルを確認してください：

```bash
# 最新のログを確認
tail -f logs/scraper.log

# エラーログを検索
grep ERROR logs/scraper.log
```

## テストの実行

開発時のテストスクリプトを実行する場合：

```bash
# プロジェクトルートから実行
cd /path/to/ScraperUpdated

# 例: Gemini APIのテスト
python tests/test_gemini_api.py

# 例: 統合テスト
python tests/test_integration.py
```

## 次のステップ

- [README.md](./README.md) - プロジェクトの詳細な説明
- [Spec.md](./Spec.md) - 仕様書
- [CSV_OUTPUT_GUIDE.md](./CSV_OUTPUT_GUIDE.md) - CSV出力機能の詳細
- [EMAIL_TEMPLATE_GUIDE.md](./EMAIL_TEMPLATE_GUIDE.md) - メールテンプレート機能の詳細
- [AI_EMAIL_SETUP.md](./AI_EMAIL_SETUP.md) - AIメール機能のセットアップ
- [MULTI_AI_SETUP.md](./MULTI_AI_SETUP.md) - マルチAI機能のセットアップ

## サポート

問題が解決しない場合は、以下を確認してください：

1. ログファイル（`logs/scraper.log`）
2. GitHubのIssues
3. 設定ファイル（`config.yaml`）
4. 環境変数（`.env`）
