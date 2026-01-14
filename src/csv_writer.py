"""
CSV出力モジュール
企業データをCSV形式で出力する
"""

import os
import csv
from typing import List, Dict, Any, Optional
from pathlib import Path
import datetime

from .logger import get_logger
from .config_manager import get_config


class CSVWriter:
    """CSV出力クラス"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.config = get_config()
        self.output_config = self.config.get_output_config()
        
        # 出力設定
        self.output_dir = self.output_config.get('directory', './output')
        self.file_prefix = self.output_config.get('file_prefix', 'output')
        self.encoding = self.output_config.get('encoding', 'utf-8-sig')  # BOM付きUTF-8
        self.headers = self.output_config.get('csv_headers', [])
        
        # 出力ディレクトリの作成
        os.makedirs(self.output_dir, exist_ok=True)
    
    def write_csv(self, companies: List[Dict[str, Any]], file_number: int) -> str:
        """
        企業データをCSVファイルに出力（バッチモード）

        Args:
            companies: 企業データのリスト
            file_number: ファイル番号

        Returns:
            出力されたファイルのパス
        """
        filename = f"{self.file_prefix}_{file_number}.csv"
        filepath = os.path.join(self.output_dir, filename)

        self.logger.info(f"CSV出力開始: {filepath} ({len(companies)}件)")

        try:
            with open(filepath, 'w', newline='', encoding=self.encoding) as csvfile:
                writer = csv.DictWriter(
                    csvfile,
                    fieldnames=self.headers,
                    extrasaction='ignore'  # 余分なフィールドを無視
                )

                # ヘッダー行の書き込み
                writer.writeheader()

                # データ行の書き込み
                for company in companies:
                    # ヘッダーに対応するデータのみ抽出
                    row_data = {}
                    for header in self.headers:
                        row_data[header] = company.get(header, 'N/A')

                    writer.writerow(row_data)

            self.logger.info(f"CSV出力完了: {filepath}")
            return filepath

        except Exception as e:
            self.logger.error(f"CSV出力エラー ({filepath}): {e}")
            raise

    def write_single_csv(self, companies: List[Dict[str, Any]], max_items: int, is_partial: bool = False) -> str:
        """
        全データを1つのCSVファイルに出力（一括出力モード）

        Args:
            companies: 企業データのリスト
            max_items: 指定された最大件数（ファイル名に使用）
            is_partial: 部分保存かどうか（中断時など）

        Returns:
            出力されたファイルのパス
        """
        # タイムスタンプ生成
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')

        # ファイル名生成
        actual_count = len(companies)
        if is_partial:
            filename = f"{self.file_prefix}_{actual_count}items_partial_{timestamp}.csv"
        else:
            filename = f"{self.file_prefix}_{max_items}items_{timestamp}.csv"

        filepath = os.path.join(self.output_dir, filename)

        self.logger.info(f"一括CSV出力開始: {filepath} ({actual_count}件)")

        try:
            with open(filepath, 'w', newline='', encoding=self.encoding) as csvfile:
                writer = csv.DictWriter(
                    csvfile,
                    fieldnames=self.headers,
                    extrasaction='ignore'  # 余分なフィールドを無視
                )

                # ヘッダー行の書き込み
                writer.writeheader()

                # データ行の書き込み（進捗ログ付き）
                for i, company in enumerate(companies, start=1):
                    # ヘッダーに対応するデータのみ抽出
                    row_data = {}
                    for header in self.headers:
                        row_data[header] = company.get(header, 'N/A')

                    writer.writerow(row_data)

                    # 進捗ログ（100件ごと）
                    if i % 100 == 0 or i == actual_count:
                        percentage = (i / actual_count) * 100
                        self.logger.debug(f"CSV書き込み進捗: {i}/{actual_count}件 ({percentage:.1f}%)")

            self.logger.info(f"一括CSV出力完了: {filepath}")
            return filepath

        except Exception as e:
            self.logger.error(f"一括CSV出力エラー ({filepath}): {e}")
            raise
    
    def write_csv_with_metadata(self, companies: List[Dict[str, Any]], file_number: int, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        メタデータ付きCSV出力
        
        Args:
            companies: 企業データのリスト
            file_number: ファイル番号
            metadata: メタデータ（処理情報など）
            
        Returns:
            出力されたファイルのパス
        """
        filepath = self.write_csv(companies, file_number)
        
        # メタデータがある場合は、同じディレクトリに情報ファイルを作成
        if metadata:
            meta_filename = f"{self.file_prefix}_{file_number}_info.txt"
            meta_filepath = os.path.join(self.output_dir, meta_filename)
            
            try:
                with open(meta_filepath, 'w', encoding='utf-8') as metafile:
                    metafile.write(f"CSV出力情報: {os.path.basename(filepath)}\n")
                    metafile.write(f"出力日時: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    metafile.write(f"データ件数: {len(companies)}件\n")
                    metafile.write("\n=== 処理情報 ===\n")
                    
                    for key, value in metadata.items():
                        metafile.write(f"{key}: {value}\n")
                
                self.logger.debug(f"メタデータファイル作成: {meta_filepath}")
                
            except Exception as e:
                self.logger.warning(f"メタデータファイル作成エラー: {e}")
        
        return filepath
    
    def get_output_summary(self, companies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        出力データのサマリー情報を生成
        
        Args:
            companies: 企業データのリスト
            
        Returns:
            サマリー情報の辞書
        """
        if not companies:
            return {
                'total_count': 0,
                'field_completion': {},
                'sample_data': []
            }
        
        # フィールド完成度の計算
        field_completion = {}
        for header in self.headers:
            completed = sum(1 for company in companies if company.get(header, 'N/A') != 'N/A')
            field_completion[header] = {
                'completed': completed,
                'total': len(companies),
                'rate': round((completed / len(companies)) * 100, 1)
            }
        
        return {
            'total_count': len(companies),
            'field_completion': field_completion,
            'sample_data': companies[:3],  # 最初の3件をサンプルとして
            'headers': self.headers
        }
    
    def validate_data(self, companies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        出力前のデータ検証
        
        Args:
            companies: 企業データのリスト
            
        Returns:
            検証結果の辞書
        """
        validation_result = {
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'stats': {}
        }
        
        if not companies:
            validation_result['errors'].append("出力データが空です")
            validation_result['is_valid'] = False
            return validation_result
        
        # データ型チェック
        if not isinstance(companies, list):
            validation_result['errors'].append("企業データがリスト形式ではありません")
            validation_result['is_valid'] = False
            return validation_result
        
        # 各レコードの検証
        empty_records = 0
        for i, company in enumerate(companies):
            if not isinstance(company, dict):
                validation_result['errors'].append(f"レコード{i+1}: 辞書形式ではありません")
                validation_result['is_valid'] = False
                continue
            
            # すべてのフィールドが N/A の場合
            if all(company.get(header, 'N/A') == 'N/A' for header in self.headers):
                empty_records += 1
        
        # 統計情報
        validation_result['stats'] = {
            'total_records': len(companies),
            'empty_records': empty_records,
            'valid_records': len(companies) - empty_records
        }
        
        # 警告の生成
        if empty_records > 0:
            rate = (empty_records / len(companies)) * 100
            validation_result['warnings'].append(f"データが空のレコードが{empty_records}件 ({rate:.1f}%)あります")
        
        if empty_records == len(companies):
            validation_result['errors'].append("すべてのレコードが空です")
            validation_result['is_valid'] = False
        
        return validation_result
    
    def get_next_file_number(self) -> int:
        """次のファイル番号を取得"""
        existing_files = []
        
        try:
            if os.path.exists(self.output_dir):
                for filename in os.listdir(self.output_dir):
                    if filename.startswith(self.file_prefix) and filename.endswith('.csv'):
                        # ファイル名から番号を抽出
                        try:
                            parts = filename.replace('.csv', '').split('_')
                            if len(parts) >= 2 and parts[-1].isdigit():
                                existing_files.append(int(parts[-1]))
                        except (ValueError, IndexError):
                            continue
        except Exception as e:
            self.logger.warning(f"既存ファイル確認エラー: {e}")
        
        return max(existing_files, default=0) + 1
    
    def cleanup_old_files(self, keep_count: int = 10) -> None:
        """
        古いファイルのクリーンアップ
        
        Args:
            keep_count: 保持するファイル数
        """
        try:
            if not os.path.exists(self.output_dir):
                return
            
            csv_files = []
            for filename in os.listdir(self.output_dir):
                if filename.startswith(self.file_prefix) and filename.endswith('.csv'):
                    filepath = os.path.join(self.output_dir, filename)
                    mtime = os.path.getmtime(filepath)
                    csv_files.append((filepath, mtime, filename))
            
            # 変更時刻でソート（新しいものが先頭）
            csv_files.sort(key=lambda x: x[1], reverse=True)
            
            # 保持数を超えるファイルを削除
            if len(csv_files) > keep_count:
                for filepath, _, filename in csv_files[keep_count:]:
                    try:
                        os.remove(filepath)
                        self.logger.info(f"古いファイルを削除: {filename}")
                        
                        # 対応する情報ファイルも削除
                        info_file = filepath.replace('.csv', '_info.txt')
                        if os.path.exists(info_file):
                            os.remove(info_file)
                            
                    except Exception as e:
                        self.logger.warning(f"ファイル削除エラー ({filename}): {e}")
        
        except Exception as e:
            self.logger.error(f"ファイルクリーンアップエラー: {e}")


# グローバルインスタンス
_csv_writer: Optional[CSVWriter] = None


def get_csv_writer() -> CSVWriter:
    """CSV出力インスタンスを取得（シングルトン）"""
    global _csv_writer
    if _csv_writer is None:
        _csv_writer = CSVWriter()
    return _csv_writer