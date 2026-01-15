"""
統合テストスクリプト
フィルタリング機能を含むメインフローをテストする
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


def test_data_flow():
    """データフロー統合テスト"""
    print("\n" + "=" * 60)
    print("統合テスト: フィルタリング機能付きデータフロー")
    print("=" * 60)

    # ログ設定
    setup_logging()
    logger = get_logger(__name__)

    # 設定読み込み
    config = get_config()
    base_url = config.get('target.base_url')

    # インスタンス取得
    batch_processor = get_batch_processor()
    detail_extractor = get_company_detail_extractor()
    company_filter = get_company_filter()
    filter_stats = get_filter_statistics()

    logger.info("統合テスト開始")

    # Step 1: 基本データ収集（少量）
    print("\n【Step 1】基本データ収集")
    print(f"対象URL: {base_url}")
    print("収集目標: 10件")

    all_companies = batch_processor.process_continuous(base_url, max_items=10, start_page=1)

    if not all_companies:
        print("❌ データ収集失敗")
        return False

    print(f"✅ 基本データ収集完了: {len(all_companies)}件")

    # Step 2: 詳細情報抽出とフィルタリング
    print("\n【Step 2】詳細情報抽出とフィルタリング")

    filtered_companies = []

    for i, company in enumerate(all_companies, 1):
        company_name = company.get('企業名', '不明')
        print(f"処理中: {i}/{len(all_companies)} - {company_name}")

        # 詳細ページURLの取得
        detail_url = company.get('detail_url')

        if not detail_url:
            logger.warning(f"詳細ページURLなし: {company_name}")
            filter_stats.add_skipped(['詳細ページURLなし'])
            continue

        try:
            # 詳細情報の抽出
            details = detail_extractor.get_company_details_from_detail_page(detail_url)

            # 企業データに追加
            company['売上'] = details.get('revenue', 'N/A')
            company['従業員数'] = details.get('employees', 'N/A')

            print(f"  売上: {company['売上']}")
            print(f"  従業員数: {company['従業員数']}")

            # フィルタリング実行
            passed, skip_reasons = company_filter.filter_company({
                'name': company_name,
                'revenue': company['売上'],
                'employees': company['従業員数']
            })

            if passed:
                filter_stats.add_passed()
                filtered_companies.append(company)
                print(f"  ✅ フィルタリング通過")
            else:
                filter_stats.add_skipped(skip_reasons)
                print(f"  ❌ フィルタリング不通過: {', '.join(skip_reasons)}")

        except Exception as e:
            logger.error(f"処理エラー ({company_name}): {e}")
            filter_stats.add_skipped([f'処理エラー: {str(e)}'])

    # Step 3: 結果表示
    print("\n【Step 3】結果サマリー")
    print(f"総収集件数: {len(all_companies)}件")
    print(f"フィルタリング通過件数: {len(filtered_companies)}件")

    # 統計情報表示
    filter_stats.print_statistics()

    # サンプルデータ表示
    if filtered_companies:
        print("\n【サンプルデータ】（フィルタリング通過企業）")
        sample = filtered_companies[0]
        print(f"企業名: {sample.get('企業名', 'N/A')}")
        print(f"住所: {sample.get('住所', 'N/A')}")
        print(f"売上: {sample.get('売上', 'N/A')}")
        print(f"従業員数: {sample.get('従業員数', 'N/A')}")
        print(f"業種: {sample.get('業種', 'N/A')}")

    print("\n" + "=" * 60)
    print("✅ 統合テスト完了")
    print("=" * 60 + "\n")

    return True


if __name__ == "__main__":
    try:
        success = test_data_flow()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
