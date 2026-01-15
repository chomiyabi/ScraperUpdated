# GitHubアップロード手順

このプロジェクトをGitHubにアップロードするための手順です。

## クイックスタート（個人リポジトリ）

個人のGitHubアカウントにアップロードする場合の最短手順：

```bash
# 1. Gitリポジトリを初期化
git init

# 2. ファイルをステージング
git add .

# 3. 初回コミット
git commit -m "Initial commit: Web scraping bot"

# 4. GitHub CLIでリポジトリを作成（個人アカウントでログイン済みの場合）
gh repo create ScraperUpdated --public --source=. --remote=origin --push
```

または、ブラウザで手動作成する場合：

```bash
# 1-3. 上記と同じ
# 4. https://github.com/new でリポジトリを作成（個人アカウントでログイン）
# 5. 以下のコマンドでプッシュ
git remote add origin https://github.com/YOUR_USERNAME/ScraperUpdated.git
git branch -M main
git push -u origin main
```

## 事前準備

### 1. 機密情報の確認
以下のファイルに機密情報が含まれていないことを確認済み：
- ✅ `.env` ファイルは `.gitignore` で除外されています
- ✅ すべてのAPIキーをコードから削除しました
- ✅ テストファイルやドキュメントからもAPIキーを削除しました

### 2. 除外されるファイル
`.gitignore` により、以下のファイル/ディレクトリは自動的に除外されます：
- `__pycache__/` - Pythonキャッシュ
- `.env` - 環境変数ファイル（機密情報）
- `logs/` - ログファイル
- `output/` - 出力CSVファイル
- `scraping_state.json` - 実行状態ファイル
- `*.log` - ログファイル
- `venv/`, `.venv/` - 仮想環境

## GitHubリポジトリの作成とアップロード

### 個人リポジトリ vs 組織リポジトリ

- **個人リポジトリ**: `https://github.com/YOUR_USERNAME/ScraperUpdated.git`
- **組織リポジトリ**: `https://github.com/ORGANIZATION_NAME/ScraperUpdated.git`

GitHub CLIでログインしたアカウント、またはブラウザでログインしているアカウントが使用されます。

### 方法1: GitHub CLIを使用（推奨・個人リポジトリ）

```bash
# 1. GitHub CLIでログイン（初回のみ）
# 個人アカウントでログインすると、自動的に個人リポジトリとして作成されます
gh auth login

# 2. 個人リポジトリとして作成（公開リポジトリ）
gh repo create ScraperUpdated --public --source=. --remote=origin --push

# または、プライベートリポジトリとして作成する場合
# gh repo create ScraperUpdated --private --source=. --remote=origin --push

# 既存のリポジトリに接続する場合
# gh repo create ScraperUpdated --public --source=. --remote=origin
# git push -u origin main
```

**注意**: GitHub CLIでログインしたアカウントが個人アカウントの場合、自動的に個人リポジトリとして作成されます。

### 方法2: 手動でGitHubにアップロード（個人リポジトリ）

```bash
# 1. Gitリポジトリを初期化（まだの場合）
git init

# 2. すべてのファイルをステージング
git add .

# 3. 初回コミット
git commit -m "Initial commit: Web scraping bot"

# 4. GitHubでリポジトリを作成（ブラウザで）
# https://github.com/new にアクセス
# - 個人アカウントでログインしていることを確認
# - リポジトリ名: ScraperUpdated
# - 公開/非公開を選択
# - 「Initialize this repository with a README」はチェックしない（既にREADMEがあるため）
# - 「Create repository」をクリック

# 5. リモートリポジトリを追加（YOUR_USERNAMEを自分のユーザー名に置き換え）
git remote add origin https://github.com/YOUR_USERNAME/ScraperUpdated.git

# 6. メインブランチを設定
git branch -M main

# 7. プッシュ
git push -u origin main
```

### 組織リポジトリとして作成する場合

組織リポジトリとして作成したい場合は、以下の手順で行います：

