"""
修正版ページネーション機能のテスト
"""

import sys
from pathlib import Path
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_manager import get_config
from src.logger import setup_logging, get_logger
from src.pagination import get_batch_processor, get_pagination_manager

def test_pagination_extraction():
    """ページネーション抽出機能のテスト"""
    logger = get_logger('test_pagination.extract')
    
    logger.info("=== ページネーション抽出テスト ===")
    
    pagination_manager = get_pagination_manager()
    
    # テストURL
    test_url = "https://biz-maps.com/s/b-inds/55"
    
    # ページネーション初期化テスト
    logger.info(f"初期化テスト: {test_url}")
    
    try:
        success = pagination_manager.initialize_pagination(test_url)
        
        if success:
            logger.info("✅ ページネーション初期化成功")
            logger.info(f"  現在のページ: {pagination_manager.current_page}")
            logger.info(f"  現在のURL: {pagination_manager.current_page_url}")
            logger.info(f"  次のページURL: {pagination_manager.next_page_url}")
            logger.info(f"  次ページ有無: {pagination_manager.has_more_pages}")
            
            print("✅ ページネーション初期化成功")
            print(f"📄 現在: ページ{pagination_manager.current_page}")
            print(f"🔗 次のページ: {'あり' if pagination_manager.has_more_pages else 'なし'}")
            
            if pagination_manager.next_page_url:
                print(f"   URL: {pagination_manager.next_page_url[:100]}...")
            
        else:
            logger.error("❌ ページネーション初期化失敗")
            print("❌ ページネーション初期化失敗")
        
        return success
        
    except Exception as e:
        logger.error(f"ページネーション初期化エラー: {e}")
        print(f"❌ エラー: {e}")
        return False

def test_single_page_transition():
    """単一ページ遷移のテスト"""
    logger = get_logger('test_pagination.transition')
    
    logger.info("=== ページ遷移テスト ===")
    
    pagination_manager = get_pagination_manager()
    
    # 初期化
    test_url = "https://biz-maps.com/s/b-inds/55"
    if not pagination_manager.initialize_pagination(test_url):
        print("❌ 初期化失敗のため、ページ遷移テストをスキップ")
        return False
    
    print(f"🚀 ページ遷移テスト開始")
    print(f"開始ページ: {pagination_manager.current_page}")
    
    try:
        # 次のページに移動
        next_url = pagination_manager.move_to_next_page()
        
        if next_url:
            logger.info("✅ 次ページ遷移成功")
            logger.info(f"  移動後ページ: {pagination_manager.current_page}")
            logger.info(f"  移動後URL: {next_url}")
            
            print(f"✅ ページ{pagination_manager.current_page}に移動成功")
            print(f"🔗 さらに次のページ: {'あり' if pagination_manager.has_more_pages else 'なし'}")
            
            return True
        else:
            logger.warning("⚠️ 次のページに移動できませんでした")
            print("⚠️ 次のページに移動できませんでした")
            return False
            
    except Exception as e:
        logger.error(f"ページ遷移エラー: {e}")
        print(f"❌ ページ遷移エラー: {e}")
        return False

