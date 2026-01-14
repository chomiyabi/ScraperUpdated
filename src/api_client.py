"""
外部API連携クライアント
Google Search API、メール検出、お問い合わせフォーム検出
"""

import re
import time
import requests
from typing import Dict, List, Optional, Any
from googleapiclient.discovery import build
from urllib.parse import urljoin, urlparse

from .config_manager import get_config
from .logger import get_logger
from .http_client import get_http_client
from .multi_ai_manager import MultiAIManager
from .company_website_crawler import get_company_website_crawler


class GoogleSearchAPI:
    """Google Custom Search API クライアント"""
    
    def __init__(self):
        self.config = get_config()
        self.logger = get_logger('api_client.google_search')
        self.service = None
        self.search_engine_id = None
        self._initialize_api()
    
    def _initialize_api(self):
        """Google Search API の初期化"""
        try:
            api_key = self.config.get('api.google_search.api_key')
            search_engine_id = self.config.get('api.google_search.search_engine_id')
            
            if not api_key or not search_engine_id:
                self.logger.warning("Google Search API設定が不完全です")
                return
            
            self.service = build('customsearch', 'v1', developerKey=api_key)
            self.search_engine_id = search_engine_id
            self.logger.info("Google Search API初期化完了")
            
        except Exception as e:
            self.logger.error(f"Google Search API初期化エラー: {e}")
    
    def is_available(self) -> bool:
        """API が利用可能かチェック"""
        return self.service is not None and self.search_engine_id is not None
    
    def search_company_info(self, company_name: str, industry: str = None) -> Optional[str]:
        """
        企業の概要情報を検索
        
        Args:
            company_name: 企業名
            industry: 業種（検索精度向上用）
            
        Returns:
            企業概要情報（テキスト）またはNone
        """
        if not self.is_available():
            self.logger.warning("Google Search APIが利用できません")
            return None
        
        try:
            # 検索クエリの構築
            query = f'"{company_name}"'
            if industry and industry != 'N/A':
                query += f' {industry}'
            query += ' 会社概要 事業内容'
            
            self.logger.debug(f"企業情報検索: {query}")
            
            # API呼び出し
            result = self.service.cse().list(
                q=query,
                cx=self.search_engine_id,
                num=3,  # 上位3件を取得
                lr='lang_ja'  # 日本語のみ
            ).execute()
            
            if 'items' not in result:
                self.logger.info(f"検索結果なし: {company_name}")
                return None
            
            # 検索結果から企業概要を抽出
            company_info = []
            for item in result['items']:
                title = item.get('title', '')
                snippet = item.get('snippet', '')
                
                # 企業サイトと思われる結果を優先
                if any(keyword in title.lower() for keyword in ['会社概要', '企業情報', '事業内容']):
                    company_info.insert(0, snippet)
                else:
                    company_info.append(snippet)
            
            if company_info:
                # 最初の有用な情報を返す
                overview = company_info[0]
                # 200文字に制限
                if len(overview) > 200:
                    overview = overview[:200] + '...'
                
                self.logger.info(f"企業概要取得成功: {company_name}")
                return overview
            
            return None
            
        except Exception as e:
            self.logger.error(f"Google Search APIエラー ({company_name}): {e}")
            return None
    
    def get_usage_stats(self) -> Dict[str, int]:
        """API使用統計の取得"""
        # 簡易実装（実際の使用量は Google Cloud Console で確認）
        return {
            'daily_queries': 0,
            'remaining_queries': 100  # 無料枠の目安
        }