```bash
# GitHub CLIを使用する場合
# 組織名を指定してリポジトリを作成
gh repo create ORGANIZATION_NAME/ScraperUpdated --public --source=. --remote=origin --push

# 手動で作成する場合
# 1. https://github.com/organizations/new で組織を作成（まだの場合）
# 2. https://github.com/new でリポジトリ作成時に、Ownerを組織名に変更
# 3. リモートURLを組織のURLに設定
git remote add origin https://github.com/ORGANIZATION_NAME/ScraperUpdated.git
```

## アップロードされるファイル

以下のファイルがGitHubにアップロードされます：

### コアファイル
- `main.py` - メインエントリーポイント
- `config.yaml` - 設定ファイル（APIキーは空）
- `requirements.txt` - 依存関係
- `README.md` - プロジェクト説明書

### ソースコード
- `src/` - すべてのソースコード

### テスト・デバッグスクリプト
- `tests/` - 開発時のテスト・デバッグスクリプト
  - `test_*.py` - 各種機能のテストスクリプト
  - `debug_*.py` - デバッグ用スクリプト
  - `quick_*.py` - クイックテストスクリプト

### ドキュメント
- `README.md` - メインドキュメント
- `Spec.md` - 仕様書
- `DevPlan.md` - 開発計画
- `CSV_OUTPUT_GUIDE.md` - CSV出力ガイド
- `EMAIL_TEMPLATE_GUIDE.md` - メールテンプレートガイド
- `AI_EMAIL_SETUP.md` - AIメール機能セットアップ
- `MULTI_AI_SETUP.md` - マルチAI機能セットアップ

### スクリプト
- `setup_*.sh` - セットアップスクリプト

## アップロードされないファイル

以下のファイルは `.gitignore` により除外されます：
- `.env` - 環境変数ファイル（ユーザーが自分で作成する必要があります）
- `logs/` - ログファイル
- `output/` - 出力CSVファイル
- `__pycache__/` - Pythonキャッシュ
- `scraping_state.json` - 実行状態ファイル

## 他の人がプロジェクトを使用する場合

### 1. リポジトリをクローン
```bash
git clone https://github.com/YOUR_USERNAME/ScraperUpdated.git
cd ScraperUpdated
```

### 2. 依存関係のインストール
```bash
pip install -r requirements.txt
```

### 3. 環境変数の設定
```bash
# .envファイルを作成
touch .env

# .envファイルを編集してAPIキーを設定
# 以下の環境変数を設定：
# - GOOGLE_API_KEY
# - GOOGLE_SEARCH_ENGINE_ID
# - GEMINI_API_KEY
# - OPENAI_API_KEY
# - LOG_LEVEL (オプション)
```

### 4. 実行
```bash
python main.py --help
```

## 注意事項

1. **APIキーの管理**: 実際のAPIキーは `.env` ファイルに保存し、GitHubにはアップロードしないでください。
2. **設定ファイル**: `config.yaml` には空のAPIキーが含まれていますが、環境変数から自動的に読み込まれます。
3. **ログファイル**: ログファイルは自動的に除外されますが、機密情報が含まれる可能性があるため、手動で確認してください。

## トラブルシューティング

### プッシュ時にエラーが発生する場合
```bash
# リモートリポジトリの確認
git remote -v

# リモートリポジトリの再設定（個人リポジトリの場合）
git remote set-url origin https://github.com/YOUR_USERNAME/ScraperUpdated.git

# または、組織リポジトリの場合
# git remote set-url origin https://github.com/ORGANIZATION_NAME/ScraperUpdated.git
```

### 個人アカウントでログインしているか確認する方法
```bash
# GitHub CLIで現在のアカウントを確認
gh auth status

# ブラウザで確認
# https://github.com/settings/profile にアクセスして、個人アカウントでログインしていることを確認
```

### 大きなファイルが含まれている場合
```bash
# .gitignoreを確認
cat .gitignore

# 除外すべきファイルを確認
git status
```
