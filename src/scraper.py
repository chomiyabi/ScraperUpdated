"""
基本スクレイピング機能モジュール
単一ページからのデータ抽出を行う
"""

from typing import List, Dict, Any, Optional
import time

from .http_client import get_http_client
from .data_extractor import get_data_extractor
from .logger import get_logger
from .config_manager import get_config


class BasicScraper:
    """基本スクレイピングクラス"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.config = get_config()
        self.http_client = get_http_client()
        self.data_extractor = get_data_extractor()
        
    def scrape_single_page(self, url: str) -> List[Dict[str, Any]]:
        """
        単一ページのスクレイピング
        
        Args:
            url: スクレイピング対象URL
            
        Returns:
            抽出された企業データのリスト
        """
        self.logger.info(f"ページスクレイピング開始: {url}")
        
        try:
            # HTMLの取得
            response = self.http_client.get(url)
            if not response:
                self.logger.error(f"HTMLの取得に失敗しました: {url}")
                return []
            
            # 文字エンコーディングの確認・設定
            if response.encoding != 'utf-8':
                response.encoding = response.apparent_encoding or 'utf-8'
                self.logger.debug(f"エンコーディングを設定: {response.encoding}")
            
            # データの抽出
            html_content = response.text
            companies = self.data_extractor.extract_companies_from_page(html_content, url)
            
            self.logger.info(f"ページスクレイピング完了: {len(companies)}件の企業データを抽出")
            return companies
            
        except Exception as e:
            self.logger.error(f"ページスクレイピングエラー ({url}): {e}")
            return []
    
    def test_extraction(self, url: str) -> Dict[str, Any]:
        """
        データ抽出のテスト（デバッグ用）
        
        Args:
            url: テスト対象URL
            
        Returns:
            テスト結果情報
        """
        self.logger.info(f"抽出テスト開始: {url}")
        
        try:
            # HTMLの取得
            response = self.http_client.get(url)
            if not response:
                return {
                    'success': False,
                    'error': 'HTMLの取得に失敗',
                    'companies': [],
                    'html_length': 0
                }
            
            html_content = response.text
            html_length = len(html_content)
            
            self.logger.debug(f"HTML取得成功: {html_length}文字")
            
            # データの抽出
            companies = self.data_extractor.extract_companies_from_page(html_content, url)
            
            # 結果の詳細分析
            result = {
                'success': True,
                'url': url,
                'html_length': html_length,
                'encoding': response.encoding,
                'status_code': response.status_code,
                'companies': companies,
                'company_count': len(companies),
                'extracted_fields': {}
            }
            
            # 各フィールドの抽出成功率を計算
            if companies:
                field_counts = {}
                for company in companies:
                    for field, value in company.items():
                        if field not in field_counts:
                            field_counts[field] = {'total': 0, 'extracted': 0}
                        field_counts[field]['total'] += 1
                        if value != 'N/A':
                            field_counts[field]['extracted'] += 1
                
                for field, counts in field_counts.items():
                    success_rate = (counts['extracted'] / counts['total']) * 100
                    result['extracted_fields'][field] = {
                        'success_rate': success_rate,
                        'extracted': counts['extracted'],
                        'total': counts['total']
                    }
            
            self.logger.info(f"抽出テスト完了: {len(companies)}件の企業データ")
            return result
            
        except Exception as e:
            self.logger.error(f"抽出テストエラー ({url}): {e}")
            return {
                'success': False,
                'error': str(e),
                'companies': [],
                'html_length': 0
            }
    
    def validate_url(self, url: str) -> bool:
        """URLの妥当性検証"""
        if not self.http_client.is_valid_url(url):
            self.logger.error(f"無効なURL形式: {url}")
            return False
        return True
    
    def build_page_url(self, base_url: str, page_number: int) -> str:
        """ページネーション用URLの構築"""
        # 基本的なパターン: base_url/page_number
        if base_url.endswith('/'):
            return f"{base_url}{page_number}"
        else:
            return f"{base_url}/{page_number}"
    
    def get_extraction_summary(self, companies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """抽出結果のサマリー作成"""
        if not companies:
            return {
                'total_companies': 0,
                'field_summary': {},
                'sample_data': []
            }
        
        # フィールドごとの統計
        field_summary = {}
        for company in companies:
            for field, value in company.items():
                if field not in field_summary:
                    field_summary[field] = {'extracted': 0, 'total': 0, 'rate': 0}
                field_summary[field]['total'] += 1
                if value != 'N/A':
                    field_summary[field]['extracted'] += 1
        
        # 成功率の計算
        for field_data in field_summary.values():
            if field_data['total'] > 0:
                field_data['rate'] = round((field_data['extracted'] / field_data['total']) * 100, 1)
        
        return {
            'total_companies': len(companies),
            'field_summary': field_summary,
            'sample_data': companies[:3]  # サンプルとして最初の3件
        }


# グローバルインスタンス
_basic_scraper: Optional[BasicScraper] = None


def get_basic_scraper() -> BasicScraper:
    """基本スクレイパーインスタンスを取得（シングルトン）"""
    global _basic_scraper
    if _basic_scraper is None:
        _basic_scraper = BasicScraper()
    return _basic_scraper