class ContactFormDetector:
    """お問い合わせフォーム検出器"""
    
    def __init__(self):
        self.logger = get_logger('api_client.contact_detector')
        self.http_client = get_http_client()
        
        # お問い合わせページの典型的なパターン
        self.contact_patterns = [
            r'/contact[/\-_]?(?:us|form)?/?$',
            r'/inquiry[/\-_]?(?:form)?/?$',
            r'/(?:お問い合わせ|問い合わせ|toiawase)/?$',
            r'/support[/\-_]?(?:form)?/?$',
            r'/feedback[/\-_]?(?:form)?/?$'
        ]
        
        # フォーム要素のパターン
        self.form_indicators = [
            'contact-form',
            'inquiry-form',
            'お問い合わせフォーム',
            'input[type="email"]',
            'textarea[name*="message"]',
            'button[type="submit"]'
        ]
    
    def find_contact_form(self, company_name: str, base_url: str = None) -> Optional[str]:
        """
        企業のお問い合わせフォームを検索
        
        Args:
            company_name: 企業名
            base_url: 企業の基本URL（分かる場合）
            
        Returns:
            お問い合わせフォームのURL またはNone
        """
        try:
            # まず企業の公式サイトを検索
            if not base_url:
                base_url = self._find_company_website(company_name)
            
            if not base_url:
                self.logger.info(f"企業サイトが見つかりません: {company_name}")
                return None
            
            # 企業サイト内のお問い合わせページを検索
            contact_url = self._search_contact_page(base_url)
            
            if contact_url:
                self.logger.info(f"お問い合わせページ発見: {company_name} -> {contact_url}")
                return contact_url
            
            return None
            
        except Exception as e:
            self.logger.error(f"お問い合わせフォーム検索エラー ({company_name}): {e}")
            return None
    
    def _find_company_website(self, company_name: str) -> Optional[str]:
        """企業の公式サイトを検索"""
        # Google Search API を使用して企業の公式サイトを検索
        google_api = GoogleSearchAPI()
        if not google_api.is_available():
            return None
        
        try:
            # 企業名の正規化（全角・半角、特殊文字対応）
            normalized_name = company_name.replace('ｔｕｔｕ', 'tutu').replace('　', ' ').strip()
            
            # 複数のクエリパターンを試行
            queries = [
                f'"{normalized_name}"',
                f'"{company_name}"',
                f'{normalized_name.replace("株式会社", "").replace("合同会社", "").replace("有限会社", "").strip()}'
            ]
            
            for query in queries:
                self.logger.debug(f"企業サイト検索クエリ: {query}")
                result = google_api.service.cse().list(
                    q=query,
                    cx=google_api.search_engine_id,
                    num=5
                ).execute()
                
                if 'items' in result:
                    # 企業名に関連する結果を優先選択
                    for item in result['items']:
                        title = item.get('title', '').lower()
                        url = item.get('link', '')
                        if any(name_part in title for name_part in normalized_name.replace('株式会社', '').replace('合同会社', '').split()):
                            self.logger.debug(f"企業サイト発見: {url}")
                            return url
                    # 関連性がない場合でも最初の結果を返す
                    return result['items'][0]['link']
            
                
        except Exception as e:
            self.logger.error(f"企業サイト検索エラー: {e}")
        
        return None
    
    def _search_contact_page(self, base_url: str) -> Optional[str]:
        """企業サイト内のお問い合わせページを検索"""
        try:
            # メインページのHTMLを取得
            response = self.http_client.get(base_url)
            if not response or response.status_code != 200:
                return None
            
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # リンクからお問い合わせページを探す
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                if not href:
                    continue
                
                # 相対URLを絶対URLに変換
                full_url = urljoin(base_url, href)
                
                # パターンマッチング
                for pattern in self.contact_patterns:
                    if re.search(pattern, href, re.IGNORECASE):
                        return full_url
                
                # リンクテキストでも判定
                link_text = link.get_text(strip=True)
                if any(keyword in link_text for keyword in ['お問い合わせ', '問い合わせ', 'Contact', 'Inquiry']):
                    return full_url
            
            return None
            
        except Exception as e:
            self.logger.error(f"お問い合わせページ検索エラー: {e}")
            return None


