"""
企業詳細ページアクセス・データ抽出モジュール
企業一覧ページから詳細ページに遷移し、企業URLを取得する
"""

from typing import Dict, Any, List, Optional, Tuple
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse

from .logger import get_logger
from .http_client import get_http_client
from .config_manager import get_config


class CompanyDetailExtractor:
    """企業詳細ページアクセス・データ抽出クラス"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.http_client = get_http_client()
        self.config = get_config()
    
    def extract_company_links_from_page(self, html_content: str, base_url: str) -> List[Tuple[str, str, str]]:
        """
        一覧ページから企業名リンクを抽出
        
        Args:
            html_content: 一覧ページのHTMLコンテンツ
            base_url: 一覧ページのベースURL
            
        Returns:
            (企業名, 詳細ページURL, 企業概要)のタプルのリスト
        """
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            company_links = []
            
            # 企業名リンクを検索
            all_links = soup.find_all('a')
            
            for link in all_links:
                text = link.get_text(strip=True)
                href = link.get('href', '')
                
                # 企業名らしいリンクを特定（法人格を含む）
                if text and self._is_company_name(text) and href:
                    # 相対URLを絶対URLに変換
                    absolute_url = urljoin(base_url, href)
                    
                    # 企業名から余分なテキストを除去
                    clean_company_name = self._clean_company_name(text)
                    
                    # 企業概要も含まれている場合は分離
                    company_name, description = self._separate_name_and_description(clean_company_name)
                    
                    company_links.append((company_name, absolute_url, description))
                    self.logger.debug(f"企業リンク発見: {company_name} -> {absolute_url}")
            
            self.logger.info(f"企業リンク抽出完了: {len(company_links)}件")
            return company_links
            
        except Exception as e:
            self.logger.error(f"企業リンク抽出エラー: {e}")
            return []
    
    def get_company_details_from_detail_page(self, detail_url: str) -> Dict[str, Optional[str]]:
        """
        詳細ページから企業の詳細情報を取得（URL、売上、従業員数）

        Args:
            detail_url: 企業詳細ページのURL

        Returns:
            {'url': 企業URL, 'revenue': 売上, 'employees': 従業員数} の辞書
        """
        result = {
            'url': None,
            'revenue': None,
            'employees': None
        }

        max_retries = 2
        retry_delay = 1.0

        for attempt in range(max_retries):
            try:
                self.logger.debug(f"詳細ページアクセス (試行{attempt+1}/{max_retries}): {detail_url}")

                # 詳細ページのHTMLを取得
                response = self.http_client.get(detail_url)
                if not response or response.status_code != 200:
                    if attempt < max_retries - 1:
                        self.logger.warning(f"詳細ページアクセス失敗 (試行{attempt+1}、再試行): {detail_url} (Status: {response.status_code if response else 'None'})")
                        import time
                        time.sleep(retry_delay)
                        continue
                    else:
                        self.logger.warning(f"詳細ページアクセス失敗 (最終試行): {detail_url} (Status: {response.status_code if response else 'None'})")
                        return result

                soup = BeautifulSoup(response.text, 'html.parser')

                # テーブルから各情報を抽出
                result['url'] = self._extract_url_from_tables(soup)
                result['revenue'] = self._extract_revenue_from_tables(soup)
                result['employees'] = self._extract_employees_from_tables(soup)

                # URLが取得できなかった場合はフォールバック
                if not result['url']:
                    result['url'] = self._extract_url_from_links(soup)

                # URL正規化
                if result['url']:
                    result['url'] = self._normalize_url(result['url'])
                    self.logger.info(f"企業URL取得成功: {result['url']}")
                else:
                    self.logger.warning(f"企業URL取得失敗: {detail_url}")

                # 売上と従業員数のログ
                if result['revenue']:
                    self.logger.info(f"売上取得成功: {result['revenue']}")
                else:
                    self.logger.debug(f"売上取得失敗: {detail_url}")

                if result['employees']:
                    self.logger.info(f"従業員数取得成功: {result['employees']}")
                else:
                    self.logger.debug(f"従業員数取得失敗: {detail_url}")

                return result

            except Exception as e:
                if attempt < max_retries - 1:
                    self.logger.warning(f"詳細ページアクセスエラー (試行{attempt+1}、再試行): {detail_url} - {e}")
                    import time
                    time.sleep(retry_delay)
                    continue
                else:
                    self.logger.error(f"詳細ページアクセスエラー (最終試行): {detail_url} - {e}")
                    return result

        return result

    def get_company_url_from_detail_page(self, detail_url: str) -> Optional[str]:
        """
        詳細ページから企業の公式サイトURLを取得（後方互換性のため保持）

        Args:
            detail_url: 企業詳細ページのURL

        Returns:
            企業の公式サイトURL またはNone
        """
        result = self.get_company_details_from_detail_page(detail_url)
        return result.get('url')
    
    def _is_company_name(self, text: str) -> bool:
        """テキストが企業名かどうかを判定"""
        # 法人格を含むかチェック
        company_suffixes = ['株式会社', '合同会社', '有限会社', '一般社団法人', '一般財団法人', '公益社団法人', '公益財団法人']
        return any(suffix in text for suffix in company_suffixes)
    
    def _clean_company_name(self, text: str) -> str:
        """企業名から余分な情報を除去"""
        # 「キーマン人数0人」などの余分な文字列を除去
        # 企業概要部分も一旦そのまま残す（後で分離）
        return text.strip()
    
    def _separate_name_and_description(self, text: str) -> Tuple[str, str]:
        """企業名と企業概要を分離"""
        try:
            # パターン1: 「企業名キーマン人数X人企業概要」
            pattern1 = r'^(.+?)キーマン人数\d+人(.+)$'
            match = re.search(pattern1, text)
            if match:
                company_name = match.group(1).strip()
                description = match.group(2).strip()
                
                # 企業概要を200文字に制限
                if len(description) > 200:
                    description = description[:200] + '...'
                
                return company_name, description
            
            # パターン2: 法人格で終わる部分を企業名とする
            # 「株式会社ABC何らかの説明文」→「株式会社ABC」と「何らかの説明文」に分離
            company_suffixes = ['株式会社', '合同会社', '有限会社', '一般社団法人', '一般財団法人']
            
            for suffix in company_suffixes:
                if suffix in text:
                    # 法人格の直後で分割
                    parts = text.split(suffix, 1)
                    if len(parts) == 2:
                        company_name = (parts[0] + suffix).strip()
                        description = parts[1].strip()
                        
                        # 企業概要を200文字に制限
                        if len(description) > 200:
                            description = description[:200] + '...'
                        
                        return company_name, description
            
            # 分離できない場合は全体を企業名として扱う
            return text, 'N/A'
            
        except Exception as e:
            self.logger.debug(f"企業名・概要分離エラー: {e}")
            return text, 'N/A'
    
    def _extract_revenue_from_tables(self, soup: BeautifulSoup) -> Optional[str]:
        """テーブルまたはdiv構造から売上高を抽出"""
        try:
            # 方法1: span.th / span.td 構造（divベースのCSSテーブル）
            th_spans = soup.find_all('span', class_='th')

            for th_span in th_spans:
                th_text = th_span.get_text(strip=True)

                # 売上フィールドを特定
                if any(keyword in th_text for keyword in ['売上', '売上高', '売り上げ', '売り上げ高', '年商']):
                    # 対応する span.td を探す（次の兄弟要素）
                    td_span = th_span.find_next_sibling('span', class_='td')

                    if td_span:
                        td_text = td_span.get_text(strip=True)
                        if td_text and td_text not in ['-', 'N/A', '未設定', 'なし', '']:
                            self.logger.debug(f"売上フィールド発見 (span): {th_text} -> {td_text}")
                            return td_text

            # 方法2: 通常のtable構造（フォールバック）
            tables = soup.find_all('table')

            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    th = row.find('th')
                    td = row.find('td')

                    if th and td:
                        th_text = th.get_text(strip=True)
                        td_text = td.get_text(strip=True).strip()

                        # 売上フィールドを特定
                        if td_text and td_text not in ['-', 'N/A', '未設定', 'なし', '']:
                            if any(keyword in th_text for keyword in ['売上', '売上高', '売り上げ', '売り上げ高', '年商']):
                                self.logger.debug(f"売上フィールド発見 (table): {th_text} -> {td_text}")
                                return td_text

            return None

        except Exception as e:
            self.logger.debug(f"売上抽出エラー: {e}")
            return None

    def _extract_employees_from_tables(self, soup: BeautifulSoup) -> Optional[str]:
        """テーブルまたはdiv構造から従業員数を抽出"""
        try:
            # 方法1: span.th / span.td 構造（divベースのCSSテーブル）
            th_spans = soup.find_all('span', class_='th')

            for th_span in th_spans:
                th_text = th_span.get_text(strip=True)

                # 従業員数フィールドを特定
                if any(keyword in th_text for keyword in ['従業員', '従業員数', '社員数', '人員']):
                    # 対応する span.td を探す（次の兄弟要素）
                    td_span = th_span.find_next_sibling('span', class_='td')

                    if td_span:
                        td_text = td_span.get_text(strip=True)
                        if td_text and td_text not in ['-', 'N/A', '未設定', 'なし', '']:
                            self.logger.debug(f"従業員数フィールド発見 (span): {th_text} -> {td_text}")
                            return td_text

            # 方法2: 通常のtable構造（フォールバック）
            tables = soup.find_all('table')

            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    th = row.find('th')
                    td = row.find('td')

                    if th and td:
                        th_text = th.get_text(strip=True)
                        td_text = td.get_text(strip=True).strip()

                        # 従業員数フィールドを特定
                        if td_text and td_text not in ['-', 'N/A', '未設定', 'なし', '']:
                            if any(keyword in th_text for keyword in ['従業員', '従業員数', '社員数', '人員']):
                                self.logger.debug(f"従業員数フィールド発見 (table): {th_text} -> {td_text}")
                                return td_text

            return None

        except Exception as e:
            self.logger.debug(f"従業員数抽出エラー: {e}")
            return None

    def _extract_url_from_tables(self, soup: BeautifulSoup) -> Optional[str]:
        """テーブルからURLフィールドを抽出（優先度に基づく）"""
        try:
            tables = soup.find_all('table')
            found_urls = {}
            
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    th = row.find('th')
                    td = row.find('td')
                    
                    if th and td:
                        th_text = th.get_text(strip=True)
                        td_text = td.get_text(strip=True).strip()
                        
                        # URLフィールドを特定し、優先度を設定
                        if td_text and td_text != '-' and self._is_valid_url(td_text):
                            priority = self._get_url_field_priority(th_text)
                            if priority > 0:
                                found_urls[priority] = {
                                    'field_name': th_text,
                                    'url': td_text
                                }
                                self.logger.debug(f"URLフィールド発見 (優先度{priority}): {th_text} -> {td_text}")
            
            # 最高優先度のURLを返す
            if found_urls:
                highest_priority = min(found_urls.keys())  # 数値が小さいほど高優先度
                selected_url = found_urls[highest_priority]['url']
                field_name = found_urls[highest_priority]['field_name']
                self.logger.debug(f"URL選択: {field_name} -> {selected_url}")
                return selected_url
            
            return None
            
        except Exception as e:
            self.logger.debug(f"テーブルからのURL抽出エラー: {e}")
            return None
    
    def _extract_url_from_links(self, soup: BeautifulSoup) -> Optional[str]:
        """リンク要素からURLを抽出（フォールバック）"""
        try:
            # 外部リンクを探す
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link.get('href', '')
                text = link.get_text(strip=True)
                
                # 企業のホームページらしいリンクを探す
                if self._is_valid_url(href) and self._is_company_website_link(href, text):
                    return href
            
            return None
            
        except Exception as e:
            self.logger.debug(f"リンクからのURL抽出エラー: {e}")
            return None
    
    def _get_url_field_priority(self, field_name: str) -> int:
        """
        URLフィールドの優先度を取得
        数値が小さいほど高優先度（0は対象外）
        
        Args:
            field_name: フィールド名
            
        Returns:
            優先度（1=最高優先度、0=対象外）
        """
        field_lower = field_name.lower()
        
        # 最高優先度：企業の公式サイト
        if field_name == 'URL' or 'ホームページ' in field_name or 'サイト' in field_name:
            return 1
        
        # 2番目：一般的なウェブサイト表記
        elif any(keyword in field_lower for keyword in ['website', 'web', 'ウェブ']):
            return 2
        
        # 3番目：お問い合わせURL（公式サイトが見つからない場合の代替）
        elif 'お問い合わせ' in field_name and 'url' in field_lower:
            return 3
        
        # 4番目：SNSやその他のURL（最後の手段）
        elif any(keyword in field_lower for keyword in ['facebook', 'twitter', 'instagram', 'linkedin']):
            return 4
        
        # 対象外
        return 0
    
    def _is_url_field(self, field_name: str) -> bool:
        """フィールド名がURLフィールドかどうかを判定（後方互換性のため保持）"""
        return self._get_url_field_priority(field_name) > 0
    
    def _is_valid_url(self, url: str) -> bool:
        """URLが有効かどうかを判定（強化版）"""
        try:
            # 空文字やNone、プレースホルダーをチェック
            if not url or url.strip() in ['-', 'N/A', '未設定', 'なし']:
                return False
            
            # 先頭・末尾の空白を除去
            url = url.strip()
            
            # http/httpsスキームがない場合は追加
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # URLの解析
            result = urlparse(url)
            
            # スキームとネットロケーションの存在確認
            if not all([result.scheme, result.netloc]):
                return False
            
            # 有効なスキームの確認
            if result.scheme not in ['http', 'https']:
                return False
            
            # 明らかに無効なドメインパターンを除外
            invalid_patterns = [
                'example.com',
                'localhost',
                '127.0.0.1',
                'test.com',
                'sample.com'
            ]
            
            netloc = result.netloc.lower()
            if any(pattern in netloc for pattern in invalid_patterns):
                return False
            
            # ドメインの基本的な形式確認（少なくとも1つのドットを含む）
            if '.' not in netloc:
                return False
            
            return True
            
        except Exception as e:
            self.logger.debug(f"URL検証エラー ({url}): {e}")
            return False
    
    def _is_company_website_link(self, url: str, text: str) -> bool:
        """リンクが企業のウェブサイトらしいかどうかを判定"""
        # 一般的なSNSやプラットフォームを除外
        excluded_domains = [
            'facebook.com', 'twitter.com', 'instagram.com', 'linkedin.com',
            'youtube.com', 'google.com', 'yahoo.co.jp', 'amazon.co.jp'
        ]
        
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        return not any(excluded_domain in domain for excluded_domain in excluded_domains)
    
    def _normalize_url(self, url: str) -> str:
        """
        URLを正規化
        
        Args:
            url: 正規化対象のURL
            
        Returns:
            正規化されたURL
        """
        try:
            # 先頭・末尾の空白を除去
            url = url.strip()
            
            # http/httpsスキームがない場合は追加
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            # URLの解析と再構築
            parsed = urlparse(url)
            
            # パスの正規化（余分なスラッシュを除去）
            path = parsed.path
            if path and path != '/':
                path = path.rstrip('/')
            
            # 正規化されたURLを構築
            normalized = f"{parsed.scheme}://{parsed.netloc}{path}"
            
            # クエリパラメータがある場合は追加
            if parsed.query:
                normalized += f"?{parsed.query}"
            
            # フラグメントがある場合は追加
            if parsed.fragment:
                normalized += f"#{parsed.fragment}"
            
            return normalized
            
        except Exception as e:
            self.logger.debug(f"URL正規化エラー ({url}): {e}")
            return url  # エラー時は元のURLを返す


# グローバルインスタンス
_company_detail_extractor: Optional[CompanyDetailExtractor] = None


def get_company_detail_extractor() -> CompanyDetailExtractor:
    """企業詳細抽出インスタンスを取得（シングルトン）"""
    global _company_detail_extractor
    if _company_detail_extractor is None:
        _company_detail_extractor = CompanyDetailExtractor()
    return _company_detail_extractor