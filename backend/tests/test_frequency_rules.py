from ayx_growth_intel.analysis.frequency_rules import parse_frequency_rules
from ayx_growth_intel.analysis.scorer import score_article
from ayx_growth_intel.models import Article


def test_frequency_rules_match_required_include_exclude_and_tags() -> None:
    rules = parse_frequency_rules(
        """
[GLOBAL_FILTER]
/博彩/

[WORD_GROUPS]
[宠物消费-品牌竞品]
+/宠物|猫粮/
/麦富迪|伯纳天纯/
!/招聘/
@tags:宠物消费,品牌增长
"""
    )
    article = Article(
        source_id="pet",
        platform="新闻",
        title="麦富迪猫粮推出宠物营养新品",
        url="https://example.com/pet",
    )

    score = score_article(article, frequency_rules=rules)

    assert score.matched_frequency_groups == ["宠物消费-品牌竞品"]
    assert score.matched_frequency_tags == ["宠物消费", "品牌增长"]
    assert not score_article(
        Article(source_id="pet", platform="新闻", title="麦富迪宠物招聘", url="https://example.com/job"),
        frequency_rules=rules,
    ).matched_frequency_groups
    assert not score_article(
        Article(source_id="pet", platform="新闻", title="博彩平台提及麦富迪宠物", url="https://example.com/filter"),
        frequency_rules=rules,
    ).matched_frequency_groups
