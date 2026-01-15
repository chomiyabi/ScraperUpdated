"""
修正後の抽出ロジックをテスト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.company_detail_extractor import get_company_detail_extractor


def test_extraction():
    """修正後の抽出ロジックをテスト"""
    print("\n" + "=" * 60)
    print("修正後の抽出ロジックテスト")
    print("=" * 60)

    detail_extractor = get_company_detail_extractor()

    # テストURL（株式会社中林安全硝子商事）
    test_url = "https://biz-maps.com/item/XJ1GQGaRZQ"

    print(f"\nテスト対象: {test_url}")
    print("企業名: 株式会社中林安全硝子商事")
    print("期待値: 売上=10億～100億, 従業員数=31名～100名")

    # 詳細情報を抽出
    details = detail_extractor.get_company_details_from_detail_page(test_url)

    print(f"\n【抽出結果】")
    print(f"企業URL: {details.get('url')}")
    print(f"売上: {details.get('revenue')}")
    print(f"従業員数: {details.get('employees')}")

    # 検証
    success = True
    if details.get('revenue'):
        print(f"\n✅ 売上の抽出に成功")
    else:
        print(f"\n❌ 売上の抽出に失敗")
        success = False

    if details.get('employees'):
        print(f"✅ 従業員数の抽出に成功")
    else:
        print(f"❌ 従業員数の抽出に失敗")
        success = False

    if details.get('url'):
        print(f"✅ 企業URLの抽出に成功")
    else:
        print(f"❌ 企業URLの抽出に失敗")
        success = False

    print("\n" + "=" * 60)
    if success:
        print("✅ すべてのフィールドの抽出に成功しました！")
    else:
        print("❌ 一部のフィールドの抽出に失敗しました")
    print("=" * 60 + "\n")

    return success


if __name__ == "__main__":
    try:
        success = test_extraction()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ エラー: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
