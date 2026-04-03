import arxiv
from typing import List, Dict, Optional
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ArxivClient:
    """arXiv API客户端封装"""

    def __init__(self, max_results: int = 50):
        self.client = arxiv.Client(
            page_size=50,
            delay_seconds=3.0,  # arXiv要求3秒延迟
            num_retries=3
        )
        self.max_results = max_results

    def search_papers(self, query: str,
                      max_results: Optional[int] = None,
                      sort_by: str = "submittedDate") -> List[Dict]:
        """
        搜索arXiv论文

        Args:
            query: 搜索查询
            max_results: 最大结果数
            sort_by: 排序方式 (submittedDate, lastUpdatedDate, relevance)
        """
        if max_results is None:
            max_results = self.max_results

        # 排序映射
        sort_map = {
            "submittedDate": arxiv.SortCriterion.SubmittedDate,
            "lastUpdatedDate": arxiv.SortCriterion.LastUpdatedDate,
            "relevance": arxiv.SortCriterion.Relevance
        }

        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=sort_map.get(sort_by, arxiv.SortCriterion.SubmittedDate),
            sort_order=arxiv.SortOrder.Descending
        )

        logger.info(f"🔍 搜索arXiv: {query}")

        papers = []
        for result in self.client.results(search):
            paper = {
                "id": result.entry_id,
                "arxiv_id": result.get_short_id(),
                "title": result.title,
                "authors": [str(author) for author in result.authors],
                "abstract": result.summary,
                "published": result.published.isoformat() if result.published else None,
                "updated": result.updated.isoformat() if result.updated else None,
                "pdf_url": result.pdf_url,
                "categories": result.categories,
                "primary_category": result.primary_category,
                "doi": result.doi,
                "comment": result.comment,
                "journal_ref": result.journal_ref
            }
            papers.append(paper)

        logger.info(f"✅ 找到 {len(papers)} 篇论文")
        return papers

    def search_by_id(self, id_list: List[str]) -> List[Dict]:
        """根据ID搜索论文"""
        search = arxiv.Search(id_list=id_list)
        papers = []
        for result in self.client.results(search):
            papers.append({
                "id": result.entry_id,
                "arxiv_id": result.get_short_id(),
                "title": result.title,
                "authors": [str(author) for author in result.authors],
                "abstract": result.summary,
                "published": result.published.isoformat() if result.published else None,
                "pdf_url": result.pdf_url,
                "categories": result.categories
            })
        return papers

    def filter_by_relevance(self, papers: List[Dict],
                            keywords: List[str]) -> List[Dict]:
        """根据关键词过滤相关论文"""
        filtered = []
        keywords_lower = [k.lower() for k in keywords]

        for paper in papers:
            title_lower = paper["title"].lower()
            abstract_lower = paper["abstract"].lower()

            # 计算相关性分数
            score = 0
            for kw in keywords_lower:
                if kw in title_lower:
                    score += 3
                if kw in abstract_lower:
                    score += 1

            if score > 0:
                paper["relevance_score"] = score
                filtered.append(paper)

        # 按相关性排序
        filtered.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
        return filtered