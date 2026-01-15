"""
修正版main.pyの動作確認テスト
"""

import sys
from pathlib import Path
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_manager import get_config
from src.logger import setup_logging
from src.pagination import get_batch_processor

def test_main_functions():
    """main.py関連機能のテスト"""
    setup_logging()
    
    # 設定テスト
    config = get_config()
    
    # URL上書きテスト
    test_url = "https://biz-maps.com/s/b-inds/55"
    config.config['target']['base_url'] = test_url
    
    print(f"設定URL: {config.get('target.base_url')}")
    
    # BatchProcessor テスト
    batch_processor = get_batch_processor()
    
    try:
        print("BatchProcessorの初期化テスト開始...")
        
        # 1件だけテスト処理
        for i, (companies, has_more) in enumerate(batch_processor.process_with_user_interaction(test_url)):
            print(f"バッチ{i+1}: {len(companies)}件取得")
            
            if companies:
                sample = companies[0]
                company_name = sample.get('企業名', '不明')
                print(f"サンプル企業: {company_name}")
            
            print(f"次のデータ: {'あり' if has_more else 'なし'}")
            
            # 1バッチのみでテスト終了
            print("✅ テスト成功 - 1バッチで正常終了")
            break
            
    except Exception as e:
        print(f"❌ エラー: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_main_functions()