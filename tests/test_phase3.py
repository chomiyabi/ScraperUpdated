"""
Phase 3 ページネーション機能のテスト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config_manager import get_config
from src.logger import setup_logging, get_logger
from src.pagination import get_pagination_manager, get_batch_processor
from src.interactive import get_interactive_manager


def test_pagination_basic():
    """基本ページネーション機能のテスト"""
    setup_logging()
    logger = get_logger('test_phase3')
    
    logger.info("=== Phase 3 ページネーション基本機能テスト ===")
    
    config = get_config()
    base_url = config.get('target.base_url')
    
    # ページネーション管理のテスト
    pagination_manager = get_pagination_manager()
    
    # URL構築テスト
    test_urls = [
        pagination_manager.build_page_url(base_url, 1),
        pagination_manager.build_page_url(base_url, 2),
        pagination_manager.build_page_url(base_url, 3)
    ]
    
    logger.info("URL構築テスト:")
    for i, url in enumerate(test_urls, 1):
        logger.info(f"  ページ {i}: {url}")
    
    # 最初の3ページのデータを取得してテスト
    logger.info("\n最初の3ページからデータ取得テスト:")
    total_companies = 0
    
    page_generator = pagination_manager.scrape_pages_generator(base_url, 1)
    
    for page_num, companies in enumerate(page_generator, 1):
        if page_num > 3:  # 最初の3ページのみテスト
            break
        
        total_companies += len(companies)
        logger.info(f"ページ {page_num}: {len(companies)}件取得")
        
        if companies:
            # サンプルデータの表示
            sample = companies[0]
            logger.info(f"  サンプル - 企業名: {sample.get('企業名', 'N/A')}")
            logger.info(f"  サンプル - 業種: {sample.get('業種', 'N/A')}")
    
    logger.info(f"\n基本機能テスト完了: 合計 {total_companies} 件取得")
    
    # ステータス確認
    status = pagination_manager.get_current_status()
    logger.info(f"最終ステータス: {status}")


def test_batch_processing():
    """バッチ処理機能のテスト"""
    logger = get_logger('test_phase3.batch')
    
    logger.info("\n=== バッチ処理機能テスト ===")
    
    config = get_config()
    base_url = config.get('target.base_url')
    
    batch_processor = get_batch_processor()
    
    # データ量推定テスト
    logger.info("データ量推定テスト:")
    estimation = batch_processor.estimate_total_pages(base_url, sample_size=2)
    
    logger.info(f"推定結果:")
    logger.info(f"  サンプルページ数: {estimation['sample_pages']}")
    logger.info(f"  平均取得件数: {estimation['average_items_per_page']} 件/ページ")
    logger.info(f"  推定総ページ数: {estimation['estimated_total_pages']}")
    logger.info(f"  推定総データ件数: {estimation['estimated_total_items']}")
    
    # 小規模バッチ取得テスト（50件まで）
    logger.info("\n小規模バッチ取得テスト（50件まで）:")
    companies = batch_processor.pagination_manager.scrape_batch(base_url, 1, 50)
    
    logger.info(f"取得件数: {len(companies)} 件")
    
    if companies:
        # データ品質確認
        fields_with_data = {}
        for company in companies:
            for field, value in company.items():
                if field not in fields_with_data:
                    fields_with_data[field] = 0
                if value != 'N/A':
                    fields_with_data[field] += 1
        
        logger.info("データ品質確認:")
        for field, count in fields_with_data.items():
            rate = (count / len(companies)) * 100
            logger.info(f"  {field}: {rate:.1f}% ({count}/{len(companies)})")


def test_interactive_components():
    """対話機能のコンポーネントテスト（ユーザー入力なし）"""
    logger = get_logger('test_phase3.interactive')
    
    logger.info("\n=== 対話機能コンポーネントテスト ===")
    
    interactive_manager = get_interactive_manager()
    
    # 推定情報表示テスト
    logger.info("推定情報表示テスト:")
    test_estimation = {
        'sample_pages': 3,
        'average_items_per_page': 20.0,
        'estimated_total_pages': 100,
        'estimated_total_items': 2000,
        'sample_data': [
            {'page': 1, 'count': 20},
            {'page': 2, 'count': 20},
            {'page': 3, 'count': 20}
        ]
    }
    
    interactive_manager.show_estimation_info(test_estimation)
    
    # バッチサマリー表示テスト
    logger.info("\nバッチサマリー表示テスト:")
    test_summary = {
        'total_companies': 50,
        'field_summary': {
            '企業名': {'extracted': 50, 'total': 50, 'rate': 100.0},
            '業種': {'extracted': 50, 'total': 50, 'rate': 100.0},
            '住所': {'extracted': 48, 'total': 50, 'rate': 96.0},
            '代表者名': {'extracted': 35, 'total': 50, 'rate': 70.0}
        },
        'sample_data': [{
            '企業名': 'テスト株式会社',
            '業種': 'IT・Web',
            '住所': '東京都渋谷区...',
            '設立年度': '2020/4'
        }]
    }
    
    interactive_manager.show_batch_summary(test_summary)
    
    logger.info("\n対話機能コンポーネントテスト完了")


def main():
    """メインテスト"""
    try:
        print("Phase 3 ページネーション機能テストを開始します...\n")
        
        # 基本機能テスト
        test_pagination_basic()
        
        # バッチ処理テスト
        test_batch_processing()
        
        # 対話機能テスト
        test_interactive_components()
        
        print("\n" + "=" * 60)
        print("✅ Phase 3 テスト完了")
        print("=" * 60)
        print("すべてのテストが正常に完了しました。")
        print("実際の対話処理をテストするには、`python main.py` を実行してください。")
        
    except KeyboardInterrupt:
        print("\nテストが中断されました。")
    except Exception as e:
        logger = get_logger('test_phase3')
        logger.error(f"テストエラー: {e}")
        logger.exception("詳細エラー情報:")


if __name__ == "__main__":
    main()