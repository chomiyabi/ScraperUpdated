"""
Webスクレイピングボット メインエントリーポイント
"""

import sys
import os
import argparse
import logging
import datetime
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.config_manager import get_config, reload_config
from src.logger import get_logger, setup_logging
from src.scraper import get_basic_scraper
from src.pagination import get_batch_processor
from src.interactive import get_interactive_manager
from src.csv_writer import get_csv_writer
from src.api_client import get_external_api_enricher
from src.company_detail_extractor import get_company_detail_extractor
from src.company_filter import get_company_filter
from src.filter_statistics import get_filter_statistics


def setup_arguments() -> argparse.ArgumentParser:
    """コマンドライン引数の設定"""
    parser = argparse.ArgumentParser(
        description='Webスクレイピングボット - 企業情報の自動収集ツール',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  python main.py --config config.yaml
  python main.py --url https://biz-maps.com/s/b-inds --start-page 1
  python main.py --test-config
        """
    )
    
    parser.add_argument(
        '--config', '-c',
        type=str,
        default='config.yaml',
        help='設定ファイルのパス (デフォルト: config.yaml)'
    )
    
    parser.add_argument(
        '--url', '-u',
        type=str,
        help='スクレイピング対象のベースURL（設定ファイルより優先）'
    )
    
    parser.add_argument(
        '--start-page', '-s',
        type=int,
        help='開始ページ番号（設定ファイルより優先）'
    )
    
    parser.add_argument(
        '--end-page', '-e',
        type=int,
        help='終了ページ番号（指定した場合、そのページまで処理）'
    )
    
    parser.add_argument(
        '--resume', '-r',
        action='store_true',
        help='前回の処理から自動的に再開（ログから最後のページを検出）'
    )
    
    parser.add_argument(
        '--batch-size', '-b',
        type=int,
        help='処理単位件数（設定ファイルより優先）'
    )
    
    parser.add_argument(
        '--output-dir', '-o',
        type=str,
        help='出力ディレクトリ（設定ファイルより優先）'
    )
    
    parser.add_argument(
        '--test-config', '-t',
        action='store_true',
        help='設定ファイルのテストのみ実行'
    )
    
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='ドライラン（実際のスクレイピングは行わない）'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='詳細ログの出力'
    )
    
    parser.add_argument(
        '--enable-api', '-a',
        action='store_true',
        help='外部API連携を有効化（Google Search API等）'
    )
    
    parser.add_argument(
        '--skip-api',
        action='store_true',
        help='外部API連携をスキップ'
    )
    
    parser.add_argument(
        '--max-items', '-m',
        type=int,
        help='最大取得件数（指定数まで自動継続）例: --max-items 1000'
    )

    parser.add_argument(
        '--template',
        type=str,
        choices=['automation', 'assessment'],
        default=None,
        help='使用するメールテンプレート (automation: 業務自動化提案、assessment: 無料診断案内)'
    )

    return parser


def test_configuration() -> bool:
    """設定のテスト"""
    logger = get_logger('main.test_config')
    
    try:
        logger.info("設定ファイルのテストを開始...")
        
        # 設定の読み込みテスト
        config = get_config()
        logger.info("✓ 設定ファイルの読み込み成功")
        
        # 基本設定の確認
        app_config = config.get('app', {})
        logger.info(f"✓ アプリケーション名: {app_config.get('name', 'N/A')}")
        logger.info(f"✓ バージョン: {app_config.get('version', 'N/A')}")
        logger.info(f"✓ バッチサイズ: {app_config.get('batch_size', 'N/A')}")
        
        # 対象サイト設定の確認
        target_config = config.get('target', {})
        logger.info(f"✓ 対象URL: {target_config.get('base_url', 'N/A')}")
        logger.info(f"✓ 開始ページ: {target_config.get('start_page', 'N/A')}")
        logger.info(f"✓ 待機時間: {target_config.get('wait_time', 'N/A')}秒")
        
        # セレクタ設定の確認
        selectors = config.get_selectors()
        logger.info(f"✓ 設定されたセレクタ数: {len(selectors)}")
        
        # API設定の確認
        if config.is_api_configured():
            logger.info("✓ Google Search API設定済み")
        else:
            logger.warning("⚠ Google Search API未設定（.envファイルを確認してください）")
        
        # 出力ディレクトリの確認
        output_config = config.get_output_config()
        output_dir = output_config.get('directory', './output')
        if os.path.exists(output_dir):
            logger.info(f"✓ 出力ディレクトリ存在確認: {output_dir}")
        else:
            logger.warning(f"⚠ 出力ディレクトリが存在しません: {output_dir}")
        
        logger.info("設定ファイルのテスト完了 - 設定は正常です")
        return True
        
    except Exception as e:
        logger.error(f"設定テストエラー: {e}")
        return False


def test_scraping_functionality():
    """Phase 2スクレイピング機能のテスト"""
    logger = get_logger('main.test_scraping')
    config = get_config()
    
    try:
        logger.info("=== Phase 2 スクレイピング機能テスト ===")
        
        # テスト用URL（設定ファイルから取得）
        base_url = config.get('target.base_url')
        start_page = config.get('target.start_page', 1)
        test_url = f"{base_url}/{start_page}"
        
        logger.info(f"テスト対象URL: {test_url}")
        
        # 基本スクレイパーの取得
        scraper = get_basic_scraper()
        
        # URL妥当性チェック
        if not scraper.validate_url(test_url):
            logger.error("テストURL妥当性チェック失敗")
            return
        
        logger.info("✓ URL妥当性チェック通過")
        
        # データ抽出テスト実行
        logger.info("データ抽出テストを実行中...")
        test_result = scraper.test_extraction(test_url)
        
        if test_result['success']:
            logger.info("✓ データ抽出テスト成功")
            logger.info(f"  - HTML取得サイズ: {test_result['html_length']:,} 文字")
            logger.info(f"  - レスポンスコード: {test_result['status_code']}")
            logger.info(f"  - エンコーディング: {test_result['encoding']}")
            logger.info(f"  - 抽出企業数: {test_result['company_count']} 件")
            
            # フィールド別の抽出成功率
            if test_result['extracted_fields']:
                logger.info("  - フィールド別抽出成功率:")
                for field, stats in test_result['extracted_fields'].items():
                    logger.info(f"    {field}: {stats['success_rate']:.1f}% ({stats['extracted']}/{stats['total']})")
            
            # サンプルデータの表示
            if test_result['companies']:
                logger.info("  - サンプルデータ (1件目):")
                sample = test_result['companies'][0]
                for field, value in sample.items():
                    logger.info(f"    {field}: {value}")
        else:
            logger.error("✗ データ抽出テスト失敗")
            logger.error(f"エラー: {test_result.get('error', '不明なエラー')}")
            
        logger.info("=== Phase 2 テスト完了 ===")
        
    except Exception as e:
        logger.error(f"スクレイピング機能テストエラー: {e}")
        logger.exception("詳細エラー情報:")


def _extract_details_and_filter(companies, detail_extractor, company_filter, filter_stats, logger):
    """
    企業詳細情報の抽出とフィルタリング処理

    Args:
        companies: 基本情報が取得された企業リスト
        detail_extractor: 詳細情報抽出インスタンス
        company_filter: フィルタリングインスタンス
        filter_stats: 統計情報インスタンス
        logger: ロガー

    Returns:
        フィルタリング通過後の企業リスト
    """
    filtered_companies = []

    print(f"\n🔍 企業詳細情報の抽出とフィルタリング中... ({len(companies)}件)")

    for i, company in enumerate(companies, 1):
        company_name = company.get('企業名', '不明')
        print(f"  処理中: {i}/{len(companies)} - {company_name}", end='\r')

        try:
            # 詳細ページURLの取得
            detail_url = company.get('detail_url')

            if not detail_url:
                logger.warning(f"詳細ページURLが見つかりません: {company_name}")
                filter_stats.add_skipped(['詳細ページURLなし'])
                continue

            # 詳細情報の抽出（売上・従業員数）
            details = detail_extractor.get_company_details_from_detail_page(detail_url)

            # 企業データに詳細情報を追加
            company['売上'] = details.get('revenue', 'N/A')
            company['従業員数'] = details.get('employees', 'N/A')

            # フィルタリング実行
            passed, skip_reasons = company_filter.filter_company({
                'name': company_name,
                'revenue': company['売上'],
                'employees': company['従業員数']
            })

            if passed:
                filter_stats.add_passed()
                filtered_companies.append(company)
                logger.debug(f"フィルタリング通過: {company_name}")
            else:
                filter_stats.add_skipped(skip_reasons)
                logger.debug(f"フィルタリング不通過: {company_name} - {', '.join(skip_reasons)}")

        except Exception as e:
            logger.error(f"詳細抽出/フィルタリングエラー ({company_name}): {e}")
            filter_stats.add_skipped([f'処理エラー: {str(e)}'])

    print(f"\n✅ フィルタリング完了: {len(filtered_companies)}/{len(companies)}件が条件を満たしました")

    return filtered_companies


def _run_single_output_mode(batch_processor, csv_writer, api_enricher, base_url, max_items, start_page, logger):
    """
    一括出力モードの処理（スキップ対応・フィルタリング対応）

    Args:
        batch_processor: バッチ処理インスタンス
        csv_writer: CSV出力インスタンス
        api_enricher: API拡張インスタンス（Noneの場合はスキップ）
        base_url: 対象URL
        max_items: 最大収集件数（フィルタリング後の件数）
        start_page: 開始ページ番号
        logger: ロガー
    """
    from src.interactive import get_interactive_manager

    interactive_manager = get_interactive_manager()

    # フィルタリング用インスタンス
    detail_extractor = get_company_detail_extractor()
    company_filter = get_company_filter()
    filter_stats = get_filter_statistics()

    try:
        if start_page > 1:
            print(f"📦 ページ{start_page}からデータ収集を開始します（目標: フィルタリング後{max_items}件）...\n")
        else:
            print(f"📦 データ収集を開始します（目標: フィルタリング後{max_items}件）...\n")

        # ページネーション初期化
        if not batch_processor.pagination_manager.initialize_pagination(base_url):
            logger.error("ページネーション初期化に失敗")
            print("❌ ページネーション初期化に失敗しました")
            return

        # 開始ページが2以上の場合、スキップ処理を実行
        if start_page > 1:
            logger.info(f"ページ{start_page}へスキップします...")
            if not batch_processor.pagination_manager.skip_to_page(start_page):
                logger.error(f"ページ{start_page}へのスキップに失敗しました")
                print(f"❌ ページ{start_page}へのスキップに失敗しました")
                return

        # フィルタリング通過企業を目標件数まで収集
        filtered_companies = []
        all_scraped_companies = []
        pages_processed = 0

        from src.scraper import get_basic_scraper
        scraper = get_basic_scraper()

        while len(filtered_companies) < max_items:
            # 現在のページからデータを取得
            current_url = batch_processor.pagination_manager.current_page_url
            current_page_num = batch_processor.pagination_manager.current_page

            logger.info(f"ページ {current_page_num} を処理中: {current_url}")
            print(f"\n📄 ページ {current_page_num} を処理中...")

            companies = scraper.scrape_single_page(current_url)

            if companies:
                # 各企業データにページ番号を追加
                for company in companies:
                    company['ページ番号'] = current_page_num

                logger.info(f"ページ {current_page_num}: {len(companies)}件のデータを取得")
                all_scraped_companies.extend(companies)

                # このページの企業をフィルタリング
                page_filtered = _extract_details_and_filter(
                    companies, detail_extractor, company_filter, filter_stats, logger
                )

                filtered_companies.extend(page_filtered)

                logger.info(f"累計: 基本データ{len(all_scraped_companies)}件, フィルタリング通過{len(filtered_companies)}件/{max_items}件")
                print(f"📊 進捗: フィルタリング通過 {len(filtered_companies)}/{max_items}件")

                # 目標件数に達した場合
                if len(filtered_companies) >= max_items:
                    logger.info(f"目標件数に達しました: {len(filtered_companies)}件")
                    print(f"\n✅ 目標件数に達しました: {len(filtered_companies)}件")
                    break
            else:
                logger.warning(f"ページ {current_page_num}: データが取得できませんでした")

            pages_processed += 1

            # 次のページに移動
            if not batch_processor.pagination_manager.move_to_next_page():
                logger.info("次のページがないため、処理を完了")
                print("\n⚠️ 次のページがありません。収集を終了します。")
                break

            # レート制限
            import time
            time.sleep(batch_processor.pagination_manager.wait_time)

        logger.info(f"基本データ収集完了: {len(all_scraped_companies)}件（{pages_processed}ページ）")
        print(f"\n✅ 基本データ収集完了: {len(all_scraped_companies)}件（{pages_processed}ページ）")

        # フィルタリング後の件数が目標に達しているか確認
        if len(filtered_companies) < max_items:
            logger.warning(f"フィルタリング後の件数({len(filtered_companies)}件)が目標({max_items}件)に達していません")
            print(f"\n⚠️ フィルタリング後の件数が目標に達していません: {len(filtered_companies)}/{max_items}件")
            print(f"   全{pages_processed}ページを処理しましたが、フィルタリング条件を満たす企業が不足しています")
        else:
            # 目標件数に達したので切り詰める
            filtered_companies = filtered_companies[:max_items]
            logger.info(f"目標件数に達しました: {max_items}件")

        if not filtered_companies:
            logger.warning("フィルタリング通過企業がありませんでした")
            print("⚠️ フィルタリング条件を満たす企業がありませんでした")
            filter_stats.print_statistics()
            return

        logger.info(f"フィルタリング通過: {len(filtered_companies)}件")

        # 外部API拡張処理（フィルタリング通過企業のみ）
        if api_enricher:
            logger.info("外部API連携によるデータ拡張中...")
            print(f"\n🔍 外部API連携中... ({len(filtered_companies)}件)")

            enriched_companies = []
            error_count = 0
            for i, company in enumerate(filtered_companies, 1):
                company_name = company.get('企業名', '不明')
                print(f"  処理中: {i}/{len(filtered_companies)} - {company_name}", end='\r')

                try:
                    enriched_company = api_enricher.enrich_company_data(company)
                    enriched_companies.append(enriched_company)
                    logger.debug(f"API拡張成功 ({company_name})")
                except KeyboardInterrupt:
                    logger.warning("ユーザーによる中断を検出")
                    raise
                except Exception as e:
                    error_count += 1
                    logger.error(f"API拡張エラー ({company_name}): {e}")
                    logger.exception("詳細エラー情報:")
                    # エラーが発生しても処理を継続（空のフィールドで追加）
                    enriched_company = api_enricher._add_empty_contact_fields(company.copy())
                    enriched_companies.append(enriched_company)
                    logger.warning(f"エラーが発生しましたが、処理を継続します ({company_name})")
            
            if error_count > 0:
                logger.warning(f"API拡張処理中に{error_count}件のエラーが発生しましたが、処理を継続しました")
                print(f"\n⚠️ {error_count}件のエラーが発生しましたが、処理を継続しました")

            filtered_companies = enriched_companies
            print(f"\n✅ 外部API連携完了: {len(filtered_companies)}件")

        # データ検証
        validation_result = csv_writer.validate_data(filtered_companies)
        if not validation_result['is_valid']:
            logger.error("データ検証エラー:")
            for error in validation_result['errors']:
                logger.error(f"  - {error}")
            print("❌ データ検証エラー")
            return

        if validation_result['warnings']:
            for warning in validation_result['warnings']:
                logger.warning(f"  - {warning}")

        # CSV一括出力
        try:
            is_partial = len(filtered_companies) < max_items
            output_file = csv_writer.write_single_csv(filtered_companies, max_items, is_partial)
            logger.info(f"CSV一括出力完了: {output_file}")

            # 出力サマリーの表示
            output_summary = csv_writer.get_output_summary(filtered_companies)
            print(f"\n📄 CSV出力完了")
            print(f"  ファイル: {os.path.basename(output_file)}")
            print(f"  データ件数: {output_summary['total_count']} 件")

            # フィルタリング統計の表示
            filter_stats.print_statistics()

            # 最終サマリー
            interactive_manager.show_final_summary(
                total_processed=len(filtered_companies),
                batches=1,
                output_file=os.path.basename(output_file)
            )

            logger.info(f"一括出力モード完了: 総処理件数 {len(filtered_companies)} 件（フィルタリング後）")

        except Exception as e:
            logger.error(f"CSV一括出力エラー: {e}")
            print(f"❌ CSV出力に失敗しました: {e}")

    except KeyboardInterrupt:
        logger.warning("ユーザーによる中断を検出")
        print("\n⚠️ 処理が中断されました")

        # フィルタリング統計を表示
        filter_stats.print_statistics()

        # 収集済みデータがあれば部分保存
        if 'filtered_companies' in locals() and filtered_companies:
            try:
                logger.info(f"部分保存を実行: {len(filtered_companies)}件")
                print(f"\n💾 フィルタリング済み{len(filtered_companies)}件を保存します...")

                output_file = csv_writer.write_single_csv(filtered_companies, max_items, is_partial=True)
                print(f"✅ 部分保存完了: {os.path.basename(output_file)}")
                logger.info(f"部分保存完了: {output_file}")

            except Exception as e:
                logger.error(f"部分保存エラー: {e}")
                print(f"❌ 部分保存に失敗しました: {e}")

    except Exception as e:
        logger.error(f"一括出力モードエラー: {e}")
        logger.exception("詳細エラー情報:")
        print(f"❌ エラーが発生しました: {e}")


def run_full_scraping(enable_api: bool = False, max_items: int = None, start_page: int = None, template_id: str = None):
    """Phase 5対応: 外部API連携付きフルスクレイピング処理（スキップ対応）"""
    logger = get_logger('main.full_scraping')
    config = get_config()

    try:
        # 設定取得
        base_url = config.get('target.base_url')
        # start_pageパラメータ優先、未指定時は設定ファイルから取得
        if start_page is None:
            start_page = config.get('target.start_page', 1)

        logger.info("=== フルスクレイピング処理開始 ===")
        logger.info(f"対象URL: {base_url}")
        logger.info(f"開始ページ: {start_page}")
        logger.info(f"外部API連携: {'有効' if enable_api else '無効'}")
        if max_items:
            logger.info(f"最大取得件数: {max_items}件（自動継続モード）")
            # 小さなテスト用にバッチサイズも調整
            if max_items <= 20:
                original_batch_size = config.get('app.batch_size', 100)
                test_batch_size = min(max_items, 20)
                config.config['app']['batch_size'] = test_batch_size
                logger.info(f"テストモード: バッチサイズを{original_batch_size}件から{test_batch_size}件に調整")

        # メールテンプレートIDの決定（優先順位: CLI引数 > 設定ファイル > デフォルト）
        if template_id is None:
            template_id = config.get('email.default_template', 'automation')

        # テンプレートIDの妥当性チェック
        from src.email_template_manager import EmailTemplateManager
        if not EmailTemplateManager.is_valid_template_id(template_id):
            logger.error(f"無効なテンプレートID: {template_id}")
            print(f"❌ 無効なテンプレートID: {template_id}")
            available = EmailTemplateManager.get_available_templates()
            print("利用可能なテンプレート:")
            for tmpl in available:
                print(f"  - {tmpl['id']}: {tmpl['name']}")
            return False

        # テンプレート情報をログに記録
        template_info = next(
            (t for t in EmailTemplateManager.get_available_templates() if t['id'] == template_id),
            {'name': template_id, 'description': ''}
        )
        logger.info(f"使用するメールテンプレート: {template_info['name']} ({template_id})")
        print(f"📧 メールテンプレート: {template_info['name']}")

        # インスタンス取得
        batch_processor = get_batch_processor()
        interactive_manager = get_interactive_manager()
        csv_writer = get_csv_writer()

        # 外部API拡張機能の初期化（テンプレートIDを渡す）
        api_enricher = None
        if enable_api:
            try:
                api_enricher = get_external_api_enricher(template_id)
                stats = api_enricher.get_enrichment_stats()
                
                if stats['google_api_available']:
                    logger.info("✓ Google Search API利用可能")
                    print("🌐 Google Search APIが有効です")
                else:
                    logger.warning("⚠ Google Search API設定不完全")
                    print("⚠️ Google Search APIが設定されていません")
                    
            except Exception as e:
                logger.error(f"外部API初期化エラー: {e}")
                print(f"❌ 外部API初期化失敗: {e}")
                api_enricher = None
        
        # データ量推定
        logger.info("データ量を推定中...")
        estimation = batch_processor.estimate_total_pages(base_url, sample_size=3)
        interactive_manager.show_estimation_info(estimation)

        # 処理開始確認
        # max-items指定時は自動確認
        auto_confirm = max_items is not None
        if not interactive_manager.confirm_start_processing(base_url, estimation, auto_confirm, max_items):
            logger.info("ユーザーの指示により処理をキャンセルしました")
            return

        print("\n🚀 スクレイピング処理を開始します...\n")

        # === 出力モード分岐 ===
        if max_items:
            # 一括出力モード
            logger.info(f"一括出力モード: {max_items}件を1ファイルに出力")
            _run_single_output_mode(
                batch_processor, csv_writer, api_enricher,
                base_url, max_items, start_page, logger
            )

            # AI API使用統計の出力
            if api_enricher:
                print("\n" + "=" * 60)
                print("📊 AI API使用統計")
                print("=" * 60)
                api_enricher.print_ai_usage_stats()

            return

        # === バッチ出力モード（従来） ===
        logger.info("バッチ出力モード: 100件ごとに出力")

        # バッチ処理の実行
        batch_count = 0
        total_processed = 0

        for companies, has_more in batch_processor.process_with_user_interaction(base_url, start_page):
            batch_count += 1
            current_batch_size = len(companies)
            total_processed += current_batch_size
            
            if companies:
                logger.info(f"バッチ {batch_count}: {current_batch_size}件のデータを取得")
                
                # 外部API拡張処理
                if api_enricher:
                    logger.info("外部API連携によるデータ拡張中...")
                    print(f"🔍 外部API連携中... ({current_batch_size}件)")
                    
                    enriched_companies = []
                    error_count = 0
                    for i, company in enumerate(companies, 1):
                        company_name = company.get('企業名', '不明')
                        print(f"  処理中: {i}/{current_batch_size} - {company_name}", end='\r')
                        
                        try:
                            enriched_company = api_enricher.enrich_company_data(company)
                            enriched_companies.append(enriched_company)
                            logger.debug(f"API拡張成功 ({company_name}): お問い合わせフォーム={enriched_company.get('お問い合わせフォーム', 'なし')}")
                        except KeyboardInterrupt:
                            logger.warning("ユーザーによる中断を検出")
                            raise
                        except Exception as e:
                            error_count += 1
                            logger.error(f"API拡張エラー ({company_name}): {e}")
                            logger.exception("詳細エラー情報:")
                            # エラーの場合は基本データにN/Aフィールドを追加
                            enriched_company = api_enricher._add_empty_contact_fields(company.copy())
                            enriched_companies.append(enriched_company)
                            logger.warning(f"エラーが発生しましたが、処理を継続します ({company_name})")
                    
                    if error_count > 0:
                        logger.warning(f"API拡張処理中に{error_count}件のエラーが発生しましたが、処理を継続しました")
                        print(f"\n⚠️ {error_count}件のエラーが発生しましたが、処理を継続しました")
                    
                    companies = enriched_companies
                    print(f"\n✅ 外部API連携完了: {current_batch_size}件")
                
                # データ検証
                validation_result = csv_writer.validate_data(companies)
                if not validation_result['is_valid']:
                    logger.error("データ検証エラー:")
                    for error in validation_result['errors']:
                        logger.error(f"  - {error}")
                    continue
                
                if validation_result['warnings']:
                    for warning in validation_result['warnings']:
                        logger.warning(f"  - {warning}")
                
                # CSV出力
                try:
                    # メタデータの準備
                    metadata = {
                        'バッチ番号': batch_count,
                        '処理開始時刻': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        '対象URL': base_url,
                        '取得ページ範囲': f"{start_page} - {batch_processor.pagination_manager.current_page}",
                        '取得件数': current_batch_size,
                        '累計件数': total_processed
                    }
                    
                    # ファイル番号を決定
                    file_number = csv_writer.get_next_file_number()
                    
                    # CSV出力実行
                    output_file = csv_writer.write_csv_with_metadata(companies, file_number, metadata)
                    logger.info(f"CSV出力完了: {output_file}")
                    
                    # 出力サマリーの表示
                    output_summary = csv_writer.get_output_summary(companies)
                    print(f"\n📄 CSV出力: {os.path.basename(output_file)}")
                    print(f"データ件数: {output_summary['total_count']} 件")
                    
                except Exception as e:
                    logger.error(f"CSV出力エラー: {e}")
                    print(f"❌ CSV出力に失敗しました: {e}")
                
                # バッチサマリー表示
                from src.scraper import get_basic_scraper
                scraper = get_basic_scraper()
                summary = scraper.get_extraction_summary(companies)
                interactive_manager.show_batch_summary(summary)
                
                # ユーザーに継続確認
                batch_info = {
                    'batch_number': batch_count,
                    'items_count': current_batch_size,
                    'total_processed': total_processed,
                    'has_more': has_more
                }
                
                # 100件未満の場合（最後のページ）は自動終了
                if not has_more:
                    logger.info("最後のページに到達しました")
                    break

                # ユーザーに継続確認
                if not interactive_manager.ask_user_continue(batch_info):
                    break
            else:
                logger.info("取得できるデータがありません")
                break
        
        # 最終サマリー
        interactive_manager.show_final_summary(total_processed, batch_count)
        logger.info(f"フルスクレイピング完了: 総処理件数 {total_processed} 件")

        # AI API使用統計の出力
        if api_enricher:
            print("\n" + "=" * 60)
            print("📊 AI API使用統計")
            print("=" * 60)
            api_enricher.print_ai_usage_stats()
        
    except KeyboardInterrupt:
        logger.info("ユーザーによって処理が中断されました")
        print("\n処理を中断しました。")
    except Exception as e:
        logger.error(f"フルスクレイピングエラー: {e}")
        logger.exception("詳細エラー情報:")


def main():
    """メイン処理"""
    # コマンドライン引数の解析
    parser = setup_arguments()
    args = parser.parse_args()
    
    try:
        # 設定の初期化
        if args.config != 'config.yaml':
            reload_config(args.config)
        
        # ログ設定の初期化
        setup_logging()
        logger = get_logger('main')
        
        # アプリケーション開始ログ
        config = get_config()
        app_config = config.get('app', {})
        logger.info(f"=== {app_config.get('name', 'スクレイピングボット')} v{app_config.get('version', '1.0.0')} ===")
        logger.info("アプリケーションを開始しました")
        
        # 設定テストモード
        if args.test_config:
            success = test_configuration()
            sys.exit(0 if success else 1)
        
        # コマンドライン引数による設定の上書き
        config = get_config()
        if args.url:
            config.config['target']['base_url'] = args.url
            logger.info(f"ベースURLを上書き: {args.url}")
        
        if args.start_page is not None:
            # 開始ページのバリデーション
            if args.start_page < 1:
                logger.error(f"無効な開始ページ番号: {args.start_page}（1以上を指定してください）")
                print(f"❌ エラー: 開始ページ番号は1以上である必要があります（指定値: {args.start_page}）")
                sys.exit(1)
            config.config['target']['start_page'] = args.start_page
            logger.info(f"開始ページを上書き: {args.start_page}")
        
        if args.batch_size is not None:
            config.config['app']['batch_size'] = args.batch_size
            logger.info(f"バッチサイズを上書き: {args.batch_size}")
        
        if args.output_dir:
            config.config['output']['directory'] = args.output_dir
            logger.info(f"出力ディレクトリを上書き: {args.output_dir}")
        
        # 詳細ログモード
        if args.verbose:
            logging.getLogger().setLevel(logging.DEBUG)
            logger.info("詳細ログモードを有効化")
        
        # ドライランモード
        if args.dry_run:
            logger.info("ドライランモードで実行します（実際のスクレイピングは行いません）")
        
        # 設定の最終確認
        logger.info("最終設定確認:")
        logger.info(f"  対象URL: {config.get('target.base_url')}")
        logger.info(f"  開始ページ: {config.get('target.start_page')}")
        logger.info(f"  バッチサイズ: {config.get('app.batch_size')}")
        logger.info(f"  出力ディレクトリ: {config.get('output.directory')}")
        
        # 必要なディレクトリの作成
        output_dir = config.get('output.directory', './output')
        os.makedirs(output_dir, exist_ok=True)
        logger.info(f"出力ディレクトリを準備しました: {output_dir}")
        
        # API有効化の判定
        enable_api = args.enable_api and not args.skip_api
        if enable_api:
            logger.info("外部API連携が有効化されました")
        
        # Phase 2-5: スクレイピング処理
        if args.dry_run:
            logger.info("Phase 2（基本スクレイピング）機能をテストモードで確認します")
            test_scraping_functionality()
        else:
            phase_info = "Phase 5（外部API連携）" if enable_api else "Phase 3（ページネーション）"
            logger.info(f"{phase_info}対応フルスクレイピング処理を開始します")
            # start_pageは既に設定ファイルまたはコマンドライン引数で設定済み
            run_full_scraping(
                enable_api=enable_api,
                max_items=args.max_items,
                start_page=config.get('target.start_page', 1),
                template_id=args.template
            )
        
        logger.info("アプリケーションを正常終了しました")
        
    except KeyboardInterrupt:
        logger = get_logger('main')
        logger.info("ユーザーによって中断されました")
        sys.exit(130)
    except Exception as e:
        logger = get_logger('main')
        logger.error(f"予期しないエラーが発生しました: {e}")
        logger.exception("エラー詳細:")
        sys.exit(1)


if __name__ == "__main__":
    main()