#!/usr/bin/env python3
"""
Gemini API 接続テストスクリプト

Gemini API の接続と営業メール生成機能をテストする。
環境変数 GEMINI_API_KEY が設定されている必要があります。
"""

import os
import sys
from pathlib import Path
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.gemini_client import GeminiAPIClient
from src.email_template_manager import EmailTemplateManager

def test_gemini_api():
    """Gemini API の接続テスト"""
    print("=== Gemini API 接続テスト ===")
    
    # API キーの確認
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY 環境変数が設定されていません")
        print("設定方法: export GEMINI_API_KEY='your_api_key_here'")
        return False
    
    print(f"✅ API キー確認: {api_key[:10]}...")
    
    # テンプレートマネージャーのテスト
    print("\n📝 テンプレートマネージャーテスト中...")
    template_manager = EmailTemplateManager()
    
    # サンプルカスタマイゼーションの確認
    sample_customizations = template_manager.get_sample_customizations()
    print(f"✅ サンプルカスタマイゼーション取得成功: {len(sample_customizations)}項目")
    
    # クライアントの初期化
    client = GeminiAPIClient()
    
    # 接続テスト
    print("\n📡 API 接続テスト中...")
    if client.test_connection():
        print("✅ API 接続成功")
    else:
        print("❌ API 接続失敗")
        return False
    
    # 営業メール生成テスト
    print("\n📧 営業メール生成テスト中...")
    
    test_company_name = "株式会社てくてくＬａｂ"
    test_company_description = ("株式会社てくてくＬａｂは、就労継続支援B型事業を行う会社である。"
                               "特徴として、利用者にはまず最初の数か月間は、学習をメインとして利用し、"
                               "少しずつ仕事の割合を増やすシステムである。週2時間から利用でき、"
                               "仕事は現役のクリエイターがレクチャーを行う。作業に集中できる個人ブースや"
                               "ハイスペックPCなどを完備している。最先端の環境で学びながら働ける。")
    
    generated_email, is_quota_error = client.generate_sales_email(test_company_name, test_company_description)
    
    if generated_email != "N/A":
        print("✅ 営業メール生成成功")
        
        # メール品質検証のテスト
        print("\n🔍 メール品質検証テスト中...")
        is_valid = template_manager.validate_generated_email(generated_email)
        if is_valid:
            print("✅ メール品質検証合格")
        else:
            print("⚠️ メール品質検証不合格（ただし生成は成功）")
        
        print("\n" + "="*50)
        print("生成された営業メール:")
        print("="*50)
        print(generated_email)
        print("="*50)
    else:
        print("❌ 営業メール生成失敗")
        return False
    
    print("\n🎉 全てのテストに成功しました！")
    return True

if __name__ == "__main__":
    success = test_gemini_api()
    sys.exit(0 if success else 1)