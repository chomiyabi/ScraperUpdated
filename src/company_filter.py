"""
企業データフィルタリングモジュール
売上、従業員数による企業データのフィルタリング
"""

from typing import Dict, Any, List, Optional, Tuple
from .logger import get_logger
from .data_normalizer import get_data_normalizer


class CompanyFilter:
    """企業データフィルタリングクラス"""

    # 最小売上（円）
    MIN_REVENUE = 300000000  # 3億円

    # 最小従業員数
    MIN_EMPLOYEES = 30

    def __init__(self):
        self.logger = get_logger(__name__)
        self.normalizer = get_data_normalizer()

    def check_revenue(self, revenue_str: str) -> Tuple[bool, str]:
        """
        売上チェック

        Args:
            revenue_str: 売上高の文字列

        Returns:
            (通過/不通過, 理由)
        """
        try:
            if not revenue_str or revenue_str in ['N/A', '-', '未設定', 'なし', '']:
                return False, "売上がN/A"

            # 売上を数値に変換
            revenue = self.normalizer.normalize_revenue(revenue_str)

            if revenue is None:
                return False, f"売上の数値変換失敗: {revenue_str}"

            # 最小売上チェック
            if revenue >= self.MIN_REVENUE:
                self.logger.debug(f"売上フィルタ通過: {revenue_str} ({revenue}円 >= {self.MIN_REVENUE}円)")
                return True, f"売上: {revenue}円"
            else:
                self.logger.debug(f"売上フィルタ不通過: {revenue_str} ({revenue}円 < {self.MIN_REVENUE}円)")
                return False, f"売上が{self.MIN_REVENUE}円未満"

        except Exception as e:
            self.logger.error(f"売上チェックエラー: {revenue_str} - {e}")
            return False, f"売上チェックエラー: {e}"

    def check_employee_count(self, count_str: str) -> Tuple[bool, str]:
        """
        従業員数チェック

        Args:
            count_str: 従業員数の文字列

        Returns:
            (通過/不通過, 理由)
        """
        try:
            if not count_str or count_str in ['N/A', '-', '未設定', 'なし', '']:
                return False, "従業員数がN/A"

            # 従業員数を数値に変換
            count = self.normalizer.normalize_employee_count(count_str)

            if count is None:
                return False, f"従業員数の数値変換失敗: {count_str}"

            # 最小従業員数チェック
            if count >= self.MIN_EMPLOYEES:
                self.logger.debug(f"従業員数フィルタ通過: {count_str} ({count}名 >= {self.MIN_EMPLOYEES}名)")
                return True, f"従業員数: {count}名"
            else:
                self.logger.debug(f"従業員数フィルタ不通過: {count_str} ({count}名 < {self.MIN_EMPLOYEES}名)")
                return False, f"従業員数が{self.MIN_EMPLOYEES}名未満"

        except Exception as e:
            self.logger.error(f"従業員数チェックエラー: {count_str} - {e}")
            return False, f"従業員数チェックエラー: {e}"

    def filter_company(self, company: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        統合フィルタリング（2条件すべてをAND判定）

        Args:
            company: 企業データ辞書
                     {'name': 企業名, 'revenue': 売上, 'employees': 従業員数, ...}

        Returns:
            (通過/不通過, スキップ理由リスト)
        """
        skip_reasons = []

        # 売上チェック
        revenue = company.get('revenue', 'N/A')
        revenue_pass, revenue_reason = self.check_revenue(revenue)
        if not revenue_pass:
            skip_reasons.append(revenue_reason)

        # 従業員数チェック
        employees = company.get('employees', 'N/A')
        employees_pass, employees_reason = self.check_employee_count(employees)
        if not employees_pass:
            skip_reasons.append(employees_reason)

        # すべての条件を満たす場合のみ通過
        passed = revenue_pass and employees_pass

        if passed:
            self.logger.info(f"フィルタリング通過: {company.get('name', '不明')}")
            return True, []
        else:
            self.logger.info(f"フィルタリング不通過: {company.get('name', '不明')} - 理由: {', '.join(skip_reasons)}")
            return False, skip_reasons


# グローバルインスタンス
_company_filter: Optional[CompanyFilter] = None


def get_company_filter() -> CompanyFilter:
    """企業フィルタインスタンスを取得（シングルトン）"""
    global _company_filter
    if _company_filter is None:
        _company_filter = CompanyFilter()
    return _company_filter
