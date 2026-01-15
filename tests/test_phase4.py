"""
Phase 4 CSV出力機能のテスト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config_manager import get_config
from src.logger import setup_logging, get_logger
from src.csv_writer import get_csv_writer
from src.pagination import get_batch_processor


def create_test_data():
    """テスト用の企業データを作成"""
    return [
        {
            '企業名': 'テスト株式会社',
            '業種': 'IT・Web',
            '住所': '東京都渋谷区1-2-3',
            '設立年度': '2020/4',
            '代表者名': '田中太郎',
            '資本金': '1,000万円',
            'オリジナルタグ': '新設法人, IT関連'
        },
        {
            '企業名': 'サンプル商事',
            '業種': '商社・卸売業',
            '住所': '大阪府大阪市北区4-5-6',
            '設立年度': '2019/12',
            '代表者名': '佐藤花子',
            '資本金': '500万円',
            'オリジナルタグ': '商社'
        },
        {
            '企業名': '例示工業',
            '業種': '製造業',
            '住所': '愛知県名古屋市中区7-8-9',
            '設立年度': '2021/1',
            '代表者名': 'N/A',
            '資本金': 'N/A',
            'オリジナルタグ': 'N/A'
        }
    ]


def test_csv_basic_functionality():
    """CSV基本機能のテスト"""
    logger = get_logger('test_phase4.csv')
    
    logger.info("=== CSV基本機能テスト ===")
    
    csv_writer = get_csv_writer()
    test_data = create_test_data()
    
    # データ検証テスト
    logger.info("データ検証テスト:")
    validation_result = csv_writer.validate_data(test_data)
    
    logger.info(f"  検証結果: {'成功' if validation_result['is_valid'] else '失敗'}")
    logger.info(f"  総レコード数: {validation_result['stats']['total_records']}")
    logger.info(f"  有効レコード数: {validation_result['stats']['valid_records']}")
    logger.info(f"  空レコード数: {validation_result['stats']['empty_records']}")
    
    if validation_result['warnings']:
        for warning in validation_result['warnings']:
            logger.warning(f"  警告: {warning}")
    
    # 出力サマリーテスト
    logger.info("\n出力サマリーテスト:")
    summary = csv_writer.get_output_summary(test_data)
    
    logger.info(f"  総件数: {summary['total_count']}")
    logger.info("  フィールド完成度:")
    for field, stats in summary['field_completion'].items():
        logger.info(f"    {field}: {stats['rate']}% ({stats['completed']}/{stats['total']})")
    
    # CSV出力テスト
    logger.info("\nCSV出力テスト:")
    try:
        # 次のファイル番号を取得
        file_number = csv_writer.get_next_file_number()
        logger.info(f"  次のファイル番号: {file_number}")
        
        # メタデータ付きCSV出力
        metadata = {
            'テストバッチ': 'Phase 4 テスト',
            '作成日時': '2025-09-01',
            'データ種別': 'テストデータ'
        }
        
        output_file = csv_writer.write_csv_with_metadata(test_data, file_number, metadata)
        logger.info(f"  CSV出力成功: {output_file}")
        
        # ファイル存在確認
        import os
        if os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            logger.info(f"  ファイルサイズ: {file_size} bytes")
            
            # ファイル内容のサンプル表示
            with open(output_file, 'r', encoding='utf-8-sig') as f:
                lines = f.readlines()[:5]  # 最初の5行
                logger.info("  ファイル内容（最初の5行）:")
                for i, line in enumerate(lines):
                    logger.info(f"    {i+1}: {line.strip()}")
        
    except Exception as e:
        logger.error(f"CSV出力テストエラー: {e}")
        raise


def test_integration_with_real_data():
    """実際のスクレイピングデータとの統合テスト"""
    logger = get_logger('test_phase4.integration')
    
    logger.info("\n=== 実データ統合テスト ===")
    
    config = get_config()
    base_url = config.get('target.base_url')
    
    # 少量の実データを取得
    batch_processor = get_batch_processor()
    
    logger.info("実データ取得中（20件まで）...")
    real_data = batch_processor.pagination_manager.scrape_batch(base_url, 1, 20)
    
    if real_data:
        logger.info(f"実データ取得成功: {len(real_data)}件")
        
        # CSV出力テスト
        csv_writer = get_csv_writer()
        
        try:
            file_number = csv_writer.get_next_file_number()
            metadata = {
                'データ種別': '実スクレイピングデータ',
                '取得URL': f"{base_url}/1",
                '取得件数': len(real_data)
            }
            
            output_file = csv_writer.write_csv_with_metadata(real_data, file_number, metadata)
            logger.info(f"実データCSV出力成功: {output_file}")
            
            # データ品質確認
            summary = csv_writer.get_output_summary(real_data)
            logger.info("実データ品質:")
            for field, stats in summary['field_completion'].items():
                logger.info(f"  {field}: {stats['rate']}%")
            
        except Exception as e:
            logger.error(f"実データCSV出力エラー: {e}")
            raise
    else:
        logger.warning("実データの取得に失敗しました")


def test_file_management():
    """ファイル管理機能のテスト"""
    logger = get_logger('test_phase4.file_mgmt')
    
    logger.info("\n=== ファイル管理機能テスト ===")
    
    csv_writer = get_csv_writer()
    
    # 複数ファイルの作成（既存ファイル確認のため）
    test_data = create_test_data()
    
    logger.info("複数ファイル作成テスト:")
    for i in range(3):
        try:
            file_number = csv_writer.get_next_file_number()
            output_file = csv_writer.write_csv(test_data, file_number)
            logger.info(f"  ファイル {i+1} 作成: {output_file}")
        except Exception as e:
            logger.error(f"ファイル {i+1} 作成エラー: {e}")
    
    # 次のファイル番号確認
    next_number = csv_writer.get_next_file_number()
    logger.info(f"次のファイル番号: {next_number}")
    
    # クリーンアップテスト（テスト用に keep_count=2 に設定）
    logger.info("ファイルクリーンアップテスト:")
    try:
        csv_writer.cleanup_old_files(keep_count=2)
        logger.info("クリーンアップ完了")
    except Exception as e:
        logger.error(f"クリーンアップエラー: {e}")


def main():
    """メインテスト"""
    try:
        setup_logging()
        print("Phase 4 CSV出力機能テストを開始します...\n")
        
        # 基本機能テスト
        test_csv_basic_functionality()
        
        # 実データ統合テスト
        test_integration_with_real_data()
        
        # ファイル管理テスト
        test_file_management()
        
        print("\n" + "=" * 60)
        print("✅ Phase 4 テスト完了")
        print("=" * 60)
        print("CSV出力機能のテストが正常に完了しました。")
        print("出力されたファイルは ./output ディレクトリで確認できます。")
        
    except KeyboardInterrupt:
        print("\nテストが中断されました。")
    except Exception as e:
        logger = get_logger('test_phase4')
        logger.error(f"テストエラー: {e}")
        logger.exception("詳細エラー情報:")


if __name__ == "__main__":
    main()