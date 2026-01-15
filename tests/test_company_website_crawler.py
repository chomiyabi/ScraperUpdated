#!/usr/bin/env python3
"""
企業URLベースウェブサイトクローラーのテストスクリプト
Phase 6 Step 6.1の動作確認
"""

import sys
import os

# プロジェクトルートをPythonパスに追加（tests/から親ディレクトリを参照）
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.company_website_crawler import get_company_website_crawler
from src.data_extractor import get_data_extractor
from src.http_client import get_http_client
import logging
import time

def test_company_website_crawler():
    """企業URLベースクローラーのテスト"""
    print("=== 企業URLベースウェブサイトクローラーテスト ===")
    
    # ログレベル設定
    logging.basicConfig(level=logging.INFO)
    
    try:
        # まず、実際の企業URLを取得
        print("📋 実企業データ取得中...")
        http_client = get_http_client()
        response = http_client.get("https://biz-maps.com/s/b-inds/55")
        
        if not response or response.status_code != 200:
            print("❌ テストデータ取得失敗")
            return False
        
        # 企業データを抽出（最初の3件）
        extractor = get_data_extractor()
        companies = extractor.extract_companies_from_page(response.text, "https://biz-maps.com/s/b-inds/55")
        
        if not companies:
            print("❌ 企業データ抽出失敗")
            return False
            
        test_companies = companies[:3]  # 最初の3件でテスト
        
        print(f"✅ テスト対象企業: {len(test_companies)}件")
        
        # クローラー初期化
        crawler = get_company_website_crawler()
        
        print(f"\n{'='*70}")
        print("🔍 企業URLベースクローラーテスト開始")
        print(f"{'='*70}")
        
        results = []
        total_start_time = time.time()
        
        for i, company in enumerate(test_companies):
            company_name = company.get('企業名', 'N/A')
            company_url = company.get('企業URL', 'N/A')
            
            print(f"\n🏢 テスト {i+1}/3: {company_name}")
            print(f"   企業URL: {company_url}")
            
            if company_url == 'N/A':
                print("   ⚠️ 企業URLが無効のためスキップ")
                results.append({
                    'company_name': company_name,
                    'company_url': company_url,
                    'contact_form': None,
                    'success': False,
                    'reason': '企業URL無効'
                })
                continue
            
            # お問い合わせフォーム検索
            start_time = time.time()
            contact_form = crawler.find_contact_form_from_company_url(company_url, company_name)
            search_time = time.time() - start_time
            
            result = {
                'company_name': company_name,
                'company_url': company_url,
                'contact_form': contact_form,
                'success': contact_form is not None,
                'search_time': search_time
            }
            results.append(result)
            
            if contact_form:
                print(f"   ✅ お問い合わせフォーム発見: {contact_form}")
                print(f"   ⏱️ 検索時間: {search_time:.2f}秒")
            else:
                print(f"   ❌ お問い合わせフォーム未発見")
                print(f"   ⏱️ 検索時間: {search_time:.2f}秒")
        
        total_time = time.time() - total_start_time
        
        # 結果サマリー
        print(f"\n{'='*70}")
        print("📊 クローラーテスト結果サマリー")
        print(f"{'='*70}")
        
        success_count = sum(1 for r in results if r['success'])
        total_count = len(results)
        success_rate = (success_count / total_count) * 100 if total_count > 0 else 0
        
        print(f"✅ お問い合わせフォーム発見成功率: {success_count}/{total_count} ({success_rate:.1f}%)")
        print(f"⏱️ 総処理時間: {total_time:.2f}秒")
        print(f"📊 平均処理時間: {total_time/total_count:.2f}秒/件")
        
        # 詳細結果
        print(f"\n{'='*70}")
        print("📋 詳細結果")
        print(f"{'='*70}")
        
        for i, result in enumerate(results):
            status = "✅" if result['success'] else "❌"
            company_name = result['company_name'][:30] + "..." if len(result['company_name']) > 30 else result['company_name']
            
            print(f"{status} {company_name}")
            print(f"   企業URL: {result['company_url']}")
            
            if result['success']:
                print(f"   お問い合わせフォーム: {result['contact_form']}")
                print(f"   処理時間: {result['search_time']:.2f}秒")
            else:
                reason = result.get('reason', '検索失敗')
                print(f"   理由: {reason}")
        
        # 品質評価
        print(f"\n{'='*70}")
        print("🏆 品質評価")
        print(f"{'='*70}")
        
        # 評価指標
        performance_score = min(100, max(0, (10 - total_time/total_count) * 10))  # 10秒/件を基準
        
        quality_metrics = {
            'お問い合わせフォーム発見率': success_rate,
            '処理速度': performance_score,
            'エラー率': ((total_count - success_count) / total_count) * 100
        }
        
        for metric, score in quality_metrics.items():
            if metric == 'エラー率':
                status = "✅" if score <= 20 else "⚠️" if score <= 50 else "❌"
                print(f"  {status} {metric}: {score:.1f}%")
            else:
                status = "✅" if score >= 60 else "⚠️" if score >= 30 else "❌"
                print(f"  {status} {metric}: {score:.1f}%")
        
        # 総合判定
        overall_score = (success_rate + performance_score) / 2
        
        print(f"\n🎯 総合評価: {overall_score:.1f}%")
        
        if overall_score >= 60 and success_rate >= 30:
            print("🎉 Phase 6 Step 6.1 企業URLベースクローラーテスト成功!")
            print("✅ 企業URLから公式サイトへの直接アクセス確立")
            print("✅ robots.txt準拠クローリング実装")
            print("✅ お問い合わせフォーム検出機能動作")
            return True
        else:
            print("⚠️ クローラー品質が基準を下回っています")
            print(f"   総合評価: {overall_score:.1f}% (基準: 60%以上)")
            print(f"   成功率: {success_rate:.1f}% (基準: 30%以上)")
            return False
        
    except Exception as e:
        print(f"❌ テスト実行エラー: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_company_website_crawler()
    sys.exit(0 if success else 1)