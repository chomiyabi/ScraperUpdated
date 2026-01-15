# Webスクレイピングボット

企業情報を自動収集するWebスクレイピングボットです。指定されたWebサイトから企業情報を抽出し、外部APIを活用して追加情報を付与し、CSV形式で保存します。

## 現在の実装状況

### ✅ Phase 1: プロジェクト基盤構築（完了）
- プロジェクト構造の構築
- 依存関係管理（requirements.txt）
- 設定管理システム（config.yaml + 環境変数）
- ログ設定（ファイル出力 + コンソール出力）
- コマンドライン引数処理
- エラーハンドリング基盤

### ✅ Phase 2: 基本スクレイピング機能（完了）
- HTTP クライアント（リトライ、ウェイト、タイムアウト機能付き）
- HTML 解析とデータ抽出機能
- テーブル構造対応のデータ抽出
- 企業情報の基本項目抽出（業種、住所、設立年度、代表者名、資本金）
- エラーハンドリング強化
- **抽出成功率**: 基本項目で70-100%の成功率を達成

### 🔄 次のフェーズ
- Phase 3: ページネーション機能
- Phase 4: データ出力機能
- Phase 5以降: 外部API連携など

## インストール

1. 必要なライブラリのインストール:
```bash
pip install -r requirements.txt
```

2. 環境変数の設定:
```bash
# .envファイルを作成
touch .env

# .envファイルを編集してAPIキーを設定
# 以下の環境変数を設定してください：
# - GOOGLE_API_KEY: Google Search API キー
# - GOOGLE_SEARCH_ENGINE_ID: Google Search Engine ID
# - GEMINI_API_KEY: Gemini API キー（第一選択のAI API）
# - OPENAI_API_KEY: OpenAI API キー（フォールバック用）
# - LOG_LEVEL: ログレベル（オプション、デフォルト: INFO）
```

.envファイルの例:
```bash
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
LOG_LEVEL=INFO
```

## 使用方法

### 設定テスト
```bash
python main.py --test-config
```

### ドライラン（テスト実行）
```bash
python main.py --dry-run
```

### 詳細ログ付きテスト
```bash
python main.py --dry-run --verbose
```

### ヘルプの表示
```bash
python main.py --help
```

### CSV一括出力機能（新機能）

指定件数を1つのCSVファイルに出力できます：

```bash
# 1000件を1ファイルで出力（一括出力モード）
python main.py --enable-api --max-items 1000

# 出力: output_1000items_20251014_140530.csv
```

**従来のバッチ出力モード（100件ごと）も継続利用可能:**

```bash
# --max-items未指定で従来通り動作
python main.py --enable-api

# 出力: output_1.csv, output_2.csv, ...
```

詳細は [CSV_OUTPUT_GUIDE.md](./CSV_OUTPUT_GUIDE.md) を参照してください。

### ページネーション途中開始機能（新機能）

指定したページ番号からスクレイピングを開始できます：

```bash
# ページ5から開始
python main.py --start-page 5

# ページ10から1000件収集
python main.py --start-page 10 --max-items 1000 --enable-api

# ページ3から開始（従来の100件ごと出力モード）
python main.py --start-page 3
```

### メールテンプレート選択機能（新機能）

目的に応じて異なるメールテンプレートを選択できます：

```bash
# 業務自動化提案メール（デフォルト）
python main.py --enable-api --max-items 100

# 無料診断案内メール
python main.py --enable-api --max-items 100 --template assessment
```

**利用可能なテンプレート:**
- `automation`: 業務自動化提案メール（価格情報・具体的な自動化提案含む）
- `assessment`: 無料診断案内メール（無料WEB診断ツールの案内に特化）

詳細は [EMAIL_TEMPLATE_GUIDE.md](./EMAIL_TEMPLATE_GUIDE.md) を参照してください。

**動作の仕組み:**
- ページネーションURLには規則性のない暗号化トークンが含まれるため、URL直接構築は不可能
- ページ1から順番にリンクをクリックして指定ページまで移動（データ収集はスキップ）
- 指定ページ到達後、通常のデータ収集を開始
- スキップ中もウェイト時間（1秒以上）を遵守してサーバー負荷を軽減

**例:**
```bash
# ページ5から開始する場合
# → ページ1→2→3→4とスキップ（データ収集なし）
# → ページ5からデータ収集開始
python main.py --start-page 5
```

### コマンドライン引数

