# マルチAI API機能 セットアップガイド

## 概要

このスクレイピングボットは、Gemini API と OpenAI API の両方を使用してAI営業メールを生成します。
Gemini APIをメインとし、Usage Limitやエラーが発生した場合に自動的にOpenAI APIにフォールバックします。

## フォールバック戦略

```
企業データ
↓
Gemini API (第一選択)
├─ 成功 → メール生成完了
└─ 失敗 (Usage Limit / Error)
    ↓
    OpenAI API (フォールバック)
    ├─ 成功 → メール生成完了
    └─ 失敗 → "N/A" を出力
```

## セットアップ手順

### 1. 必要なパッケージのインストール

```bash
pip install google-generativeai openai
```

### 2. 環境変数の設定

`.env` ファイルを編集して、両方のAPIキーを設定します：

```bash
# Gemini API 設定（第一選択）
GEMINI_API_KEY=your_gemini_api_key_here

# OpenAI API 設定（フォールバック）
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. 動作確認

マルチAI機能のテストを実行：

```bash
python test_multi_ai.py
```

期待される出力:
- Gemini API / OpenAI API の接続テスト結果
- 実際のメール生成テスト
- API使用統計（どちらのAPIを使用したか）

## 実装ファイル

### 新規作成ファイル

1. **src/openai_client.py**
   - OpenAI API (GPT-4o) クライアント
   - Gemini APIクライアントと同等のインターフェース
   - エラーハンドリングとレート制限対応

2. **src/multi_ai_manager.py**
   - マルチAI APIマネージャー
   - Gemini → OpenAI の自動フォールバック機能
   - API使用統計の記録と出力

3. **test_multi_ai.py**
   - マルチAI機能の統合テスト
   - 個別APIクライアントのテスト
   - フォールバックシナリオのテスト

### 変更されたファイル

1. **src/api_client.py**
   - `ExternalAPIEnricher` クラスで `MultiAIManager` を使用
   - Gemini APIクライアントの直接呼び出しから置き換え
   - API使用統計出力機能を追加

2. **main.py**
   - 処理完了時にAI API使用統計を出力

3. **config.yaml**
   - OpenAI API設定を追加

4. **.env**
   - OPENAI_API_KEY を追加

5. **.env.example**
   - OPENAI_API_KEY のテンプレートを追加

## API使用統計

スクレイピング処理完了後、以下の統計情報が表示されます：

```
============================================================
📊 AI API使用統計
============================================================
総リクエスト数: 100
Gemini API 成功: 50
Gemini API 失敗: 50
OpenAI API 成功 (フォールバック): 50
OpenAI API 失敗: 0
N/A 出力: 0
全体成功率: 100.00%
Gemini API 成功率: 50.00%
フォールバック使用率: 50.00%
============================================================
```

## エラーハンドリング

### Gemini APIエラー種別

1. **Usage Limit (429 Too Many Requests)**
   - 即座にOpenAI APIにフォールバック
   - ログに「Gemini Usage Limit到達」を記録

2. **認証エラー (401 Unauthorized)**
   - ログに記録
   - OpenAI APIにフォールバック

3. **ネットワークエラー (Timeout, Connection Error)**
   - OpenAI APIにフォールバック

### OpenAI APIエラー種別

1. **Usage Limit (429 Too Many Requests)**
   - ログに記録
   - 「N/A」を出力して処理継続

2. **その他のエラー**
   - ログに記録
   - 「N/A」を出力して処理継続

## コスト管理

- **Gemini API**: 第一選択として使用（コスト効率が高い）
- **OpenAI API**: フォールバック時のみ使用
- API使用統計を確認してコスト管理

## トラブルシューティング

### OpenAI APIが初期化できない

**エラー**: `Client.__init__() got an unexpected keyword argument 'proxies'`

**解決策**:
```bash
pip install --upgrade openai
```

OpenAI SDKのバージョンを2.0以上にアップグレードしてください。

### 両方のAPIが失敗する

両方のAPIでエラーが発生した場合、営業メール列に「N/A」が出力されます。
これは仕様通りの動作で、スクレイピング処理は継続されます。

### APIキーが無効

環境変数が正しく設定されているか確認してください：

```bash
echo $GEMINI_API_KEY
echo $OPENAI_API_KEY
```

## 1000件処理時の動作

1000件スクレイプしてメール生成する場合：
1. Gemini APIでメール生成を試行
2. Usage Limitに達したら自動的にOpenAI APIに切り替え
3. 処理を中断せずに1000件すべて完了
4. 最後にAPI使用統計を表示

これにより、APIのUsage Limitを気にせずに大量のデータを処理できます。
