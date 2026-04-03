from typing import List, Dict
import logging
from utils.arxiv_client import ArxivClient

logger = logging.getLogger(__name__)


class SearchAgent:
    """搜索Agent - 负责论文检索"""

    def __init__(self, max_papers: int = 30):
        self.arxiv_client = ArxivClient(max_results=max_papers)

    async def search(self, topic: str,
                     max_results: int = 20,
                     year_range: tuple = None) -> List[Dict]:
        """
        搜索论文

        Args:
            topic: 研究主题
            max_results: 最大论文数
            year_range: 年份范围 (start_year, end_year)
        """
        # 构建查询语句
        query = self._build_query(topic, year_range)

        # 搜索论文
        papers = self.arxiv_client.search_papers(
            query=query,
            max_results=max_results * 2  # 多搜一些用于筛选
        )

        # 提取关键词用于相关性过滤
        keywords = self._extract_keywords(topic)

        # 相关性过滤
        relevant_papers = self.arxiv_client.filter_by_relevance(papers, keywords)

        # 限制数量
        return relevant_papers[:max_results]

    def _build_query(self, topic: str, year_range: tuple = None) -> str:
        """构建arXiv查询语句"""
        # 基础查询
        query = f'all:"{topic}" OR ti:"{topic}" OR abs:"{topic}"'

        # 年份过滤
        if year_range:
            start_year, end_year = year_range
            query += f' AND submittedDate:[{start_year}0101 TO {end_year}1231]'

        return query

    def _extract_keywords(self, topic: str) -> List[str]:
        """从主题中提取关键词"""
        # 简单分词，实际可用NLP工具
        return [topic.lower()]