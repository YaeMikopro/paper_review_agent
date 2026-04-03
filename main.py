#!/usr/bin/env python3
"""
学术文献综述Agent
基于DeepSeek API + arXiv搜索，自动生成文献综述
"""

import asyncio
import sys
import os
from datetime import datetime
from typing import Optional

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import settings
from agents.search_agent import SearchAgent
from agents.extract_agent import ExtractAgent
from agents.review_agent import ReviewAgent
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LiteratureReviewAgent:
    """文献综述Agent主控制器"""

    def __init__(self):
        self.search_agent = SearchAgent(max_papers=30)
        self.extract_agent = ExtractAgent(settings.DEEPSEEK_API_KEY)
        self.review_agent = ReviewAgent(settings.DEEPSEEK_API_KEY)

    async def run(self,
                  topic: str,
                  max_papers: int = 15,
                  year_range: Optional[tuple] = None,
                  output_format: str = "markdown") -> dict:
        """
        运行完整的文献综述流程

        Args:
            topic: 研究主题
            max_papers: 最多使用的论文数
            year_range: 年份范围 (start_year, end_year)
            output_format: 输出格式 (markdown, json)
        """
        logger.info("=" * 60)
        logger.info(f"📚 开始文献综述生成")
        logger.info(f"📖 研究主题: {topic}")
        logger.info("=" * 60)

        # Step 1: 搜索论文
        logger.info("\n🔍 Step 1: 搜索相关论文...")
        papers = await self.search_agent.search(
            topic=topic,
            max_results=max_papers,
            year_range=year_range
        )

        if not papers:
            logger.error("❌ 未找到相关论文")
            return None

        logger.info(f"✅ 找到 {len(papers)} 篇相关论文")

        # Step 2: 提取关键信息
        logger.info("\n📊 Step 2: 提取论文关键信息...")
        papers_with_extractions = await self.extract_agent.extract_all(papers)

        # Step 3: 生成综述
        logger.info("\n✍️ Step 3: 生成文献综述...")
        review = await self.review_agent.generate_review(
            topic=topic,
            papers=papers_with_extractions
        )

        # Step 4: 保存结果
        logger.info("\n💾 Step 4: 保存结果...")
        result = self._save_results(topic, review, papers_with_extractions, output_format)

        return result

    def _save_results(self, topic: str, review: str, papers: list, output_format: str) -> dict:
        """保存生成的结果"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = topic.replace(" ", "_").replace("/", "_")[:30]

        # 创建输出目录
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)

        # 保存综述
        review_filename = f"{output_dir}/review_{safe_topic}_{timestamp}.md"
        with open(review_filename, "w", encoding="utf-8") as f:
            f.write(f"# Literature Review: {topic}\n\n")
            f.write(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Papers Reviewed**: {len(papers)}\n\n")
            f.write("---\n\n")
            f.write(review)

        # 保存论文列表
        papers_filename = f"{output_dir}/papers_{safe_topic}_{timestamp}.json"
        import json
        with open(papers_filename, "w", encoding="utf-8") as f:
            # 简化输出，避免过大的文件
            simple_papers = []
            for p in papers:
                simple_papers.append({
                    "title": p["title"],
                    "authors": p["authors"][:3],
                    "arxiv_id": p["arxiv_id"],
                    "published": p["published"],
                    "abstract": p["abstract"][:500],
                    "extracted": p.get("extracted", {})
                })
            json.dump(simple_papers, f, ensure_ascii=False, indent=2)

        logger.info(f"✅ 综述已保存: {review_filename}")
        logger.info(f"✅ 论文列表已保存: {papers_filename}")

        return {
            "review_file": review_filename,
            "papers_file": papers_filename,
            "papers_count": len(papers),
            "topic": topic
        }


async def main():
    """主函数"""
    print("=" * 70)
    print("📚 学术文献综述Agent")
    print("   基于DeepSeek API + arXiv搜索")
    print("=" * 70)

    # 检查API Key
    if not settings.DEEPSEEK_API_KEY:
        print("\n❌ 请设置DEEPSEEK_API_KEY环境变量")
        print("   export DEEPSEEK_API_KEY=your_api_key")
        return

    # 获取用户输入
    print("\n请输入研究方向 (例如: 'Large Language Model Reasoning'):")
    topic = input("> ").strip()

    if not topic:
        print("❌ 研究方向不能为空")
        return

    # 可选参数
    print("\n最多使用多少篇论文? (默认15, 推荐10-20):")
    max_papers_input = input("> ").strip()
    max_papers = int(max_papers_input) if max_papers_input else 15

    print("\n是否限制年份范围? (y/n, 默认n):")
    year_restrict = input("> ").strip().lower()
    year_range = None
    if year_restrict == 'y':
        start_year = input("起始年份 (如2020): ").strip()
        end_year = input("结束年份 (如2025): ").strip()
        if start_year and end_year:
            year_range = (int(start_year), int(end_year))

    # 确认
    print("\n" + "=" * 70)
    print(f"📖 研究方向: {topic}")
    print(f"📊 最大论文数: {max_papers}")
    print(f"📅 年份范围: {year_range if year_range else '不限'}")
    print("=" * 70)

    confirm = input("\n确认开始生成综述? (y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消")
        return

    # 运行Agent
    agent = LiteratureReviewAgent()

    try:
        result = await agent.run(
            topic=topic,
            max_papers=max_papers,
            year_range=year_range
        )

        if result:
            print("\n" + "=" * 70)
            print("✅ 文献综述生成完成！")
            print("=" * 70)
            print(f"📄 综述文件: {result['review_file']}")
            print(f"📋 论文列表: {result['papers_file']}")
            print(f"📊 共综述 {result['papers_count']} 篇论文")
            print("=" * 70)

            # 显示预览
            print("\n📖 综述预览 (前500字符):")
            with open(result['review_file'], 'r', encoding='utf-8') as f:
                content = f.read()
                print(content[:500] + "...\n")

    except Exception as e:
        logger.error(f"❌ 生成失败: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())