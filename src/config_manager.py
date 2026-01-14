"""
設定管理モジュール
設定ファイルと環境変数の読み込み・検証を行う
"""

import os
import yaml
from typing import Dict, Any, Optional
from dotenv import load_dotenv


class ConfigManager:
    """設定管理クラス"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        初期化
        
        Args:
            config_path: 設定ファイルのパス
        """
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        self._load_config()
        self._load_env_variables()
        self._validate_config()
    
    def _load_config(self) -> None:
        """設定ファイルを読み込む"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as file:
                self.config = yaml.safe_load(file) or {}
        except FileNotFoundError:
            raise FileNotFoundError(f"設定ファイルが見つかりません: {self.config_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"設定ファイルの形式が正しくありません: {e}")
    
    def _load_env_variables(self) -> None:
        """環境変数を読み込む"""
        # .envファイルを読み込む
        load_dotenv()
        
        # API設定を環境変数から取得
        if 'api' in self.config and 'google_search' in self.config['api']:
            google_config = self.config['api']['google_search']
            google_config['api_key'] = os.getenv('GOOGLE_API_KEY', google_config.get('api_key', ''))
            google_config['search_engine_id'] = os.getenv('GOOGLE_SEARCH_ENGINE_ID', google_config.get('search_engine_id', ''))
        
        # ログレベルを環境変数から取得
        if 'logging' in self.config:
            self.config['logging']['level'] = os.getenv('LOG_LEVEL', self.config['logging'].get('level', 'INFO'))
    
    def _validate_config(self) -> None:
        """設定値の検証"""
        required_sections = ['app', 'target', 'selectors', 'output', 'logging']
        
        for section in required_sections:
            if section not in self.config:
                raise ValueError(f"必須設定セクション '{section}' が見つかりません")
        
        # 基本設定の検証
        app_config = self.config['app']
        if not app_config.get('batch_size') or app_config['batch_size'] <= 0:
            raise ValueError("batch_sizeは正の整数である必要があります")
        
        # 対象サイト設定の検証
        target_config = self.config['target']
        if not target_config.get('base_url'):
            raise ValueError("base_urlは必須です")
        
        if target_config.get('wait_time', 0) < 1.0:
            raise ValueError("wait_timeは1.0秒以上である必要があります")
        
        # 出力設定の検証
        output_config = self.config['output']
        if not output_config.get('directory'):
            raise ValueError("出力ディレクトリの指定は必須です")
        
        # ログ設定の検証
        logging_config = self.config['logging']
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if logging_config.get('level') not in valid_levels:
            raise ValueError(f"ログレベルは {valid_levels} のいずれかである必要があります")
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        ドット記法で設定値を取得
        
        Args:
            key_path: 設定キーのパス（例: "app.batch_size"）
            default: デフォルト値
            
        Returns:
            設定値
        """
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def get_all(self) -> Dict[str, Any]:
        """全設定を取得"""
        return self.config.copy()
    
    def get_selectors(self) -> Dict[str, str]:
        """データ抽出用セレクタを取得"""
        return self.config.get('selectors', {})
    
    def get_api_config(self) -> Dict[str, Any]:
        """API設定を取得"""
        return self.config.get('api', {})
    
    def get_output_config(self) -> Dict[str, Any]:
        """出力設定を取得"""
        return self.config.get('output', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """ログ設定を取得"""
        return self.config.get('logging', {})
    
    def is_api_configured(self) -> bool:
        """API設定が完了しているかチェック"""
        google_config = self.config.get('api', {}).get('google_search', {})
        return bool(google_config.get('api_key') and google_config.get('search_engine_id'))


# 設定インスタンス（シングルトン）
_config_instance: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """設定インスタンスを取得（シングルトン）"""
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigManager()
    return _config_instance


def reload_config(config_path: str = "config.yaml") -> ConfigManager:
    """設定を再読み込み"""
    global _config_instance
    _config_instance = ConfigManager(config_path)
    return _config_instance