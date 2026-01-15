#!/usr/bin/env python3
"""
リスティングページと詳細ページアクセスの統合テストスクリプト
Phase 5 Step 5.3の動作確認
"""

import sys
import os
import time

# プロジェクトルートをPythonパスに追加（tests/から親ディレクトリを参照）
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.scraper import BasicScraper
from src.data_extractor import get_data_extractor
import logging

def test_integrated_scraping_flow():
    """統合スクレイピングフローのテスト"""
    print("=== 統合スクレイピングフローテスト ===")
    
    # ログレベル設定
    logging.basicConfig(level=logging.INFO)
    
    # テスト用URL（少数件で）
    test_url = "https://biz-maps.com/s/b-inds/55"
    
    try:
        # スクレイパー初期化
        scraper = BasicScraper()
        
        print(f"📡 統合フローテスト開始: {test_url}")
        start_time = time.time()
        
        # 統合スクレイピング実行
        companies = scraper.scrape_single_page(test_url)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        if not companies:
            print("❌ 企業データ抽出失敗")
            return False
        
        # 結果詳細分析
        print(f"\n✅ 企業データ抽出成功: {len(companies)}件")
        print(f"⏱️ 処理時間: {processing_time:.2f}秒")
        print(f"📊 平均処理時間: {processing_time/len(companies):.2f}秒/件")
        
        print(f"\n{'='*70}")
        print("📋 抽出データサンプル (最初の3件)")
        print(f"{'='*70}")
        
        # フィールド統計
        field_stats = {
            '企業名': 0, '企業URL': 0, '企業概要': 0, '住所': 0,
            '設立年度': 0, '代表者名': 0, '資本金': 0
        }
        
        # 最初の3件を詳細表示
        for i, company in enumerate(companies[:3]):
            print(f"\n📊 企業 {i+1}:")
            for field, value in company.items():
                if field in field_stats and value != 'N/A':
                    field_stats[field] += 1
                
                # 表示用に値を短縮
                display_value = value
                if isinstance(value, str) and len(value) > 80:
                    display_value = value[:80] + '...'
                
                print(f"  {field}: {display_value}")
        
        # 全データの統計を計算
        for company in companies:
            for field in field_stats:
                if company.get(field, 'N/A') != 'N/A':
                    if field not in [c.get(field) for c in companies[:3]]:  # 既にカウント済みでない場合
                        field_stats[field] += 1
        
        # フィールド統計の正確な計算
        field_stats = {}
        for field in ['企業名', '企業URL', '企業概要', '住所', '設立年度', '代表者名', '資本金']:
            field_stats[field] = sum(1 for c in companies if c.get(field, 'N/A') != 'N/A')
        
        print(f"\n{'='*70}")
        print("📈 フィールド取得統計")
        print(f"{'='*70}")
        
        total_companies = len(companies)
        for field, count in field_stats.items():
            percentage = (count / total_companies) * 100
            print(f"  {field}: {count}/{total_companies} ({percentage:.1f}%)")
        
        # 品質評価
        print(f"\n{'='*70}")
        print("🏆 統合フロー品質評価")
        print(f"{'='*70}")
        
        # 重要メトリクス
        url_success_rate = (field_stats['企業URL'] / total_companies) * 100
        company_name_rate = (field_stats['企業名'] / total_companies) * 100
        description_rate = (field_stats['企業概要'] / total_companies) * 100
        
        quality_scores = {
            '企業名抽出率': company_name_rate,
            '企業URL抽出率': url_success_rate,
            '企業概要抽出率': description_rate,
            '処理速度': min(100, (5.0 - processing_time/len(companies)) * 20)  # 5秒/件を基準
        }
        
        for metric, score in quality_scores.items():
            status = "✅" if score >= 90 else "⚠️" if score >= 70 else "❌"
            print(f"  {status} {metric}: {score:.1f}%")
        
        # ナビゲーション品質テスト
        print(f"\n{'='*70}")
        print("🧭 ページナビゲーション品質テスト")
        print(f"{'='*70}")
        
        # 詳細ページへのアクセス成功を間接的にチェック
        successful_url_extractions = field_stats['企業URL']
        navigation_success_rate = (successful_url_extractions / total_companies) * 100
        
        print(f"  詳細ページアクセス成功: {successful_url_extractions}/{total_companies} ({navigation_success_rate:.1f}%)")
        
        # 総合評価
        overall_score = sum(quality_scores.values()) / len(quality_scores)
        
        print(f"\n{'='*70}")
        print(f"🎯 総合評価: {overall_score:.1f}%")
        print(f"{'='*70}")
        
        if overall_score >= 85 and url_success_rate >= 90:
            print("🎉 Phase 5 Step 5.3 統合テスト成功!")
            print("✅ リスティング→詳細ページナビゲーション完全統合")
            print("✅ 高品質データ抽出達成")
            print("✅ 処理パフォーマンス良好")
            return True
        else:
            print("⚠️ 統合品質が基準を下回っています")
            print(f"   総合評価: {overall_score:.1f}% (基準: 85%以上)")
            print(f"   URL抽出率: {url_success_rate:.1f}% (基準: 90%以上)")
            return False
        
    except Exception as e:
        print(f"❌ テスト実行エラー: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_integrated_scraping_flow()
    sys.exit(0 if success else 1)