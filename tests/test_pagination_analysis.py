"""
実際のサイトのページネーション構造を分析
"""

import sys
from pathlib import Path
import sys
from pathlib import Path
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
sys.path.insert(0, str(Path(__file__).parent.parent))

from bs4 import BeautifulSoup
from src.http_client import get_http_client

def analyze_pagination(url):
    """ページネーション構造を分析"""
    print(f"分析対象URL: {url}")
    
    client = get_http_client()
    response = client.get(url)
    
    if not response:
        print("❌ ページの取得に失敗")
        return
    
    print(f"✅ ページ取得成功 (ステータス: {response.status_code})")
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # ページネーション要素を探す
    print("\n🔍 ページネーション要素の分析:")
    
    # 一般的なページネーション要素のパターンを検索
    pagination_selectors = [
        'nav[class*="pagination"]',
        '.pagination',
        '.page-nav',
        '.pager',
        'ul[class*="pagination"]',
        'div[class*="pagination"]',
        'a[href*="page="]',
        'a[class*="next"]',
        'a[class*="page"]',
        'button[class*="page"]'
    ]
    
    found_elements = []
    
    for selector in pagination_selectors:
        elements = soup.select(selector)
        if elements:
            print(f"  ✓ 発見: {selector} ({len(elements)}個)")
            found_elements.extend(elements)
        else:
            print(f"  - なし: {selector}")
    
    # 発見した要素の詳細を表示
    if found_elements:
        print("\n📋 ページネーション要素の詳細:")
        unique_elements = []
        for elem in found_elements:
            elem_info = {
                'tag': elem.name,
                'class': elem.get('class', []),
                'href': elem.get('href', ''),
                'text': elem.get_text(strip=True)[:50]
            }
            if elem_info not in unique_elements:
                unique_elements.append(elem_info)
        
        for i, elem in enumerate(unique_elements[:10], 1):  # 最初の10個のみ表示
            print(f"  {i}. <{elem['tag']}> class='{' '.join(elem['class'])}' href='{elem['href']}' text='{elem['text']}'")
    
    # 「次へ」リンクを具体的に探す
    print("\n🔍 「次へ」リンクの検索:")
    next_patterns = [
        'a:contains("次")',
        'a:contains("Next")', 
        'a:contains(">")',
        'a[class*="next"]',
        'button[class*="next"]'
    ]
    
    for pattern in next_patterns:
        try:
            if 'contains' in pattern:
                # BeautifulSoupではcontains擬似セレクタが使えないので手動検索
                if '次' in pattern:
                    elements = [a for a in soup.find_all('a') if '次' in a.get_text()]
                elif 'Next' in pattern:
                    elements = [a for a in soup.find_all('a') if 'Next' in a.get_text()]
                elif '>' in pattern:
                    elements = [a for a in soup.find_all('a') if a.get_text().strip() == '>']
                else:
                    elements = []
            else:
                elements = soup.select(pattern)
                
            if elements:
                print(f"  ✅ 発見: {pattern}")
                for elem in elements[:3]:  # 最初の3個のみ
                    href = elem.get('href', '')
                    text = elem.get_text(strip=True)
                    print(f"    → href: {href}, text: '{text}'")
            else:
                print(f"  - なし: {pattern}")
        except Exception as e:
            print(f"  ❌ エラー: {pattern} - {e}")
    
    # URL構造の分析
    print(f"\n📊 URL構造分析:")
    print(f"  元のURL: {url}")
    
    # フォーム要素の確認
    forms = soup.find_all('form')
    if forms:
        print(f"\n📝 フォーム要素: {len(forms)}個発見")
        for i, form in enumerate(forms[:3], 1):
            action = form.get('action', '')
            method = form.get('method', 'get')
            print(f"  {i}. action='{action}' method='{method}'")
            
            # hidden input fields
            hidden_inputs = form.find_all('input', type='hidden')
            if hidden_inputs:
                print(f"     hiddenフィールド: {len(hidden_inputs)}個")
                for inp in hidden_inputs[:5]:
                    name = inp.get('name', '')
                    value = inp.get('value', '')
                    print(f"       {name}: {value}")

# テスト実行
if __name__ == "__main__":
    test_url = "https://biz-maps.com/s/b-inds/55"  # ユーザー指定のURL
    analyze_pagination(test_url)