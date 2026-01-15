#!/usr/bin/env python3
"""
企業詳細ページ遷移機能のテストスクリプト
Phase 5 Step 5.1の動作確認
"""

import sys
import os

# プロジェクトルートをPythonパスに追加（tests/から親ディレクトリを参照）
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_extractor import get_data_extractor
from src.http_client import get_http_client
import logging

def test_company_detail_extraction():
    """企業詳細ページアクセステスト"""
    print("=== 企業詳細ページ遷移機能テスト ===")
    
    # ログレベル設定
    logging.basicConfig(level=logging.INFO)
    
    # テスト用URL
    test_url = "https://biz-maps.com/s/b-inds/55"
    
    try:
        # HTTPクライアント取得
        http_client = get_http_client()
        
        # ページのHTMLを取得
        print(f"📡 テストページアクセス: {test_url}")
        response = http_client.get(test_url)
        
        if not response or response.status_code != 200:
            print(f"❌ ページアクセス失敗: {response.status_code if response else 'None'}")
            return False
        
        print(f"✅ ページアクセス成功 (サイズ: {len(response.text)} 文字)")
        
        # データ抽出器取得
        extractor = get_data_extractor()
        
        # 企業データ抽出（最大3件でテスト）
        print("📋 企業データ抽出開始...")
        companies = extractor.extract_companies_from_page(response.text, test_url)
        
        if not companies:
            print("❌ 企業データ抽出失敗")
            return False
        
        # 結果表示
        print(f"\n✅ 企業データ抽出成功: {len(companies)}件")
        print("\n" + "="*60)
        
        # 最初の3件を詳細表示
        for i, company in enumerate(companies[:3]):
            print(f"\n📊 企業 {i+1}: {company.get('企業名', 'N/A')}")
            print(f"  企業概要: {company.get('企業概要', 'N/A')[:100]}{'...' if len(company.get('企業概要', '')) > 100 else ''}")
            print(f"  企業URL: {company.get('企業URL', 'N/A')}")
            print(f"  住所: {company.get('住所', 'N/A')}")
            print(f"  設立年度: {company.get('設立年度', 'N/A')}")
            print(f"  代表者名: {company.get('代表者名', 'N/A')}")
            print(f"  資本金: {company.get('資本金', 'N/A')}")
        
        print("\n" + "="*60)
        
        # 成功統計
        with_url_count = sum(1 for c in companies if c.get('企業URL') != 'N/A')
        with_address_count = sum(1 for c in companies if c.get('住所') != 'N/A')
        
        print(f"📈 抽出統計:")
        print(f"  企業URL取得成功: {with_url_count}/{len(companies)} ({with_url_count/len(companies)*100:.1f}%)")
        print(f"  住所取得成功: {with_address_count}/{len(companies)} ({with_address_count/len(companies)*100:.1f}%)")
        
        if with_url_count > 0:
            print("\n🎉 Phase 5 Step 5.1 テスト成功!")
            return True
        else:
            print("\n⚠️ 企業URL取得に失敗しました")
            return False
        
    except Exception as e:
        print(f"❌ テスト実行エラー: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_company_detail_extraction()
    sys.exit(0 if success else 1)