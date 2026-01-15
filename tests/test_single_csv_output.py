"""
CSV一括出力機能の統合テスト

テスト項目:
1. 一括出力モードで指定件数が1ファイルに出力される
2. ファイル名が正しい形式（output_{件数}items_{timestamp}.csv）
3. バッチ出力モード（従来）が正常に動作する
4. 後方互換性が保たれている
"""

import os
import sys
import glob
import datetime
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config_manager import get_config
from src.logger import setup_logging, get_logger
from src.pagination import get_batch_processor
from src.csv_writer import get_csv_writer


def cleanup_output_directory():
    """テスト前に出力ディレクトリをクリーンアップ"""
    config = get_config()
    output_dir = config.get('output.directory', './output')

    # CSVファイルを削除
    csv_files = glob.glob(os.path.join(output_dir, "output_*.csv"))
    for csv_file in csv_files:
        try:
            os.remove(csv_file)
            print(f"削除: {csv_file}")
        except Exception as e:
            print(f"削除失敗: {csv_file} - {e}")


def test_single_output_mode():
    """テスト1: 一括出力モード（100件を1ファイルに出力）"""
    logger = get_logger('test.single_output')

    print("\n" + "=" * 60)
    print("テスト1: 一括出力モード（100件を1ファイルに出力）")
    print("=" * 60)

    try:
        # クリーンアップ
        cleanup_output_directory()

        # インスタンス取得
        batch_processor = get_batch_processor()
        csv_writer = get_csv_writer()
        config = get_config()

        # テスト用URL
        base_url = config.get('target.base_url')
        max_items = 100

        print(f"\n📦 {max_items}件を一括収集中...")

        # 一括収集実行
        all_companies = batch_processor.process_continuous(base_url, max_items)

        if not all_companies:
            print("❌ データが収集できませんでした")
            return False

        print(f"✅ データ収集完了: {len(all_companies)}件")

        # CSV一括出力
        output_file = csv_writer.write_single_csv(all_companies, max_items, is_partial=False)

        # 検証
        if not os.path.exists(output_file):
            print(f"❌ 出力ファイルが見つかりません: {output_file}")
            return False

        # ファイル名形式の検証
        filename = os.path.basename(output_file)
        if not filename.startswith("output_") or not filename.endswith(".csv"):
            print(f"❌ ファイル名形式が不正: {filename}")
            return False

        if f"{max_items}items" not in filename:
            print(f"❌ ファイル名に件数が含まれていません: {filename}")
            return False

        # タイムスタンプの確認（YYYYMMDD_HHMMSS形式）
        parts = filename.replace(".csv", "").split("_")
        if len(parts) < 3:
            print(f"❌ ファイル名形式が不正（タイムスタンプなし）: {filename}")
            return False

        # データ件数の確認
        import csv
        with open(output_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            row_count = sum(1 for row in reader)

        if row_count != len(all_companies):
            print(f"❌ CSVの行数が不一致: 期待={len(all_companies)}, 実際={row_count}")
            return False

        print(f"✅ 出力ファイル: {filename}")
        print(f"✅ データ件数: {row_count}件")
        print("✅ テスト1: 成功")

        logger.info(f"テスト1成功: {filename}, {row_count}件")
        return True

    except Exception as e:
        print(f"❌ テスト1失敗: {e}")
        logger.error(f"テスト1エラー: {e}")
        logger.exception("詳細:")
        return False


def test_batch_output_mode():
    """テスト2: バッチ出力モード（従来の100件ごと出力）"""
    logger = get_logger('test.batch_output')

    print("\n" + "=" * 60)
    print("テスト2: バッチ出力モード（従来の100件ごと出力）")
    print("=" * 60)

    try:
        # クリーンアップ
        cleanup_output_directory()

        # インスタンス取得
        batch_processor = get_batch_processor()
        csv_writer = get_csv_writer()
        config = get_config()

        # テスト用URL
        base_url = config.get('target.base_url')

        print(f"\n📦 バッチ処理開始（最大1バッチ）...")

        # バッチ処理実行（1バッチのみ）
        batch_count = 0
        file_number = 1

        for companies, has_more in batch_processor.process_with_user_interaction(base_url):
            batch_count += 1

            # CSV出力
            output_file = csv_writer.write_csv(companies, file_number)
            file_number += 1

            print(f"✅ バッチ{batch_count}出力完了: {os.path.basename(output_file)}")

            # 1バッチのみテスト
            break

        # 検証: output_1.csv が存在するか
        expected_file = os.path.join(config.get('output.directory', './output'), "output_1.csv")

        if not os.path.exists(expected_file):
            print(f"❌ 期待されるファイルが見つかりません: {expected_file}")
            return False

        # ファイル名形式の検証（従来形式）
        filename = os.path.basename(expected_file)
        if filename != "output_1.csv":
            print(f"❌ ファイル名が従来形式ではありません: {filename}")
            return False

        print(f"✅ 出力ファイル: {filename}")
        print("✅ テスト2: 成功")

        logger.info(f"テスト2成功: {filename}")
        return True

    except Exception as e:
        print(f"❌ テスト2失敗: {e}")
        logger.error(f"テスト2エラー: {e}")
        logger.exception("詳細:")
        return False


def test_partial_save():
    """テスト3: 部分保存機能（中断時）"""
    logger = get_logger('test.partial_save')

    print("\n" + "=" * 60)
    print("テスト3: 部分保存機能（中断シミュレーション）")
    print("=" * 60)

    try:
        # クリーンアップ
        cleanup_output_directory()

        # インスタンス取得
        batch_processor = get_batch_processor()
        csv_writer = get_csv_writer()
        config = get_config()

        # テスト用URL
        base_url = config.get('target.base_url')
        max_items = 100

        # 部分的にデータ収集（50件のみ）
        print(f"\n📦 50件のみ収集（中断シミュレーション）...")

        all_companies = []
        for page_companies in batch_processor.pagination_manager.scrape_pages_generator(base_url):
            all_companies.extend(page_companies)
            if len(all_companies) >= 50:
                all_companies = all_companies[:50]
                break

        print(f"✅ データ収集完了: {len(all_companies)}件")

        # 部分保存
        output_file = csv_writer.write_single_csv(all_companies, max_items, is_partial=True)

        # 検証
        if not os.path.exists(output_file):
            print(f"❌ 出力ファイルが見つかりません: {output_file}")
            return False

        # ファイル名に"partial"が含まれているか
        filename = os.path.basename(output_file)
        if "partial" not in filename:
            print(f"❌ ファイル名に'partial'が含まれていません: {filename}")
            return False

        print(f"✅ 部分保存ファイル: {filename}")
        print("✅ テスト3: 成功")

        logger.info(f"テスト3成功: {filename}")
        return True

    except Exception as e:
        print(f"❌ テスト3失敗: {e}")
        logger.error(f"テスト3エラー: {e}")
        logger.exception("詳細:")
        return False


def run_all_tests():
    """全テストを実行"""
    print("\n" + "=" * 60)
    print("CSV一括出力機能 統合テスト")
    print("=" * 60)

    # ログ設定
    setup_logging()

    # テスト実行
    results = {
        "テスト1: 一括出力モード": test_single_output_mode(),
        "テスト2: バッチ出力モード": test_batch_output_mode(),
        "テスト3: 部分保存機能": test_partial_save(),
    }

    # 結果サマリー
    print("\n" + "=" * 60)
    print("テスト結果サマリー")
    print("=" * 60)

    for test_name, result in results.items():
        status = "✅ 成功" if result else "❌ 失敗"
        print(f"{test_name}: {status}")

    # 全体結果
    all_passed = all(results.values())
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ すべてのテストが成功しました")
    else:
        print("❌ 一部のテストが失敗しました")
    print("=" * 60)

    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
