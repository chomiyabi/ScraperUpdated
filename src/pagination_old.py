"""
ページネーション処理モジュール
複数ページの自動取得と管理を行う
"""

from typing import List, Dict, Any, Optional, Generator, Tuple
import time
from urllib.parse import urljoin

from .scraper import get_basic_scraper
from .logger import get_logger
from .config_manager import get_config


class PaginationManager:
    """ページネーション管理クラス"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.config = get_config()
        self.scraper = get_basic_scraper()
        self.current_page = 0
        self.total_collected = 0
        self.batch_size = self.config.get('app.batch_size', 100)
        
    def build_page_url(self, base_url: str, page_number: int) -> str:
        """ページネーション用URLの構築"""
        # 基本的なパターン: base_url/page_number
        if base_url.endswith('/'):
            return f"{base_url}{page_number}"
        else:
            return f"{base_url}/{page_number}"
    
    def scrape_pages_generator(self, base_url: str, start_page: int = 1) -> Generator[List[Dict[str, Any]], None, None]:
        """
        ページごとにデータを取得するジェネレータ
        
        Args:
            base_url: ベースURL
            start_page: 開始ページ番号
            
        Yields:
            各ページから取得した企業データのリスト
        """
        current_page = start_page
        consecutive_empty_pages = 0
        max_empty_pages = 3  # 連続して空のページが3回続いたら終了
        
        self.logger.info(f"ページネーション開始: {base_url} (開始ページ: {start_page})")
        
        while True:
            page_url = self.build_page_url(base_url, current_page)
            self.logger.info(f"ページ {current_page} を処理中: {page_url}")
            
            try:
                # 単一ページのスクレイピング
                companies = self.scraper.scrape_single_page(page_url)
                
                if companies:
                    consecutive_empty_pages = 0
                    self.current_page = current_page
                    self.total_collected += len(companies)
                    
                    self.logger.info(f"ページ {current_page} 完了: {len(companies)}件取得 (累計: {self.total_collected}件)")
                    yield companies
                else:
                    consecutive_empty_pages += 1
                    self.logger.warning(f"ページ {current_page} でデータが取得できませんでした (連続空ページ: {consecutive_empty_pages})")
                    
                    if consecutive_empty_pages >= max_empty_pages:
                        self.logger.info(f"連続して{max_empty_pages}ページでデータが取得できないため、ページネーション終了")
                        break
                
                current_page += 1
                
                # ページ間のウェイト
                wait_time = self.config.get('target.wait_time', 1.0)
                if wait_time > 0:
                    time.sleep(wait_time)
                
            except Exception as e:
                self.logger.error(f"ページ {current_page} の処理中にエラーが発生: {e}")
                consecutive_empty_pages += 1
                
                if consecutive_empty_pages >= max_empty_pages:
                    self.logger.error(f"連続エラーが{max_empty_pages}回発生したため、処理を中断します")
                    break
                
                current_page += 1
                continue
        
        self.logger.info(f"ページネーション完了: 累計 {self.total_collected} 件のデータを取得")
    
    def scrape_batch(self, base_url: str, start_page: int = 1, max_items: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        指定件数までのデータを一括取得
        
        Args:
            base_url: ベースURL
            start_page: 開始ページ番号
            max_items: 最大取得件数（Noneの場合は無制限）
            
        Returns:
            取得された企業データのリスト
        """
        all_companies = []
        target_items = max_items or self.batch_size
        
        self.logger.info(f"バッチ取得開始: 最大{target_items}件")
        
        for page_companies in self.scrape_pages_generator(base_url, start_page):
            all_companies.extend(page_companies)
            
            # 目標件数に達した場合
            if len(all_companies) >= target_items:
                all_companies = all_companies[:target_items]  # 超過分を切り捨て
                self.logger.info(f"目標件数({target_items}件)に到達したため処理終了")
                break
        
        self.logger.info(f"バッチ取得完了: {len(all_companies)}件のデータを取得")
        return all_companies
    
    def get_current_status(self) -> Dict[str, Any]:
        """現在の処理状況を取得"""
        return {
            'current_page': self.current_page,
            'total_collected': self.total_collected,
            'batch_size': self.batch_size
        }
    
    def reset_status(self):
        """処理状況をリセット"""
        self.current_page = 0
        self.total_collected = 0
        self.logger.debug("ページネーション状況をリセットしました")


