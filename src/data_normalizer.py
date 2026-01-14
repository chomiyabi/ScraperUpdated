"""
データ正規化モジュール
売上高、従業員数などのデータを数値に変換する
"""

from typing import Optional
import re
from .logger import get_logger


class DataNormalizer:
    """データ正規化クラス"""

    def __init__(self):
        self.logger = get_logger(__name__)

    def normalize_revenue(self, revenue_str: str) -> Optional[int]:
        """
        売上高を数値に変換（円単位）

        Args:
            revenue_str: 売上高の文字列（例: 「3億円」「300,000,000円」「3.5億」）

        Returns:
            売上高の数値（円単位）、変換できない場合はNone
        """
        try:
            if not revenue_str or revenue_str in ['N/A', '-', '未設定', 'なし', '']:
                return None

            # 文字列をクリーンアップ
            clean_str = revenue_str.strip()

            # カンマを除去
            clean_str = clean_str.replace(',', '')
            clean_str = clean_str.replace('，', '')

            # 「円」「¥」「￥」を除去
            clean_str = clean_str.replace('円', '')
            clean_str = clean_str.replace('¥', '')
            clean_str = clean_str.replace('￥', '')
            clean_str = clean_str.strip()

            # パターン1: 「3億」「3.5億」「30億」などの億単位
            pattern_oku = r'^(\d+(?:\.\d+)?)\s*億'
            match_oku = re.search(pattern_oku, clean_str)
            if match_oku:
                value = float(match_oku.group(1))
                result = int(value * 100000000)  # 億→円
                self.logger.debug(f"売上正規化: {revenue_str} -> {result}円")
                return result

            # パターン2: 「3000万」「3000万円」などの万単位
            pattern_man = r'^(\d+(?:\.\d+)?)\s*万'
            match_man = re.search(pattern_man, clean_str)
            if match_man:
                value = float(match_man.group(1))
                result = int(value * 10000)  # 万→円
                self.logger.debug(f"売上正規化: {revenue_str} -> {result}円")
                return result

            # パターン3: 「3千万」「3000千円」などの千単位
            pattern_sen = r'^(\d+(?:\.\d+)?)\s*千'
            match_sen = re.search(pattern_sen, clean_str)
            if match_sen:
                value = float(match_sen.group(1))
                result = int(value * 1000)  # 千→円
                self.logger.debug(f"売上正規化: {revenue_str} -> {result}円")
                return result

            # パターン4: 純粋な数値（カンマなし、単位なし）
            # 例: "300000000" → 300000000円
            pattern_num = r'^(\d+(?:\.\d+)?)$'
            match_num = re.search(pattern_num, clean_str)
            if match_num:
                value = float(match_num.group(1))
                result = int(value)
                self.logger.debug(f"売上正規化: {revenue_str} -> {result}円")
                return result

            # 変換できない場合
            self.logger.warning(f"売上正規化失敗: {revenue_str}")
            return None

        except Exception as e:
            self.logger.error(f"売上正規化エラー: {revenue_str} - {e}")
            return None

    def normalize_employee_count(self, count_str: str) -> Optional[int]:
        """
        従業員数を数値に変換

        Args:
            count_str: 従業員数の文字列（例: 「30名」「30人」「30」）

        Returns:
            従業員数の数値、変換できない場合はNone
        """
        try:
            if not count_str or count_str in ['N/A', '-', '未設定', 'なし', '']:
                return None

            # 文字列をクリーンアップ
            clean_str = count_str.strip()

            # カンマを除去
            clean_str = clean_str.replace(',', '')
            clean_str = clean_str.replace('，', '')

            # 「名」「人」を除去
            clean_str = clean_str.replace('名', '')
            clean_str = clean_str.replace('人', '')
            clean_str = clean_str.strip()

            # パターン1: 純粋な数値
            # 例: "30" → 30
            pattern_num = r'^(\d+)$'
            match_num = re.search(pattern_num, clean_str)
            if match_num:
                result = int(match_num.group(1))
                self.logger.debug(f"従業員数正規化: {count_str} -> {result}")
                return result

            # パターン2: 範囲表記（例: 「30～50名」）→ 下限値を採用
            pattern_range = r'^(\d+)\s*[～~-]\s*\d+'
            match_range = re.search(pattern_range, clean_str)
            if match_range:
                result = int(match_range.group(1))
                self.logger.debug(f"従業員数正規化（範囲）: {count_str} -> {result}")
                return result

            # 変換できない場合
            self.logger.warning(f"従業員数正規化失敗: {count_str}")
            return None

        except Exception as e:
            self.logger.error(f"従業員数正規化エラー: {count_str} - {e}")
            return None


# グローバルインスタンス
_data_normalizer: Optional[DataNormalizer] = None


def get_data_normalizer() -> DataNormalizer:
    """データ正規化インスタンスを取得（シングルトン）"""
    global _data_normalizer
    if _data_normalizer is None:
        _data_normalizer = DataNormalizer()
    return _data_normalizer
