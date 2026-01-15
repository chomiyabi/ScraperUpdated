"""
ページネーション途中開始機能のテストスクリプト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config_manager import get_config, reload_config
from src.logger import get_logger, setup_logging
from src.pagination import get_pagination_manager, get_batch_processor


def test_skip_navigation():
    """スキップナビゲーション機能のテスト"""
    print("=" * 60)
    print("ページネーション途中開始機能テスト")
    print("=" * 60)

    # ロギング設定
    setup_logging()
    logger = get_logger('test_start_page')

    # 設定取得
    config = get_config()
    base_url = config.get('target.base_url')

    # PaginationManagerのインスタンス取得
    pagination_manager = get_pagination_manager()

    # テスト1: 初期化
    print("\n[テスト1] ページネーション初期化")
    if pagination_manager.initialize_pagination(base_url):
        print(f"✅ 初期化成功")
        print(f"  現在のページ: {pagination_manager.current_page}")
        print(f"  次ページURL: {pagination_manager.next_page_url[:80] if pagination_manager.next_page_url else 'なし'}...")
    else:
        print("❌ 初期化失敗")
        return

    # テスト2: ページ3へスキップ
    print("\n[テスト2] ページ3へスキップ")
    target_page = 3

    if pagination_manager.skip_to_page(target_page):
        print(f"✅ ページ{target_page}へのスキップ成功")
        print(f"  現在のページ: {pagination_manager.current_page}")
        print(f"  次ページURL: {pagination_manager.next_page_url[:80] if pagination_manager.next_page_url else 'なし'}...")
    else:
        print(f"❌ ページ{target_page}へのスキップ失敗")
        return

    # テスト3: 現在のページからデータ収集
    print(f"\n[テスト3] ページ{pagination_manager.current_page}からデータ収集")
    from src.scraper import get_basic_scraper
    scraper = get_basic_scraper()

    companies = scraper.scrape_single_page(pagination_manager.current_page_url)
    print(f"✅ {len(companies)}件のデータを取得")

    if companies:
        print(f"\nサンプルデータ（1件目）:")
        sample = companies[0]
        for key, value in sample.items():
            display_value = value[:50] + "..." if isinstance(value, str) and len(value) > 50 else value
            print(f"  {key}: {display_value}")

    print("\n" + "=" * 60)
    print("✅ 全テスト完了")
    print("=" * 60)


def test_batch_processor_with_start_page():
    """BatchProcessorのスキップ機能統合テスト"""
    print("\n\n" + "=" * 60)
    print("BatchProcessor スキップ機能統合テスト")
    print("=" * 60)

    # ロギング設定
    logger = get_logger('test_batch_processor')

    # 設定取得
    config = get_config()
    base_url = config.get('target.base_url')

    # BatchProcessorのインスタンス取得
    batch_processor = get_batch_processor()

    # テスト: ページ2から10件収集
    print("\n[テスト] ページ2から10件収集")
    start_page = 2
    max_items = 10

    companies = batch_processor.process_continuous(base_url, max_items, start_page)

    print(f"\n✅ {len(companies)}件のデータを収集しました")

    if companies:
        print(f"\n最初のデータ:")
        sample = companies[0]
        for key, value in sample.items():
            display_value = value[:50] + "..." if isinstance(value, str) and len(value) > 50 else value
            print(f"  {key}: {display_value}")

    print("\n" + "=" * 60)
    print("✅ BatchProcessor統合テスト完了")
    print("=" * 60)


def main():
    """メインテスト実行"""
    try:
        print("🚀 ページネーション途中開始機能のテストを開始します\n")

        # テスト1: スキップナビゲーション
        test_skip_navigation()

        # テスト2: BatchProcessor統合
        test_batch_processor_with_start_page()

        print("\n\n🎉 すべてのテストが正常に完了しました！")

    except KeyboardInterrupt:
        print("\n\n⚠️ テストが中断されました")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n❌ テスト実行エラー: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
