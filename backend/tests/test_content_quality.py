from ayx_growth_intel.content_extractor import extract_html_content
from ayx_growth_intel.content_quality import normalize_article_summary, parse_metric_count


def test_metric_only_summary_is_removed_and_parsed_as_metric():
    summary = normalize_article_summary("早啊！新闻来了【2026.07.15】", "10.0万")

    assert summary == ""
    assert parse_metric_count("10.0万") == 100000


def test_metadata_summary_is_removed():
    summary = normalize_article_summary("27.解锁安徽五大文化之美", "互动数据 热度：21037 创建时间：2026-07-15")

    assert summary == ""


def test_real_summary_is_preserved():
    summary = normalize_article_summary("标题", "这是一个关于消费市场变化的有效摘要。")

    assert summary == "这是一个关于消费市场变化的有效摘要。"


def test_article_html_is_reduced_to_readable_content():
    html = "<html><body><nav>MENU</nav><article><h1>Title</h1><p>This is real article content with enough text to verify extraction and keep scripts out of the result.</p></article><script>bad()</script></body></html>"

    content = extract_html_content(html)

    assert "real article content" in content
    assert "real article content" in content
