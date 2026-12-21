from __future__ import annotations

import time
from threading import Lock

from ayx_growth_intel.analysis.scorer import score_article
from ayx_growth_intel.analysis.frequency_rules import FrequencyRules
from ayx_growth_intel.collectors import HotlistCollector, RssCollector, SocialIntelImporter, WebIntelCollector
from ayx_growth_intel.config import AppConfig, SourceConfig, resolve_path
from ayx_growth_intel.models import CollectionBatch
from ayx_growth_intel.models import Article, Metric
from ayx_growth_intel.storage import Repository
from ayx_growth_intel.runtime_logging import configure_runtime_logging, error_details


class CollectionPipeline:
    def __init__(self, config: AppConfig, repository: Repository, frequency_rules: FrequencyRules | None = None):
        self.config = config
        self.repository = repository
        self.frequency_rules = frequency_rules or FrequencyRules()
        self.run_lock = Lock()
        self.logger = configure_runtime_logging()
        self.collectors = {
            "hotlist": HotlistCollector(),
            "rss": RssCollector(),
            "web_intel": WebIntelCollector(config.web_intel_endpoint),
            "social_intel": SocialIntelImporter(resolve_path(config.social_import_dir)),
        }

    def run_all(self, keywords: list[str] | None = None, core_terms: list[str] | None = None, job_query: str = "collect/run-all") -> dict:
        with self.run_lock:
            job_id = self.repository.create_job({"query": job_query, "status": "running"})
            self.repository.record_runtime_log("INFO", "collection", "job_started", "采集任务已开始", job_id, details={"query": job_query})
            total = 0
            failures: list[dict] = []
            for source in self.config.sources:
                started_at = time.perf_counter()
                self.repository.record_runtime_log("INFO", "collection", "source_started", "数据源采集开始", job_id, source.id, {"type": source.type, "url": source.url})
                try:
                    saved = self.run_source(source, keywords=keywords, core_terms=core_terms)
                    total += saved
                    details = {"saved": saved, "duration_ms": round((time.perf_counter() - started_at) * 1000)}
                    self.repository.record_runtime_log("INFO", "collection", "source_completed", "数据源采集完成", job_id, source.id, details)
                    self.logger.info("source_completed job_id=%s source_id=%s details=%s", job_id, source.id, details)
                except Exception as exc:
                    details = error_details(exc, started_at)
                    failures.append({"source_id": source.id, "error": str(exc), **details})
                    self.repository.record_runtime_log("ERROR", "collection", "source_failed", str(exc), job_id, source.id, details)
                    self.logger.exception("source_failed job_id=%s source_id=%s details=%s", job_id, source.id, details)
            self.repository.finish_job(job_id, "partial" if failures else "completed", total)
            events = self.repository.refresh_intelligence_events()
            self.repository.record_runtime_log(
                "WARNING" if failures else "INFO",
                "collection",
                "job_completed",
                "采集任务部分完成" if failures else "采集任务完成",
                job_id,
                details={"saved": total, "failures": len(failures), "events": len(events)},
            )
            return {"job_id": job_id, "saved": total, "events": len(events), "failures": failures, "supabase": self.repository.sync_supabase_snapshot()}

    def run_source(
        self,
        source: SourceConfig,
        keywords: list[str] | None = None,
        core_terms: list[str] | None = None,
    ) -> int:
        collector = self.collectors.get(source.type)
        if collector is None:
            raise ValueError(f"Unsupported source type: {source.type}")
        self.repository.upsert_source(source.id, source.name, source.type, source.platform, source.url, source.tags)
        batch: CollectionBatch = collector.collect(source)
        saved = self.repository.save_batch(batch)
        metrics_by_url = {metric.article_url: metric for metric in batch.metrics}
        for article in batch.articles:
            score = score_article(article, metrics_by_url.get(article.url), keywords, core_terms, self.frequency_rules)
            self.repository.update_article_analysis(
                article.url,
                score.sentiment,
                score.risk_level,
                score.heat_score,
                score.matched_keywords,
                score.matched_core_terms,
                score.matched_frequency_groups,
                score.matched_frequency_tags,
            )
        return saved

    def reanalyze_existing(self, limit: int = 5000) -> int:
        rows = self.repository.latest_articles(limit=limit, days=0)
        for row in rows:
            article = Article(
                source_id=str(row.get("source_id") or ""),
                platform=str(row.get("platform") or ""),
                title=str(row.get("title") or ""),
                url=str(row.get("url") or ""),
                summary=str(row.get("summary") or ""),
                content=str(row.get("content") or ""),
            )
            metric = Metric(
                article_url=article.url,
                platform=article.platform,
                read_count=int(row.get("read_count") or 0),
                like_count=int(row.get("like_count") or 0),
                comment_count=int(row.get("comment_count") or 0),
                share_count=int(row.get("share_count") or 0),
            )
            score = score_article(article, metric, frequency_rules=self.frequency_rules)
            self.repository.update_article_analysis(
                article.url,
                score.sentiment,
                score.risk_level,
                score.heat_score,
                score.matched_keywords,
                score.matched_core_terms,
                score.matched_frequency_groups,
                score.matched_frequency_tags,
            )
        return len(rows)
