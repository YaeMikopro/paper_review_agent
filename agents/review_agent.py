import requests
import json
import asyncio
from typing import List, Dict
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ReviewAgent:
    """综述Agent - 负责生成文献综述"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.deepseek.com/chat/completions"

    async def generate_review(self,
                              topic: str,
                              papers: List[Dict],
                              review_type: str = "comprehensive") -> str:
        """
        生成文献综述
        """
        # 构建论文信息摘要
        papers_summary = self._build_papers_summary(papers)

        prompt = f"""
        You are an expert academic researcher. Please write a comprehensive literature review on the following topic:

        ## Research Topic
        {topic}

        ## Papers to Review ({len(papers)} papers)
        {papers_summary}

        ## Review Requirements
        Please write a structured literature review with the following sections:

        1. **Introduction** 
           - Background and significance of the research topic
           - Scope and objectives of this review
           - Search methodology (brief)

        2. **Main Research Themes**
           - Identify and organize key themes emerging from the literature
           - For each theme, discuss relevant papers and their contributions

        3. **Methodological Approaches**
           - Overview of methods used across studies
           - Strengths and limitations of different approaches

        4. **Key Findings and Contributions**
           - Synthesis of main findings across papers
           - Highlight significant discoveries or advances

        5. **Research Gaps and Future Directions**
           - Identify limitations in current research
           - Suggest promising future research directions

        6. **Conclusion**
           - Summary of key insights
           - Implications for the field

        7. **References**
           - List all cited papers with proper academic format

        ## Writing Guidelines
        - Write in academic English, suitable for a journal review article
        - Be objective and critical where appropriate
        - Integrate findings across papers (don't just list summaries)
        - Highlight agreements, disagreements, and gaps in the literature
        - Length: approximately 2000-3000 words

        Please write the complete literature review now.
        """

        logger.info(f"📝 正在生成文献综述...")

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        data = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system",
                 "content": "You are an expert academic researcher who writes excellent literature reviews."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.5,
            "max_tokens": 8000
        }

        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: requests.post(self.api_url, headers=headers, json=data)
            )

            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                logger.info(f"✅ 综述生成成功")
                return content
            else:
                logger.error(f"API 调用失败: {response.status_code}")
                return f"生成失败: {response.text}"

        except Exception as e:
            logger.error(f"综述生成失败: {e}")
            raise

    def _build_papers_summary(self, papers: List[Dict]) -> str:
        """构建论文信息摘要"""
        summary = []

        for i, paper in enumerate(papers, 1):
            extracted = paper.get("extracted", {})

            paper_summary = f"""
### Paper {i}: {paper['title']}
- **Authors**: {', '.join(paper['authors'][:3])}{' et al.' if len(paper['authors']) > 3 else ''}
- **Year**: {paper['published'][:4] if paper['published'] else 'N/A'}
- **arXiv ID**: {paper['arxiv_id']}
- **Categories**: {', '.join(paper['categories'][:3])}

**Research Question**: {extracted.get('research_question', 'Not extracted')}

**Methodology**: {extracted.get('methodology', 'Not extracted')}

**Key Findings**:
{chr(10).join(f'  - {f}' for f in extracted.get('key_findings', ['Not extracted']))}

**Main Contributions**: {extracted.get('contributions', 'Not extracted')}

**Keywords**: {', '.join(extracted.get('keywords', []))}
"""
            summary.append(paper_summary)

        return '\n'.join(summary)