class BatchProcessor:
    """100件単位での処理管理クラス"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.config = get_config()
        self.pagination_manager = PaginationManager()
        self.batch_size = self.config.get('app.batch_size', 100)
        # スクレイパーインスタンスを追加
        from .scraper import get_basic_scraper
        self.scraper = get_basic_scraper()
    
    def process_with_user_interaction(self, base_url: str, start_page: int = 1) -> Generator[Tuple[List[Dict[str, Any]], bool], None, None]:
        """
        100件ごとにユーザーとの対話を行いながら処理
        
        Args:
            base_url: ベースURL
            start_page: 開始ページ番号
            
        Yields:
            (企業データリスト, 続行フラグ) のタプル
        """
        current_start_page = start_page
        batch_count = 1
        
        self.logger.info(f"バッチ処理開始: {self.batch_size}件単位での処理")
        
        while True:
            self.logger.info(f"=== バッチ {batch_count} 開始 (ページ {current_start_page}～) ===")
            
            # 100件までのデータを取得
            companies = self.pagination_manager.scrape_batch(
                base_url, 
                current_start_page, 
                self.batch_size
            )
            
            if not companies:
                self.logger.info("取得できるデータがありません。処理を終了します。")
                yield companies, False
                break
            
            self.logger.info(f"バッチ {batch_count} 完了: {len(companies)}件のデータを取得")
            
            # データとともに続行判定をyield
            # 呼び出し元がユーザーに確認を取る
            should_continue = yield companies, len(companies) == self.batch_size
            
            if not should_continue:
                self.logger.info("ユーザーの指示により処理を終了します")
                break
            
            # 次のバッチの準備
            batch_count += 1
            status = self.pagination_manager.get_current_status()
            current_start_page = status['current_page'] + 1
            
            # データが100件未満だった場合（最後のページに到達）
            if len(companies) < self.batch_size:
                self.logger.info("最後のページに到達しました。処理を終了します。")
                break
    
    def estimate_total_pages(self, base_url: str, sample_size: int = 3) -> Dict[str, Any]:
        """
        総ページ数とデータ数の推定
        
        Args:
            base_url: ベースURL
            sample_size: サンプリングするページ数
            
        Returns:
            推定情報の辞書
        """
        self.logger.info(f"総ページ数推定開始: サンプルサイズ {sample_size} ページ")
        
        sample_data = []
        for i in range(1, sample_size + 1):
            page_url = self.pagination_manager.build_page_url(base_url, i)
            companies = self.scraper.scrape_single_page(page_url)
            
            if companies:
                sample_data.append({
                    'page': i,
                    'count': len(companies),
                    'url': page_url
                })
                self.logger.debug(f"サンプルページ {i}: {len(companies)}件")
            else:
                self.logger.debug(f"サンプルページ {i}: データなし")
                break
            
            # サンプリング間のウェイト
            if i < sample_size:
                time.sleep(self.config.get('target.wait_time', 1.0))
        
        if not sample_data:
            return {
                'estimated_total_pages': 0,
                'estimated_total_items': 0,
                'average_items_per_page': 0,
                'sample_pages': 0
            }
        
        avg_per_page = sum(d['count'] for d in sample_data) / len(sample_data)
        
        # 簡易的な推定（実際のサイトによっては調整が必要）
        estimated_total_pages = max(100, len(sample_data) * 10)  # とりあえず最小100ページと仮定
        estimated_total_items = int(estimated_total_pages * avg_per_page)
        
        result = {
            'estimated_total_pages': estimated_total_pages,
            'estimated_total_items': estimated_total_items,
            'average_items_per_page': round(avg_per_page, 1),
            'sample_pages': len(sample_data),
            'sample_data': sample_data
        }
        
        self.logger.info(f"推定結果: 約{estimated_total_pages}ページ, 約{estimated_total_items}件")
        return result


# グローバルインスタンス
_pagination_manager: Optional[PaginationManager] = None
_batch_processor: Optional[BatchProcessor] = None


def get_pagination_manager() -> PaginationManager:
    """ページネーション管理インスタンスを取得（シングルトン）"""
    global _pagination_manager
    if _pagination_manager is None:
        _pagination_manager = PaginationManager()
    return _pagination_manager


def get_batch_processor() -> BatchProcessor:
    """バッチ処理インスタンスを取得（シングルトン）"""
    global _batch_processor
    if _batch_processor is None:
        _batch_processor = BatchProcessor()
    return _batch_processor