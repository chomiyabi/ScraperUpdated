"""
ログ管理モジュール
アプリケーション全体のログ設定と管理を行う
"""

import os
import logging
import logging.handlers
from typing import Optional
from .config_manager import get_config


class LoggerManager:
    """ログ管理クラス"""
    
    def __init__(self):
        self.loggers = {}
        self._setup_logging()
    
    def _setup_logging(self) -> None:
        """ログ設定のセットアップ"""
        config = get_config()
        logging_config = config.get_logging_config()
        
        # ログレベルの設定
        level = getattr(logging, logging_config.get('level', 'INFO').upper())
        
        # フォーマッターの設定
        formatter = logging.Formatter(
            logging_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        
        # ルートロガーの設定
        root_logger = logging.getLogger()
        root_logger.setLevel(level)
        
        # 既存のハンドラーをクリア
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
        
        # コンソールハンドラーの設定
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
        
        # ファイルハンドラーの設定
        log_file = logging_config.get('file')
        if log_file:
            # ログディレクトリの作成
            log_dir = os.path.dirname(log_file)
            if log_dir:
                os.makedirs(log_dir, exist_ok=True)
            
            # ローテーティングファイルハンドラーの設定
            max_bytes = logging_config.get('max_bytes', 10485760)  # デフォルト10MB
            backup_count = logging_config.get('backup_count', 5)
            
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        指定された名前のロガーを取得
        
        Args:
            name: ロガー名
            
        Returns:
            ロガーインスタンス
        """
        if name not in self.loggers:
            self.loggers[name] = logging.getLogger(name)
        return self.loggers[name]


# ロガーマネージャーインスタンス（シングルトン）
_logger_manager: Optional[LoggerManager] = None


def get_logger(name: str = __name__) -> logging.Logger:
    """
    ロガーを取得
    
    Args:
        name: ロガー名（デフォルトは呼び出し元のモジュール名）
        
    Returns:
        ロガーインスタンス
    """
    global _logger_manager
    if _logger_manager is None:
        _logger_manager = LoggerManager()
    return _logger_manager.get_logger(name)


def setup_logging() -> None:
    """ログ設定を初期化"""
    global _logger_manager
    _logger_manager = LoggerManager()