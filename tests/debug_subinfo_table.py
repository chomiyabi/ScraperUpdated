"""
company__subInfo__table の構造を詳しく調査
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.http_client import get_http_client
from bs4 import BeautifulSoup


def debug_subinfo_table():
    """company__subInfo__tableの詳細構造を確認"""
    print("\n" + "=" * 60)
    print("company__subInfo__table 詳細調査")
    print("=" * 60)

    detail_url = "https://biz-maps.com/item/XJ1GQGaRZQ"
    print(f"\nURL: {detail_url}")

    http_client = get_http_client()
    response = http_client.get(detail_url)

    if not response:
        print("❌ ページの取得に失敗")
        return

    soup = BeautifulSoup(response.text, 'html.parser')

    # company__subInfo__table を探す
    subinfo_table = soup.find('table', class_='company__subInfo__table')

    if not subinfo_table:
        print("❌ company__subInfo__table が見つかりません")
        return

    print("✅ company__subInfo__table 発見")
    print("\n【テーブルの完全なHTML構造】")
    print(subinfo_table.prettify())

    print("\n【行ごとの詳細解析】")
    rows = subinfo_table.find_all('tr')
    print(f"行数: {len(rows)}")

    for i, row in enumerate(rows, 1):
        print(f"\n--- 行 {i} ---")
        print(f"HTML: {row}")

        # すべての子要素を確認
        children = list(row.children)
        print(f"子要素数: {len(children)}")

        for j, child in enumerate(children):
            if child.name:
                print(f"  子要素 {j}: <{child.name}> {child.get('class')} - {child.get_text(strip=True)[:100]}")

        # span.th と span.td を探す
        th_spans = row.find_all('span', class_='th')
        td_spans = row.find_all('span', class_='td')

        print(f"span.th 数: {len(th_spans)}")
        print(f"span.td 数: {len(td_spans)}")

        for th_span in th_spans:
            print(f"  span.th: {th_span.get_text(strip=True)}")

        for td_span in td_spans:
            print(f"  span.td: {td_span.get_text(strip=True)}")

    # span.th を全部探す
    print("\n【全 span.th 要素の探索】")
    all_th_spans = soup.find_all('span', class_='th')
    print(f"ページ内の span.th 総数: {len(all_th_spans)}")

    for i, span in enumerate(all_th_spans, 1):
        text = span.get_text(strip=True)
        parent = span.parent
        print(f"  {i}. {text} (親: {parent.name}, クラス: {parent.get('class')})")

        # 対応する span.td を探す
        # 兄弟要素を確認
        next_sibling = span.find_next_sibling('span', class_='td')
        if next_sibling:
            print(f"     対応値: {next_sibling.get_text(strip=True)}")
        else:
            # 同じ行内の span.td を探す
            row = span.find_parent('tr')
            if row:
                td_spans = row.find_all('span', class_='td')
                if td_spans:
                    print(f"     行内の span.td: {[s.get_text(strip=True) for s in td_spans]}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    try:
        debug_subinfo_table()
    except Exception as e:
        print(f"\n❌ エラー: {e}")
        import traceback
        traceback.print_exc()