def test_data_estimation():
    """データ量推定のテスト"""
    logger = get_logger('test_pagination.estimation')
    
    logger.info("=== データ量推定テスト ===")
    
    batch_processor = get_batch_processor()
    test_url = "https://biz-maps.com/s/b-inds/55"
    
    print("📊 データ量推定中...")
    
    try:
        estimation = batch_processor.estimate_total_pages(test_url, sample_size=1)
        
        logger.info("推定結果:")
        logger.info(f"  推定総ページ数: {estimation.get('estimated_total_pages', 0)}")
        logger.info(f"  推定総データ数: {estimation.get('estimated_total_items', 0)}")
        logger.info(f"  1ページあたり: {estimation.get('items_per_page', 0)}件")
        
        print("📊 推定結果:")
        print(f"  📑 総ページ数: {estimation.get('estimated_total_pages', 0):,}ページ")
        print(f"  📈 総データ数: {estimation.get('estimated_total_items', 0):,}件")
        print(f"  📄 1ページ当たり: {estimation.get('items_per_page', 0)}件")
        
        if estimation.get('error'):
            print(f"  ⚠️ エラー: {estimation['error']}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"データ量推定エラー: {e}")
        print(f"❌ データ量推定エラー: {e}")
        return False

def test_small_batch():
    """小規模バッチ処理のテスト（2ページ分）"""
    logger = get_logger('test_pagination.batch')
    
    logger.info("=== 小規模バッチ処理テスト ===")
    
    batch_processor = get_batch_processor()
    test_url = "https://biz-maps.com/s/b-inds/55"
    
    print("🔄 小規模バッチ処理テスト（最大40件）")
    
    try:
        # 2ページ分 (約40件) のデータ取得
        batch_count = 0
        total_items = 0
        
        for companies, has_more in batch_processor.process_with_user_interaction(test_url):
            batch_count += 1
            current_batch_size = len(companies)
            total_items += current_batch_size
            
            logger.info(f"バッチ {batch_count}: {current_batch_size}件取得")
            print(f"📦 バッチ{batch_count}: {current_batch_size}件取得")
            
            # サンプルデータ表示
            if companies:
                sample = companies[0]
                company_name = sample.get('企業名', '不明')
                industry = sample.get('業種', '不明')
                print(f"   サンプル: {company_name} ({industry})")
            
            # 2バッチまたは40件で停止
            if batch_count >= 2 or total_items >= 40:
                logger.info("テスト制限により処理を停止")
                print("🛑 テスト制限により処理を停止")
                break
        
        print(f"✅ バッチ処理完了: {batch_count}バッチ、合計{total_items}件")
        return True
        
    except Exception as e:
        logger.error(f"バッチ処理テストエラー: {e}")
        print(f"❌ バッチ処理エラー: {e}")
        return False

def main():
    """メインテスト"""
    try:
        setup_logging()
        print("修正版ページネーション機能テストを開始します...\n")
        
        # 1. ページネーション抽出テスト
        print("1️⃣ ページネーション抽出テスト")
        success1 = test_pagination_extraction()
        
        if not success1:
            print("❌ 基本機能が動作しないため、後続テストをスキップします")
            return
        
        print("\n" + "-"*50 + "\n")
        
        # 2. ページ遷移テスト
        print("2️⃣ ページ遷移テスト")
        success2 = test_single_page_transition()
        
        print("\n" + "-"*50 + "\n")
        
        # 3. データ量推定テスト
        print("3️⃣ データ量推定テスト")
        success3 = test_data_estimation()
        
        print("\n" + "-"*50 + "\n")
        
        # 4. 小規模バッチ処理テスト
        print("4️⃣ 小規模バッチ処理テスト")
        success4 = test_small_batch()
        
        print("\n" + "="*60)
        print("🎯 修正版ページネーションテスト結果")
        print("="*60)
        print(f"1️⃣ ページネーション抽出: {'✅ 成功' if success1 else '❌ 失敗'}")
        print(f"2️⃣ ページ遷移: {'✅ 成功' if success2 else '❌ 失敗'}")
        print(f"3️⃣ データ量推定: {'✅ 成功' if success3 else '❌ 失敗'}")
        print(f"4️⃣ 小規模バッチ処理: {'✅ 成功' if success4 else '❌ 失敗'}")
        
        overall_success = all([success1, success2, success3, success4])
        print(f"\n🏆 総合結果: {'✅ 全テスト成功' if overall_success else '⚠️ 一部失敗'}")
        
        if overall_success:
            print("\n🎉 修正版ページネーション実装が正常に動作しています！")
            print("実際の使用: python main.py --url https://biz-maps.com/s/b-inds/55 --enable-api")
        
    except KeyboardInterrupt:
        print("\nテストが中断されました。")
    except Exception as e:
        logger = get_logger('test_pagination')
        logger.error(f"テストエラー: {e}")
        logger.exception("詳細エラー情報:")

if __name__ == "__main__":
    main()