class EmailDetector:
    """メールアドレス検出器"""
    
    def __init__(self):
        self.logger = get_logger('api_client.email_detector')
        self.http_client = get_http_client()
        
        # メールアドレスの正規表現パターン（より広範囲）
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b|'
            r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}',
            re.IGNORECASE
        )
        
        # 除外するメールアドレス
        self.excluded_emails = {
            'example@example.com',
            'info@example.com',
            'noreply@example.com',
            'webmaster@example.com'
        }
    
    def extract_emails(self, company_name: str, contact_url: str = None, base_url: str = None) -> List[str]:
        """
        企業のメールアドレスを抽出
        
        Args:
            company_name: 企業名
            contact_url: お問い合わせページのURL
            base_url: 企業の基本URL
            
        Returns:
            メールアドレスのリスト
        """
        emails = set()
        
        try:
            # お問い合わせページから抽出
            if contact_url:
                page_emails = self._extract_from_page(contact_url)
                emails.update(page_emails)
            
            # 企業サイトのトップページから抽出
            if base_url and len(emails) == 0:
                page_emails = self._extract_from_page(base_url)
                emails.update(page_emails)
            
            # 企業サイトのよくあるメールページから抽出
            if base_url and len(emails) == 0:
                common_pages = ['/company', '/about', '/profile']
                for page in common_pages:
                    try:
                        page_url = urljoin(base_url, page)
                        page_emails = self._extract_from_page(page_url)
                        emails.update(page_emails)
                        if emails:
                            break
                    except:
                        continue
            
            # 除外メールを削除
            valid_emails = [email for email in emails if email.lower() not in self.excluded_emails]
            
            if valid_emails:
                self.logger.info(f"メールアドレス発見: {company_name} -> {len(valid_emails)}件")
                return valid_emails[:3]  # 最大3件
            
            return []
            
        except Exception as e:
            self.logger.error(f"メールアドレス抽出エラー ({company_name}): {e}")
            return []
    
    def _extract_from_page(self, url: str) -> List[str]:
        """指定されたページからメールアドレスを抽出"""
        try:
            response = self.http_client.get(url)
            if not response or response.status_code != 200:
                return []
            
            # HTMLテキストから直接抽出
            emails = self.email_pattern.findall(response.text)
            
            # BeautifulSoupでも抽出試行（リンクやテキストノード）
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # mailto:リンクから抽出
                mailto_links = soup.find_all('a', href=lambda x: x and x.startswith('mailto:'))
                for link in mailto_links:
                    email = link['href'].replace('mailto:', '').split('?')[0]
                    if '@' in email:
                        emails.append(email)
                
                # テキストノードからも検索
                for text_node in soup.find_all(text=True):
                    found_emails = self.email_pattern.findall(text_node)
                    emails.extend(found_emails)
                    
            except Exception as e:
                self.logger.debug(f"BeautifulSoup抽出エラー: {e}")
            
            # 重複を除去して返す
            return list(set(emails))
            
        except Exception as e:
            self.logger.error(f"ページからのメール抽出エラー ({url}): {e}")
            return []


