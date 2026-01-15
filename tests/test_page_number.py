"""
ページ番号機能のテスト
"""

import sys
import os

# プロジェクトのルートディレクトリをパスに追加（tests/から親ディレクトリを参照）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pagination import PaginationManager, BatchProcessor
from src.csv_writer import get_csv_writer
from src.logger import get_logger

logger = get_logger(__name__)


def test_page_number_tracking():
    """ページ番号追跡機能のテスト"""
    logger.info("=" * 60)
    logger.info("ページ番号追跡機能テスト開始")
    logger.info("=" * 60)

    # テストURL（実際のサイト）
    test_url = "https://biz-maps.com/s/b-inds/120"

    try:
        # PaginationManagerの初期化
        pagination_manager = PaginationManager()

        # ページネーション初期化
        logger.info(f"テストURL: {test_url}")
        if not pagination_manager.initialize_pagination(test_url):
            logger.error("ページネーション初期化に失敗しました")
            return False

        # 最初の3ページ分のデータを取得してページ番号を確認
        from src.scraper import get_basic_scraper
        scraper = get_basic_scraper()

        all_companies = []
        max_pages = 3
        page_count = 0

        while page_count < max_pages and pagination_manager.has_more_pages:
            current_url = pagination_manager.current_page_url
            current_page_num = pagination_manager.current_page

            logger.info(f"\nページ {current_page_num} を処理中...")

            # ページからデータを取得
            companies = scraper.scrape_single_page(current_url)

            if companies:
                # 各企業データにページ番号を追加
                for company in companies:
                    company['ページ番号'] = current_page_num

                logger.info(f"ページ {current_page_num}: {len(companies)}件のデータを取得")

                # 最初の企業のページ番号を確認
                if companies:
                    first_company = companies[0]
                    logger.info(f"  企業例: {first_company.get('企業名', 'N/A')}")
                    logger.info(f"  ページ番号: {first_company.get('ページ番号', 'N/A')}")

                    # ページ番号が正しく設定されているか確認
                    if first_company.get('ページ番号') == current_page_num:
                        logger.info(f"  ✓ ページ番号が正しく設定されています")
                    else:
                        logger.error(f"  ✗ ページ番号が正しく設定されていません")
                        return False

                all_companies.extend(companies)
                page_count += 1
            else:
                logger.warning(f"ページ {current_page_num}: データが取得できませんでした")

            # 次のページに移動
            if not pagination_manager.move_to_next_page():
                logger.info("次のページがありません")
                break

        logger.info(f"\n総データ件数: {len(all_companies)}件")

        # ページ番号の分布を確認
        page_distribution = {}
        for company in all_companies:
            page_num = company.get('ページ番号', 'N/A')
            page_distribution[page_num] = page_distribution.get(page_num, 0) + 1

        logger.info("\nページ番号分布:")
        for page_num in sorted(page_distribution.keys()):
            count = page_distribution[page_num]
            logger.info(f"  ページ {page_num}: {count}件")

        # CSV出力テスト
        logger.info("\nCSV出力テスト...")
        csv_writer = get_csv_writer()
        output_file = csv_writer.write_csv(all_companies, 999)
        logger.info(f"テストCSVファイル: {output_file}")

        # CSVヘッダーにページ番号が含まれているか確認
        import csv
        with open(output_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            headers = next(reader)
            if 'ページ番号' in headers:
                logger.info("✓ CSVヘッダーに「ページ番号」列が含まれています")
                logger.info(f"  ヘッダー位置: {headers.index('ページ番号') + 1}列目")
            else:
                logger.error("✗ CSVヘッダーに「ページ番号」列が含まれていません")
                return False

            # 最初のデータ行のページ番号を確認
            first_row = next(reader, None)
            if first_row:
                page_num_index = headers.index('ページ番号')
                page_num_value = first_row[page_num_index]
                logger.info(f"  最初のデータ行のページ番号: {page_num_value}")

        logger.info("\n" + "=" * 60)
        logger.info("✓ すべてのテストが成功しました！")
        logger.info("=" * 60)
        return True

    except Exception as e:
        logger.error(f"テスト中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_page_number_tracking()
    sys.exit(0 if success else 1)
