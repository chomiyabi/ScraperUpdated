#!/bin/bash
# AI営業メール生成統合テスト環境設定スクリプト

echo "=== AI営業メール生成統合テスト環境設定 ==="
echo ""

# APIキーの設定（環境変数から取得、または手動で設定）
# export GEMINI_API_KEY="your_gemini_api_key_here"
# export GOOGLE_API_KEY="your_google_api_key_here"
# export GOOGLE_SEARCH_ENGINE_ID="your_search_engine_id_here"

echo "✅ 環境変数を設定しました:"
echo "   GEMINI_API_KEY: ${GEMINI_API_KEY:0:10}..."
echo "   GOOGLE_API_KEY: ${GOOGLE_API_KEY:0:10}..."
echo "   GOOGLE_SEARCH_ENGINE_ID: ${GOOGLE_SEARCH_ENGINE_ID}"
echo ""

# 必要なパッケージのインストール確認
echo "📦 必要なパッケージのインストール状況確認中..."
pip show google-generativeai >/dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "⚠️ google-generativeai がインストールされていません。インストール中..."
    pip install google-generativeai==0.8.3
else
    echo "✅ google-generativeai インストール済み"
fi

echo ""
echo "🧪 統合テストを実行します..."
echo "----------------------------------------"
python test_email_integration.py

echo ""
echo "💡 このスクリプト実行後、以下のコマンドが利用できます:"
echo ""
echo "📧 営業メール生成のみをテスト:"
echo "   python test_gemini_api.py"
echo ""
echo "🔄 統合データフローをテスト:"
echo "   python test_email_integration.py"
echo ""
echo "🌐 実際のスクレイピング実行（5件テスト）:"
echo "   python main.py --url https://biz-maps.com/s/b-inds/55 --max-items 5 --enable-api"
echo ""
echo "🎯 本格的なスクレイピング実行（100件バッチ）:"
echo "   python main.py --url https://biz-maps.com/s/b-inds/55 --enable-api"