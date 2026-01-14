"""
メールテンプレート管理システム

営業メール生成用の複数テンプレートとプロンプトを管理する。
Spec.mdの要件に基づいた正確なテンプレート構造を提供する。
"""

import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)


class EmailTemplateManager:
    """営業メールテンプレート管理クラス（複数テンプレート対応）"""

    # 複数のメールテンプレート定義
    TEMPLATES = {
        'automation': {
            'name': '業務自動化提案メール',
            'description': '自動化サービスの具体的な提案メール',
            'template': """件名: {subject}

{company_name} ご担当者様

突然のご連絡失礼いたします。
私、企業の業務改善をご支援しております、株式会社Haru代表の尾形と申します。

{customization_1}

一方、そのような貴社だからこそ、{time_consuming_task_intro}といった業務に、多くの工数を割かれているのではないかと拝察いたします。もしこれらの業務を自動化できれば、皆様がコア業務により集中できる環境を作ることができ、御社の事業がより広がるのではないかと考え、ご連絡いたしました。

弊社が提供する「Haru Automation」は、ChatGPTなどの生成AIとPowerAutomateなどの業務効率化ツールを組み合わせ、人の手で行っていた業務を自動化するサービスです。初回は、98000円からご利用いただくことができます。

{customization_2}

弊社は、従業員数名の企業様から上場企業様まで、事業規模を問わず幅広い業務効率化の支援実績がございます。

もし少しでもご興味をお持ちいただけましたら、まずは30分ほどで、貴社が日々の業務で「少し面倒だ」「時間がかかっている」と感じていらっしゃることをお伺いする、無料の「お悩み相談」の機会を頂戴できませんでしょうか。

もし上記が難しい場合でも、3分で業務改善の可能性を診断できる無料アセスメントツールもご用意しておりますので、ぜひお試しください。
▼無料アセスメントツール
https://haru-automation.com/assessment-lp

サービスの詳しい内容につきましては、下記サイトにまとめておりますので、ぜひ一度ご覧くださいませ
▼Haru Automation サービスサイト
https://haru-automation.com/

お忙しいところ大変恐縮ですが、ご検討いただけますと幸いです。
何卒よろしくお願い申し上げます。

株式会社Haru
代表 尾形拓海""",
            'prompt_template': """以下の企業情報を基に、株式会社Haruの業務自動化サービスのパーソナライズされた営業メールを生成してください。

企業名: {company_name}
企業概要: {company_description}

要件:
1. 企業概要の内容を分析し、その企業の特徴や強み、事業内容を理解する
2. 指定されたメールテンプレート構造に従って営業メールを生成する
3. 件名は「「{{自動化業務例1}}」や「{{自動化業務例2}}」の時間をAIで削減するご提案」という形式にする（例：「「施工報告書の作成」や「技術的な顧客対応」の時間をAIで削減するご提案」）
4. カスタマイズ箇所1では、「貴社のWebサイトを拝見し、」から始まり、「{{事業の特徴や強み、印象に残るところ}}点に、{{企業として大切にしていると推察されるところ}}を感じました」という文面にする。{{事業の特徴や強み、印象に残るところ}}は、事業内容をしっかり理解していることが伝わるように表現する。文字量が増える場合には2文に分けて良い。評価するような口調や上から目線での表現は絶対に使わず、その企業をリスペクトしていることが微かに感じられる文章にする（露骨にはしすぎない）
5. time_consuming_task_introでは、その企業が工数をかけているであろう業務例を2つ引用符で囲んで記載する（例：「技術的な顧客対応」や「詳細な施工報告書の作成」）
6. サービス紹介の後に「初回は、98000円からご利用いただくことができます。」という文言を必ず含める
7. カスタマイズ箇所2では、「貴社の事業内容に即して、例えば以下のような自動化が可能です。」という文章から始め、企業の事業内容に即した具体的な業務自動化提案を2つ作成する（* 【1】{{自動化業務例1}} {{自動化業務例1の簡単な説明}} という形式）
8. 全体で適切な長さに収める
9. 丁寧で親しみやすい文体を保つ
10. マークダウン記法は使わない

テンプレート構造:
{template_structure}

営業メールのみを出力してください。余計な説明は不要です。""",
            'template_structure': """件名： 「{{自動化業務例1}}」や「{{自動化業務例2}}」の時間をAIで削減するご提案

{企業名} ご担当者様

突然のご連絡失礼いたします。
私、企業の業務改善をご支援しております、株式会社Haru代表の尾形と申します。

{{カスタマイズ箇所1: 「貴社のWebサイトを拝見し、」から始まる企業理解メッセージ（100文字程度）}}

一方、そのような貴社だからこそ、{{工数がかかっているであろう業務例1}}や{{工数がかかっているであろう業務例2}}といった業務に、多くの工数を割かれているのではないかと拝察いたします。もしこれらの業務を自動化できれば、皆様がコア業務により集中できる環境を作ることができ、御社の事業がより広がるのではないかと考え、ご連絡いたしました。

弊社が提供する「Haru Automation」は、ChatGPTなどの生成AIとPowerAutomateなどの業務効率化ツールを組み合わせ、人の手で行っていた業務を自動化するサービスです。初回は、98000円からご利用いただくことができます。

{{カスタマイズ箇所2: 具体的な自動化提案2つ}}
貴社の事業内容に即して、例えば以下のような自動化が可能です。
* 【1】{{自動化業務例1}} {{自動化業務例1の簡単な説明}}
* 【2】{{自動化業務例2}} {{自動化業務例2の簡単な説明}}

弊社は、従業員数名の企業様から上場企業様まで、事業規模を問わず幅広い業務効率化の支援実績がございます。

もし少しでもご興味をお持ちいただけましたら、まずは30分ほどで、貴社が日々の業務で「少し面倒だ」「時間がかかっている」と感じていらっしゃることをお伺いする、無料の「お悩み相談」の機会を頂戴できませんでしょうか。

もし上記が難しい場合でも、3分で業務改善の可能性を診断できる無料アセスメントツールもご用意しておりますので、ぜひお試しください。
▼無料アセスメントツール
https://haru-automation.com/assessment-lp

サービスの詳しい内容につきましては、下記サイトにまとめておりますので、ぜひ一度ご覧くださいませ
▼Haru Automation サービスサイト
https://haru-automation.com/

お忙しいところ大変恐縮ですが、ご検討いただけますと幸いです。
何卒よろしくお願い申し上げます。

株式会社Haru
代表 尾形拓海"""
        },
        'assessment': {
            'name': '無料診断案内メール',
            'description': '無料WEB診断ツールの案内に特化したシンプルなメール',
            'template': """件名: 貴社の業務改善余地に関する簡易無料WEB診断のご案内

{company_name} ご担当者様

突然のご連絡失礼いたします。株式会社Haru代表の尾形と申します。

{customization_1}

一方、そのような貴社だからこそ、{time_consuming_task_intro}といった業務に、多くの工数を割かれているのではないかと拝察いたします。

弊社にできるお手伝いとして、「貴社の日常業務に、どれくらいの改善余地があるのか?」を、無料で手軽に把握して頂ける、簡易WEB診断ツールをご用意いたしました。AIやDXに関する12の質問にお答えいただくだけで、おおよそ3分程で貴社における業務改善余地と、具体的なアクション内容を完全無料でレポーティングいたします。

▼3分で業務改善の可能性を診断できる無料アセスメントツール
https://haru-automation.com/assessment-lp

よろしければ、まずは上記ツールをご活用いただき、貴社の業務効率化のヒントとしてお役立ていただけますと幸いです。

お忙しいところ大変恐縮ですが、ぜひお試しくださいませ。
何卒よろしくお願い申し上げます。

株式会社Haru
代表 尾形拓海""",
            'prompt_template': """以下の企業情報を基に、株式会社Haruの無料WEB診断ツールを案内するパーソナライズされたメールを生成してください。

企業名: {company_name}
企業概要: {company_description}

要件:
1. 企業概要の内容を分析し、その企業の特徴や強み、事業内容を理解する
2. 指定されたメールテンプレート構造に従ってメールを生成する
3. 件名は固定: 「貴社の業務改善余地に関する簡易無料WEB診断のご案内」
4. カスタマイズ箇所1では、「貴社のWebサイトを拝見し、」から始まり、「{{事業の特徴や強み、印象に残るところ}}点に、{{企業として大切にしていると推察されるところ}}を感じました」という文面にする。{{事業の特徴や強み、印象に残るところ}}は、事業内容をしっかり理解していることが伝わるように表現する。文字量が増える場合には2文に分けて良い。評価するような口調や上から目線での表現は絶対に使わず、その企業をリスペクトしていることが微かに感じられる文章にする（露骨にはしすぎない）
5. time_consuming_task_introでは、その企業が工数をかけているであろう業務例を2つ、引用符で囲んで記載する（例：「入会手続き書類の作成」や「顧客への運動メニュー提案」）
6. 全体でシンプルかつ適切な長さに収める
7. 丁寧で親しみやすい文体を保つ
8. テンプレートの固定部分（無料診断ツールの説明、URL等）は変更しない
9. マークダウン記法は使わない

テンプレート構造:
{template_structure}

メールのみを出力してください。余計な説明は不要です。""",
            'template_structure': """件名: 貴社の業務改善余地に関する簡易無料WEB診断のご案内

{企業名} ご担当者様

突然のご連絡失礼いたします。株式会社Haru代表の尾形と申します。

{{カスタマイズ箇所1: 「貴社のWebサイトを拝見し、」から始まる企業理解メッセージ（100文字程度）}}

一方、そのような貴社だからこそ、{{工数がかかっているであろう業務例1}}や{{工数がかかっているであろう業務例2}}といった業務に、多くの工数を割かれているのではないかと拝察いたします。

弊社にできるお手伝いとして、「貴社の日常業務に、どれくらいの改善余地があるのか?」を、無料で手軽に把握して頂ける、簡易WEB診断ツールをご用意いたしました。AIやDXに関する12の質問にお答えいただくだけで、おおよそ3分程で貴社における業務改善余地と、具体的なアクション内容を完全無料でレポーティングいたします。

▼3分で業務改善の可能性を診断できる無料アセスメントツール
https://haru-automation.com/assessment-lp

よろしければ、まずは上記ツールをご活用いただき、貴社の業務効率化のヒントとしてお役立ていただけますと幸いです。

お忙しいところ大変恐縮ですが、ぜひお試しくださいませ。
何卒よろしくお願い申し上げます。

株式会社Haru
代表 尾形拓海"""
        }
    }

    def __init__(self, template_id: str = 'automation'):
        """
        テンプレートマネージャーを初期化

        Args:
            template_id (str): 使用するテンプレートID ('automation' or 'assessment')

        Raises:
            ValueError: 無効なテンプレートIDが指定された場合
        """
        if template_id not in self.TEMPLATES:
            available = ', '.join(self.TEMPLATES.keys())
            raise ValueError(
                f"無効なテンプレートID: {template_id}。"
                f"利用可能なテンプレート: {available}"
            )

        self.template_id = template_id
        self.template_data = self.TEMPLATES[template_id]

        logger.info(
            f"メールテンプレートマネージャーを初期化しました "
            f"(テンプレート: {template_id} - {self.template_data['name']})"
        )

    def get_prompt_template(self, company_name: str, company_description: str) -> str:
        """
        Gemini/OpenAI API用のプロンプトテンプレートを取得

        Args:
            company_name (str): 企業名
            company_description (str): 企業概要

        Returns:
            str: 構築されたプロンプト
        """
        # 選択されたテンプレートのプロンプトテンプレートを取得
        prompt_template = self.template_data['prompt_template']
        template_structure = self.template_data['template_structure']

        # プロンプトを構築
        prompt = prompt_template.format(
            company_name=company_name,
            company_description=company_description,
            template_structure=template_structure
        )

        logger.debug(f"プロンプトを生成しました (テンプレート: {self.template_id})")

        return prompt

    def validate_generated_email(self, generated_email: str) -> bool:
        """
        生成されたメールの品質を検証

        Args:
            generated_email (str): 生成されたメール

        Returns:
            bool: 検証結果
        """
        if not generated_email or generated_email.strip() == "":
            logger.warning("生成されたメールが空です")
            return False

        # テンプレート別の必須要素
        if self.template_id == 'automation':
            required_elements = [
                "ご担当者様",
                "株式会社Haru代表の尾形",
                "Haru Automation",
                "98000円",
                "https://haru-automation.com/assessment-lp",
                "https://haru-automation.com/",
                "代表 尾形拓海"
            ]
        elif self.template_id == 'assessment':
            required_elements = [
                "ご担当者様",
                "株式会社Haru代表の尾形",
                "貴社の業務改善余地に関する簡易無料WEB診断のご案内",
                "https://haru-automation.com/assessment-lp",
                "代表 尾形拓海"
            ]
        else:
            # 未知のテンプレート（念のため）
            required_elements = []

        missing_elements = []
        for element in required_elements:
            if element not in generated_email:
                missing_elements.append(element)

        if missing_elements:
            logger.warning(
                f"生成メールに必須要素が不足 (テンプレート: {self.template_id}): "
                f"{missing_elements}"
            )
            return False

        # 長さのチェック（極端に短い・長いメールを除外）
        if len(generated_email) < 300:
            logger.warning(
                f"生成メールが短すぎます (テンプレート: {self.template_id}): "
                f"{len(generated_email)} 文字"
            )
            return False

        if len(generated_email) > 3000:
            logger.warning(
                f"生成メールが長すぎます (テンプレート: {self.template_id}): "
                f"{len(generated_email)} 文字"
            )
            return False

        logger.info(
            f"生成メールの品質検証に合格しました (テンプレート: {self.template_id})"
        )
        return True

    def get_template_structure(self) -> str:
        """
        基本テンプレート構造を取得

        Returns:
            str: テンプレート構造
        """
        return self.template_data['template']

    def get_template_info(self) -> Dict[str, str]:
        """
        現在のテンプレート情報を取得

        Returns:
            Dict[str, str]: テンプレート情報
        """
        return {
            'id': self.template_id,
            'name': self.template_data['name'],
            'description': self.template_data['description']
        }

    @classmethod
    def get_available_templates(cls) -> List[Dict[str, str]]:
        """
        利用可能なテンプレート一覧を取得

        Returns:
            List[Dict[str, str]]: テンプレート情報のリスト
        """
        templates = []
        for template_id, template_data in cls.TEMPLATES.items():
            templates.append({
                'id': template_id,
                'name': template_data['name'],
                'description': template_data['description']
            })
        return templates

    @classmethod
    def is_valid_template_id(cls, template_id: str) -> bool:
        """
        テンプレートIDの妥当性を検証

        Args:
            template_id (str): 検証するテンプレートID

        Returns:
            bool: 妥当な場合True
        """
        return template_id in cls.TEMPLATES
