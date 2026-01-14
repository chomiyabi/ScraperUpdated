"""
Gemini API クライアント

Gemini API を使用して営業メールを自動生成するクライアント。
企業情報を基にパーソナライズされたメールコンテンツを作成する。
"""

import os
import time
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

try:
    from google.api_core import exceptions as gcp_exceptions
    GCP_EXCEPTIONS_AVAILABLE = True
except ImportError:
    GCP_EXCEPTIONS_AVAILABLE = False

from .email_template_manager import EmailTemplateManager

# 環境変数を読み込み
load_dotenv()

logger = logging.getLogger(__name__)


class GeminiAPIClient:
    """Gemini API を使用した営業メール生成クライアント"""

    def __init__(self, template_id: str = 'automation'):
        """
        Gemini API クライアントを初期化

        Args:
            template_id (str): 使用するメールテンプレートID (デフォルト: 'automation')
        """
        self.api_key = os.getenv('GEMINI_API_KEY')
        self.model = None
        self.last_request_time = 0
        self.template_id = template_id
        self.template_manager = EmailTemplateManager(template_id)

        # API の設定とモデルの初期化
        self._initialize_api()
    
    def _initialize_api(self) -> None:
        """
        Gemini API の初期化と認証
        """
        if not GENAI_AVAILABLE:
            logger.error("google-generativeai パッケージがインストールされていません")
            return

        if not self.api_key:
            logger.error(f"GEMINI_API_KEY 環境変数が設定されていません (値: {self.api_key})")
            logger.error("環境変数の確認: export GEMINI_API_KEY='your_api_key_here'")
            return

        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
            template_info = self.template_manager.get_template_info()
            logger.info(
                f"Gemini API の初期化が完了しました "
                f"(テンプレート: {template_info['name']})"
            )
        except Exception as e:
            logger.error(f"Gemini API の初期化に失敗しました: {e}")
            self.model = None
    
    def _ensure_rate_limit(self) -> None:
        """
        API レート制限の遵守（1秒間隔）
        """
        current_time = time.time()
        time_diff = current_time - self.last_request_time
        
        if time_diff < 1.0:
            sleep_time = 1.0 - time_diff
            logger.info(f"レート制限のため {sleep_time:.2f} 秒待機します")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _build_prompt(self, company_name: str, company_description: str) -> str:
        """
        営業メール生成用のプロンプトを構築
        
        Args:
            company_name (str): 企業名
            company_description (str): 企業概要
            
        Returns:
            str: 構築されたプロンプト
        """
        return self.template_manager.get_prompt_template(company_name, company_description)
    
    def _handle_api_error(self, error: Exception) -> tuple[str, bool]:
        """
        API エラーのハンドリング
        
        Args:
            error (Exception): 発生したエラー
            
        Returns:
            tuple[str, bool]: (エラー時の返却値（"N/A"）, クォータエラーかどうか)
        """
        error_str = str(error).lower()
        error_type = type(error).__name__
        
        # クォータエラー（429）の判定（リトライ不要、即座にフォールバック）
        # 1. 例外の型をチェック（google.api_core.exceptions.ResourceExhausted）
        is_quota_error = False
        if GCP_EXCEPTIONS_AVAILABLE:
            try:
                from google.api_core import exceptions as gcp_exceptions
                if isinstance(error, gcp_exceptions.ResourceExhausted):
                    is_quota_error = True
            except:
                pass
        
        # 2. エラーメッセージの内容をチェック
        if not is_quota_error:
            is_quota_error = any(keyword in error_str for keyword in [
                '429', 'quota', 'rate limit', 'quota exceeded', 
                'resource exhausted', 'per-user-quota', 'quota_exceeded',
                'resourceexhausted'
            ])
        
        # エラーの種類を判定
        if is_quota_error:
            logger.error(f"Gemini API クォータエラー (429) - 即座にOpenAIへフォールバック: {error}")
        elif '500' in error_str or '502' in error_str or '503' in error_str or '504' in error_str:
            logger.error(f"Gemini API サーバーエラー (5xx): {error}")
        elif 'timeout' in error_str:
            logger.error(f"Gemini API タイムアウトエラー: {error}")
        elif 'connection' in error_str:
            logger.error(f"Gemini API 接続エラー: {error}")
        else:
            logger.error(f"Gemini API エラー ({error_type}): {error}")
        
        return ("N/A", is_quota_error)
    
    def generate_sales_email(self, company_name: str, company_description: str) -> tuple[str, bool]:
        """
        企業情報を基に営業メールを生成
        
        Args:
            company_name (str): 企業名
            company_description (str): 企業概要
            
        Returns:
            tuple[str, bool]: (生成された営業メール（エラー時は "N/A"）, クォータエラーかどうか)
        """
        if not self.model:
            logger.error("Gemini API が初期化されていません")
            return ("N/A", False)
        
        if not company_name or company_description == "N/A":
            logger.warning(f"企業情報が不十分です: {company_name}, {company_description}")
            return ("N/A", False)
        
        try:
            # レート制限の遵守
            self._ensure_rate_limit()
            
            # プロンプトの構築
            prompt = self._build_prompt(company_name, company_description)
            
            # API 呼び出し
            logger.info(f"企業 '{company_name}' の営業メールを生成中...")
            response = self.model.generate_content(prompt)
            
            if response.text:
                generated_email = response.text.strip()
                
                # メール品質の検証
                if self.template_manager.validate_generated_email(generated_email):
                    logger.info(f"営業メール生成完了: {company_name}")
                    return (generated_email, False)
                else:
                    logger.warning(f"生成されたメールが品質基準を満たしません: {company_name}")
                    return ("N/A", False)
            else:
                logger.warning(f"空のレスポンスが返されました: {company_name}")
                return ("N/A", False)
                
        except Exception as e:
            return self._handle_api_error(e)
    
    def test_connection(self) -> bool:
        """
        API 接続のテスト
        
        Returns:
            bool: 接続テストの成功可否
        """
        if not self.model:
            logger.error("Gemini API が初期化されていません")
            return False
        
        try:
            test_response = self.model.generate_content("テストメッセージ")
            logger.info("Gemini API 接続テスト成功")
            return True
        except Exception as e:
            logger.error(f"Gemini API 接続テスト失敗: {e}")
            return False