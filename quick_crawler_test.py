#!/usr/bin/env python3
"""
Contact form detection quick test
"""

import sys
import os

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.company_website_crawler import get_company_website_crawler
import logging
import time

def quick_test():
    """Quick contact form detection test"""
    print("=== Quick Contact Form Detection Test ===")
    
    # Set log level
    logging.basicConfig(level=logging.WARNING)  # Reduce log noise
    
    # Test with known companies that had contact forms
    test_companies = [
        {"name": "Brillia株式会社", "url": "https://brillia-kagayaku.jimdofree.com/"},
        {"name": "株式会社てくてくLab", "url": "https://www.tekuteku-st.com/"},
        {"name": "株式会社フォト・オフィス tetu", "url": "https://www.tutu.photography/"}
    ]
    
    crawler = get_company_website_crawler()
    results = []
    
    for company in test_companies:
        name = company["name"]
        url = company["url"]
        
        print(f"\nTesting: {name}")
        print(f"URL: {url}")
        
        start_time = time.time()
        contact_form = crawler.find_contact_form_from_company_url(url, name)
        search_time = time.time() - start_time
        
        results.append({
            'name': name,
            'url': url,
            'contact_form': contact_form,
            'success': contact_form is not None,
            'time': search_time
        })
        
        if contact_form:
            print(f"✅ Found: {contact_form}")
        else:
            print("❌ Not found")
        print(f"Time: {search_time:.2f}s")
    
    # Results summary
    print(f"\n{'='*50}")
    print("RESULTS SUMMARY")
    print(f"{'='*50}")
    
    success_count = sum(1 for r in results if r['success'])
    total_count = len(results)
    success_rate = (success_count / total_count) * 100
    
    print(f"Success Rate: {success_count}/{total_count} ({success_rate:.1f}%)")
    print(f"Average Time: {sum(r['time'] for r in results) / total_count:.2f}s")
    
    for result in results:
        status = "✅" if result['success'] else "❌"
        print(f"{status} {result['name']}")
        if result['success']:
            print(f"   Contact Form: {result['contact_form']}")
    
    print(f"\nImprovement Target: Achieve >66% success rate (vs previous 33.3%)")
    return success_rate

if __name__ == "__main__":
    success_rate = quick_test()
    sys.exit(0 if success_rate > 50 else 1)