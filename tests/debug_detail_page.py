"""
詳細ページのHTML構造を確認するデバッグスクリプト
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.http_client import get_http_client
from src.company_detail_extractor import get_company_detail_extractor
from bs4 import BeautifulSoup


def debug_detail_page():
    """詳細ページのHTML構造を確認"""
    print("\n" + "=" * 60)
    print("詳細ページHTML構造デバッグ")
    print("=" * 60)

    # まず、リストページから企業リンクを取得
    http_client = get_http_client()
    detail_extractor = get_company_detail_extractor()

    list_url = "https://biz-maps.com/s/b-inds/64"
    print(f"\n【Step 1】リストページから企業リンクを取得")
    print(f"URL: {list_url}")

    response = http_client.get(list_url)
    if not response:
        print("❌ リストページの取得に失敗")
        return

    company_links = detail_extractor.extract_company_links_from_page(response.text, list_url)

    if not company_links:
        print("❌ 企業リンクが見つかりません")
        return

    print(f"✅ {len(company_links)}件の企業リンクを取得")

    # 最初の企業の詳細ページを確認
    company_name, detail_url, description = company_links[0]

    print(f"\n【Step 2】詳細ページのHTML構造を確認")
    print(f"企業名: {company_name}")
    print(f"詳細URL: {detail_url}")

    response = http_client.get(detail_url)
    if not response:
        print("❌ 詳細ページの取得に失敗")
        return

    soup = BeautifulSoup(response.text, 'html.parser')

    # テーブル構造を確認
    print(f"\n【Step 3】テーブル構造の解析")
    tables = soup.find_all('table')
    print(f"テーブル数: {len(tables)}件")

    for i, table in enumerate(tables, 1):
        print(f"\n--- テーブル {i} ---")
        rows = table.find_all('tr')
        print(f"行数: {len(rows)}")

        for j, row in enumerate(rows[:10], 1):  # 最初の10行のみ表示
            th = row.find('th')
            td = row.find('td')

            if th and td:
                th_text = th.get_text(strip=True)
                td_text = td.get_text(strip=True)

                # 売上・従業員数・資本金などを探す
                keywords = ['売上', '従業員', '資本金', 'URL', '代表者', '設立']
                if any(keyword in th_text for keyword in keywords):
                    print(f"  行 {j}: [{th_text}] = {td_text[:100]}")

    # 売上・従業員数フィールドを特定
    print(f"\n【Step 4】売上・従業員数フィールドの検索")

    found_revenue = False
    found_employees = False

    for table in tables:
        rows = table.find_all('tr')
        for row in rows:
            th = row.find('th')
            td = row.find('td')

            if th and td:
                th_text = th.get_text(strip=True)
                td_text = td.get_text(strip=True)

                # 売上フィールド
                if not found_revenue and any(keyword in th_text for keyword in ['売上', '売上高', '年商']):
                    print(f"\n✅ 売上フィールド発見:")
                    print(f"   ヘッダー: {th_text}")
                    print(f"   値: {td_text}")
                    found_revenue = True

                # 従業員数フィールド
                if not found_employees and any(keyword in th_text for keyword in ['従業員', '従業員数', '社員数']):
                    print(f"\n✅ 従業員数フィールド発見:")
                    print(f"   ヘッダー: {th_text}")
                    print(f"   値: {td_text}")
                    found_employees = True

    if not found_revenue:
        print("\n⚠️ 売上フィールドが見つかりませんでした")

    if not found_employees:
        print("\n⚠️ 従業員数フィールドが見つかりませんでした")

    # 現在の抽出ロジックでの結果
    print(f"\n【Step 5】現在の抽出ロジックでの結果")
    details = detail_extractor.get_company_details_from_detail_page(detail_url)
    print(f"企業URL: {details.get('url')}")
    print(f"売上: {details.get('revenue')}")
    print(f"従業員数: {details.get('employees')}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    try:
        debug_detail_page()
    except Exception as e:
        print(f"\n❌ エラー: {e}")
        import traceback
        traceback.print_exc()
