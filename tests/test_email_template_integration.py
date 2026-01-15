"""
メールテンプレート選択機能の統合テスト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.email_template_manager import EmailTemplateManager
from src.multi_ai_manager import MultiAIManager
from src.api_client import ExternalAPIEnricher, get_external_api_enricher


def test_template_integration():
    """テンプレート選択機能の統合テスト"""
    print("=" * 70)
    print("メールテンプレート選択機能 統合テスト")
    print("=" * 70 + "\n")

    results = []

    # Test 1: automationテンプレートでのMultiAIManager初期化
    print("Test 1: automationテンプレートでのMultiAIManager初期化")
    print("-" * 70)
    try:
        manager = MultiAIManager('automation')
        assert manager.template_id == 'automation'
        assert manager.gemini_client.template_id == 'automation'
        assert manager.openai_client.template_id == 'automation'
        print("✓ automationテンプレートでの初期化成功")
        results.append(("MultiAIManager - automation", True))
    except Exception as e:
        print(f"✗ 失敗: {e}")
        results.append(("MultiAIManager - automation", False))
    print()

    # Test 2: assessmentテンプレートでのMultiAIManager初期化
    print("Test 2: assessmentテンプレートでのMultiAIManager初期化")
    print("-" * 70)
    try:
        manager = MultiAIManager('assessment')
        assert manager.template_id == 'assessment'
        assert manager.gemini_client.template_id == 'assessment'
        assert manager.openai_client.template_id == 'assessment'
        print("✓ assessmentテンプレートでの初期化成功")
        results.append(("MultiAIManager - assessment", True))
    except Exception as e:
        print(f"✗ 失敗: {e}")
        results.append(("MultiAIManager - assessment", False))
    print()

    # Test 3: automationテンプレートでのExternalAPIEnricher初期化
    print("Test 3: automationテンプレートでのExternalAPIEnricher初期化")
    print("-" * 70)
    try:
        enricher = ExternalAPIEnricher('automation')
        assert enricher.template_id == 'automation'
        assert enricher.multi_ai_manager.template_id == 'automation'
        print("✓ automationテンプレートでの初期化成功")
        results.append(("ExternalAPIEnricher - automation", True))
    except Exception as e:
        print(f"✗ 失敗: {e}")
        results.append(("ExternalAPIEnricher - automation", False))
    print()

    # Test 4: assessmentテンプレートでのExternalAPIEnricher初期化
    print("Test 4: assessmentテンプレートでのExternalAPIEnricher初期化")
    print("-" * 70)
    try:
        enricher = ExternalAPIEnricher('assessment')
        assert enricher.template_id == 'assessment'
        assert enricher.multi_ai_manager.template_id == 'assessment'
        print("✓ assessmentテンプレートでの初期化成功")
        results.append(("ExternalAPIEnricher - assessment", True))
    except Exception as e:
        print(f"✗ 失敗: {e}")
        results.append(("ExternalAPIEnricher - assessment", False))
    print()

    # Test 5: ファクトリ関数でのテンプレート選択
    print("Test 5: ファクトリ関数でのテンプレート選択")
    print("-" * 70)
    try:
        enricher1 = get_external_api_enricher('automation')
        enricher2 = get_external_api_enricher('assessment')

        assert enricher1.template_id == 'automation'
        assert enricher2.template_id == 'assessment'

        # 同じテンプレートIDで再度取得すると、同じインスタンスが返る（シングルトン）
        enricher1_again = get_external_api_enricher('automation')
        assert enricher1 is enricher1_again

        print("✓ ファクトリ関数でのテンプレート選択成功")
        print("✓ シングルトンパターンが正しく動作")
        results.append(("ファクトリ関数 - テンプレート選択", True))
    except Exception as e:
        print(f"✗ 失敗: {e}")
        results.append(("ファクトリ関数 - テンプレート選択", False))
    print()

    # Test 6: プロンプトの差異確認
    print("Test 6: プロンプトの差異確認")
    print("-" * 70)
    try:
        manager_auto = EmailTemplateManager('automation')
        manager_assess = EmailTemplateManager('assessment')

        prompt_auto = manager_auto.get_prompt_template("テスト株式会社", "テスト概要")
        prompt_assess = manager_assess.get_prompt_template("テスト株式会社", "テスト概要")

        # 2つのプロンプトは異なるはず
        assert prompt_auto != prompt_assess

        # automationは「業務自動化サービス」を含む
        assert "業務自動化サービス" in prompt_auto

        # assessmentは「無料WEB診断ツール」を含む
        assert "無料WEB診断ツール" in prompt_assess

        print("✓ automationプロンプトに「業務自動化サービス」が含まれている")
        print("✓ assessmentプロンプトに「無料WEB診断ツール」が含まれている")
        print("✓ 2つのプロンプトは異なる内容")
        results.append(("プロンプトの差異", True))
    except Exception as e:
        print(f"✗ 失敗: {e}")
        results.append(("プロンプトの差異", False))
    print()

    # Test 7: 無効なテンプレートIDでのエラーハンドリング
    print("Test 7: 無効なテンプレートIDでのエラーハンドリング")
    print("-" * 70)
    try:
        try:
            manager = MultiAIManager('invalid_template')
            print("✗ 例外が発生すべきだが、発生しなかった")
            results.append(("無効なテンプレートID - エラーハンドリング", False))
        except ValueError as e:
            print(f"✓ 期待通りの例外が発生: {e}")
            results.append(("無効なテンプレートID - エラーハンドリング", True))
    except Exception as e:
        print(f"✗ 予期しない例外: {e}")
        results.append(("無効なテンプレートID - エラーハンドリング", False))
    print()

    # 結果サマリー
    print("=" * 70)
    print("テスト結果サマリー")
    print("=" * 70)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")

    print("\n" + "=" * 70)
    print(f"結果: {passed}/{total} テスト成功")

    if passed == total:
        print("🎉 全てのテストが成功しました！")
    else:
        print("⚠️ 一部のテストが失敗しました")

    print("=" * 70 + "\n")

    return passed == total


if __name__ == "__main__":
    success = test_template_integration()
    sys.exit(0 if success else 1)
