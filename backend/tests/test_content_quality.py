from ayx_growth_intel.collectors.rss_collector import RssCollector
from ayx_growth_intel.content_extractor import extract_html_content
from ayx_growth_intel.content_quality import normalize_article_summary, parse_metric_count
from ayx_growth_intel.config import SourceConfig


def test_metric_only_summary_is_removed_and_parsed_as_metric():
    summary = normalize_article_summary("早啊！新闻来了【2026.07.15】", "10.0万")

    assert summary == ""
    assert parse_metric_count("10.0万") == 100000


def test_metadata_summary_is_removed():
    summary = normalize_article_summary("27.解锁安徽五大文化之美", "互动数据 热度：21037 创建时间：2026-07-15")

    assert summary == ""


def test_icon_metadata_summary_is_removed():
    summary = normalize_article_summary("标题", "{'icon': {'url': 'https://simg.s.weibo.com/moter/flags/1_0.png', 'scale': 1.5}}")

    assert summary == ""


def test_captcha_summary_is_removed():
    summary = normalize_article_summary("标题", "请将下方的拼图块拖动到图片中的正确位置，验证超时 60 秒")

    assert summary == ""


def test_site_navigation_is_removed_from_summary_and_content():
    chrome = "关于我们 网站声明 联系方式 用户反馈 网站地图 帮助 首页 电报 话题 盯盘 VIP FM 投研 下载"
    summary = normalize_article_summary("上海印发重磅规划", f"{chrome} 上海印发重磅规划，十万卡集群落地。")
    content = extract_html_content(f"<html><body><nav>{chrome}</nav><article><p>上海印发重磅规划，十万卡集群落地，相关项目正在推进，并将为本地企业提供更稳定的算力资源和服务支持。</p></article></body></html>")

    assert chrome not in summary
    assert summary.startswith("上海印发重磅规划")
    assert chrome not in content
    assert "十万卡集群落地" in content


def test_real_summary_is_preserved():
    summary = normalize_article_summary("标题", "这是一个关于消费市场变化的有效摘要。")

    assert summary == "这是一个关于消费市场变化的有效摘要。"


def test_article_html_is_reduced_to_readable_content():
    html = "<html><body><nav>MENU</nav><article><h1>Title</h1><p>This is real article content with enough text to verify extraction and keep scripts out of the result.</p></article><script>bad()</script></body></html>"

    content = extract_html_content(html)

    assert "real article content" in content
    assert "real article content" in content


def test_rss_collector_rejects_captcha_returned_by_article_page(monkeypatch):
    source = SourceConfig(id="rss", name="RSS", type="rss", url="https://example.test/feed")
    feed = type("Feed", (), {"entries": [{"title": "标题", "link": "https://example.test/article", "summary": "请将下方的拼图块拖动到图片中"}]})()
    monkeypatch.setattr("ayx_growth_intel.collectors.rss_collector.feedparser.parse", lambda _: feed)
    monkeypatch.setattr("ayx_growth_intel.collectors.rss_collector.requests.get", lambda *args, **kwargs: type("Response", (), {"content": b"", "raise_for_status": lambda self: None})())
    monkeypatch.setattr("ayx_growth_intel.collectors.rss_collector.fetch_article_content", lambda *args, **kwargs: "请将下方的拼图块拖动到图片中")

    batch = RssCollector().collect(source)

    assert batch.articles == []
