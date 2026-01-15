"""
マルチAI API機能のテスト

Gemini API と OpenAI API のフォールバック機能をテストする。
"""

import os
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.multi_ai_manager import MultiAIManager
from src.gemini_client import GeminiAPIClient
from src.openai_client import OpenAIAPIClient
from src.logger import setup_logging, get_logger

# ログ設定
setup_logging()
logger = get_logger('test_multi_ai')


def test_individual_clients():
    """個別のAPIクライアントをテスト"""
    print("\n" + "=" * 60)
    print("個別APIクライアントのテスト")
    print("=" * 60)

    # Gemini APIクライアントのテスト
    print("\n[1] Gemini APIクライアントのテスト")
    print("-" * 60)
    gemini_client = GeminiAPIClient()

    if gemini_client.model:
        print("✓ Gemini API: 初期化成功")
        gemini_result = gemini_client.test_connection()
        if gemini_result:
            print("✓ Gemini API: 接続テスト成功")
        else:
            print("✗ Gemini API: 接続テスト失敗")
    else:
        print("✗ Gemini API: 初期化失敗")

    # OpenAI APIクライアントのテスト
    print("\n[2] OpenAI APIクライアントのテスト")
    print("-" * 60)
    openai_client = OpenAIAPIClient()

    if openai_client.client:
        print("✓ OpenAI API: 初期化成功")
        openai_result = openai_client.test_connection()
        if openai_result:
            print("✓ OpenAI API: 接続テスト成功")
        else:
            print("✗ OpenAI API: 接続テスト失敗")
    else:
        print("✗ OpenAI API: 初期化失敗")


def test_multi_ai_manager():
    """MultiAIManagerのテスト"""
    print("\n" + "=" * 60)
    print("MultiAIManagerのテスト")
    print("=" * 60)

    manager = MultiAIManager()

    # 接続テスト
    print("\n[3] 両方のAPI接続テスト")
    print("-" * 60)
    connection_results = manager.test_connection()

    print(f"\nGemini API: {'✓ 接続成功' if connection_results['gemini'] else '✗ 接続失敗'}")
    print(f"OpenAI API: {'✓ 接続成功' if connection_results['openai'] else '✗ 接続失敗'}")

    # 実際のメール生成テスト
    print("\n[4] 実際のメール生成テスト")
    print("-" * 60)

    test_company = "株式会社テスト"
    test_description = "業務効率化ソリューションを提供する企業です。クラウドサービスとAI技術を活用し、企業の生産性向上を支援しています。"

    print(f"企業名: {test_company}")
    print(f"企業概要: {test_description}")
    print("\nメール生成中...")

    email = manager.generate_sales_email(test_company, test_description)

    if email and email != "N/A":
        print("\n✓ メール生成成功!")
        print("\n生成されたメール:")
        print("-" * 60)
        print(email[:500] + "..." if len(email) > 500 else email)
        print("-" * 60)
    else:
        print("\n✗ メール生成失敗（N/A）")

    # 統計情報の表示
    print("\n[5] API使用統計")
    print("-" * 60)
    manager.print_usage_stats()


def test_fallback_scenario():
    """フォールバックシナリオのテスト"""
    print("\n" + "=" * 60)
    print("フォールバックシナリオのテスト")
    print("=" * 60)

    manager = MultiAIManager()

    # 複数回メール生成を試行
    test_cases = [
        ("株式会社ABC", "製造業向けのシステム開発を行っている会社です。"),
        ("株式会社XYZ", "人材派遣サービスを提供している企業です。"),
        ("合同会社DEF", "Webマーケティング支援を行うコンサルティング会社です。"),
    ]

    print("\n複数企業でメール生成を試行（フォールバック動作確認）")
    print("-" * 60)

    for i, (company_name, description) in enumerate(test_cases, 1):
        print(f"\n[{i}] {company_name}")
        email = manager.generate_sales_email(company_name, description)

        if email and email != "N/A":
            print(f"  ✓ 生成成功 (メール長: {len(email)}文字)")
        else:
            print(f"  ✗ 生成失敗 (N/A)")

    # 最終統計
    print("\n最終統計:")
    print("-" * 60)
    manager.print_usage_stats()


def main():
    """メインテスト実行"""
    print("\n" + "=" * 60)
    print("マルチAI API機能 統合テスト")
    print("=" * 60)

    # 環境変数の確認
    print("\n[環境変数の確認]")
    print("-" * 60)
    gemini_key = os.getenv('GEMINI_API_KEY')
    openai_key = os.getenv('OPENAI_API_KEY')

    print(f"GEMINI_API_KEY: {'✓ 設定済み' if gemini_key else '✗ 未設定'}")
    print(f"OPENAI_API_KEY: {'✓ 設定済み' if openai_key else '✗ 未設定'}")

    if not gemini_key and not openai_key:
        print("\n⚠️  警告: 両方のAPIキーが未設定です")
        print("   .envファイルにAPIキーを設定してください")
        return

    try:
        # テスト実行
        test_individual_clients()
        test_multi_ai_manager()
        test_fallback_scenario()

        print("\n" + "=" * 60)
        print("✓ すべてのテストが完了しました")
        print("=" * 60 + "\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  テストが中断されました")
    except Exception as e:
        logger.error(f"テスト実行エラー: {e}")
        logger.exception("詳細:")
        print(f"\n✗ テスト実行エラー: {e}")


if __name__ == "__main__":
    main()
