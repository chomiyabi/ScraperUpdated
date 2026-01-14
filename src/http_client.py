"""
HTTPクライアントモジュール
安全で制御されたHTTPリクエストの送信を行う
"""

import time
import requests
from typing import Optional, Dict, Any
from urllib.parse import urljoin, urlparse
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .logger import get_logger
from .config_manager import get_config


class ScrapingHTTPClient:
    """スクレイピング用HTTPクライアント"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.config = get_config()
        self.session = self._create_session()
        self._last_request_time = 0
    
    def _create_session(self) -> requests.Session:
        """HTTPセッションの作成"""
        session = requests.Session()
        
        # User-Agentの設定
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # リトライ設定
        retry_count = self.config.get('target.retry_count', 3)
        retry_strategy = Retry(
            total=retry_count,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"],
            backoff_factor=1
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def _wait_if_needed(self) -> None:
        """必要に応じて待機"""
        wait_time = self.config.get('target.wait_time', 1.0)
        current_time = time.time()
        time_since_last = current_time - self._last_request_time
        
        if time_since_last < wait_time:
            sleep_time = wait_time - time_since_last
            self.logger.debug(f"レート制限のため{sleep_time:.2f}秒待機")
            time.sleep(sleep_time)
    
    def get(self, url: str, **kwargs) -> Optional[requests.Response]:
        """
        GETリクエストの送信
        
        Args:
            url: リクエストURL
            **kwargs: requests.getの追加引数
            
        Returns:
            レスポンスオブジェクトまたはNone（エラー時）
        """
        self._wait_if_needed()
        
        try:
            # timeoutが既にkwargsに含まれていない場合のみデフォルト値を設定
            if 'timeout' not in kwargs:
                kwargs['timeout'] = self.config.get('target.timeout', 30)
            
            self.logger.debug(f"HTTPリクエスト送信: {url}")
            response = self.session.get(url, **kwargs)
            
            self._last_request_time = time.time()
            
            # ステータスコードの確認
            response.raise_for_status()
            
            self.logger.debug(f"HTTPレスポンス受信: {response.status_code} ({len(response.content)} bytes)")
            return response
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"HTTPリクエストエラー ({url}): {e}")
            return None
        except Exception as e:
            self.logger.error(f"予期しないエラー ({url}): {e}")
            return None
    
    def is_valid_url(self, url: str) -> bool:
        """URLの妥当性チェック"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    def build_url(self, base_url: str, path: str = "") -> str:
        """URLの構築"""
        return urljoin(base_url, path)
    
    def close(self):
        """セッションのクローズ"""
        if self.session:
            self.session.close()
            self.logger.debug("HTTPセッションをクローズしました")


# グローバルインスタンス
_http_client: Optional[ScrapingHTTPClient] = None


def get_http_client() -> ScrapingHTTPClient:
    """HTTPクライアントインスタンスを取得（シングルトン）"""
    global _http_client
    if _http_client is None:
        _http_client = ScrapingHTTPClient()
    return _http_client