"""
マルチAI APIマネージャー

複数のAI APIを統合管理し、自動フォールバック機能を提供する。
Gemini APIを第一選択とし、エラー時にOpenAI APIにフォールバックする。
"""

import logging
from typing import Dict, Any, Optional
from collections import defaultdict

from .gemini_client import GeminiAPIClient
from .openai_client import OpenAIAPIClient

logger = logging.getLogger(__name__)


class MultiAIManager:
    """複数のAI APIを統合管理し、自動フォールバック機能を提供"""

    def __init__(self, template_id: str = 'automation'):
        """
        MultiAIManagerを初期化

        Args:
            template_id (str): 使用するメールテンプレートID (デフォルト: 'automation')
        """
        self.template_id = template_id

        # 各APIクライアントの初期化（テンプレートIDを渡す）
        self.gemini_client = GeminiAPIClient(template_id)
        self.openai_client = OpenAIAPIClient(template_id)

        # API使用統計
        self.usage_stats = {
            'gemini_success': 0,
            'gemini_failure': 0,
            'openai_success': 0,
            'openai_failure': 0,
            'total_requests': 0,
            'na_count': 0
        }

        # テンプレート情報の取得
        from .email_template_manager import EmailTemplateManager
        template_info = EmailTemplateManager.get_available_templates()
        template_name = next(
            (t['name'] for t in template_info if t['id'] == template_id),
            template_id
        )

        logger.info(
            f"MultiAIManager の初期化が完了しました "
            f"(テンプレート: {template_name})"
        )

    def _try_gemini(self, company_name: str, company_description: str, max_retries: int = 3) -> Optional[str]:
        """
        Gemini API でメール生成を試行（リトライ機能付き・クォータエラー即フォールバック）

        Args:
            company_name (str): 企業名
            company_description (str): 企業概要
            max_retries (int): 最大リトライ回数（デフォルト: 3回）

        Returns:
            Optional[str]: 生成されたメール、または None（失敗時）
        """
        retry_count = 0
        
        while retry_count <= max_retries:
            try:
                if retry_count == 0:
                    logger.info(f"[MultiAI] Gemini API で '{company_name}' のメール生成を試行")
                else:
                    logger.info(f"[MultiAI] Gemini API で '{company_name}' のメール生成をリトライ中 (試行 {retry_count + 1}/{max_retries + 1})")
                
                result, is_quota_error = self.gemini_client.generate_sales_email(company_name, company_description)

                # クォータエラーの場合、即座にフォールバック（リトライ不要）
                if is_quota_error:
                    self.usage_stats['gemini_failure'] += 1
                    logger.warning(f"[MultiAI] Gemini API クォータエラー検出 - 即座にOpenAIへフォールバック: {company_name}")
                    return None

                if result and result != "N/A":
                    self.usage_stats['gemini_success'] += 1
                    logger.info(f"[MultiAI] Gemini API でメール生成成功: {company_name}")
                    return result
                else:
                    # リトライ可能なエラーの場合（クォータエラー以外）
                    if retry_count < max_retries:
                        retry_count += 1
                        wait_time = 2 ** retry_count  # 指数バックオフ: 2秒、4秒、8秒...
                        logger.warning(f"[MultiAI] Gemini API でメール生成失敗、{wait_time}秒待機してリトライ: {company_name}")
                        import time
                        time.sleep(wait_time)
                        continue
                    else:
                        self.usage_stats['gemini_failure'] += 1
                        logger.warning(f"[MultiAI] Gemini API でメール生成失敗（リトライ上限）: {company_name}")
                        return None

            except Exception as e:
                error_str = str(e).lower()
                # クォータエラーの判定（リトライ不要、即座にフォールバック）
                is_quota_error = any(keyword in error_str for keyword in [
                    '429', 'quota', 'rate limit', 'quota exceeded',
                    'resource exhausted', 'per-user-quota', 'quota_exceeded'
                ])
                
                if is_quota_error:
                    self.usage_stats['gemini_failure'] += 1
                    logger.warning(f"[MultiAI] Gemini API クォータエラー検出（例外） - 即座にOpenAIへフォールバック: {e}")
                    return None
                
                # 一時的なエラー（リトライ可能）かどうかを判定
                is_retryable = any(keyword in error_str for keyword in [
                    'timeout', 'connection', '500', '502', '503', '504',
                    'service unavailable'
                ])
                
                if is_retryable and retry_count < max_retries:
                    retry_count += 1
                    wait_time = 2 ** retry_count  # 指数バックオフ
                    logger.warning(f"[MultiAI] Gemini API 一時的エラー発生、{wait_time}秒待機してリトライ: {e}")
                    import time
                    time.sleep(wait_time)
                    continue
                else:
                    self.usage_stats['gemini_failure'] += 1
                    logger.error(f"[MultiAI] Gemini API 例外発生: {e}")
                    return None
        
        return None

    def _try_openai(self, company_name: str, company_description: str, max_retries: int = 3) -> Optional[str]:
        """
        OpenAI API でメール生成を試行（フォールバック・リトライ機能付き）

        Args:
            company_name (str): 企業名
            company_description (str): 企業概要
            max_retries (int): 最大リトライ回数（デフォルト: 3回）

        Returns:
            Optional[str]: 生成されたメール、または None（失敗時）
        """
        retry_count = 0
        
        while retry_count <= max_retries:
            try:
                if retry_count == 0:
                    logger.info(f"[MultiAI] OpenAI API (フォールバック) で '{company_name}' のメール生成を試行")
                else:
                    logger.info(f"[MultiAI] OpenAI API (フォールバック) で '{company_name}' のメール生成をリトライ中 (試行 {retry_count + 1}/{max_retries + 1})")
                
                result = self.openai_client.generate_sales_email(company_name, company_description)

                if result and result != "N/A":
                    self.usage_stats['openai_success'] += 1
                    logger.info(f"[MultiAI] OpenAI API (フォールバック) でメール生成成功: {company_name}")
                    return result
                else:
                    # リトライ可能なエラーの場合
                    if retry_count < max_retries:
                        retry_count += 1
                        wait_time = 2 ** retry_count  # 指数バックオフ: 2秒、4秒、8秒...
                        logger.warning(f"[MultiAI] OpenAI API でメール生成失敗、{wait_time}秒待機してリトライ: {company_name}")
                        import time
                        time.sleep(wait_time)
                        continue
                    else:
                        self.usage_stats['openai_failure'] += 1
                        logger.warning(f"[MultiAI] OpenAI API でメール生成失敗（リトライ上限）: {company_name}")
                        return None

            except Exception as e:
                error_str = str(e).lower()
                # 一時的なエラー（リトライ可能）かどうかを判定
                is_retryable = any(keyword in error_str for keyword in [
                    'timeout', 'connection', '429', '500', '502', '503', '504',
                    'rate limit', 'quota', 'too many requests', 'service unavailable',
                    'api', 'error', 'retry'
                ])
                
                if is_retryable and retry_count < max_retries:
                    retry_count += 1
                    wait_time = 2 ** retry_count  # 指数バックオフ
                    logger.warning(f"[MultiAI] OpenAI API 一時的エラー発生、{wait_time}秒待機してリトライ: {e}")
                    import time
                    time.sleep(wait_time)
                    continue
                else:
                    self.usage_stats['openai_failure'] += 1
                    logger.error(f"[MultiAI] OpenAI API 例外発生: {e}")
                    return None
        
        return None

    def generate_sales_email(self, company_name: str, company_description: str) -> str:
        """
        企業情報を基に営業メールを生成（自動フォールバック機能付き）

        処理フロー:
        1. Gemini API で生成を試行
        2. 失敗した場合、OpenAI API で生成を試行
        3. 両方失敗した場合、"N/A" を返す

        Args:
            company_name (str): 企業名
            company_description (str): 企業概要

        Returns:
            str: 生成された営業メール（両方失敗時は "N/A"）
        """
        self.usage_stats['total_requests'] += 1

        # 企業情報の検証
        if not company_name or company_description == "N/A":
            logger.warning(f"[MultiAI] 企業情報が不十分です: {company_name}, {company_description}")
            self.usage_stats['na_count'] += 1
            return "N/A"

        # Step 1: Gemini API で試行
        result = self._try_gemini(company_name, company_description)
        if result:
            self._log_api_usage("Gemini", company_name)
            return result

        # Step 2: OpenAI API (フォールバック) で試行
        logger.warning(f"[MultiAI] Gemini API失敗、OpenAI API にフォールバック: {company_name}")
        result = self._try_openai(company_name, company_description)
        if result:
            self._log_api_usage("OpenAI (Fallback)", company_name)
            return result

        # Step 3: 両方失敗
        logger.error(f"[MultiAI] 両方のAPI失敗、N/A を返します: {company_name}")
        self.usage_stats['na_count'] += 1
        return "N/A"

    def _log_api_usage(self, api_name: str, company_name: str) -> None:
        """
        API使用状況をログに記録

        Args:
            api_name (str): 使用したAPI名
            company_name (str): 企業名
        """
        logger.info(
            f"[MultiAI] API使用: {api_name} | テンプレート: {self.template_id} | "
            f"企業: {company_name}"
        )

    def get_usage_stats(self) -> Dict[str, int]:
        """
        API使用統計を取得

        Returns:
            Dict[str, int]: API使用統計
        """
        return self.usage_stats.copy()

    def print_usage_stats(self) -> None:
        """
        API使用統計をログに出力
        """
        logger.info("=" * 60)
        logger.info(f"[MultiAI] API使用統計 (テンプレート: {self.template_id})")
        logger.info("=" * 60)
        logger.info(f"総リクエスト数: {self.usage_stats['total_requests']}")
        logger.info(f"Gemini API 成功: {self.usage_stats['gemini_success']}")
        logger.info(f"Gemini API 失敗: {self.usage_stats['gemini_failure']}")
        logger.info(f"OpenAI API 成功 (フォールバック): {self.usage_stats['openai_success']}")
        logger.info(f"OpenAI API 失敗: {self.usage_stats['openai_failure']}")
        logger.info(f"N/A 出力: {self.usage_stats['na_count']}")

        # 成功率の計算
        total = self.usage_stats['total_requests']
        if total > 0:
            success_rate = ((self.usage_stats['gemini_success'] + self.usage_stats['openai_success']) / total) * 100
            logger.info(f"全体成功率: {success_rate:.2f}%")

            if self.usage_stats['gemini_success'] + self.usage_stats['gemini_failure'] > 0:
                gemini_rate = (self.usage_stats['gemini_success'] /
                              (self.usage_stats['gemini_success'] + self.usage_stats['gemini_failure'])) * 100
                logger.info(f"Gemini API 成功率: {gemini_rate:.2f}%")

            if self.usage_stats['openai_success'] > 0:
                fallback_rate = (self.usage_stats['openai_success'] / total) * 100
                logger.info(f"フォールバック使用率: {fallback_rate:.2f}%")

        logger.info("=" * 60)

    def test_connection(self) -> Dict[str, bool]:
        """
        両方のAPI接続をテスト

        Returns:
            Dict[str, bool]: 各APIの接続テスト結果
        """
        logger.info("[MultiAI] API接続テストを開始")

        results = {
            'gemini': self.gemini_client.test_connection(),
            'openai': self.openai_client.test_connection()
        }

        if results['gemini']:
            logger.info("[MultiAI] Gemini API: 接続成功 ✓")
        else:
            logger.error("[MultiAI] Gemini API: 接続失敗 ✗")

        if results['openai']:
            logger.info("[MultiAI] OpenAI API: 接続成功 ✓")
        else:
            logger.error("[MultiAI] OpenAI API: 接続失敗 ✗")

        return results