class ExternalAPIEnricher:
    """外部APIを使用したデータ拡張機能"""

    def __init__(self, template_id: str = 'automation'):
        """
        外部API拡張機能を初期化

        Args:
            template_id (str): 使用するメールテンプレートID (デフォルト: 'automation')
        """
        self.logger = get_logger('api_client.enricher')
        self.template_id = template_id
        self.google_api = GoogleSearchAPI()
        self.contact_detector = ContactFormDetector()
        self.email_detector = EmailDetector()
        self.multi_ai_manager = MultiAIManager(template_id)

        self.logger.info(f"ExternalAPIEnricher を初期化しました (テンプレート: {template_id})")

        # レート制限
        self.last_request_time = 0
        self.min_interval = 2.0  # 2秒間隔
    
    def enrich_company_data(self, company: Dict[str, Any]) -> Dict[str, Any]:
        """
        企業データを外部APIで拡張
        企業URLを使用してお問い合わせフォーム・営業メールを取得
        
        Args:
            company: 基本企業データ（企業URL含む）
            
        Returns:
            拡張された企業データ
        """
        enriched = company.copy()
        
        company_name = company.get('企業名', '')
        company_url = company.get('企業URL', 'N/A')
        company_description = company.get('企業概要', 'N/A')
        
        if not company_name or company_name == 'N/A':
            self.logger.warning("企業名が空のためAPI連携をスキップ")
            return self._add_empty_contact_fields(enriched)
        
        self.logger.info(f"API連携開始: {company_name}")
        
        # レート制限
        self._rate_limit()
        
        try:
            # 1. 企業概要はページ内から既に抽出済みなのでスキップ
            # （enriched['企業概要'] は既にdata_extractorで設定済み）
            
            # 2. 企業URLを使用してお問い合わせフォームの検索
            contact_form = None
            if company_url and company_url != 'N/A':
                # 新しいクローラーを使用
                crawler = get_company_website_crawler()
                contact_form = crawler.find_contact_form_from_company_url(company_url, company_name)
            
            # フォールバック：従来の方法
            if not contact_form:
                contact_form = self.contact_detector.find_contact_form(company_name, company_url if company_url != 'N/A' else None)
            
            enriched['お問い合わせフォーム'] = contact_form or 'N/A'
            
            # 3. AI営業メールの生成（マルチAI対応: Gemini → OpenAI フォールバック）
            if contact_form and contact_form != 'N/A':
                try:
                    sales_email = self.multi_ai_manager.generate_sales_email(company_name, company_description)
                    enriched['営業メール'] = sales_email
                    if sales_email and sales_email != 'N/A':
                        self.logger.info(f"営業メール生成完了: {company_name}")
                    else:
                        self.logger.warning(f"営業メール生成失敗（N/A）: {company_name}")
                except Exception as email_error:
                    self.logger.error(f"営業メール生成中にエラー発生 ({company_name}): {email_error}")
                    enriched['営業メール'] = 'N/A'
                    # エラーが発生しても処理を継続
            else:
                enriched['営業メール'] = 'N/A'
                self.logger.info(f"お問い合わせフォーム未発見のため営業メール生成をスキップ: {company_name}")
            
            self.logger.info(f"API連携完了: {company_name}")
            
        except Exception as e:
            self.logger.error(f"API連携エラー ({company_name}): {e}")
            self.logger.exception("詳細エラー情報:")
            # エラーが発生しても、可能な限りデータを返す
            return self._add_empty_contact_fields(enriched)
        
        return enriched
    
    def _rate_limit(self):
        """レート制限の実装"""
        now = time.time()
        elapsed = now - self.last_request_time
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request_time = time.time()
    
    def _add_empty_contact_fields(self, company: Dict[str, Any]) -> Dict[str, Any]:
        """拡張フィールド（お問い合わせ・営業メール）を空で追加"""
        # 企業概要は既にdata_extractorで設定済みなので変更しない
        if '企業概要' not in company:
            company['企業概要'] = 'N/A'
        company['お問い合わせフォーム'] = 'N/A'
        company['営業メール'] = 'N/A'
        return company
    
    def _add_empty_fields(self, company: Dict[str, Any]) -> Dict[str, Any]:
        """拡張フィールドを空で追加（後方互換性のため）"""
        return self._add_empty_contact_fields(company)
    
    def _extract_base_url(self, url: str) -> Optional[str]:
        """URLからベースURLを抽出"""
        if not url:
            return None
        try:
            parsed = urlparse(url)
            return f"{parsed.scheme}://{parsed.netloc}"
        except:
            return None
    
    def get_enrichment_stats(self) -> Dict[str, Any]:
        """拡張処理の統計情報"""
        # MultiAIManagerの統計も含める
        ai_stats = self.multi_ai_manager.get_usage_stats()
        return {
            'google_api_available': self.google_api.is_available(),
            'multi_ai_manager_stats': ai_stats,
            'rate_limit_interval': self.min_interval,
            'last_request': self.last_request_time
        }

    def print_ai_usage_stats(self):
        """AI API使用統計を出力"""
        self.multi_ai_manager.print_usage_stats()


def get_external_api_enricher(template_id: str = 'automation'):
    """
    外部API拡張機能のシングルトン取得（テンプレートID別）

    Args:
        template_id (str): 使用するメールテンプレートID (デフォルト: 'automation')

    Returns:
        ExternalAPIEnricher: 外部API拡張機能インスタンス
    """
    if not hasattr(get_external_api_enricher, '_instances'):
        get_external_api_enricher._instances = {}

    if template_id not in get_external_api_enricher._instances:
        get_external_api_enricher._instances[template_id] = ExternalAPIEnricher(template_id)

    return get_external_api_enricher._instances[template_id]