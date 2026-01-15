"""
EmailTemplateManagerの複数テンプレート対応のテスト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.email_template_manager import EmailTemplateManager


def test_automation_template():
    """automationテンプレートのテスト"""
    print("=" * 60)
    print("Test 1: automationテンプレート")
    print("=" * 60)

    try:
        manager = EmailTemplateManager('automation')
        print(f"✓ テンプレート初期化成功: {manager.template_id}")

        info = manager.get_template_info()
        print(f"  - 名前: {info['name']}")
        print(f"  - 説明: {info['description']}")

        # プロンプト生成テスト
        prompt = manager.get_prompt_template(
            company_name="テスト株式会社",
            company_description="テスト用の企業概要"
        )
        print(f"✓ プロンプト生成成功 (長さ: {len(prompt)} 文字)")

        # 必須要素のチェック
        assert "株式会社Haruの業務自動化サービス" in prompt
        assert "98000円" in prompt
        print("✓ プロンプトに必須要素が含まれている")

        print("✓ automationテンプレート: 正常\n")
        return True

    except Exception as e:
        print(f"✗ automationテンプレートのテスト失敗: {e}\n")
        return False


def test_assessment_template():
    """assessmentテンプレートのテスト"""
    print("=" * 60)
    print("Test 2: assessmentテンプレート")
    print("=" * 60)

    try:
        manager = EmailTemplateManager('assessment')
        print(f"✓ テンプレート初期化成功: {manager.template_id}")

        info = manager.get_template_info()
        print(f"  - 名前: {info['name']}")
        print(f"  - 説明: {info['description']}")

        # プロンプト生成テスト
        prompt = manager.get_prompt_template(
            company_name="テスト株式会社",
            company_description="テスト用の企業概要"
        )
        print(f"✓ プロンプト生成成功 (長さ: {len(prompt)} 文字)")

        # 必須要素のチェック
        assert "無料WEB診断ツール" in prompt
        assert "貴社の業務改善余地に関する簡易無料WEB診断のご案内" in prompt
        print("✓ プロンプトに必須要素が含まれている")

        print("✓ assessmentテンプレート: 正常\n")
        return True

    except Exception as e:
        print(f"✗ assessmentテンプレートのテスト失敗: {e}\n")
        return False


def test_invalid_template():
    """無効なテンプレートIDのテスト"""
    print("=" * 60)
    print("Test 3: 無効なテンプレートID")
    print("=" * 60)

    try:
        manager = EmailTemplateManager('invalid_template')
        print("✗ 例外が発生すべきだが、発生しなかった\n")
        return False

    except ValueError as e:
        print(f"✓ 期待通りの例外が発生: {e}")
        print("✓ 無効なテンプレートIDのエラーハンドリング: 正常\n")
        return True

    except Exception as e:
        print(f"✗ 予期しない例外が発生: {e}\n")
        return False


def test_available_templates():
    """利用可能なテンプレート一覧のテスト"""
    print("=" * 60)
    print("Test 4: 利用可能なテンプレート一覧")
    print("=" * 60)

    try:
        templates = EmailTemplateManager.get_available_templates()
        print(f"✓ テンプレート一覧取得成功 ({len(templates)} 件)")

        for template in templates:
            print(f"  - {template['id']}: {template['name']}")
            print(f"    {template['description']}")

        assert len(templates) == 2
        assert any(t['id'] == 'automation' for t in templates)
        assert any(t['id'] == 'assessment' for t in templates)
        print("✓ 期待通りのテンプレートが存在する")

        print("✓ テンプレート一覧: 正常\n")
        return True

    except Exception as e:
        print(f"✗ テンプレート一覧のテスト失敗: {e}\n")
        return False


def test_template_validation():
    """テンプレートID検証のテスト"""
    print("=" * 60)
    print("Test 5: テンプレートID検証")
    print("=" * 60)

    try:
        assert EmailTemplateManager.is_valid_template_id('automation') == True
        print("✓ 'automation'は有効")

        assert EmailTemplateManager.is_valid_template_id('assessment') == True
        print("✓ 'assessment'は有効")

        assert EmailTemplateManager.is_valid_template_id('invalid') == False
        print("✓ 'invalid'は無効")

        print("✓ テンプレートID検証: 正常\n")
        return True

    except Exception as e:
        print(f"✗ テンプレートID検証のテスト失敗: {e}\n")
        return False


def main():
    """全テストを実行"""
    print("\n" + "=" * 60)
    print("EmailTemplateManager 複数テンプレート対応テスト")
    print("=" * 60 + "\n")

    results = []
    results.append(("automationテンプレート", test_automation_template()))
    results.append(("assessmentテンプレート", test_assessment_template()))
    results.append(("無効なテンプレートID", test_invalid_template()))
    results.append(("利用可能なテンプレート一覧", test_available_templates()))
    results.append(("テンプレートID検証", test_template_validation()))

    # 結果サマリー
    print("=" * 60)
    print("テスト結果サマリー")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")

    print("\n" + "=" * 60)
    print(f"結果: {passed}/{total} テスト成功")
    print("=" * 60 + "\n")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
