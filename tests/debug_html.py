"""
HTMLデバッグ用スクリプト
実際のサイト構造を確認してセレクタを修正するため
"""

import sys
from pathlib import Path
from bs4 import BeautifulSoup

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.http_client import get_http_client
from src.config_manager import get_config
from src.logger import setup_logging, get_logger


def analyze_site_structure():
    """サイト構造の解析"""
    setup_logging()
    logger = get_logger('debug')
    
    config = get_config()
    base_url = config.get('target.base_url')
    start_page = config.get('target.start_page', 1)
    test_url = f"{base_url}/{start_page}"
    
    logger.info(f"サイト構造解析開始: {test_url}")
    
    # HTMLを取得
    http_client = get_http_client()
    response = http_client.get(test_url)
    
    if not response:
        logger.error("HTML取得失敗")
        return
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("=" * 60)
    print("HTML構造解析結果")
    print("=" * 60)
    
    # タイトル確認
    title = soup.find('title')
    print(f"ページタイトル: {title.get_text() if title else 'N/A'}")
    
    # 企業情報らしき要素を探す
    print("\n【企業情報要素の候補】")
    patterns_to_check = [
        ('article', 'article要素'),
        ('.company', '.company クラス'),
        ('.item', '.item クラス'),
        ('.card', '.card クラス'),
        ('.list-item', '.list-item クラス'),
        ('tr', 'テーブル行'),
        ('div[class*="company"]', '「company」を含むclass'),
        ('div[class*="item"]', '「item」を含むclass'),
    ]
    
    for pattern, description in patterns_to_check:
        elements = soup.select(pattern)
        print(f"{description}: {len(elements)}件")
        if elements and len(elements) <= 10:  # 10件以下の場合は詳細表示
            for i, elem in enumerate(elements[:3]):  # 最初の3件のみ
                print(f"  [{i+1}] {elem.name} - class: {elem.get('class', 'なし')}")
                text = elem.get_text(strip=True)[:100]  # 最初の100文字
                print(f"      テキスト: {text}...")
    
    # 一般的な企業情報を含みそうな要素を探す
    print("\n【企業名らしき要素】")
    name_patterns = ['h1', 'h2', 'h3', '.name', '.title', '.company-name']
    for pattern in name_patterns:
        elements = soup.select(pattern)
        if elements:
            print(f"{pattern}: {len(elements)}件")
            for i, elem in enumerate(elements[:3]):
                text = elem.get_text(strip=True)
                if text:
                    print(f"  [{i+1}] {text}")
    
    # 住所らしき要素を探す
    print("\n【住所らしき要素】")
    address_patterns = ['.address', '.location', 'dd.address', '[class*="address"]']
    for pattern in address_patterns:
        elements = soup.select(pattern)
        if elements:
            print(f"{pattern}: {len(elements)}件")
            for i, elem in enumerate(elements[:3]):
                text = elem.get_text(strip=True)
                if text:
                    print(f"  [{i+1}] {text}")
    
    # テーブル構造の確認
    print("\n【テーブル構造】")
    tables = soup.find_all('table')
    print(f"テーブル数: {len(tables)}")
    
    for i, table in enumerate(tables[:2]):  # 最初の2つのテーブル
        print(f"\nテーブル {i+1}:")
        rows = table.find_all('tr')
        print(f"  行数: {len(rows)}")
        
        for j, row in enumerate(rows[:3]):  # 最初の3行
            cells = row.find_all(['th', 'td'])
            cell_texts = [cell.get_text(strip=True) for cell in cells]
            print(f"  行{j+1}: {cell_texts}")
    
    # 企業テーブルの詳細解析
    print("\n【企業テーブルの詳細解析】")
    for i, table in enumerate(tables[:3]):  # 最初の3つのテーブル
        print(f"\nテーブル {i+1} の詳細:")
        table_text = table.get_text()
        
        # 企業情報かどうかのチェック
        keywords = ['業種', '住所', '設立年度', 'オリジナルタグ']
        found_keywords = [k for k in keywords if k in table_text]
        print(f"  企業情報キーワード: {found_keywords}")
        
        if found_keywords:
            print("  このテーブルは企業情報を含む可能性が高い")
            rows = table.find_all('tr')
            for j, row in enumerate(rows):
                th = row.find('th')
                td = row.find('td')
                if th and td:
                    th_text = th.get_text(strip=True)
                    td_text = td.get_text(strip=True)
                    print(f"    行{j+1}: {th_text} = {td_text[:50]}...")
        else:
            print("  企業情報ではない可能性")
    
    # サンプルHTML出力（デバッグ用）
    print("\n【HTMLサンプル（最初の1000文字）】")
    print("-" * 40)
    print(response.text[:1000])
    print("-" * 40)
    
    # 見つかった全てのクラス名
    print("\n【使用されているクラス名（サンプル）】")
    all_elements = soup.find_all(attrs={'class': True})
    class_names = set()
    for elem in all_elements:
        if isinstance(elem.get('class'), list):
            class_names.update(elem.get('class'))
    
    sorted_classes = sorted(list(class_names))
    for i, class_name in enumerate(sorted_classes[:20]):  # 最初の20個
        print(f"  {class_name}")
    if len(sorted_classes) > 20:
        print(f"  ... 他 {len(sorted_classes)-20} 個")


if __name__ == "__main__":
    analyze_site_structure()