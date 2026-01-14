"""
コマンドライン引数によるテンプレート選択の検証テスト
"""

import sys
import subprocess
import re


def test_template_selection():
    """テンプレート選択のCLIテスト"""
    print("=" * 70)
    print("コマンドライン引数によるテンプレート選択テスト")
    print("=" * 70 + "\n")

    results = []

    # Test 1: デフォルト（テンプレート未指定）
    print("Test 1: デフォルト設定（config.yamlから読み込み）")
    print("-" * 70)
    try:
        # 設定ファイルのテストのみ実行（スクレイピングは実行しない）
        result = subprocess.run(
            ["python", "main.py", "--test-config"],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            print("✓ デフォルト設定で正常に動作")
            results.append(("デフォルト設定", True))
        else:
            print(f"✗ エラー発生: {result.stderr}")
            results.append(("デフォルト設定", False))
    except Exception as e:
        print(f"✗ 例外発生: {e}")
        results.append(("デフォルト設定", False))
    print()

    # Test 2: --template automation
    print("Test 2: --template automation 指定")
    print("-" * 70)
    try:
        result = subprocess.run(
            ["python", "main.py", "--template", "automation", "--test-config"],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            print("✓ automation テンプレート指定で正常に動作")
            results.append(("automation指定", True))
        else:
            print(f"✗ エラー発生: {result.stderr}")
            results.append(("automation指定", False))
    except Exception as e:
        print(f"✗ 例外発生: {e}")
        results.append(("automation指定", False))
    print()

    # Test 3: --template assessment
    print("Test 3: --template assessment 指定")
    print("-" * 70)
    try:
        result = subprocess.run(
            ["python", "main.py", "--template", "assessment", "--test-config"],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            print("✓ assessment テンプレート指定で正常に動作")
            results.append(("assessment指定", True))
        else:
            print(f"✗ エラー発生: {result.stderr}")
            results.append(("assessment指定", False))
    except Exception as e:
        print(f"✗ 例外発生: {e}")
        results.append(("assessment指定", False))
    print()

    # Test 4: --template invalid（エラーが期待される）
    print("Test 4: --template invalid 指定（エラーが期待される）")
    print("-" * 70)
    try:
        result = subprocess.run(
            ["python", "main.py", "--template", "invalid", "--test-config"],
            capture_output=True,
            text=True,
            timeout=10
        )

        # この場合、エラーが返るべき
        if result.returncode != 0 and "invalid choice" in result.stderr:
            print("✓ 期待通りエラーが発生（無効なテンプレートIDを検出）")
            results.append(("無効なテンプレート検出", True))
        else:
            print(f"✗ 予期しない動作: returncode={result.returncode}")
            results.append(("無効なテンプレート検出", False))
    except Exception as e:
        print(f"✗ 例外発生: {e}")
        results.append(("無効なテンプレート検出", False))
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
        print("\n✅ NameError修正完了 - テンプレート選択機能が正常に動作しています")
    else:
        print("⚠️ 一部のテストが失敗しました")

    print("=" * 70 + "\n")

    return passed == total


if __name__ == "__main__":
    success = test_template_selection()
    sys.exit(0 if success else 1)
