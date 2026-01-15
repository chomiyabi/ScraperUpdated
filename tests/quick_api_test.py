"""
API連携の簡単テスト
"""
import sys
from pathlib import Path
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api_client import get_external_api_enricher

# テスト用企業データ
test_company = {
    '企業名': '株式会社メルカリ',
    '業種': 'IT・Web',
    '住所': '東京都港区六本木6-10-1',
    '設立年度': '2013/2',
    '代表者名': '山田進太郎',
    '資本金': '約184億円',
    'オリジナルタグ': 'フリマアプリ, EC'
}

print("API連携テスト開始...")
print(f"テスト企業: {test_company['企業名']}")

enricher = get_external_api_enricher()
enriched = enricher.enrich_company_data(test_company)

print("\n結果:")
print(f"企業概要: {enriched.get('企業概要', 'N/A')}")
print(f"お問い合わせフォーム: {enriched.get('お問い合わせフォーム', 'N/A')}")
print(f"メールアドレス: {enriched.get('メールアドレス', 'N/A')}")

print("\n✅ テスト完了")