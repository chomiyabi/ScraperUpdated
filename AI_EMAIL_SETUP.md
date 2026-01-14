# AI営業メール生成機能 セットアップガイド

## 概要

本機能は、企業情報を基にGemini APIを使用してパーソナライズされた営業メールを自動生成します。Spec.mdの8.1メールテンプレートに準拠し、企業の事業内容に応じたカスタマイゼーションを行います。

## 必要な環境変数

### Gemini API設定
```bash
export GEMINI_API_KEY="your_gemini_api_key_here"
```

### Google Search API設定（既存）
```bash
export GOOGLE_API_KEY="your_google_api_key_here"
export GOOGLE_SEARCH_ENGINE_ID="your_search_engine_id_here"
```

## インストール

### 必要パッケージのインストール
```bash
pip install google-generativeai==0.8.3
```

### 既存パッケージの確認
```bash
pip install -r requirements.txt
```

## 機能テスト

### 1. 自動セットアップ・テスト実行
```bash
./setup_integration_test.sh
```

### 2. 個別テスト

#### Gemini API接続テスト
```bash
export GEMINI_API_KEY="your_gemini_api_key_here"
python test_gemini_api.py
```

#### 統合データフローテスト
```bash
python test_email_integration.py
```

## 実際の使用方法

### 小規模テスト（5件）
```bash
python main.py --url https://biz-maps.com/s/b-inds/55 --max-items 5 --enable-api
```

### 本格実行（100件バッチ）
```bash
python main.py --url https://biz-maps.com/s/b-inds/55 --enable-api
```

## 出力形式

CSVファイルに以下の列が追加されます：

| 列名 | 説明 |
|------|------|
| 営業メール | AI生成されたパーソナライズ営業メール |

### 出力例
```csv
企業名,業種,住所,設立年度,代表者名,資本金,オリジナルタグ,企業概要,お問い合わせフォーム,営業メール
株式会社てくてくＬａｂ,広告・制作業界, ゲーム・アニメーション系デザイン,〒192-0082東京都杉並区高円寺北２丁目１－２４Ｃｏｒｅ高円寺ビル２階,N/A,畑田 裕太,N/A,2022年11月新設法人,"株式会社てくてくＬａｂは、就労継続支援B型事業を行う会社である...",https://www.tekuteku-st.com/contact/,"件名: 貴社の利用者様への支援品質向上と職員様の業務効率化に関するご提案

株式会社てくてくＬａｂ ご担当者様

突然のご連絡失礼いたします。
私、企業の業務改善や事業開発を支援する株式会社Haru代表の尾形と申します。

——
貴社の事業内容を拝見し、利用者様一人ひとりの成長に真摯に向き合い、最先端の環境で学びと就労の機会を提供されている点に深く感銘を受けました...
——"
```

## エラーハンドリング

### Gemini APIエラー時の動作
- API呼び出しに失敗した場合、「営業メール」列に「N/A」が出力されます
- 処理は継続され、他の企業データの収集に影響しません

### 品質検証機能
- 生成されたメールに必須要素（署名、URL等）が含まれているかチェック
- 品質基準を満たさない場合は「N/A」として処理

### レート制限対応
- API呼び出し間に1秒の間隔を設けてレート制限を遵守
- 既存のGoogle Search API呼び出しと合わせて適切な間隔で実行

## トラブルシューティング

### API接続エラー
1. 環境変数の設定確認：`echo $GEMINI_API_KEY`
2. ネットワーク接続確認
3. APIキーの有効性確認

### メール生成品質の問題
1. 企業概要が「N/A」の場合、メール生成をスキップ
2. 企業名が空の場合、API呼び出しをスキップ
3. 生成メールの長さが500-3000文字の範囲外の場合、品質検証で「N/A」

### パフォーマンス最適化
- 100件処理時間：約15-25分（API呼び出し間隔込み）
- メモリ使用量：通常の処理に若干の追加使用量
- ログレベルをINFOに設定して進捗を確認可能

## 技術仕様

### 使用AI モデル
- **モデル**: gemini-2.0-flash-exp
- **プロバイダー**: Google AI

### メールテンプレート
- Spec.md 8.1の完全準拠
- 企業の事業内容に応じた2箇所のカスタマイゼーション
- 株式会社Haruの業務自動化サービス紹介

### データフロー
```
企業データ抽出（基本情報・企業概要）
↓
Google Search API（お問い合わせフォーム検索）
↓
Gemini API（営業メール生成）
↓
品質検証
↓
CSV出力
```

## サポート

問題が発生した場合は、以下のログファイルを確認してください：
- `./logs/scraper.log`

テストスクリプトでの事前確認を推奨します：
```bash
./setup_integration_test.sh
```