"""
データ抽出モジュール
HTMLからの企業情報抽出を行う
"""

from typing import Dict, Any, List, Optional
from bs4 import BeautifulSoup, Tag
import re

from .logger import get_logger
from .config_manager import get_config
from .company_detail_extractor import get_company_detail_extractor


class DataExtractor:
    """データ抽出クラス"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.config = get_config()
        self.selectors = self.config.get_selectors()
    
    def extract_company_data(self, html_content: str, url: str = "") -> Dict[str, Any]:
        """
        HTMLから企業データを抽出
        
        Args:
            html_content: HTMLコンテンツ
            url: 取得元URL（ログ用）
            
        Returns:
            抽出された企業データの辞書
        """
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 基本データ構造
            company_data = {
                '企業名': 'N/A',
                '業種': 'N/A',
                '住所': 'N/A',
                '設立年度': 'N/A',
                '代表者名': 'N/A',
                '資本金': 'N/A',
                'オリジナルタグ': 'N/A'
            }
            
            self.logger.debug(f"データ抽出開始: {url}")
            
            # 各項目の抽出
            company_data['企業名'] = self._extract_company_name(soup)
            company_data['業種'] = self._extract_industry(soup)
            company_data['住所'] = self._extract_address(soup)
            company_data['設立年度'] = self._extract_established_year(soup)
            company_data['代表者名'] = self._extract_representative(soup)
            company_data['資本金'] = self._extract_capital(soup)
            company_data['オリジナルタグ'] = self._extract_tags(soup)
            
            # 抽出結果のログ
            extracted_count = sum(1 for v in company_data.values() if v != 'N/A')
            self.logger.debug(f"データ抽出完了: {extracted_count}/{len(company_data)}項目")
            
            return company_data
            
        except Exception as e:
            self.logger.error(f"データ抽出エラー ({url}): {e}")
            return self._get_empty_data()
    
    def _extract_company_name(self, soup: BeautifulSoup) -> str:
        """企業名の抽出"""
        selector = self.selectors.get('company_name', 'h1.company-name')
        try:
            element = soup.select_one(selector)
            if element:
                name = element.get_text(strip=True)
                if name:
                    self.logger.debug(f"企業名抽出成功: {name}")
                    return name
        except Exception as e:
            self.logger.debug(f"企業名抽出エラー: {e}")
        
        return 'N/A'
    
    def _extract_industry(self, soup: BeautifulSoup) -> str:
        """業種の抽出"""
        selector = self.selectors.get('industry', 'dd.gyoushu')
        try:
            element = soup.select_one(selector)
            if element:
                industry = element.get_text(strip=True)
                if industry:
                    self.logger.debug(f"業種抽出成功: {industry}")
                    return industry
        except Exception as e:
            self.logger.debug(f"業種抽出エラー: {e}")
        
        return 'N/A'
    
    def _extract_address(self, soup: BeautifulSoup) -> str:
        """住所の抽出"""
        selector = self.selectors.get('address', 'dd.address')
        try:
            element = soup.select_one(selector)
            if element:
                address = element.get_text(strip=True)
                if address:
                    self.logger.debug(f"住所抽出成功: {address}")
                    return address
        except Exception as e:
            self.logger.debug(f"住所抽出エラー: {e}")
        
        return 'N/A'
    
    def _extract_table_data(self, soup: BeautifulSoup, keyword: str) -> str:
        """テーブルからのデータ抽出"""
        try:
            # th要素でキーワードを含む要素を検索
            th_elements = soup.find_all('th')
            for th in th_elements:
                if keyword in th.get_text(strip=True):
                    # 対応するtd要素を取得
                    td = th.find_next_sibling('td')
                    if td:
                        value = td.get_text(strip=True)
                        if value:
                            self.logger.debug(f"{keyword}抽出成功: {value}")
                            return value
        except Exception as e:
            self.logger.debug(f"{keyword}抽出エラー: {e}")
        
        return 'N/A'
    
    def _extract_established_year(self, soup: BeautifulSoup) -> str:
        """設立年度の抽出"""
        return self._extract_table_data(soup, '設立')
    
    def _extract_representative(self, soup: BeautifulSoup) -> str:
        """代表者名の抽出"""
        return self._extract_table_data(soup, '代表者')
    
    def _extract_capital(self, soup: BeautifulSoup) -> str:
        """資本金の抽出"""
        return self._extract_table_data(soup, '資本金')
    
    def _extract_tags(self, soup: BeautifulSoup) -> str:
        """オリジナルタグの抽出"""
        selector = self.selectors.get('tags', 'ul.tag-list > li')
        try:
            elements = soup.select(selector)
            if elements:
                tags = [elem.get_text(strip=True) for elem in elements if elem.get_text(strip=True)]
                if tags:
                    tags_str = ', '.join(tags)
                    self.logger.debug(f"タグ抽出成功: {tags_str}")
                    return tags_str
        except Exception as e:
            self.logger.debug(f"タグ抽出エラー: {e}")
        
        return 'N/A'
    
    def _get_empty_data(self) -> Dict[str, str]:
        """空のデータ構造を返す"""
        return {
            '企業名': 'N/A',
            '業種': 'N/A',
            '住所': 'N/A',
            '設立年度': 'N/A',
            '代表者名': 'N/A',
            '資本金': 'N/A',
            'オリジナルタグ': 'N/A'
        }
    
    def extract_companies_from_page(self, html_content: str, url: str = "") -> List[Dict[str, Any]]:
        """
        1ページから複数企業のデータを抽出
        企業名リンクから詳細ページにアクセスして企業URLも取得
        
        Args:
            html_content: HTMLコンテンツ
            url: 取得元URL
            
        Returns:
            企業データのリスト
        """
        try:
            detail_extractor = get_company_detail_extractor()
            
            # 企業名リンクを抽出
            company_links = detail_extractor.extract_company_links_from_page(html_content, url)
            
            self.logger.info(f"ページ内企業数: {len(company_links)} ({url})")
            
            companies = []
            
            for i, (company_name, detail_url, description) in enumerate(company_links):
                try:
                    self.logger.debug(f"企業処理開始 [{i+1}]: {company_name}")
                    
                    # 基本的な企業データ構造を作成
                    company_data = {
                        '企業名': company_name,
                        '業種': 'N/A',
                        '住所': 'N/A',
                        '設立年度': 'N/A',
                        '代表者名': 'N/A',
                        '資本金': 'N/A',
                        'オリジナルタグ': 'N/A',
                        '企業概要': description if description != 'N/A' else 'N/A',
                        'detail_url': detail_url  # フィルタリング用に詳細ページURLを保存
                    }

                    # 詳細ページから企業URLと追加情報を一度に取得（パフォーマンス最適化）
                    company_url, additional_info = self._extract_all_detail_info(detail_url)
                    company_data['企業URL'] = company_url if company_url else 'N/A'
                    
                    if additional_info:
                        company_data.update(additional_info)
                    
                    companies.append(company_data)
                    self.logger.debug(f"企業データ抽出成功 [{i+1}]: {company_name}")
                    
                except Exception as e:
                    self.logger.warning(f"企業データ抽出エラー [{i+1}] ({company_name}): {e}")
                    continue
            
            self.logger.info(f"抽出成功企業数: {len(companies)} / {len(company_links)}")
            return companies
            
        except Exception as e:
            self.logger.error(f"ページ解析エラー ({url}): {e}")
            return []
    
    def _find_company_elements(self, soup: BeautifulSoup) -> List[Tag]:
        """
        企業情報要素の検索
        実際のサイト構造：li.results__item が各企業のコンテナ
        """
        # 実際のサイト構造：li.results__item内に企業名(.results__name)とテーブルが格納
        company_items = soup.select('li.results__item')
        
        if company_items:
            self.logger.debug(f"企業アイテム発見: {len(company_items)}件")
            return company_items
        
        # フォールバック：テーブルベースの検索
        table_selector = self.selectors.get('company_table', 'table')
        tables = soup.select(table_selector)
        
        if tables:
            # 企業情報を含むテーブルをフィルタリング
            company_tables = []
            for table in tables:
                # テーブル内で企業情報らしきキーワードを含むかチェック
                table_text = table.get_text()
                if any(keyword in table_text for keyword in ['業種', '住所', '設立年度']):
                    company_tables.append(table)
            
            if company_tables:
                # 企業テーブルを企業単位でグループ化
                # 基本情報テーブル（業種、住所、設立年度を含む）が各企業の開始点
                company_groups = self._group_company_tables(tables, company_tables)
                
                self.logger.debug(f"企業グループ発見: {len(company_groups)}件")
                return company_groups
        
        # テーブル構造が見つからない場合のフォールバック
        fallback_patterns = [
            'article',
            '.company-item',
            '.company-card',
            '[class*="company"]',
            'div[class*="item"]'
        ]
        
        for pattern in fallback_patterns:
            elements = soup.select(pattern)
            if elements:
                self.logger.debug(f"フォールバック企業要素パターン発見: {pattern} ({len(elements)}件)")
                return elements
        
        # 最終的にページ全体を1企業として扱う
        self.logger.debug("企業要素パターンが見つからないため、ページ全体を1企業として処理")
        return [soup]
    
    def _group_company_tables(self, all_tables: List[Tag], main_tables: List[Tag]) -> List[Tag]:
        """
        企業テーブルをグループ化
        基本情報テーブルとその後続のタグテーブルをセットにする
        """
        company_groups = []
        
        # 簡略化：各基本情報テーブルを個別の企業として扱う
        # 後でオリジナルタグは別途検索する
        for main_table in main_tables:
            company_groups.append(main_table)
        
        return company_groups
    
    def _extract_single_company_from_element(self, element: Tag) -> Dict[str, Any]:
        """単一企業要素からのデータ抽出"""
        company_data = {
            '企業名': 'N/A',
            '業種': 'N/A', 
            '住所': 'N/A',
            '設立年度': 'N/A',
            '代表者名': 'N/A',
            '資本金': 'N/A',
            'オリジナルタグ': 'N/A'
        }
        
        # 各項目を要素内から検索
        try:
            # 企業名の抽出（.results__nameセレクター使用）
            company_name_elem = element.select_one(self.selectors.get('company_name', '.results__name'))
            if company_name_elem:
                company_name = company_name_elem.get_text(strip=True)
                if company_name:
                    company_data['企業名'] = company_name
                    self.logger.debug(f"企業名抽出成功: {company_name}")
            
            # 企業概要の抽出（ページ内のp要素から）
            company_data['企業概要'] = self._extract_company_description_from_element(element, company_data['企業名'])
            
            # テーブルベースの抽出
            company_data['業種'] = self._extract_table_data_from_element(element, '業種')
            company_data['住所'] = self._extract_table_data_from_element(element, '住所')
            company_data['設立年度'] = self._extract_table_data_from_element(element, '設立年度')
            company_data['代表者名'] = self._extract_table_data_from_element(element, '代表者')
            company_data['資本金'] = self._extract_table_data_from_element(element, '資本金')
            company_data['オリジナルタグ'] = self._extract_table_data_from_element(element, 'オリジナルタグ')
            
            # 企業名が見つからない場合の代替手段
            if company_data['企業名'] == 'N/A':
                # テーブルの前にある見出しやリンクから企業名を推定
                # テーブルの親要素や前の要素を確認
                parent = element.parent
                if parent:
                    # 親要素内のリンクや見出しを探す
                    name_candidates = parent.select('a, h1, h2, h3, .company-name, .title')
                    for candidate in name_candidates:
                        candidate_text = candidate.get_text(strip=True)
                        # 企業名らしい文字列をフィルタ（あまりに長すぎたり短すぎたりするものを除外）
                        if candidate_text and 5 <= len(candidate_text) <= 50:
                            # 特定のキーワードを含まない場合は企業名として採用
                            skip_keywords = ['業種', '住所', '設立', '代表者', '資本金', 'ダウンロード', '検索', 'ログイン']
                            if not any(keyword in candidate_text for keyword in skip_keywords):
                                company_data['企業名'] = candidate_text
                                self.logger.debug(f"企業名推定成功: {candidate_text}")
                                break
                
                # まだ見つからない場合は、郵便番号から企業識別子を生成
                if company_data['企業名'] == 'N/A' and company_data['住所'] != 'N/A':
                    address = company_data['住所']
                    # 郵便番号を企業識別子として使用
                    import re
                    zipcode_match = re.search(r'〒\s*(\d{3}-\d{4})', address)
                    if zipcode_match:
                        company_data['企業名'] = f"企業(〒 {zipcode_match.group(1)}...)"
                    else:
                        # 郵便番号がない場合は都道府県名を使用
                        prefecture_match = re.search(r'([都道府県]+[市区町村]+)', address)
                        if prefecture_match:
                            company_data['企業名'] = f"企業({prefecture_match.group(1)}...)"
                        else:
                            company_data['企業名'] = f"企業({address[:15]}...)"
            
        except Exception as e:
            self.logger.debug(f"企業要素解析エラー: {e}")
        
        return company_data
    
    def _extract_table_data_from_element(self, element: Tag, keyword: str) -> str:
        """要素内テーブルからのデータ抽出"""
        try:
            # elementがテーブル自体の場合
            if element.name == 'table':
                th_elements = element.find_all('th')
                for th in th_elements:
                    th_text = th.get_text(strip=True)
                    if keyword in th_text:
                        td = th.find_next_sibling('td')
                        if td:
                            value = td.get_text(strip=True)
                            if value and value != '-':
                                self.logger.debug(f"{keyword}抽出成功: {value}")
                                return value
            
            # elementがコンテナの場合、内部のテーブルを検索
            th_elements = element.find_all('th')
            for th in th_elements:
                th_text = th.get_text(strip=True)
                if keyword in th_text:
                    td = th.find_next_sibling('td')
                    if td:
                        value = td.get_text(strip=True)
                        if value and value != '-':
                            self.logger.debug(f"{keyword}抽出成功: {value}")
                            return value
        except Exception as e:
            self.logger.debug(f"{keyword}抽出エラー: {e}")
        
        return 'N/A'
    
    def _extract_company_description_from_element(self, element: Tag, company_name: str) -> str:
        """要素内から企業概要テキストを抽出"""
        try:
            description_selector = self.selectors.get('company_description', 'p')
            p_elements = element.select(description_selector)
            
            # 企業名を含む長文のp要素を探す
            for p in p_elements:
                text = p.get_text(strip=True)
                # 企業名を含み、50文字以上の説明文を対象とする
                if text and len(text) >= 50 and company_name and company_name != 'N/A':
                    # 企業名から「株式会社」など法人格を除いたベース名でもチェック
                    base_company_name = company_name.replace('株式会社', '').replace('合同会社', '').replace('有限会社', '').strip()
                    if base_company_name in text or company_name in text:
                        # 200文字程度に短縮
                        if len(text) > 200:
                            text = text[:200] + '...'
                        self.logger.debug(f"企業概要抽出成功: {text[:50]}...")
                        return text
            
            # 企業名を含まない場合でも、最も長いp要素を企業概要とみなす
            long_texts = []
            for p in p_elements:
                text = p.get_text(strip=True)
                if text and len(text) >= 50:
                    long_texts.append(text)
            
            if long_texts:
                # 最も長いテキストを選択
                longest_text = max(long_texts, key=len)
                if len(longest_text) > 200:
                    longest_text = longest_text[:200] + '...'
                self.logger.debug(f"企業概要抽出（フォールバック）: {longest_text[:50]}...")
                return longest_text
                
        except Exception as e:
            self.logger.debug(f"企業概要抽出エラー: {e}")
        
        return 'N/A'
    
    def _extract_all_detail_info(self, detail_url: str) -> tuple:
        """
        詳細ページから企業URLと追加情報を一度に取得（最適化版）
        
        Args:
            detail_url: 詳細ページのURL
            
        Returns:
            (企業URL, 追加情報辞書)のタプル
        """
        try:
            from .http_client import get_http_client
            http_client = get_http_client()
            
            response = http_client.get(detail_url)
            if not response or response.status_code != 200:
                return None, None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 一回のHTMLパース処理で企業URLと詳細情報を両方取得
            company_url = None
            additional_info = {}
            
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    th = row.find('th')
                    td = row.find('td')
                    
                    if th and td:
                        th_text = th.get_text(strip=True)
                        td_text = td.get_text(strip=True)
                        
                        if td_text and td_text != '-':
                            # 企業URLの取得
                            if not company_url and th_text == 'URL':
                                from .company_detail_extractor import get_company_detail_extractor
                                extractor = get_company_detail_extractor()
                                if extractor._is_valid_url(td_text):
                                    company_url = extractor._normalize_url(td_text)
                            
                            # 追加情報の取得
                            if '住所' in th_text:
                                additional_info['住所'] = td_text
                            elif '設立年度' in th_text:
                                additional_info['設立年度'] = td_text
                            elif '代表者' in th_text:
                                additional_info['代表者名'] = td_text
                            elif '資本金' in th_text:
                                additional_info['資本金'] = td_text
                            elif '業種' in th_text:
                                additional_info['業種'] = td_text
            
            return company_url, additional_info if additional_info else None
            
        except Exception as e:
            self.logger.debug(f"詳細ページ統合抽出エラー ({detail_url}): {e}")
            return None, None
    
    def _extract_additional_info_from_detail_page(self, detail_url: str) -> Optional[Dict[str, str]]:
        """
        詳細ページから追加情報を抽出（住所、設立年度、代表者名、資本金等）
        
        Args:
            detail_url: 詳細ページのURL
            
        Returns:
            追加情報の辞書 またはNone
        """
        try:
            from .http_client import get_http_client
            http_client = get_http_client()
            
            response = http_client.get(detail_url)
            if not response or response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            additional_info = {}
            
            # テーブルから詳細情報を抽出
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    th = row.find('th')
                    td = row.find('td')
                    
                    if th and td:
                        th_text = th.get_text(strip=True)
                        td_text = td.get_text(strip=True)
                        
                        if td_text and td_text != '-':
                            # フィールドマッピング
                            if '住所' in th_text:
                                additional_info['住所'] = td_text
                            elif '設立年度' in th_text:
                                additional_info['設立年度'] = td_text
                            elif '代表者' in th_text:
                                additional_info['代表者名'] = td_text
                            elif '資本金' in th_text:
                                additional_info['資本金'] = td_text
                            elif '業種' in th_text:
                                additional_info['業種'] = td_text
            
            return additional_info if additional_info else None
            
        except Exception as e:
            self.logger.debug(f"詳細ページ追加情報抽出エラー ({detail_url}): {e}")
            return None


# グローバルインスタンス
_data_extractor: Optional[DataExtractor] = None


def get_data_extractor() -> DataExtractor:
    """データ抽出インスタンスを取得（シングルトン）"""
    global _data_extractor
    if _data_extractor is None:
        _data_extractor = DataExtractor()
    return _data_extractor