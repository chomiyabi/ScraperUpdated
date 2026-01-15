"""
ページめくり付きフィルタリングのテスト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config_manager import get_config
from src.logger import setup_logging, get_logger
from src.pagination import get_batch_processor
from src.company_detail_extractor import get_company_detail_extractor
from src.company_filter import get_company_filter
from src.filter_statistics import get_filter_statistics
from src.scraper import get_basic_scraper


def test_pagination_with_filtering():
    """ページめくり付きフィルタリングのテスト"""
    print("\n" + "=" * 60)
    print("ページめくり機能テスト")
    print("=" * 60)

    # ログ設定
    setup_logging()
    logger = get_logger(__name__)

    # 設定読み込み
    config = get_config()
    base_url = "https://biz-maps.com/s/b-inds/64"

    # インスタンス取得
    batch_processor = get_batch_processor()
    detail_extractor = get_company_detail_extractor()
    company_filter = get_company_filter()
    filter_stats = get_filter_statistics()
    scraper = get_basic_scraper()

    logger.info("ページめくりテスト開始")

    # ページネーション初期化
    print(f"\n【初期化】")
    print(f"対象URL: {base_url}")

    if not batch_processor.pagination_manager.initialize_pagination(base_url):
        print("❌ ページネーション初期化に失敗")
        return False

    print("✅ ページネーション初期化成功")

    # 最大2ページ処理（テスト用）
    target_items = 2  # フィルタリング後の目標件数
    max_pages = 3
    filtered_companies = []
    all_companies = []

    print(f"\n【目標】フィルタリング後{target_items}件を収集")
    print(f"【制限】最大{max_pages}ページまで処理\n")

    for page_num in range(1, max_pages + 1):
        current_url = batch_processor.pagination_manager.current_page_url
        current_page = batch_processor.pagination_manager.current_page

        print(f"--- ページ {current_page} ---")
        print(f"URL: {current_url}")

        # ページからデータ取得
        companies = scraper.scrape_single_page(current_url)

        if not companies:
            print("  ⚠️ データ取得失敗")
            break

        print(f"  基本データ取得: {len(companies)}件")
        all_companies.extend(companies)

        # 最初の企業のみフィルタリング（時間短縮のため）
        test_company = companies[0]
        company_name = test_company.get('企業名', '不明')
        detail_url = test_company.get('detail_url')

        if detail_url:
            print(f"  テスト企業: {company_name}")

            # 詳細情報抽出
            details = detail_extractor.get_company_details_from_detail_page(detail_url)
            test_company['売上'] = details.get('revenue', 'N/A')
            test_company['従業員数'] = details.get('employees', 'N/A')

            print(f"    売上: {test_company['売上']}")
            print(f"    従業員数: {test_company['従業員数']}")

            # フィルタリング
            passed, skip_reasons = company_filter.filter_company({
                'name': company_name,
                'revenue': test_company['売上'],
                'employees': test_company['従業員数']
            })

            if passed:
                filter_stats.add_passed()
                filtered_companies.append(test_company)
                print(f"    ✅ フィルタリング通過")
            else:
                filter_stats.add_skipped(skip_reasons)
                print(f"    ❌ フィルタリング不通過: {', '.join(skip_reasons)}")

        print(f"  進捗: フィルタリング通過 {len(filtered_companies)}/{target_items}件\n")

        # 目標達成確認
        if len(filtered_companies) >= target_items:
            print(f"🎯 目標達成！ {len(filtered_companies)}件収集しました")
            break

        # 次のページに移動
        if page_num < max_pages:
            if not batch_processor.pagination_manager.move_to_next_page():
                print("  ⚠️ 次のページがありません")
                break
            print(f"  ➡️ 次のページへ移動...")
        else:
            print(f"  ⚠️ 最大ページ数に達しました")

    # 結果サマリー
    print("\n" + "=" * 60)
    print("テスト結果")
    print("=" * 60)
    print(f"処理ページ数: {min(page_num, max_pages)}ページ")
    print(f"基本データ収集: {len(all_companies)}件")
    print(f"フィルタリング通過: {len(filtered_companies)}件")

    # 統計情報
    filter_stats.print_statistics()

    print("\n✅ ページめくり機能テスト完了")
    print("=" * 60 + "\n")

    return True


if __name__ == "__main__":
    try:
        success = test_pagination_with_filtering()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
