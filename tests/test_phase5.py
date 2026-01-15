"""
Phase 5 外部API連携機能のテスト
"""

import sys
import os
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config_manager import get_config
from src.logger import setup_logging, get_logger
from src.api_client import get_external_api_enricher, GoogleSearchAPI, ContactFormDetector, EmailDetector


def create_test_companies():
    """テスト用企業データを作成"""
    return [
        {
            '企業名': '株式会社メルカリ',
            '業種': 'IT・Web',
            '住所': '東京都港区六本木6-10-1',
            '設立年度': '2013/2',
            '代表者名': '山田進太郎',
            '資本金': '約184億円',
            'オリジナルタグ': 'フリマアプリ, EC'
        },
        {
            '企業名': '楽天グループ株式会社',
            '業種': 'IT・Web',
            '住所': '東京都世田谷区玉川1-14-1',
            '設立年度': '1997/2',
            '代表者名': '三木谷浩史',
            '資本金': '約2,892億円',
            'オリジナルタグ': 'EC, インターネットサービス'
        },
        {
            '企業名': 'テスト架空企業',
            '業種': 'N/A',
            '住所': 'N/A',
            '設立年度': 'N/A',
            '代表者名': 'N/A',
            '資本金': 'N/A',
            'オリジナルタグ': 'N/A'
        }
    ]


def test_google_search_api():
    """Google Search API機能のテスト"""
    logger = get_logger('test_phase5.google_api')
    
    logger.info("=== Google Search API テスト ===")
    
    try:
        google_api = GoogleSearchAPI()
        
        # API利用可能性チェック
        if not google_api.is_available():
            logger.warning("Google Search APIが利用できません（設定を確認してください）")
            print("⚠️ Google Search API未設定 - .envファイルでAPI_KEYとSEARCH_ENGINE_IDを設定してください")
            return False
        
        logger.info("✓ Google Search API利用可能")
        
        # テスト検索
        test_companies = ['株式会社メルカリ', '楽天グループ株式会社']
        
        for company_name in test_companies:
            logger.info(f"企業情報検索テスト: {company_name}")
            
            try:
                overview = google_api.search_company_info(company_name, 'IT・Web')
                
                if overview:
                    logger.info(f"  ✓ 企業概要取得成功: {len(overview)}文字")
                    logger.info(f"  内容: {overview[:100]}...")
                    print(f"✅ {company_name}: 企業概要取得成功")
                else:
                    logger.info(f"  - 企業概要が見つかりませんでした")
                    print(f"ℹ️ {company_name}: 企業概要なし")
                    
            except Exception as e:
                logger.error(f"  ✗ 検索エラー: {e}")
                print(f"❌ {company_name}: 検索エラー")
        
        return True
        
    except Exception as e:
        logger.error(f"Google Search APIテストエラー: {e}")
        print(f"❌ Google Search APIテストエラー: {e}")
        return False


def test_contact_form_detection():
    """お問い合わせフォーム検出のテスト"""
    logger = get_logger('test_phase5.contact_detection')
    
    logger.info("=== お問い合わせフォーム検出テスト ===")
    
    try:
        detector = ContactFormDetector()
        
        # 有名企業でテスト
        test_companies = [
            ('株式会社メルカリ', None),
            ('楽天グループ株式会社', None)
        ]
        
        for company_name, base_url in test_companies:
            logger.info(f"お問い合わせフォーム検索: {company_name}")
            
            try:
                contact_form = detector.find_contact_form(company_name, base_url)
                
                if contact_form:
                    logger.info(f"  ✓ お問い合わせフォーム発見: {contact_form}")
                    print(f"✅ {company_name}: {contact_form}")
                else:
                    logger.info(f"  - お問い合わせフォームが見つかりませんでした")
                    print(f"ℹ️ {company_name}: フォームなし")
                    
            except Exception as e:
                logger.error(f"  ✗ 検索エラー: {e}")
                print(f"❌ {company_name}: 検索エラー")
        
        return True
        
    except Exception as e:
        logger.error(f"お問い合わせフォーム検出テストエラー: {e}")
        print(f"❌ お問い合わせフォーム検出テストエラー: {e}")
        return False


def test_email_detection():
    """メールアドレス検出のテスト"""
    logger = get_logger('test_phase5.email_detection')
    
    logger.info("=== メールアドレス検出テスト ===")
    
    try:
        detector = EmailDetector()
        
        # テスト用URL（公開されている企業サイト）
        test_cases = [
            ('テスト企業', None, 'https://example.com/contact'),
            ('サンプル企業', 'https://example.org', None)
        ]
        
        for company_name, base_url, contact_url in test_cases:
            logger.info(f"メールアドレス検索: {company_name}")
            
            try:
                emails = detector.extract_emails(company_name, contact_url, base_url)
                
                if emails:
                    logger.info(f"  ✓ メールアドレス発見: {len(emails)}件")
                    for email in emails:
                        logger.info(f"    - {email}")
                    print(f"✅ {company_name}: {', '.join(emails)}")
                else:
                    logger.info(f"  - メールアドレスが見つかりませんでした")
                    print(f"ℹ️ {company_name}: メールなし")
                    
            except Exception as e:
                logger.error(f"  ✗ 検索エラー: {e}")
                print(f"❌ {company_name}: 検索エラー")
        
        return True
        
    except Exception as e:
        logger.error(f"メールアドレス検出テストエラー: {e}")
        print(f"❌ メールアドレス検出テストエラー: {e}")
        return False


