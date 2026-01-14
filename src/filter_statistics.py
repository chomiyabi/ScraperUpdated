"""
フィルタリング統計情報管理モジュール
フィルタリング結果の統計情報を収集・管理する
"""

from typing import Dict, List
from collections import defaultdict
from .logger import get_logger


class FilterStatistics:
    """フィルタリング統計情報管理クラス"""

    def __init__(self):
        self.logger = get_logger(__name__)
        self.total_count = 0  # 総取得件数
        self.passed_count = 0  # フィルタリング通過件数
        self.skipped_count = 0  # スキップ件数
        self.skip_reasons = defaultdict(int)  # スキップ理由ごとのカウント

    def add_passed(self):
        """フィルタリング通過企業を記録"""
        self.total_count += 1
        self.passed_count += 1

    def add_skipped(self, reasons: List[str]):
        """
        フィルタリング不通過企業を記録

        Args:
            reasons: スキップ理由のリスト
        """
        self.total_count += 1
        self.skipped_count += 1

        # 各理由をカウント
        for reason in reasons:
            self.skip_reasons[reason] += 1

    def get_statistics(self) -> Dict[str, any]:
        """
        統計情報を取得

        Returns:
            統計情報の辞書
        """
        return {
            'total': self.total_count,
            'passed': self.passed_count,
            'skipped': self.skipped_count,
            'pass_rate': (self.passed_count / self.total_count * 100) if self.total_count > 0 else 0,
            'skip_reasons': dict(self.skip_reasons)
        }

    def print_statistics(self):
        """統計情報をコンソールに出力"""
        stats = self.get_statistics()

        print("\n" + "=" * 50)
        print("フィルタリング統計")
        print("=" * 50)
        print(f"総取得件数: {stats['total']}件")
        print(f"フィルタリング通過件数: {stats['passed']}件 ({stats['pass_rate']:.1f}%)")
        print(f"スキップ件数: {stats['skipped']}件 ({100 - stats['pass_rate']:.1f}%)")

        if stats['skip_reasons']:
            print("\nスキップ理由内訳:")
            # スキップ理由を件数の多い順にソート
            sorted_reasons = sorted(stats['skip_reasons'].items(), key=lambda x: x[1], reverse=True)
            for reason, count in sorted_reasons:
                percentage = (count / stats['skipped'] * 100) if stats['skipped'] > 0 else 0
                print(f"  - {reason}: {count}件 ({percentage:.1f}%)")

        print("=" * 50 + "\n")

        # ログにも記録
        self.logger.info(f"フィルタリング統計 - 総取得: {stats['total']}, 通過: {stats['passed']}, スキップ: {stats['skipped']}")

    def reset(self):
        """統計情報をリセット"""
        self.total_count = 0
        self.passed_count = 0
        self.skipped_count = 0
        self.skip_reasons.clear()
        self.logger.debug("フィルタリング統計をリセットしました")


# グローバルインスタンス
_filter_statistics = None


def get_filter_statistics() -> FilterStatistics:
    """フィルタリング統計インスタンスを取得（シングルトン）"""
    global _filter_statistics
    if _filter_statistics is None:
        _filter_statistics = FilterStatistics()
    return _filter_statistics
