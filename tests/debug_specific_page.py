"""
特定ページの詳細デバッグ - 株式会社中林安全硝子商事
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.http_client import get_http_client
from bs4 import BeautifulSoup


def debug_specific_page():
    """特定ページのHTML構造を詳しく確認"""
    print("\n" + "=" * 60)
    print("株式会社中林安全硝子商事 詳細ページデバッグ")
    print("=" * 60)

    detail_url = "https://biz-maps.com/item/XJ1GQGaRZQ"
    print(f"\nURL: {detail_url}")

    http_client = get_http_client()
    response = http_client.get(detail_url)

    if not response:
        print("❌ ページの取得に失敗")
        return

    soup = BeautifulSoup(response.text, 'html.parser')

    # 基本情報セクションを探す
    print(f"\n【基本情報セクションの探索】")

    # h2, h3などの見出しを確認
    headings = soup.find_all(['h2', 'h3', 'h4'])
    print(f"\n見出し一覧:")
    for heading in headings[:10]:
        print(f"  {heading.name}: {heading.get_text(strip=True)}")

    # テーブル構造を詳しく確認
    print(f"\n【テーブル構造の詳細】")
    tables = soup.find_all('table')
    print(f"テーブル数: {len(tables)}")

    for i, table in enumerate(tables, 1):
        print(f"\n--- テーブル {i} ---")
        print(f"クラス: {table.get('class')}")

        rows = table.find_all('tr')
        print(f"行数: {len(rows)}")

        for j, row in enumerate(rows, 1):
            th = row.find('th')
            td = row.find('td')

            if th and td:
                th_text = th.get_text(strip=True)
                td_text = td.get_text(strip=True)
                print(f"  行 {j}: [{th_text}] = [{td_text}]")
            elif th:
                th_text = th.get_text(strip=True)
                print(f"  行 {j}: [{th_text}] (tdなし)")
            elif td:
                td_text = td.get_text(strip=True)
                print(f"  行 {j}: (thなし) [{td_text}]")

    # dl/dt/dd構造を確認
    print(f"\n【dl/dt/dd構造の確認】")
    dls = soup.find_all('dl')
    print(f"dl要素数: {len(dls)}")

    for i, dl in enumerate(dls[:3], 1):
        print(f"\n--- dl {i} ---")
        print(f"クラス: {dl.get('class')}")

        dts = dl.find_all('dt')
        dds = dl.find_all('dd')

        print(f"dt数: {len(dts)}, dd数: {len(dds)}")

        for dt, dd in zip(dts[:10], dds[:10]):
            dt_text = dt.get_text(strip=True)
            dd_text = dd.get_text(strip=True)
            print(f"  {dt_text}: {dd_text}")

    # 「売上」「従業員数」を含むテキストを検索
    print(f"\n【売上・従業員数テキストの検索】")

    # すべてのテキストノードを検索
    all_text = soup.get_text()

    if '売上' in all_text:
        print("✅ ページ内に「売上」テキストが存在")
        # 売上周辺のHTML構造を確認
        elements_with_uriage = soup.find_all(string=lambda text: text and '売上' in text)
        print(f"  「売上」を含む要素数: {len(elements_with_uriage)}")
        for elem in elements_with_uriage[:3]:
            parent = elem.parent
            print(f"  - タグ: {parent.name}, クラス: {parent.get('class')}, テキスト: {elem.strip()[:50]}")
    else:
        print("❌ ページ内に「売上」テキストが見つかりません")

    if '従業員' in all_text:
        print("✅ ページ内に「従業員」テキストが存在")
        elements_with_employee = soup.find_all(string=lambda text: text and '従業員' in text)
        print(f"  「従業員」を含む要素数: {len(elements_with_employee)}")
        for elem in elements_with_employee[:3]:
            parent = elem.parent
            print(f"  - タグ: {parent.name}, クラス: {parent.get('class')}, テキスト: {elem.strip()[:50]}")
    else:
        print("❌ ページ内に「従業員」テキストが見つかりません")

    # 特定のクラス名やID名を持つ要素を探す
    print(f"\n【基本情報関連の要素探索】")

    # よくあるクラス名
    possible_classes = ['company-info', 'detail', 'info', 'data', 'table', 'list']

    for class_name in possible_classes:
        elements = soup.find_all(class_=lambda x: x and class_name in str(x).lower())
        if elements:
            print(f"\n「{class_name}」を含むクラス名の要素: {len(elements)}個")
            for elem in elements[:2]:
                print(f"  - {elem.name}.{elem.get('class')}: {str(elem)[:200]}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    try:
        debug_specific_page()
    except Exception as e:
        print(f"\n❌ エラー: {e}")
        import traceback
        traceback.print_exc()