def test_full_enrichment():
    """統合拡張機能のテスト"""
    logger = get_logger('test_phase5.full_enrichment')
    
    logger.info("=== 統合拡張機能テスト ===")
    
    try:
        enricher = get_external_api_enricher()
        test_companies = create_test_companies()
        
        # 統計情報表示
        stats = enricher.get_enrichment_stats()
        logger.info(f"Google API利用可能: {stats['google_api_available']}")
        logger.info(f"レート制限間隔: {stats['rate_limit_interval']}秒")
        
        print(f"\\n🔍 統合拡張機能テスト開始...")
        print(f"テスト対象: {len(test_companies)}件")
        
        enriched_results = []
        for i, company in enumerate(test_companies, 1):
            company_name = company.get('企業名', '不明')
            logger.info(f"拡張処理: {i}/{len(test_companies)} - {company_name}")
            print(f"  処理中: {i}/{len(test_companies)} - {company_name}")
            
            try:
                enriched = enricher.enrich_company_data(company)
                enriched_results.append(enriched)
                
                # 拡張結果の表示
                overview = enriched.get('企業概要', 'N/A')
                contact_form = enriched.get('お問い合わせフォーム', 'N/A')
                email = enriched.get('メールアドレス', 'N/A')
                
                logger.info(f"  企業概要: {'あり' if overview != 'N/A' else 'なし'}")
                logger.info(f"  お問い合わせフォーム: {'あり' if contact_form != 'N/A' else 'なし'}")
                logger.info(f"  メールアドレス: {'あり' if email != 'N/A' else 'なし'}")
                
                print(f"    概要: {'✓' if overview != 'N/A' else '✗'} "
                      f"フォーム: {'✓' if contact_form != 'N/A' else '✗'} "
                      f"メール: {'✓' if email != 'N/A' else '✗'}")
                
            except Exception as e:
                logger.error(f"拡張処理エラー ({company_name}): {e}")
                print(f"    ❌ エラー: {e}")
                enriched_results.append(enricher._add_empty_fields(company.copy()))
        
        print(f"\\n✅ 統合拡張機能テスト完了: {len(enriched_results)}件処理")
        
        # 結果サマリー
        success_count = sum(1 for r in enriched_results 
                          if any(r.get(field, 'N/A') != 'N/A' 
                                for field in ['企業概要', 'お問い合わせフォーム', 'メールアドレス']))
        
        logger.info(f"拡張成功: {success_count}/{len(enriched_results)}件")
        print(f"📊 拡張成功率: {success_count}/{len(enriched_results)}件 "
              f"({success_count/len(enriched_results)*100:.1f}%)")
        
        return enriched_results
        
    except Exception as e:
        logger.error(f"統合拡張機能テストエラー: {e}")
        print(f"❌ 統合拡張機能テストエラー: {e}")
        return []


def test_csv_output_with_enriched_data():
    """拡張データのCSV出力テスト"""
    logger = get_logger('test_phase5.csv_output')
    
    logger.info("=== 拡張データCSV出力テスト ===")
    
    try:
        from src.csv_writer import get_csv_writer
        
        # 統合拡張テストを実行して拡張データを取得
        enriched_companies = test_full_enrichment()
        
        if not enriched_companies:
            logger.warning("拡張データがないためCSV出力テストをスキップ")
            return False
        
        # CSV出力テスト
        csv_writer = get_csv_writer()
        
        # メタデータ付きCSV出力
        metadata = {
            'テスト種別': 'Phase 5 外部API連携テスト',
            '拡張機能': 'Google Search API, お問い合わせフォーム検出, メール検出',
            'テスト日時': '2025-09-01',
            '処理件数': len(enriched_companies)
        }
        
        file_number = csv_writer.get_next_file_number()
        output_file = csv_writer.write_csv_with_metadata(enriched_companies, file_number, metadata)
        
        logger.info(f"拡張データCSV出力成功: {output_file}")
        print(f"📄 拡張データCSV出力: {os.path.basename(output_file)}")
        
        # 出力データの確認
        if os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"   ファイルサイズ: {file_size} bytes")
            
            # ファイル内容のサンプル表示
            with open(output_file, 'r', encoding='utf-8-sig') as f:
                lines = f.readlines()[:3]  # ヘッダー + データ2行
                print("   出力内容（サンプル）:")
                for i, line in enumerate(lines):
                    print(f"     {i+1}: {line.strip()}")
        
        return True
        
    except Exception as e:
        logger.error(f"拡張データCSV出力テストエラー: {e}")
        print(f"❌ 拡張データCSV出力テストエラー: {e}")
        return False


def main():
    """メインテスト"""
    try:
        setup_logging()
        print("Phase 5 外部API連携機能テストを開始します...\\n")
        
        # 設定確認
        config = get_config()
        if config.is_api_configured():
            print("✅ Google Search API設定確認済み")
        else:
            print("⚠️ Google Search API未設定 - テストは制限的に実行されます")
        
        print("\\n" + "="*60)
        
        # 個別機能テスト
        print("\\n1️⃣ Google Search APIテスト")
        test_google_search_api()
        
        print("\\n2️⃣ お問い合わせフォーム検出テスト")
        test_contact_form_detection()
        
        print("\\n3️⃣ メールアドレス検出テスト")
        test_email_detection()
        
        print("\\n4️⃣ 統合拡張機能テスト")
        test_full_enrichment()
        
        print("\\n5️⃣ 拡張データCSV出力テスト")
        test_csv_output_with_enriched_data()
        
        print("\\n" + "="*60)
        print("✅ Phase 5 テスト完了")
        print("="*60)
        print("外部API連携機能のテストが完了しました。")
        print("実際の使用時は --enable-api オプションを使用してください。")
        print("例: python main.py --enable-api")
        
    except KeyboardInterrupt:
        print("\\nテストが中断されました。")
    except Exception as e:
        logger = get_logger('test_phase5')
        logger.error(f"テストエラー: {e}")
        logger.exception("詳細エラー情報:")


if __name__ == "__main__":
    main()