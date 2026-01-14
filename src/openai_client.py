"""
OpenAI API クライアント

OpenAI API (GPT-4o) を使用して営業メールを自動生成するクライアント。
Gemini APIのフォールバックとして使用される。
"""

import os
import time
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from .email_template_manager import EmailTemplateManager

# 環境変数を読み込み
load_dotenv()

logger = logging.getLogger(__name__)


class OpenAIAPIClient:
    """OpenAI API を使用した営業メール生成クライアント"""

    def __init__(self, template_id: str = 'automation'):
        """
        OpenAI API クライアントを初期化

        Args:
            template_id (str): 使用するメールテンプレートID (デフォルト: 'automation')
        """
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.client = None
        self.model = "gpt-4o"
        self.last_request_time = 0
        self.template_id = template_id
        self.template_manager = EmailTemplateManager(template_id)

        # API の設定とクライアントの初期化
        self._initialize_api()

    def _initialize_api(self) -> None:
        """
        OpenAI API の初期化と認証
        """
        if not OPENAI_AVAILABLE:
            logger.error("openai パッケージがインストールされていません")
            logger.error("インストール: pip install openai")
            return

        if not self.api_key:
            logger.error(f"OPENAI_API_KEY 環境変数が設定されていません (値: {self.api_key})")
            logger.error("環境変数の確認: export OPENAI_API_KEY='sk-proj-...'")
            return

        try:
            self.client = OpenAI(api_key=self.api_key)
            template_info = self.template_manager.get_template_info()
            logger.info(
                f"OpenAI API の初期化が完了しました "
                f"(テンプレート: {template_info['name']})"
            )
        except Exception as e:
            logger.error(f"OpenAI API の初期化に失敗しました: {e}")
            self.client = None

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

    def _handle_api_error(self, error: Exception) -> str:
        """
        API エラーのハンドリング

        Args:
            error (Exception): 発生したエラー

        Returns:
            str: エラー時の返却値（"N/A"）
        """
        error_str = str(error).lower()
        error_type = type(error).__name__
        
        # エラーの種類を判定
        if '429' in error_str or 'quota' in error_str or 'rate limit' in error_str:
            logger.error(f"OpenAI API レート制限エラー (429): {error}")
        elif '500' in error_str or '502' in error_str or '503' in error_str or '504' in error_str:
            logger.error(f"OpenAI API サーバーエラー (5xx): {error}")
        elif 'timeout' in error_str:
            logger.error(f"OpenAI API タイムアウトエラー: {error}")
        elif 'connection' in error_str:
            logger.error(f"OpenAI API 接続エラー: {error}")
        else:
            logger.error(f"OpenAI API エラー ({error_type}): {error}")
        
        return "N/A"

    def generate_sales_email(self, company_name: str, company_description: str) -> str:
        """
        企業情報を基に営業メールを生成

        Args:
            company_name (str): 企業名
            company_description (str): 企業概要

        Returns:
            str: 生成された営業メール（エラー時は "N/A"）
        """
        if not self.client:
            logger.error("OpenAI API が初期化されていません")
            return "N/A"

        if not company_name or company_description == "N/A":
            logger.warning(f"企業情報が不十分です: {company_name}, {company_description}")
            return "N/A"

        try:
            # レート制限の遵守
            self._ensure_rate_limit()

            # プロンプトの構築
            prompt = self._build_prompt(company_name, company_description)

            # API 呼び出し
            logger.info(f"[OpenAI] 企業 '{company_name}' の営業メールを生成中...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "あなたは企業向けの営業メールを作成する専門家です。与えられた企業情報を基に、パーソナライズされた営業メールを生成してください。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )

            if response.choices and response.choices[0].message.content:
                generated_email = response.choices[0].message.content.strip()

                # メール品質の検証
                if self.template_manager.validate_generated_email(generated_email):
                    logger.info(f"[OpenAI] 営業メール生成完了: {company_name}")
                    return generated_email
                else:
                    logger.warning(f"[OpenAI] 生成されたメールが品質基準を満たしません: {company_name}")
                    return "N/A"
            else:
                logger.warning(f"[OpenAI] 空のレスポンスが返されました: {company_name}")
                return "N/A"

        except Exception as e:
            return self._handle_api_error(e)

    def test_connection(self) -> bool:
        """
        API 接続のテスト

        Returns:
            bool: 接続テストの成功可否
        """
        if not self.client:
            logger.error("OpenAI API が初期化されていません")
            return False

        try:
            test_response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": "テストメッセージ"}
                ],
                max_tokens=10
            )
            logger.info("OpenAI API 接続テスト成功")
            return True
        except Exception as e:
            logger.error(f"OpenAI API 接続テスト失敗: {e}")
            return False
