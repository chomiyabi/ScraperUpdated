"""
対話処理モジュール
ユーザーとの対話を管理する
"""

import sys
from typing import Dict, Any, Optional
from .logger import get_logger


class InteractiveManager:
    """対話管理クラス"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
    
    def ask_user_continue(self, batch_info: Dict[str, Any]) -> bool:
        """
        ユーザーに処理継続の確認を取る
        
        Args:
            batch_info: バッチ処理の情報
            
        Returns:
            True: 処理継続, False: 処理終了
        """
        batch_num = batch_info.get('batch_number', 1)
        items_count = batch_info.get('items_count', 0)
        total_processed = batch_info.get('total_processed', 0)
        
        print("\n" + "=" * 60)
        print(f"📊 バッチ {batch_num} 処理完了")
        print("=" * 60)
        print(f"今回取得件数: {items_count} 件")
        print(f"累計処理件数: {total_processed} 件")
        print("-" * 60)
        
        while True:
            try:
                print("\n次の100件を処理しますか？")
                print("  [c] 続ける (Continue)")
                print("  [s] 停止 (Stop)")
                print("  [q] 終了 (Quit)")
                
                user_input = input("\n選択してください [c/s/q]: ").strip().lower()
                
                if user_input in ['c', 'continue', '続ける', 'はい', 'y', 'yes']:
                    self.logger.info(f"ユーザー指示: 処理継続 (バッチ{batch_num})")
                    print("処理を継続します...\n")
                    return True
                
                elif user_input in ['s', 'stop', 'ストップ', '停止']:
                    self.logger.info(f"ユーザー指示: 処理停止 (バッチ{batch_num})")
                    print("処理を停止します。")
                    return False
                
                elif user_input in ['q', 'quit', '終了', 'いいえ', 'n', 'no']:
                    self.logger.info(f"ユーザー指示: アプリケーション終了 (バッチ{batch_num})")
                    print("アプリケーションを終了します。")
                    sys.exit(0)
                
                else:
                    print(f"無効な入力です: '{user_input}'. c, s, q のいずれかを入力してください。")
                    continue
                    
            except KeyboardInterrupt:
                self.logger.info("ユーザーによる割り込み (Ctrl+C)")
                print("\n\n処理が中断されました。")
                return False
            
            except EOFError:
                self.logger.info("入力ストリーム終了")
                print("\n入力が終了しました。処理を停止します。")
                return False
    
    def show_processing_status(self, status: Dict[str, Any]) -> None:
        """処理状況の表示"""
        current_page = status.get('current_page', 0)
        total_items = status.get('total_collected', 0)
        
        print(f"\r処理中... [ページ: {current_page}, 取得件数: {total_items}]", end="", flush=True)
    
    def show_batch_summary(self, batch_data: Dict[str, Any]) -> None:
        """バッチ処理結果のサマリー表示"""
        print("\n" + "-" * 40)
        print("📈 取得データサマリー")
        print("-" * 40)
        
        if 'field_summary' in batch_data:
            field_summary = batch_data['field_summary']
            for field, stats in field_summary.items():
                rate = stats.get('rate', 0)
                extracted = stats.get('extracted', 0)
                total = stats.get('total', 0)
                print(f"{field}: {rate}% ({extracted}/{total})")
        
        if 'sample_data' in batch_data and batch_data['sample_data']:
            print("\n📝 サンプルデータ (1件目):")
            sample = batch_data['sample_data'][0]
            for field, value in sample.items():
                display_value = value[:50] + "..." if len(str(value)) > 50 else value
                print(f"  {field}: {display_value}")
    
    def show_estimation_info(self, estimation: Dict[str, Any]) -> None:
        """推定情報の表示"""
        print("\n" + "=" * 50)
        print("📊 データ量推定")
        print("=" * 50)
        print(f"サンプルページ数: {estimation.get('sample_pages', 0)} ページ")
        print(f"平均取得件数: {estimation.get('average_items_per_page', 0)} 件/ページ")
        print(f"推定総ページ数: {estimation.get('estimated_total_pages', 0)} ページ")
        print(f"推定総データ件数: {estimation.get('estimated_total_items', 0)} 件")
        
        if 'sample_data' in estimation:
            print("\nサンプルページ詳細:")
            for sample in estimation['sample_data']:
                print(f"  ページ {sample['page']}: {sample['count']} 件")
        
        print("-" * 50)
    
    def confirm_start_processing(self, base_url: str, estimation: Optional[Dict[str, Any]] = None, auto_confirm: bool = False, max_items: Optional[int] = None) -> bool:
        """
        処理開始の確認

        Args:
            base_url: 対象URL
            estimation: 推定情報
            auto_confirm: 自動確認フラグ
            max_items: 最大収集件数（一括出力モード時）

        Returns:
            True: 処理開始, False: キャンセル
        """
        print("\n" + "=" * 60)
        print("🚀 スクレイピング処理開始確認")
        print("=" * 60)
        print(f"対象URL: {base_url}")

        # 出力モードの判定と表示
        is_single_output = max_items is not None
        if is_single_output:
            print(f"\n📄 出力モード: 一括出力モード")
            print(f"   - 目標件数: {max_items} 件")
            print(f"   - 出力ファイル: 1ファイル (タイムスタンプ付き)")
            print(f"   - ユーザー確認: なし（自動継続）")
        else:
            from .config_manager import get_config
            batch_size = get_config().get('app.batch_size', 100)
            print(f"\n📄 出力モード: バッチ出力モード（従来）")
            print(f"   - バッチサイズ: {batch_size} 件")
            print(f"   - 出力ファイル: 複数ファイル (output_1.csv, output_2.csv, ...)")
            print(f"   - ユーザー確認: {batch_size}件ごと")

        if estimation:
            print(f"\n推定データ件数: 約 {estimation.get('estimated_total_items', '不明')} 件")
            print(f"推定処理時間: 約 {self._estimate_processing_time(estimation, max_items)} 分")

        print("\n⚠️  注意事項:")
        print("- 各リクエスト間に1秒以上の間隔を空けます")
        print("- 処理中断はいつでも可能です (Ctrl+C)")
        if is_single_output:
            print("- 中断時は収集済みデータを部分保存します")

        # テストモードでは自動確認
        if auto_confirm:
            print("\n[テストモード] 自動的に処理を開始します...")
            self.logger.info("テストモード: 処理開始自動承認")
            return True

        while True:
            try:
                user_input = input("\n処理を開始しますか？ [y/n]: ").strip().lower()

                if user_input in ['y', 'yes', 'はい', '開始']:
                    self.logger.info(f"ユーザー確認: 処理開始承認 (モード: {'一括出力' if is_single_output else 'バッチ出力'})")
                    return True
                elif user_input in ['n', 'no', 'いいえ', '中止']:
                    self.logger.info("ユーザー確認: 処理開始拒否")
                    return False
                else:
                    print("y または n を入力してください。")

            except KeyboardInterrupt:
                print("\n処理をキャンセルしました。")
                return False
            except EOFError:
                print("\n[入力エラー] 自動的に処理をキャンセルします。")
                self.logger.info("EOFError: 処理キャンセル")
                return False
    
    def _estimate_processing_time(self, estimation: Dict[str, Any], max_items: Optional[int] = None) -> int:
        """
        処理時間の推定（分単位）

        Args:
            estimation: 推定情報
            max_items: 最大収集件数（指定時はこちらを優先）

        Returns:
            推定処理時間（分）
        """
        # max_items指定時はそれを使用、未指定時は推定値を使用
        total_items = max_items if max_items else estimation.get('estimated_total_items', 0)
        if total_items <= 0:
            return 0

        # 1件あたり約1秒（リクエスト間隔含む）と仮定
        # さらに外部API処理時間を考慮して2倍
        estimated_seconds = total_items * 2
        estimated_minutes = max(1, estimated_seconds // 60)

        return estimated_minutes
    
    def show_final_summary(self, total_processed: int, batches: int, output_file: Optional[str] = None) -> None:
        """
        最終サマリーの表示

        Args:
            total_processed: 総処理件数
            batches: 処理バッチ数
            output_file: 出力ファイルパス（一括出力モード時）
        """
        print("\n" + "=" * 60)
        print("✅ 処理完了サマリー")
        print("=" * 60)
        print(f"総処理件数: {total_processed} 件")

        if output_file:
            # 一括出力モード
            print(f"出力モード: 一括出力")
            print(f"出力ファイル: {output_file}")
        else:
            # バッチ出力モード（従来）
            print(f"出力モード: バッチ出力")
            print(f"処理バッチ数: {batches} バッチ")
            print(f"出力ファイル数: {batches} ファイル")
            print("-" * 60)
            print("出力ファイル:")
            for i in range(1, batches + 1):
                print(f"  output_{i}.csv")

        print("=" * 60)


# グローバルインスタンス
_interactive_manager: Optional[InteractiveManager] = None


def get_interactive_manager() -> InteractiveManager:
    """対話管理インスタンスを取得（シングルトン）"""
    global _interactive_manager
    if _interactive_manager is None:
        _interactive_manager = InteractiveManager()
    return _interactive_manager