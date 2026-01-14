"""
修正版ページネーション管理モジュール
実際のページネーションリンクを追跡
"""

import time
from typing import Dict, List, Any, Optional, Generator, Tuple
from urllib.parse import urljoin, urlparse, parse_qs
from bs4 import BeautifulSoup

from .config_manager import get_config
from .logger import get_logger
from .http_client import get_http_client


class PaginationManager:
    """実際のページネーションリンクを追跡するページネーション管理"""
    
    def __init__(self):
        self.config = get_config()
        self.logger = get_logger(__name__)
        self.http_client = get_http_client()
        
        # 設定取得
        self.current_page = 1
        self.total_collected = 0
        self.batch_size = self.config.get('app.batch_size', 100)
        self.wait_time = self.config.get('target.wait_time', 1.0)
        
        # ページネーション追跡
        self.current_page_url = None
        self.next_page_url = None
        self.has_more_pages = True
    
    def extract_pagination_links(self, html_content: str, current_url: str) -> Dict[str, Optional[str]]:
        """
        HTMLからページネーションリンクを抽出
        
        Args:
            html_content: HTMLコンテンツ
            current_url: 現在のページURL
            
        Returns:
            ページネーションリンクの辞書
        """
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # ページネーション要素を探す
            pagination_links = soup.select('a.page-link')
            
            if not pagination_links:
                self.logger.info("ページネーションリンクが見つかりません")
                return {
                    'next': None,
                    'previous': None,
                    'current_page': 1,
                    'total_pages': 1
                }
            
            # 現在のページ番号を取得
            current_page_num = self._extract_page_number_from_url(current_url)
            
            # リンクを整理
            links = {}
            page_numbers = []
            
            for link in pagination_links:
                href = link.get('href', '')
                text = link.get_text(strip=True)
                
                if not href:
                    continue
                
                # 絶対URLに変換
                if href.startswith('/'):
                    href = urljoin('https://biz-maps.com', href)
                elif not href.startswith('http'):
                    href = urljoin(current_url, href)
                
                # ページ番号を抽出
                page_num = self._extract_page_number_from_url(href)
                
                if page_num:
                    page_numbers.append(page_num)
                    
                    # 次のページを特定
                    if page_num == current_page_num + 1:
                        links['next'] = href
                    
                    # 前のページを特定
                    if page_num == current_page_num - 1:
                        links['previous'] = href
                
                # 「›」「次」「>」などの次へリンク
                if text in ['›', '次', '>', 'Next', 'next']:
                    links['next'] = href
                
                # 「‹」「前」「<」などの前へリンク
                if text in ['‹', '前', '<', 'Previous', 'prev']:
                    links['previous'] = href
            
            # 統計情報
            links['current_page'] = current_page_num or 1
            links['total_pages'] = max(page_numbers) if page_numbers else 1
            
            self.logger.debug(f"ページネーション解析結果: 現在{links['current_page']}ページ, 総{links['total_pages']}ページ")
            
            return links
            
        except Exception as e:
            self.logger.error(f"ページネーションリンク抽出エラー: {e}")
            return {
                'next': None,
                'previous': None,
                'current_page': 1,
                'total_pages': 1
            }
    
    def _extract_page_number_from_url(self, url: str) -> Optional[int]:
        """URLからページ番号を抽出（pageクエリパラメータのみ）"""
        try:
            parsed = urlparse(url)
            query_params = parse_qs(parsed.query)

            if 'page' in query_params:
                return int(query_params['page'][0])

            # pageパラメータがない場合はページ1とみなす
            return 1

        except (ValueError, IndexError):
            return 1
    
    def initialize_pagination(self, start_url: str) -> bool:
        """
        ページネーションを初期化
        
        Args:
            start_url: 開始URL
            
        Returns:
            初期化成功フラグ
        """
        try:
            self.logger.info(f"ページネーション初期化: {start_url}")
            
            # 最初のページを取得
            response = self.http_client.get(start_url)
            if not response or response.status_code != 200:
                self.logger.error(f"初期ページの取得に失敗: {start_url}")
                return False
            
            # ページネーションリンクを抽出
            links = self.extract_pagination_links(response.text, start_url)
            
            # 初期状態を設定
            self.current_page_url = start_url
            self.next_page_url = links.get('next')
            self.current_page = links.get('current_page', 1)
            self.has_more_pages = self.next_page_url is not None
            
            self.logger.info(f"ページネーション初期化完了: ページ{self.current_page}, 次ページ{'あり' if self.has_more_pages else 'なし'}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"ページネーション初期化エラー: {e}")
            return False
    
    def get_next_page_url(self) -> Optional[str]:
        """次のページのURLを取得"""
        return self.next_page_url if self.has_more_pages else None
    
    def move_to_next_page(self, max_retries: int = 5) -> Optional[str]:
        """
        次のページに移動（リトライ機能強化版）

        Args:
            max_retries: 最大リトライ回数（デフォルト: 5回）

        Returns:
            次のページのURL または None
        """
        if not self.has_more_pages or not self.next_page_url:
            self.logger.info("次のページがありません")
            return None

        retry_count = 0
        consecutive_errors = 0
        max_consecutive_errors = 3  # 連続エラーが3回続いたら終了

        while retry_count < max_retries:
            try:
                self.logger.info(f"次のページに移動: {self.next_page_url} (試行 {retry_count + 1}/{max_retries})")

                # レート制限（リトライ時は待機時間を長くする）
                wait_time = self.wait_time * (1 + retry_count * 0.5)  # リトライ回数に応じて待機時間を延長
                time.sleep(wait_time)

                # 次のページを取得
                response = self.http_client.get(self.next_page_url)
                
                if response and response.status_code == 200:
                    # 成功した場合、連続エラーカウンターをリセット
                    consecutive_errors = 0
                    
                    # ページネーションリンクを更新
                    links = self.extract_pagination_links(response.text, self.next_page_url)

                    # 状態を更新
                    self.current_page_url = self.next_page_url
                    self.next_page_url = links.get('next')
                    self.current_page = links.get('current_page', self.current_page + 1)
                    self.has_more_pages = self.next_page_url is not None

                    self.logger.info(f"ページ移動完了: ページ{self.current_page}")
                    return self.current_page_url
                else:
                    # エラーが発生した場合
                    consecutive_errors += 1
                    retry_count += 1
                    
                    if response:
                        status_code = response.status_code
                        self.logger.warning(f"次のページの取得に失敗 (ステータス: {status_code}): {self.next_page_url} (リトライ {retry_count}/{max_retries})")
                    else:
                        self.logger.warning(f"次のページの取得に失敗 (レスポンスなし): {self.next_page_url} (リトライ {retry_count}/{max_retries})")
                    
                    # 連続エラーが一定回数に達した場合、処理を終了
                    if consecutive_errors >= max_consecutive_errors:
                        self.logger.error(f"連続エラーが{max_consecutive_errors}回発生したため、ページネーションを終了します")
                        self.has_more_pages = False
                        return None
                    
                    # リトライ前に追加の待機時間を設ける（特に504エラーの場合）
                    if retry_count < max_retries:
                        additional_wait = 5 * retry_count  # リトライ回数に応じて待機時間を延長（5秒、10秒、15秒...）
                        self.logger.info(f"{additional_wait}秒待機してからリトライします...")
                        time.sleep(additional_wait)

            except Exception as e:
                consecutive_errors += 1
                retry_count += 1
                self.logger.error(f"ページ移動エラー (試行 {retry_count}/{max_retries}): {e}")
                
                # 連続エラーが一定回数に達した場合、処理を終了
                if consecutive_errors >= max_consecutive_errors:
                    self.logger.error(f"連続エラーが{max_consecutive_errors}回発生したため、ページネーションを終了します")
                    self.has_more_pages = False
                    return None
                
                # リトライ前に追加の待機時間を設ける
                if retry_count < max_retries:
                    additional_wait = 5 * retry_count
                    self.logger.info(f"{additional_wait}秒待機してからリトライします...")
                    time.sleep(additional_wait)

        # 最大リトライ回数に達した場合
        self.logger.error(f"次のページの取得に{max_retries}回失敗したため、ページネーションを終了します: {self.next_page_url}")
        self.has_more_pages = False
        return None

    def skip_to_page(self, target_page: int) -> bool:
        """
        指定ページまでスキップ（データ収集なし）で移動

        Args:
            target_page: 目標ページ番号

        Returns:
            成功フラグ
        """
        if target_page < 1:
            self.logger.error(f"無効なページ番号: {target_page}（1以上を指定してください）")
            return False

        if target_page == 1:
            self.logger.info("開始ページが1なので、スキップは不要です")
            return True

        # 現在のページ番号を確認
        if self.current_page >= target_page:
            self.logger.info(f"既にページ{self.current_page}にいます（目標: ページ{target_page}）")
            return True

        # スキップ処理開始
        pages_to_skip = target_page - self.current_page
        self.logger.info(f"ページ{target_page}まで{pages_to_skip}ページをスキップします（推定時間: 約{pages_to_skip * self.wait_time:.0f}秒）")

        retry_count = 0
        max_retries = 3

        try:
            while self.current_page < target_page:
                # 次のページがあるか確認
                if not self.has_more_pages or not self.next_page_url:
                    self.logger.error(f"ページ{self.current_page}で終端に達しました。指定ページ({target_page})には到達できません")
                    return False

                # 進捗ログ
                self.logger.info(f"ページ{target_page}へスキップ中... 現在: ページ{self.current_page}/{target_page}")

                # レート制限
                time.sleep(self.wait_time)

                # 次のページを取得
                try:
                    response = self.http_client.get(self.next_page_url)
                    if not response or response.status_code != 200:
                        retry_count += 1
                        if retry_count >= max_retries:
                            self.logger.error(f"ページ{self.current_page + 1}の取得に{max_retries}回失敗しました")
                            return False

                        self.logger.warning(f"ページ取得失敗（リトライ {retry_count}/{max_retries}）: {self.next_page_url}")
                        time.sleep(2)  # リトライ前に2秒待機
                        continue

                    # リトライカウンターをリセット
                    retry_count = 0

                    # ページネーションリンクを更新
                    links = self.extract_pagination_links(response.text, self.next_page_url)

                    # 状態を更新
                    self.current_page_url = self.next_page_url
                    self.next_page_url = links.get('next')
                    self.current_page = links.get('current_page', self.current_page + 1)
                    self.has_more_pages = self.next_page_url is not None

                    # 総ページ数が判明している場合は事前チェック
                    total_pages = links.get('total_pages', 0)
                    if total_pages > 0 and target_page > total_pages:
                        self.logger.error(f"指定ページ({target_page})は総ページ数({total_pages})を超えています")
                        return False

                except Exception as e:
                    retry_count += 1
                    if retry_count >= max_retries:
                        self.logger.error(f"ページ{self.current_page + 1}へのスキップ中にエラー: {e}")
                        return False

                    self.logger.warning(f"エラー発生（リトライ {retry_count}/{max_retries}）: {e}")
                    time.sleep(2)
                    continue

            self.logger.info(f"ページ{target_page}に到達しました。データ収集を開始します")
            return True

        except Exception as e:
            self.logger.error(f"スキップ処理中に予期しないエラー: {e}")
            return False
    
    def scrape_pages_generator(self, start_url: str) -> Generator[List[Dict[str, Any]], None, None]:
        """
        ページごとにデータを取得するジェネレータ（修正版）
        
        Args:
            start_url: 開始URL
            
        Yields:
            各ページの企業データリスト
        """
        from .scraper import get_basic_scraper
        
        scraper = get_basic_scraper()
        
        # ページネーション初期化
        if not self.initialize_pagination(start_url):
            self.logger.error("ページネーション初期化に失敗")
            return
        
        consecutive_empty_pages = 0
        max_empty_pages = 3
        
        while True:
            try:
                current_url = self.current_page_url
                
                self.logger.info(f"ページ {self.current_page} を処理中: {current_url}")
                
                # 現在のページからデータを取得
                companies = scraper.scrape_single_page(current_url)

                if companies:
                    # 各企業データにページ番号を追加
                    for company in companies:
                        company['ページ番号'] = self.current_page

                    self.logger.info(f"ページ {self.current_page}: {len(companies)}件のデータを取得")
                    self.total_collected += len(companies)
                    consecutive_empty_pages = 0
                    yield companies
                else:
                    self.logger.warning(f"ページ {self.current_page}: データが取得できませんでした")
                    consecutive_empty_pages += 1
                
                # 連続空ページチェック
                if consecutive_empty_pages >= max_empty_pages:
                    self.logger.error(f"連続{max_empty_pages}ページでデータが空のため、処理を中断")
                    break
                
                # 次のページに移動
                if not self.move_to_next_page():
                    self.logger.info("次のページがないため、処理を完了")
                    break
                    
            except Exception as e:
                self.logger.error(f"ページ {self.current_page} の処理中にエラー: {e}")
                consecutive_empty_pages += 1
                
                if consecutive_empty_pages >= max_empty_pages:
                    self.logger.error(f"連続エラーが{max_empty_pages}回発生したため、処理を中断")
                    break
                
                # エラー時は次のページに移動を試す
                if not self.move_to_next_page():
                    break
        
        self.logger.info(f"ページネーション完了: 累計 {self.total_collected} 件のデータを取得")
    
    def scrape_batch(self, start_url: str, max_items: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        指定件数までのデータを一括取得（修正版）
        
        Args:
            start_url: 開始URL
            max_items: 最大取得件数
            
        Returns:
            取得された企業データのリスト
        """
        all_companies = []
        target_items = max_items or self.batch_size
        
        self.logger.info(f"バッチ取得開始: 最大{target_items}件")
        
        for page_companies in self.scrape_pages_generator(start_url):
            all_companies.extend(page_companies)
            
            # 目標件数に達した場合
            if len(all_companies) >= target_items:
                all_companies = all_companies[:target_items]
                self.logger.info(f"目標件数{target_items}件に到達しました")
                break
        
        self.logger.info(f"バッチ取得完了: {len(all_companies)}件")
        return all_companies


class BatchProcessor:
    """バッチ処理管理（修正版）"""
    
    def __init__(self):
        self.config = get_config()
        self.logger = get_logger(__name__)
        self.pagination_manager = PaginationManager()
        
        # scraper インスタンスを追加
        from .scraper import get_basic_scraper
        self.scraper = get_basic_scraper()
    
    def process_with_user_interaction(self, start_url: str, start_page: int = 1) -> Generator[Tuple[List[Dict[str, Any]], bool], None, None]:
        """
        100件ごとにユーザーとの対話を行いながら処理（修正版・スキップ対応）

        Args:
            start_url: 開始URL
            start_page: 開始ページ番号（デフォルト: 1）

        Yields:
            (企業データのリスト, 次のデータがあるかのフラグ)
        """
        self.logger.info(f"バッチ処理開始: {start_url}")
        if start_page > 1:
            self.logger.info(f"開始ページ: {start_page}")

        # ページネーション初期化
        if not self.pagination_manager.initialize_pagination(start_url):
            self.logger.error("ページネーション初期化に失敗")
            return

        # 開始ページが2以上の場合、スキップ処理を実行
        if start_page > 1:
            self.logger.info(f"ページ{start_page}へスキップします...")
            if not self.pagination_manager.skip_to_page(start_page):
                self.logger.error(f"ページ{start_page}へのスキップに失敗しました")
                return
            self.logger.info(f"ページ{start_page}からデータ収集を開始します")

        batch_companies = []
        consecutive_empty_pages = 0
        max_empty_pages = 3

        try:
            # スキップ後は scrape_pages_generator を使わず、直接データ収集
            while True:
                current_url = self.pagination_manager.current_page_url
                current_page_num = self.pagination_manager.current_page

                self.logger.info(f"ページ {current_page_num} を処理中: {current_url}")

                # 現在のページからデータを取得
                companies = self.scraper.scrape_single_page(current_url)

                if companies:
                    # 各企業データにページ番号を追加
                    for company in companies:
                        company['ページ番号'] = current_page_num

                    self.logger.info(f"ページ {current_page_num}: {len(companies)}件のデータを取得")
                    batch_companies.extend(companies)
                    consecutive_empty_pages = 0
                else:
                    self.logger.warning(f"ページ {current_page_num}: データが取得できませんでした")
                    consecutive_empty_pages += 1

                # 連続空ページチェック
                if consecutive_empty_pages >= max_empty_pages:
                    self.logger.error(f"連続{max_empty_pages}ページでデータが空のため、処理を中断")
                    break

                # 100件に達したら返す
                while len(batch_companies) >= self.pagination_manager.batch_size:
                    batch_to_yield = batch_companies[:self.pagination_manager.batch_size]
                    batch_companies = batch_companies[self.pagination_manager.batch_size:]

                    has_more = self.pagination_manager.has_more_pages or len(batch_companies) > 0

                    self.logger.info(f"バッチ完成: {len(batch_to_yield)}件 (次のデータ: {'あり' if has_more else 'なし'})")
                    yield batch_to_yield, has_more

                # 次のページに移動
                if not self.pagination_manager.move_to_next_page():
                    self.logger.info("次のページがないため、処理を完了")
                    break

            # 残りのデータがある場合
            if batch_companies:
                has_more = self.pagination_manager.has_more_pages
                self.logger.info(f"最終バッチ: {len(batch_companies)}件")
                yield batch_companies, has_more

        except Exception as e:
            self.logger.error(f"バッチ処理中にエラー: {e}")
            # 収集済みデータがあれば返す
            if batch_companies:
                yield batch_companies, False

    def process_continuous(self, start_url: str, max_items: int, start_page: int = 1) -> List[Dict[str, Any]]:
        """
        指定件数まで継続的にデータ収集（一括出力モード・スキップ対応）

        Args:
            start_url: 開始URL
            max_items: 最大収集件数
            start_page: 開始ページ番号（デフォルト: 1）

        Returns:
            収集された全企業データのリスト
        """
        self.logger.info(f"一括収集モード開始: 目標 {max_items} 件")
        if start_page > 1:
            self.logger.info(f"開始ページ: {start_page}")

        # ページネーション初期化
        if not self.pagination_manager.initialize_pagination(start_url):
            self.logger.error("ページネーション初期化に失敗")
            return []

        # 開始ページが2以上の場合、スキップ処理を実行
        if start_page > 1:
            self.logger.info(f"ページ{start_page}へスキップします...")
            if not self.pagination_manager.skip_to_page(start_page):
                self.logger.error(f"ページ{start_page}へのスキップに失敗しました")
                return []
            self.logger.info(f"ページ{start_page}からデータ収集を開始します")

        all_companies = []
        progress_interval = 100  # 進捗ログ出力間隔
        consecutive_empty_pages = 0
        max_empty_pages = 3

        try:
            # スキップ後は scrape_pages_generator を使わず、直接データ収集
            while True:
                current_url = self.pagination_manager.current_page_url
                current_page_num = self.pagination_manager.current_page

                self.logger.info(f"ページ {current_page_num} を処理中: {current_url}")

                # 現在のページからデータを取得
                companies = self.scraper.scrape_single_page(current_url)

                if companies:
                    # 各企業データにページ番号を追加
                    for company in companies:
                        company['ページ番号'] = current_page_num

                    self.logger.info(f"ページ {current_page_num}: {len(companies)}件のデータを取得")
                    all_companies.extend(companies)
                    consecutive_empty_pages = 0
                else:
                    self.logger.warning(f"ページ {current_page_num}: データが取得できませんでした")
                    consecutive_empty_pages += 1

                # 連続空ページチェック
                if consecutive_empty_pages >= max_empty_pages:
                    self.logger.error(f"連続{max_empty_pages}ページでデータが空のため、処理を中断")
                    break

                # 進捗ログを100件ごとに出力
                if len(all_companies) % progress_interval == 0 or len(all_companies) >= max_items:
                    progress = min(len(all_companies), max_items)
                    percentage = (progress / max_items) * 100
                    self.logger.info(f"収集進捗: {progress}/{max_items}件 ({percentage:.1f}%)")

                # 目標件数に達した場合
                if len(all_companies) >= max_items:
                    all_companies = all_companies[:max_items]
                    self.logger.info(f"目標件数 {max_items} 件に到達しました")
                    break

                # 次のページに移動
                if not self.pagination_manager.move_to_next_page():
                    self.logger.info("次のページがないため、処理を完了")
                    break

            self.logger.info(f"一括収集完了: {len(all_companies)} 件を収集")
            return all_companies

        except KeyboardInterrupt:
            self.logger.warning(f"ユーザーによる中断を検出: {len(all_companies)} 件まで収集済み")
            return all_companies
        except Exception as e:
            self.logger.error(f"一括収集中にエラー: {e}")
            return all_companies
    
    def estimate_total_pages(self, start_url: str, sample_size: int = 3) -> Dict[str, Any]:
        """
        データ量を推定（修正版）
        
        Args:
            start_url: ベースURL
            sample_size: サンプルページ数
            
        Returns:
            推定結果
        """
        self.logger.info(f"データ量推定開始: {start_url}")
        
        try:
            # 最初のページでページネーション情報を取得
            response = self.pagination_manager.http_client.get(start_url)
            if not response:
                return {
                    'estimated_total_items': 0,
                    'estimated_total_pages': 0,
                    'sample_pages': [],
                    'items_per_page': 0,
                    'error': 'ページの取得に失敗'
                }
            
            # ページネーション情報を抽出
            links = self.pagination_manager.extract_pagination_links(response.text, start_url)
            total_pages = links.get('total_pages', 1)
            
            # サンプルページでデータ量を確認
            sample_data = []
            companies = self.scraper.scrape_single_page(start_url)

            if companies:
                # 各企業データにページ番号を追加（推定用なのでページ1として記録）
                for company in companies:
                    company['ページ番号'] = 1

                items_per_page = len(companies)
                sample_data.append({
                    'page': 1,
                    'count': items_per_page,
                    'url': start_url
                })
                
                estimated_total_items = items_per_page * total_pages
                
                self.logger.info(f"推定結果: {total_pages}ページ, 約{estimated_total_items}件")
                
                return {
                    'estimated_total_items': estimated_total_items,
                    'estimated_total_pages': total_pages,
                    'sample_pages': sample_data,
                    'items_per_page': items_per_page
                }
            else:
                return {
                    'estimated_total_items': 0,
                    'estimated_total_pages': 0,
                    'sample_pages': [],
                    'items_per_page': 0,
                    'error': 'データが取得できません'
                }
                
        except Exception as e:
            self.logger.error(f"データ量推定エラー: {e}")
            return {
                'estimated_total_items': 0,
                'estimated_total_pages': 0,
                'sample_pages': [],
                'items_per_page': 0,
                'error': str(e)
            }


def get_pagination_manager():
    """修正版ページネーション管理のシングルトン取得"""
    if not hasattr(get_pagination_manager, '_instance'):
        get_pagination_manager._instance = PaginationManager()
    return get_pagination_manager._instance


def get_batch_processor():
    """修正版バッチ処理のシングルトン取得"""
    if not hasattr(get_batch_processor, '_instance'):
        get_batch_processor._instance = BatchProcessor()
    return get_batch_processor._instance