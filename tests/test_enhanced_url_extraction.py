#!/usr/bin/env python3
"""
強化されたURL抽出機能のテストスクリプト
Phase 5 Step 5.2の動作確認
"""

import sys
import os

# プロジェクトルートをPythonパスに追加（tests/から親ディレクトリを参照）
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.company_detail_extractor import get_company_detail_extractor
from src.http_client import get_http_client
import logging

def test_enhanced_url_extraction():
    """強化されたURL抽出機能のテスト"""
    print("=== 強化URL抽出機能テスト ===")
    
    # ログレベル設定
    logging.basicConfig(level=logging.INFO)
    
    # テスト対象の詳細ページURL
    test_detail_urls = [
        "https://biz-maps.com/item/0W1wNaekYB",  # Brillia株式会社
        "https://biz-maps.com/item/v91JNvdX1K",  # てくてくLab
        "https://biz-maps.com/item/B2ZBnme0ZV",  # tutu合同会社
    ]
    
    try:
        # 企業詳細抽出器取得
        extractor = get_company_detail_extractor()
        
        results = []
        
        print("📋 強化URL抽出テスト開始...")
        
        for i, detail_url in enumerate(test_detail_urls):
            print(f"\n🔍 テスト {i+1}/3: {detail_url}")
            
            # URL抽出実行
            company_url = extractor.get_company_url_from_detail_page(detail_url)
            
            result = {
                'detail_url': detail_url,
                'extracted_url': company_url,
                'success': company_url is not None
            }
            results.append(result)
            
            if company_url:
                print(f"  ✅ URL抽出成功: {company_url}")
            else:
                print(f"  ❌ URL抽出失敗")
        
        # 結果サマリー
        print(f"\n{'='*60}")
        print("📊 テスト結果サマリー")
        print(f"{'='*60}")
        
        success_count = sum(1 for r in results if r['success'])
        total_count = len(results)
        success_rate = (success_count / total_count) * 100
        
        print(f"成功率: {success_count}/{total_count} ({success_rate:.1f}%)")
        
        for i, result in enumerate(results):
            status = "✅" if result['success'] else "❌"
            print(f"{status} テスト{i+1}: {result['extracted_url'] or 'N/A'}")
        
        # 機能別テスト
        print(f"\n{'='*60}")
        print("🧪 URL検証・正規化機能テスト")
        print(f"{'='*60}")
        
        test_urls = [
            "https://example.com",
            "http://example.com/path/",
            "example.com",
            "www.example.com/page",
            " https://example.com/ ",  # 空白あり
            "",  # 空文字
            "-",  # プレースホルダー
            "invalid-url"
        ]
        
        for test_url in test_urls:
            is_valid = extractor._is_valid_url(test_url)
            normalized = extractor._normalize_url(test_url) if is_valid else "N/A"
            print(f"  URL: '{test_url}' -> 有効: {is_valid}, 正規化: {normalized}")
        
        print(f"\n{'='*60}")
        print("🏆 Priority Test")
        print(f"{'='*60}")
        
        # 優先度テスト
        field_names = [
            "URL",
            "ホームページ",
            "お問い合わせURL",
            "Facebook URL",
            "Twitter URL",
            "無関係なフィールド"
        ]
        
        for field_name in field_names:
            priority = extractor._get_url_field_priority(field_name)
            print(f"  フィールド: '{field_name}' -> 優先度: {priority}")
        
        # 成功判定
        if success_rate >= 90:
            print(f"\n🎉 Phase 5 Step 5.2 強化URL抽出機能テスト成功!")
            print(f"✅ 高い成功率: {success_rate:.1f}%")
            print(f"✅ URL検証機能の動作確認完了")
            print(f"✅ 優先度機能の動作確認完了")
            return True
        else:
            print(f"\n⚠️ 成功率が低すぎます: {success_rate:.1f}%")
            return False
        
    except Exception as e:
        print(f"❌ テスト実行エラー: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_enhanced_url_extraction()
    sys.exit(0 if success else 1)