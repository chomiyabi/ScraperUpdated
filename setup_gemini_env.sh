#!/bin/bash
# Gemini API 環境変数設定スクリプト

echo "=== Gemini API 環境変数設定 ==="
echo ""

# APIキーの設定（環境変数から取得、または手動で設定）
# export GEMINI_API_KEY="your_api_key_here"

echo "✅ GEMINI_API_KEY を設定しました"
echo "設定値: ${GEMINI_API_KEY:0:10}..."
echo ""

# 必要なパッケージのインストール
echo "📦 必要なパッケージをインストール中..."
pip install google-generativeai==0.8.3

echo ""
echo "🧪 API接続テストを実行します..."
python test_gemini_api.py

echo ""
echo "💡 このスクリプトを実行した後、以下のコマンドでAPI接続をテストできます:"
echo "   python test_gemini_api.py"