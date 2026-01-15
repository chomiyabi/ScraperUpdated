#!/usr/bin/env python3
"""
AI営業メール生成統合テストスクリプト

データフロー全体（企業データ → API拡張 → 営業メール生成）をテストする。
"""

import os
import sys
from pathlib import Path
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.api_client import ExternalAPIEnricher

def test_email_integration():
    """営業メール生成統合テスト"""
    print("=== AI営業メール生成統合テスト ===")
    
    # Gemini API キーの確認
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    if not gemini_api_key:
        print("❌ GEMINI_API_KEY 環境変数が設定されていません")
        print("設定方法: export GEMINI_API_KEY='your_api_key_here'")
        return False
    
    print(f"✅ Gemini API キー確認: {gemini_api_key[:10]}...")
    
    # API拡張機能の初期化
    print("\n🔧 API拡張機能初期化中...")
    enricher = ExternalAPIEnricher()
    
    # 統計情報の確認
    stats = enricher.get_enrichment_stats()
    print(f"📊 Google API利用可能: {stats['google_api_available']}")
    print(f"📊 Gemini API利用可能: {stats['gemini_api_available']}")
    
    if not stats['gemini_api_available']:
        print("❌ Gemini API が利用できません")
        return False
    
    # テストデータの準備
    print("\n📋 テストデータ準備中...")
    test_company = {
        '企業名': '株式会社てくてくＬａｂ',
        '業種': '広告・制作業界, ゲーム・アニメーション系デザイン',
        '住所': '〒192-0082東京都杉並区高円寺北２丁目１－２４Ｃｏｒｅ高円寺ビル２階',
        '設立年度': 'N/A',
        '代表者名': '畑田 裕太',
        '資本金': 'N/A',
        'オリジナルタグ': '2022年11月新設法人',
        '企業概要': ('株式会社てくてくＬａｂは、就労継続支援B型事業を行う会社である。'
                   '特徴として、利用者にはまず最初の数か月間は、学習をメインとして利用し、'
                   '少しずつ仕事の割合を増やすシステムである。週2時間から利用でき、'
                   '仕事は現役のクリエイターがレクチャーを行う。作業に集中できる個人ブースや'
                   'ハイスペックPCなどを完備している。最先端の環境で学びながら働ける。')
    }
    
    print(f"✅ テスト企業: {test_company['企業名']}")
    print(f"✅ 企業概要: {test_company['企業概要'][:50]}...")
    
    # データ拡張の実行
    print("\n🚀 データ拡張実行中（お問い合わせフォーム + 営業メール生成）...")
    enriched_data = enricher.enrich_company_data(test_company)
    
    # 結果の確認
    print("\n" + "="*60)
    print("📊 データ拡張結果:")
    print("="*60)
    
    for key, value in enriched_data.items():
        if key == '営業メール':
            print(f"\n🎯 {key}:")
            if value and value != 'N/A':
                print("✅ 営業メール生成成功")
                print("-" * 40)
                print(value)
                print("-" * 40)
            else:
                print("❌ 営業メール生成失敗")
        elif key == 'お問い合わせフォーム':
            print(f"\n🔗 {key}: {value}")
        else:
            # 企業概要が長い場合は短縮表示
            display_value = value[:100] + "..." if isinstance(value, str) and len(value) > 100 else value
            print(f"{key}: {display_value}")
    
    # 成功判定
    sales_email = enriched_data.get('営業メール', 'N/A')
    contact_form = enriched_data.get('お問い合わせフォーム', 'N/A')
    
    success = True
    if sales_email == 'N/A':
        print("\n❌ 営業メール生成に失敗しました")
        success = False
    else:
        print("\n✅ 営業メール生成に成功しました")
    
    if contact_form == 'N/A':
        print("⚠️ お問い合わせフォーム検出に失敗しました（これはAPI制限等で正常な場合があります）")
    else:
        print("✅ お問い合わせフォーム検出に成功しました")
    
    if success:
        print("\n🎉 統合テストに成功しました！")
        print("\n💡 実際のスクレイピングでは以下のコマンドを使用できます:")
        print("   export GEMINI_API_KEY='your_api_key_here'")
        print("   python main.py --url https://biz-maps.com/s/b-inds/55 --max-items 5 --enable-api")
    
    return success

if __name__ == "__main__":
    success = test_email_integration()
    sys.exit(0 if success else 1)