| オプション | 短縮形 | 説明 |
|-----------|--------|------|
| `--config` | `-c` | 設定ファイルのパス |
| `--url` | `-u` | スクレイピング対象のベースURL |
| `--start-page` | `-s` | 開始ページ番号 |
| `--batch-size` | `-b` | 処理単位件数 |
| `--output-dir` | `-o` | 出力ディレクトリ |
| `--max-items` | `-m` | 最大取得件数（一括出力モード） |
| `--enable-api` | `-a` | 外部API連携を有効化 |
| `--test-config` | `-t` | 設定ファイルのテストのみ実行 |
| `--dry-run` | `-d` | ドライラン |
| `--verbose` | `-v` | 詳細ログの出力 |

## 設定ファイル

`config.yaml`で各種設定を管理しています：

- **app**: アプリケーション基本設定
- **target**: 対象サイト設定
- **selectors**: データ抽出用CSSセレクタ
- **api**: 外部API設定
- **output**: 出力設定
- **logging**: ログ設定
- **crawl**: クロール設定

## プロジェクト構造

```
ScraperUpdated/
├── main.py              # メインエントリーポイント
├── config.yaml          # 設定ファイル
├── requirements.txt     # 依存関係
├── .env.example        # 環境変数のサンプル
├── src/
│   ├── __init__.py
│   ├── config_manager.py  # 設定管理
│   └── logger.py         # ログ管理
├── tests/               # テスト・デバッグスクリプト
│   ├── __init__.py
│   ├── test_*.py        # 各種テストスクリプト
│   ├── debug_*.py       # デバッグ用スクリプト
│   └── quick_*.py       # クイックテストスクリプト
├── logs/
│   └── scraper.log      # ログファイル
├── output/              # 出力ディレクトリ
├── Spec.md             # 仕様書
├── DevPlan.md          # 開発計画
└── README.md           # このファイル
```

## Phase 1-2 検証結果

### ✅ 動作確認済み機能（Phase 1）
1. **設定管理システム**
   - YAMLファイルからの設定読み込み
   - 環境変数の読み込み
   - 設定値の検証
   - ドット記法での設定値アクセス

2. **ログシステム**
   - ファイル出力（ローテーション対応）
   - コンソール出力
   - レベル設定
   - フォーマット設定

3. **コマンドライン インターフェース**
   - 引数解析
   - ヘルプ表示
   - 設定の上書き機能

4. **エラーハンドリング**
   - 設定ファイルエラー
   - 環境変数エラー
   - 実行時エラー

### ✅ 動作確認済み機能（Phase 2）
1. **HTTP 通信機能**
   - 安全なリクエスト送信（User-Agent、タイムアウト設定）
   - リトライ機能（3回、バックオフ付き）
   - レート制限対応（1秒以上のウェイト）

2. **データ抽出機能**
   - 実際のサイト構造解析とセレクタ最適化
   - テーブルベースのデータ抽出
   - 企業情報の基本項目抽出
   - フィールドごとの抽出成功率測定

### 📊 Phase 2 テスト結果
- ✅ **20件の企業データを正常に抽出**
- ✅ **フィールド別抽出成功率**:
  - 企業名: 100% (20/20) 
  - 業種: 100% (20/20)
  - 住所: 100% (20/20)
  - 設立年度: 100% (20/20)
  - 代表者名: 70% (14/20)
  - 資本金: 50% (10/20)
  - オリジナルタグ: 0% (0/20) ※要改善
- ✅ HTTPリクエスト制御（ウェイト、リトライ、タイムアウト）
- ✅ エラーハンドリング（データ欠損時のN/A設定）

## 次のステップ

Phase 3では以下を実装予定：
1. ページネーション機能（複数ページの自動取得）
2. 100件区切り処理と対話機能
3. 処理状況の保存・復元機能

## 開発者向け情報

### 設定の追加
新しい設定項目を追加する場合：
1. `config.yaml`に設定項目を追加
2. `config_manager.py`で検証ロジックを更新（必要に応じて）
3. 使用箇所で`config.get('key.path')`でアクセス

### ログの使用
```python
from src.logger import get_logger

logger = get_logger(__name__)
logger.info("情報ログ")
logger.error("エラーログ")
```

### 環境変数
`.env`ファイルまたはシステム環境変数で設定：
- `GOOGLE_API_KEY`: Google Search API キー
- `GOOGLE_SEARCH_ENGINE_ID`: 検索エンジンID
- `LOG_LEVEL`: ログレベル（DEBUG, INFO, WARNING, ERROR, CRITICAL）