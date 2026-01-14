"""
売上・従業員数データがある企業を探すスクリプト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.http_client import get_http_client
from src.company_detail_extractor import get_company_detail_extractor
from bs4 import BeautifulSoup


def find_companies_with_data():
    """売上・従業員数データがある企業を探す"""
    print("\n" + "=" * 60)
    print("売上・従業員数データがある企業を検索")
    print("=" * 60)

    http_client = get_http_client()
    detail_extractor = get_company_detail_extractor()

    # 複数のページを確認
    test_urls = [
        "https://biz-maps.com/s/b-inds/64",
        "https://biz-maps.com/s/b-inds",  # メインページ
    ]

    for list_url in test_urls:
        print(f"\n{'='*60}")
        print(f"確認中: {list_url}")
        print('='*60)

        response = http_client.get(list_url)
        if not response:
            print("❌ ページの取得に失敗")
            continue

        company_links = detail_extractor.extract_company_links_from_page(response.text, list_url)

        if not company_links:
            print("❌ 企業リンクが見つかりません")
            continue

        print(f"✅ {len(company_links)}件の企業リンクを取得")

        # 最初の10社を確認
        found_count = 0
        for i, (company_name, detail_url, description) in enumerate(company_links[:10], 1):
            print(f"\n【{i}】{company_name}")
            print(f"   URL: {detail_url}")

            response = http_client.get(detail_url)
            if not response:
                print("   ❌ 詳細ページの取得に失敗")
                continue

            soup = BeautifulSoup(response.text, 'html.parser')

            # 売上・従業員数を探す
            has_revenue = False
            has_employees = False
            revenue_value = None
            employees_value = None

            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    th = row.find('th')
                    td = row.find('td')

                    if th and td:
                        th_text = th.get_text(strip=True)
                        td_text = td.get_text(strip=True)

                        if td_text and td_text not in ['-', 'N/A', '未設定', 'なし', '']:
                            if any(keyword in th_text for keyword in ['売上', '売上高', '年商']):
                                has_revenue = True
                                revenue_value = td_text
                            if any(keyword in th_text for keyword in ['従業員', '従業員数', '社員数']):
                                has_employees = True
                                employees_value = td_text

            if has_revenue or has_employees:
                print(f"   ✅ データ発見!")
                if has_revenue:
                    print(f"      売上: {revenue_value}")
                if has_employees:
                    print(f"      従業員数: {employees_value}")
                found_count += 1
            else:
                print(f"   ⚠️ 売上・従業員数データなし")

        print(f"\n{'='*60}")
        print(f"結果: {found_count}/{min(10, len(company_links))}件でデータ発見")
        print('='*60)


if __name__ == "__main__":
    try:
        find_companies_with_data()
    except Exception as e:
        print(f"\n❌ エラー: {e}")
        import traceback
        traceback.print_exc()
