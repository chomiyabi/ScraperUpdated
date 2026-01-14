"""
企業ウェブサイトクローラーモジュール
企業URLを起点として公式サイト内のお問い合わせフォームを検出する
"""

from typing import Dict, Any, List, Optional, Tuple
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urljoin, urlparse, urlunparse
from urllib.robotparser import RobotFileParser

from .logger import get_logger
from .http_client import get_http_client
from .config_manager import get_config


class CompanyWebsiteCrawler:
    """企業ウェブサイトクローラークラス"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.http_client = get_http_client()
        self.config = get_config()
        
        # お問い合わせページの検索パターン（大幅拡張版）
        self.contact_patterns = [
            # 基本的な英語パターン
            r'/contact[/\-_]?(?:us|form|page)?/?(?:\?.*)?$',
            r'/inquiry[/\-_]?(?:form|page)?/?(?:\?.*)?$',
            r'/enquiry[/\-_]?(?:form|page)?/?(?:\?.*)?$',
            r'/support[/\-_]?(?:form|page)?/?(?:\?.*)?$',
            r'/feedback[/\-_]?(?:form|page)?/?(?:\?.*)?$',
            r'/form[/\-_]?(?:contact|inquiry)?/?(?:\?.*)?$',
            
            # 日本語パターン（URL エンコード対応）
            r'/(?:お問い合わせ|問い合わせ|toiawase|otoiawase)/?(?:\?.*)?$',
            r'/(?:そうだん|相談|consultation)/?(?:\?.*)?$',
            r'/(?:しつもん|質問|question)/?(?:\?.*)?$',
            r'/(?:めーる|メール|mail|email)/?(?:\?.*)?$',
            
            # 混合・変形パターン
            r'/contactus/?(?:\?.*)?$',
            r'/contact-us/?(?:\?.*)?$',
            r'/contact_us/?(?:\?.*)?$',
            r'/get-in-touch/?(?:\?.*)?$',
            r'/reach-out/?(?:\?.*)?$',
            
            # より寛容なパターン（中間パスも許可）
            r'contact[/\-_]',
            r'inquiry[/\-_]',
            r'お問い合わせ',
            r'問い合わせ'
        ]
        
        # お問い合わせリンクのテキストパターン（大幅拡張版）
        self.contact_link_texts = [
            # 日本語パターン（メイン）
            'お問い合わせ', '問い合わせ', 'お問合わせ', 'お問合せ', 'といあわせ',
            'ご相談', '相談', 'そうだん', 'コンタクト', 'こんたくと',
            'お電話', '電話', 'でんわ', 'メール', 'めーる', 'メッセージ',
            'フォーム', 'ふぉーむ', '送信', 'そうしん', '申し込み', 'もうしこみ',
            'ご質問', '質問', 'しつもん', '資料請求', 'しりょうせいきゅう',
            'お見積もり', '見積もり', 'みつもり', '無料相談', 'むりょうそうだん',
            
            # 英語パターン（メイン）
            'contact', 'contact us', 'inquiry', 'inquiries', 'enquiry',
            'support', 'help', 'feedback', 'get in touch', 'reach out',
            'phone', 'call', 'tell', 'mail', 'email', 'message',
            'form', 'send', 'submit', 'question', 'q&a', 'faq',
            'quote', 'estimate', 'consultation', 'free consultation',
            
            # 混合・その他パターン
            'contactus', 'お気軽に', 'まずはご相談', 'ご不明な点',
            '資料ダウンロード', 'サポート', '営業時間', 'office hours'
        ]
        
        # アクセス制限（最適化）
        self.max_crawl_depth = 2
        self.max_pages_per_site = 10
        self.crawl_delay = 0.5
        self.max_path_attempts = 12  # 共通パス試行の最大数（HTMLファイル対応で拡張）
        
    def find_contact_form_from_company_url(self, company_url: str, company_name: str = "") -> Optional[str]:
        """
        企業URLからお問い合わせフォームを検索
        
        Args:
            company_url: 企業の公式サイトURL
            company_name: 企業名（ログ用）
            
        Returns:
            お問い合わせフォームのURL またはNone
        """
        if not company_url or company_url == 'N/A':
            self.logger.info(f"企業URLが無効です: {company_name}")
            return None
            
        try:
            self.logger.debug(f"企業サイトクロール開始: {company_url} ({company_name})")
            
            # 企業サイトの基本アクセス確認
            site_info = self._analyze_company_website(company_url)
            if not site_info['accessible']:
                self.logger.warning(f"企業サイトにアクセスできません: {company_url}")
                return None
            
            # robots.txtの確認（アクセス後に実行、制限があっても警告のみ）
            robots_allowed = self._check_robots_txt(company_url)
            if not robots_allowed:
                self.logger.info(f"robots.txt制限あり、慎重にクロール: {company_url}")
                # robots.txt制限があっても処理は継続（マナーを守りつつ）
            
            # 複数の手法でお問い合わせページを検索
            contact_url = self._comprehensive_contact_search(company_url)
            
            if contact_url:
                self.logger.info(f"お問い合わせページ発見: {company_name} -> {contact_url}")
                return contact_url
            
            self.logger.info(f"お問い合わせページが見つかりません: {company_name}")
            return None
            
        except Exception as e:
            self.logger.error(f"企業サイトクロールエラー ({company_name}): {e}")
            return None
    
    def _check_robots_txt(self, base_url: str) -> bool:
        """
        robots.txtの確認
        
        Args:
            base_url: 基本URL
            
        Returns:
            クロール可能かどうか
        """
        try:
            parsed_url = urlparse(base_url)
            robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
            
            rp = RobotFileParser()
            rp.set_url(robots_url)
            
            # タイムアウト付きでrobots.txtを読み込み
            try:
                rp.read()
                # User-agent * でのクロール許可を確認
                can_crawl = rp.can_fetch('*', base_url)
                self.logger.debug(f"robots.txt確認: {robots_url} - 許可: {can_crawl}")
                return can_crawl
            except Exception:
                # robots.txtが存在しないか読み込めない場合はクロールを許可
                self.logger.debug(f"robots.txtが見つからないため、クロールを許可: {robots_url}")
                return True
                
        except Exception as e:
            self.logger.debug(f"robots.txt確認エラー ({base_url}): {e}")
            return True  # エラー時はクロールを許可
    
    def _analyze_company_website(self, company_url: str) -> Dict[str, Any]:
        """
        企業ウェブサイトの基本分析
        
        Args:
            company_url: 企業URL
            
        Returns:
            サイト情報辞書
        """
        site_info = {
            'accessible': False,
            'status_code': None,
            'title': None,
            'content_type': None,
            'response_time': None
        }
        
        try:
            start_time = time.time()
            response = self.http_client.get(company_url)
            site_info['response_time'] = time.time() - start_time
            
            if not response:
                return site_info
                
            site_info['status_code'] = response.status_code
            site_info['content_type'] = response.headers.get('content-type', '')
            
            if response.status_code == 200:
                site_info['accessible'] = True
                
                # HTMLタイトルの取得
                if 'text/html' in site_info['content_type'].lower():
                    soup = BeautifulSoup(response.text, 'html.parser')
                    title_tag = soup.find('title')
                    if title_tag:
                        site_info['title'] = title_tag.get_text(strip=True)
                
                self.logger.debug(f"サイト分析完了: {company_url} - {site_info['title']}")
            
            return site_info
            
        except Exception as e:
            self.logger.debug(f"サイト分析エラー ({company_url}): {e}")
            return site_info
    
    def _comprehensive_contact_search(self, base_url: str) -> Optional[str]:
        """
        包括的なお問い合わせページ検索
        複数のアプローチを組み合わせて検出率を向上
        """
        search_methods = [
            ('リンク解析', self._search_contact_page_from_base),
            ('直接パス', self._try_common_contact_paths),
            ('フォーム検索', self._search_embedded_forms)
        ]
        
        for method_name, method in search_methods:
            try:
                result = method(base_url)
                if result:
                    self.logger.debug(f"お問い合わせページ発見 ({method_name}): {result}")
                    return result
            except Exception as e:
                self.logger.debug(f"{method_name}検索エラー: {e}")
                continue
        
        return None
    
    def _search_embedded_forms(self, base_url: str) -> Optional[str]:
        """
        メインページ内の埋め込みフォームを検索（大幅強化版）
        """
        try:
            response = self.http_client.get(base_url)
            if not response or response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 1. 直接的なフォーム検索
            forms = soup.find_all('form')
            for form in forms:
                if self._analyze_form_for_contact(form):
                    self.logger.debug(f"埋め込みコンタクトフォーム発見: {base_url}")
                    return base_url
            
            # 2. iframe内のフォーム検索
            iframes = soup.find_all('iframe')
            for iframe in iframes:
                src = iframe.get('src', '')
                if src and ('contact' in src.lower() or 'form' in src.lower() or 'お問い合わせ' in src):
                    self.logger.debug(f"iframeコンタクトフォーム発見: {base_url}")
                    return base_url
            
            # 3. 動的フォーム要素の検索（JavaScript生成フォーム対応）
            contact_divs = soup.find_all(['div', 'section'], class_=re.compile(r'contact|inquiry|form', re.IGNORECASE))
            for div in contact_divs:
                if self._has_contact_form_indicators(div):
                    self.logger.debug(f"動的コンタクトフォーム発見: {base_url}")
                    return base_url
            
            return None
            
        except Exception as e:
            self.logger.debug(f"埋め込みフォーム検索エラー: {e}")
            return None
    
    def _analyze_form_for_contact(self, form) -> bool:
        """フォームがお問い合わせフォームかどうかを詳細分析"""
        try:
            # フォーム内テキスト分析
            form_text = form.get_text().lower()
            form_html = str(form).lower()
            
            # より広範囲なキーワード検索
            contact_indicators = [
                'お問い合わせ', 'contact', 'inquiry', 'enquiry', 'message',
                'メール', '連絡', '相談', 'support', 'feedback', 'question',
                '質問', '資料請求', 'quote', 'estimate', 'consultation'
            ]
            
            has_contact_keywords = any(keyword in form_text or keyword in form_html for keyword in contact_indicators)
            
            # フォーム要素の分析
            inputs = form.find_all('input')
            textareas = form.find_all('textarea')
            selects = form.find_all('select')
            
            # 入力フィールドの種類を分析
            input_types = [inp.get('type', 'text').lower() for inp in inputs]
            input_names = [inp.get('name', '').lower() for inp in inputs]
            input_placeholders = [inp.get('placeholder', '').lower() for inp in inputs]
            
            # お問い合わせフォームらしい要素の検出
            has_email_field = any('email' in t for t in input_types) or any('mail' in name for name in input_names)
            has_text_area = len(textareas) >= 1
            has_name_field = any('name' in name for name in input_names) or any('名前' in placeholder for placeholder in input_placeholders)
            has_message_field = any('message' in name for name in input_names) or any('メッセージ' in placeholder for placeholder in input_placeholders)
            
            # より寛容な判定条件
            sufficient_fields = (
                len(inputs) >= 2 or 
                has_text_area or 
                (has_email_field and (has_name_field or has_message_field))
            )
            
            return has_contact_keywords and sufficient_fields
            
        except Exception:
            return False
    
    def _has_contact_form_indicators(self, element) -> bool:
        """要素内にお問い合わせフォームの兆候があるかチェック"""
        try:
            element_text = element.get_text().lower()
            element_html = str(element).lower()
            
            # フォーム関連キーワード
            form_keywords = [
                'form', 'input', 'textarea', 'select', 'button',
                'submit', '送信', '送る', 'send', 'メール送信'
            ]
            
            # お問い合わせ関連キーワード
            contact_keywords = [
                'contact', 'inquiry', 'お問い合わせ', '連絡', '相談',
                'message', 'メッセージ', '質問', 'question'
            ]
            
            has_form_elements = any(keyword in element_html for keyword in form_keywords)
            has_contact_context = any(keyword in element_text or keyword in element_html for keyword in contact_keywords)
            
            return has_form_elements and has_contact_context
            
        except Exception:
            return False
    
    def _search_contact_page_from_base(self, base_url: str) -> Optional[str]:
        """
        ベースURLからお問い合わせページを検索
        
        Args:
            base_url: 企業サイトのベースURL
            
        Returns:
            お問い合わせページURL またはNone
        """
        try:
            # メインページのHTMLを取得
            response = self.http_client.get(base_url)
            if not response or response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 方法1: URLパターンマッチング
            contact_url = self._find_contact_by_url_pattern(soup, base_url)
            if contact_url:
                return contact_url
            
            # 方法2: リンクテキストマッチング
            contact_url = self._find_contact_by_link_text(soup, base_url)
            if contact_url:
                return contact_url
            
            # 方法3: 一般的なパス推測
            contact_url = self._try_common_contact_paths(base_url)
            if contact_url:
                return contact_url
            
            return None
            
        except Exception as e:
            self.logger.debug(f"お問い合わせページ検索エラー ({base_url}): {e}")
            return None
    
    def _find_contact_by_url_pattern(self, soup: BeautifulSoup, base_url: str) -> Optional[str]:
        """URLパターンマッチングでお問い合わせページを検索"""
        try:
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link.get('href', '').strip()
                if not href:
                    continue
                
                # 相対URLを絶対URLに変換
                absolute_url = urljoin(base_url, href)
                
                # パターンマッチング
                for pattern in self.contact_patterns:
                    if re.search(pattern, href, re.IGNORECASE):
                        # URLの有効性確認
                        if self._verify_contact_url(absolute_url):
                            self.logger.debug(f"URLパターンマッチ: {pattern} -> {absolute_url}")
                            return absolute_url
            
            return None
            
        except Exception as e:
            self.logger.debug(f"URLパターンマッチエラー: {e}")
            return None
    
    def _find_contact_by_link_text(self, soup: BeautifulSoup, base_url: str) -> Optional[str]:
        """リンクテキストマッチングでお問い合わせページを検索（強化版）"""
        try:
            # 優先度付きリンク候補を収集
            link_candidates = []
            
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link.get('href', '').strip()
                link_text = link.get_text(strip=True)
                title_attr = link.get('title', '').strip()
                
                if not href:
                    continue
                
                # 検索対象テキストを拡張（リンクテキスト + title属性）
                search_text = f"{link_text} {title_attr}".lower()
                
                # マッチング結果と優先度
                for i, contact_text in enumerate(self.contact_link_texts):
                    if contact_text.lower() in search_text:
                        # 相対URLを絶対URLに変換
                        absolute_url = urljoin(base_url, href)
                        
                        # 優先度計算（完全一致は高優先度）
                        priority = 100 - i
                        if contact_text.lower() == search_text.strip():
                            priority += 50  # 完全一致ボーナス
                        
                        link_candidates.append({
                            'url': absolute_url,
                            'text': link_text,
                            'matched_keyword': contact_text,
                            'priority': priority
                        })
                        break  # 最初のマッチで次のリンクへ
            
            # 優先度順でソート
            link_candidates.sort(key=lambda x: x['priority'], reverse=True)
            
            # 優先度順でURL検証
            for candidate in link_candidates:
                if self._verify_contact_url(candidate['url']):
                    self.logger.debug(f"リンクテキストマッチ成功: '{candidate['matched_keyword']}' -> {candidate['url']}")
                    return candidate['url']
            
            return None
            
        except Exception as e:
            self.logger.debug(f"リンクテキストマッチエラー: {e}")
            return None
    
    def _try_common_contact_paths(self, base_url: str) -> Optional[str]:
        """一般的なお問い合わせパスを試行（大幅拡張版）"""
        # 高優先度パスのみ（効率化）
        common_paths = [
            # 最も一般的で成功率の高いパターンのみ
            '/contact/',
            '/contact',
            '/contact.html',
            '/お問い合わせ/',
            '/お問い合わせ',
            '/お問い合わせ.html',
            '/inquiry/',
            '/inquiry',
            '/inquiry.html',
            '/contactus/',
            '/contact-us/',
            '/support/',
            '/form/',
            '/問い合わせ/',
            '/問い合わせ.html',
            '/toiawase/',
            '/toiawase.html'
        ][:self.max_path_attempts]
        
        try:
            parsed = urlparse(base_url)
            base_path = f"{parsed.scheme}://{parsed.netloc}"
            
            for path in common_paths:
                test_url = base_path + path
                
                if self._verify_contact_url(test_url):
                    self.logger.debug(f"共通パス発見: {test_url}")
                    return test_url
            
            return None
            
        except Exception as e:
            self.logger.debug(f"共通パス試行エラー: {e}")
            return None
    
    def _verify_contact_url(self, url: str) -> bool:
        """
        お問い合わせURLの有効性確認（大幅強化版）
        
        Args:
            url: 確認対象URL
            
        Returns:
            URLが有効かどうか
        """
        try:
            # レート制限（短縮）
            time.sleep(0.3)
            
            response = self.http_client.get(url, timeout=15)
            
            if not response or response.status_code != 200:
                return False
            
            # HTMLコンテンツの確認
            content_type = response.headers.get('content-type', '')
            if 'text/html' in content_type.lower():
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 段階的検証（優先度順）
                
                # 1. フォーム要素の存在確認（最優先・詳細分析）
                forms = soup.find_all('form')
                for form in forms:
                    if self._analyze_form_for_contact(form):
                        self.logger.debug(f"コンタクトフォーム確認: {url}")
                        return True
                
                # 2. iframe内フォームの確認
                iframes = soup.find_all('iframe')
                for iframe in iframes:
                    src = iframe.get('src', '')
                    if src and ('contact' in src.lower() or 'form' in src.lower() or 'お問い合わせ' in src):
                        self.logger.debug(f"iframeフォーム確認: {url}")
                        return True
                
                # 3. ページタイトルの詳細確認
                title = soup.find('title')
                if title:
                    title_text = title.get_text().lower()
                    title_keywords = [
                        'お問い合わせ', 'contact', '問い合わせ', 'inquiry', 'enquiry',
                        'コンタクト', '連絡', '相談', 'support', 'feedback'
                    ]
                    title_matches = sum(1 for keyword in title_keywords if keyword in title_text)
                    if title_matches >= 1:
                        self.logger.debug(f"コンタクトページタイトル確認: {url}")
                        return True
                
                # 4. メタ情報の確認
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                if meta_desc:
                    desc_content = meta_desc.get('content', '').lower()
                    meta_keywords = ['contact', 'inquiry', 'お問い合わせ', '連絡', '相談']
                    if any(keyword in desc_content for keyword in meta_keywords):
                        self.logger.debug(f"メタ情報でコンタクトページ確認: {url}")
                        return True
                
                # 5. ページ構造の確認（セクション、ヘッダー要素）
                headers = soup.find_all(['h1', 'h2', 'h3'])
                for header in headers:
                    header_text = header.get_text().lower()
                    header_keywords = ['お問い合わせ', 'contact', '連絡', 'inquiry', '相談']
                    if any(keyword in header_text for keyword in header_keywords):
                        # ヘッダーでマッチした場合は、ページ内容も軽く確認
                        page_text = soup.get_text().lower()
                        if any(k in page_text for k in ['form', 'フォーム', 'email', 'メール', 'phone', '電話']):
                            self.logger.debug(f"ヘッダー要素でコンタクトページ確認: {url}")
                            return True
                
                # 6. ページ全体のキーワード確認（より緩い条件）
                page_text = soup.get_text().lower()
                contact_keywords = [
                    'お問い合わせ', 'contact', '連絡先', 'inquiry', 'enquiry',
                    'メールアドレス', 'email', '電話番号', 'phone', 'tel',
                    '相談', 'consultation', 'support', 'help', 'feedback',
                    '質問', 'question', '資料請求', 'quote'
                ]
                
                keyword_matches = sum(1 for keyword in contact_keywords if keyword in page_text)
                
                # より積極的な判定（1つでもマッチし、かつフォーム関連語句があれば）
                form_related = ['form', 'フォーム', 'input', '入力', 'submit', '送信', 'send']
                has_form_context = any(keyword in page_text for keyword in form_related)
                
                if keyword_matches >= 1 and has_form_context:
                    self.logger.debug(f"総合的コンタクトページ確認: {url} (キーワード: {keyword_matches}件)")
                    return True
                elif keyword_matches >= 3:  # 多数のキーワードマッチ
                    self.logger.debug(f"多重キーワードマッチでコンタクトページ確認: {url} (マッチ数: {keyword_matches})")
                    return True
            
            return False
            
        except Exception as e:
            self.logger.debug(f"URL検証エラー ({url}): {e}")
            return False


# グローバルインスタンス
_company_website_crawler: Optional[CompanyWebsiteCrawler] = None


def get_company_website_crawler() -> CompanyWebsiteCrawler:
    """企業ウェブサイトクローラーインスタンスを取得（シングルトン）"""
    global _company_website_crawler
    if _company_website_crawler is None:
        _company_website_crawler = CompanyWebsiteCrawler()
    return _company_website_crawler