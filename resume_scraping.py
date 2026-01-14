#!/usr/bin/env python3
"""
スクレイピング再開用ヘルパースクリプト
最後に処理したページを記録し、自動的に次のページから再開する
"""

import os
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path


class ScrapingResumer:
    """スクレイピング再開管理クラス"""
    
    def __init__(self, state_file="scraping_state.json"):
        self.state_file = state_file
        self.state = self.load_state()
    
    def load_state(self):
        """前回の状態を読み込む"""
        if os.path.exists(self.state_file):
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "last_page": 0,
            "total_items": 0,
            "last_run": None,
            "sessions": []
        }
    
    def save_state(self):
        """現在の状態を保存"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)
    
    def get_last_page_from_logs(self):
        """ログファイルから最後に処理したページを取得"""
        log_dir = Path("logs")
        if not log_dir.exists():
            return None
        
        # 最新のログファイルを探す
        log_files = sorted(log_dir.glob("scraping_*.log"), key=os.path.getmtime, reverse=True)
        if not log_files:
            return None
        
        latest_log = log_files[0]
        last_page = 0
        
        # ログから最後のページ番号を抽出
        try:
            with open(latest_log, 'r', encoding='utf-8') as f:
                for line in f:
                    if "ページ" in line and "処理中" in line:
                        # "ページ 5 を処理中" のような行から数値を抽出
                        import re
                        match = re.search(r'ページ\s+(\d+)\s+を処理', line)
                        if match:
                            page = int(match.group(1))
                            if page > last_page:
                                last_page = page
        except Exception as e:
            print(f"ログファイル読み込みエラー: {e}")
        
        return last_page if last_page > 0 else None
    
    def resume(self, additional_args=None):
        """スクレイピングを再開"""
        # ログから最後のページを取得
        last_page = self.get_last_page_from_logs()
        
        if last_page is None:
            last_page = self.state.get("last_page", 0)
        
        if last_page == 0:
            print("前回の実行記録が見つかりません。最初から開始します。")
            next_page = 1
        else:
            next_page = last_page + 1
            print(f"前回はページ {last_page} まで処理しました。")
            print(f"ページ {next_page} から再開します。")
        
        # セッション情報を記録
        session_info = {
            "start_time": datetime.now().isoformat(),
            "start_page": next_page,
            "previous_page": last_page
        }
        self.state["sessions"].append(session_info)
        self.state["last_run"] = datetime.now().isoformat()
        self.save_state()
        
        # main.pyを実行
        cmd = ["python", "main.py", "--start-page", str(next_page)]
        if additional_args:
            cmd.extend(additional_args)
        
        print(f"実行コマンド: {' '.join(cmd)}")
        print("-" * 50)
        
        try:
            result = subprocess.run(cmd, check=False)
            
            # 実行後の状態を更新
            new_last_page = self.get_last_page_from_logs()
            if new_last_page and new_last_page > last_page:
                self.state["last_page"] = new_last_page
                self.save_state()
                print(f"\n最後に処理したページ: {new_last_page}")
            
            return result.returncode
            
        except KeyboardInterrupt:
            print("\n処理が中断されました。")
            # 中断時も状態を保存
            interrupted_page = self.get_last_page_from_logs()
            if interrupted_page and interrupted_page > last_page:
                self.state["last_page"] = interrupted_page
                self.save_state()
                print(f"ページ {interrupted_page} まで処理しました。")
            return 1
    
    def show_status(self):
        """現在の状態を表示"""
        print("=== スクレイピング状態 ===")
        print(f"最後に処理したページ: {self.state.get('last_page', 0)}")
        print(f"総処理アイテム数: {self.state.get('total_items', 0)}")
        
        if self.state.get('last_run'):
            print(f"最終実行日時: {self.state['last_run']}")
        
        if self.state.get('sessions'):
            print(f"\n過去のセッション数: {len(self.state['sessions'])}")
            recent = self.state['sessions'][-3:]
            for session in recent:
                print(f"  - {session['start_time']}: ページ {session['start_page']} から開始")
    
    def reset(self):
        """状態をリセット"""
        self.state = {
            "last_page": 0,
            "total_items": 0,
            "last_run": None,
            "sessions": []
        }
        self.save_state()
        print("状態をリセットしました。")


def main():
    """メイン処理"""
    import argparse
    
    parser = argparse.ArgumentParser(description='スクレイピング再開ヘルパー')
    parser.add_argument('--reset', action='store_true', help='状態をリセット')
    parser.add_argument('--status', action='store_true', help='現在の状態を表示')
    parser.add_argument('--page', type=int, help='指定ページから開始（自動検出を上書き）')
    
    # main.pyに渡す追加引数
    parser.add_argument('--max-items', type=int, help='最大取得件数')
    parser.add_argument('--enable-api', action='store_true', help='API連携を有効化')
    parser.add_argument('--verbose', action='store_true', help='詳細ログ表示')
    
    args = parser.parse_args()
    
    resumer = ScrapingResumer()
    
    if args.reset:
        resumer.reset()
    elif args.status:
        resumer.show_status()
    else:
        # 追加引数を構築
        additional_args = []
        if args.max_items:
            additional_args.extend(['--max-items', str(args.max_items)])
        if args.enable_api:
            additional_args.append('--enable-api')
        if args.verbose:
            additional_args.append('--verbose')
        
        if args.page:
            # 指定ページから開始
            additional_args = ['--start-page', str(args.page)] + additional_args
            print(f"ページ {args.page} から開始します。")
            cmd = ["python", "main.py"] + additional_args
            print(f"実行コマンド: {' '.join(cmd)}")
            sys.exit(subprocess.run(cmd).returncode)
        else:
            # 自動再開
            sys.exit(resumer.resume(additional_args))


if __name__ == "__main__":
    main()