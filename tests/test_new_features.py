"""
新機能のテストスクリプト
Phase 5, 5.5, 7の実装をテストする
"""

import sys
from pathlib import Path

# プロジェクトルートをパスに追加
# プロジェクトルートをパスに追加（tests/から親ディレクトリを参照）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.data_normalizer import get_data_normalizer
from src.company_filter import get_company_filter
from src.filter_statistics import get_filter_statistics
from src.email_template_manager import EmailTemplateManager


def test_data_normalizer():
    """データ正規化のテスト"""
    print("\n" + "=" * 50)
    print("データ正規化機能のテスト")
    print("=" * 50)

    normalizer = get_data_normalizer()

    # 売上高の正規化テスト
    print("\n【売上高の正規化テスト】")
    test_revenues = [
        "3億円",
        "3.5億円",
        "30億",
        "3000万円",
        "300,000,000円",
        "300000000",
        "N/A",
        "不明"
    ]

    for revenue_str in test_revenues:
        result = normalizer.normalize_revenue(revenue_str)
        print(f"  {revenue_str:<20} → {result}")

    # 従業員数の正規化テスト
    print("\n【従業員数の正規化テスト】")
    test_employees = [
        "30名",
        "30人",
        "30",
        "100名",
        "30～50名",
        "N/A",
        "不明"
    ]

    for employee_str in test_employees:
        result = normalizer.normalize_employee_count(employee_str)
        print(f"  {employee_str:<20} → {result}")


def test_company_filter():
    """企業フィルタリングのテスト"""
    print("\n" + "=" * 50)
    print("企業フィルタリング機能のテスト")
    print("=" * 50)

    company_filter = get_company_filter()
    stats = get_filter_statistics()

    # テスト用企業データ
    test_companies = [
        {
            'name': 'テスト株式会社（通過）',
            'revenue': '5億円',
            'employees': '50名'
        },
        {
            'name': 'テスト株式会社（売上NG）',
            'revenue': '1億円',
            'employees': '50名'
        },
        {
            'name': 'テスト株式会社（従業員NG）',
            'revenue': '5億円',
            'employees': '10名'
        },
        {
            'name': 'テスト株式会社（データN/A）',
            'revenue': 'N/A',
            'employees': 'N/A'
        }
    ]

    print("\n【フィルタリングテスト】")
    for company in test_companies:
        passed, reasons = company_filter.filter_company(company)

        if passed:
            stats.add_passed()
            print(f"\n✓ 通過: {company['name']}")
        else:
            stats.add_skipped(reasons)
            print(f"\n✗ スキップ: {company['name']}")
            print(f"  理由: {', '.join(reasons)}")

    # 統計情報の表示
    stats.print_statistics()


def test_email_template():
    """メールテンプレートのテスト"""
    print("\n" + "=" * 50)
    print("メールテンプレート機能のテスト")
    print("=" * 50)

    template_manager = EmailTemplateManager()

    # プロンプトテンプレートの生成テスト
    print("\n【プロンプトテンプレート生成テスト】")
    prompt = template_manager.get_prompt_template(
        company_name="テスト株式会社",
        company_description="テスト企業です"
    )

    # 価格情報が含まれているかチェック
    if "98000円" in prompt:
        print("✓ 価格情報がプロンプトに含まれています")
    else:
        print("✗ 警告: 価格情報がプロンプトに含まれていません")

    # テンプレート構造の確認
    template = template_manager.get_template_structure()
    if "98000円" in template:
        print("✓ 価格情報がテンプレートに含まれています")
    else:
        print("✗ 警告: 価格情報がテンプレートに含まれていません")

    # 生成メールの検証テスト
    print("\n【生成メール検証テスト】")

    # 正常なメール
    valid_email = """件名: テスト

テスト株式会社 ご担当者様

突然のご連絡失礼いたします。
私、企業の業務改善や事業開発を支援する株式会社Haru代表の尾形と申します。

貴社の事業内容を拝見し、利用者様一人ひとりの成長に真摯に向き合い、最先端の環境で学びと就労の機会を提供されている点に深く感銘を受けました。

私たちは、そのような質の高い支援に注力されている貴社だからこそ、日々の運営業務を効率化することで、職員の皆様がより付加価値の高いコア業務に集中できる環境作りをご支援できるのではないかと考え、ご連絡いたしました。

「Haru Automation」は、ChatGPTなどの生成AIサービスと、ZapierやPowerAutomateといった各種自動化ツールを最適に組み合わせ、人の手で行っていた業務を自動化するサービスです。

お試しプランは98000円からご利用いただけます。

貴社の事業内容に即して、例えば以下のような業務の自動化が可能です。
・【個別支援計画の素案作成支援】 利用者様の基本情報や目標を入力するだけで、個別支援計画の骨子やトレーニングメニューの素案をAIが自動生成します。
・【利用者様の学習進捗レポートの自動作成】 日々の作業記録や面談内容を基に、利用者様ごとの学習進捗や習熟度に関するレポートを自動で集計・作成します。

弊社は、従業員数名の企業様から上場企業様まで、事業規模を問わず幅広い支援実績がございます。

もし少しでもご興味をお持ちいただけましたら、貴社が日々の業務で「少し面倒だ」「時間がかかっている」と感じていらっしゃることをお伺いする、無料の「お悩み相談」の機会を頂戴できれば幸いです。

また、簡単なアンケートに答えるだけで、貴社の業務改善ポテンシャルを即座に可視化できる無料アセスメントツールもご用意しておりますので、ぜひ一度お試しください。

▼無料アセスメントツール（約3分で完了します）
https://haru-assessment.com/

サービスの詳しい内容につきましては、下記サイトにまとめております。

▼Haru Automation サービスサイト
https://haru-automation.com/

お忙しいところ大変恐縮ですが、ご検討いただけますと幸いです。
何卒よろしくお願い申し上げます。

Haru代表 尾形
takumi.ogata@haru.agency"""

    is_valid = template_manager.validate_generated_email(valid_email)
    print(f"  正常なメールの検証: {'✓ 合格' if is_valid else '✗ 不合格'}")

    # 価格情報が欠けているメール
    invalid_email = valid_email.replace("お試しプランは98000円からご利用いただけます。", "")
    is_valid = template_manager.validate_generated_email(invalid_email)
    print(f"  価格情報欠如メールの検証: {'✗ 合格（期待は不合格）' if is_valid else '✓ 不合格（期待通り）'}")


def main():
    """メインテスト実行"""
    print("\n" + "=" * 50)
    print("新機能テストスクリプト開始")
    print("=" * 50)

    try:
        # テスト実行
        test_data_normalizer()
        test_company_filter()
        test_email_template()

        print("\n" + "=" * 50)
        print("すべてのテストが完了しました")
        print("=" * 50 + "\n")

    except Exception as e:
        print(f"\n✗ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
