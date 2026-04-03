import requests
import json
import asyncio
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class ExtractAgent:
    """提取Agent - 负责从论文中提取关键信息"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.deepseek.com/chat/completions"

    async def extract_paper_info(self, paper: Dict) -> Dict:
        """提取单篇论文的关键信息"""
        prompt = f"""
        Please extract the following key information from this academic paper abstract:

        Title: {paper['title']}
        Authors: {', '.join(paper['authors'][:3])}
        Abstract: {paper['abstract']}

        Extract and output in JSON format:
        1. research_question: The main research question or problem
        2. methodology: The methods/approaches used
        3. key_findings: The main findings or results (2-3 points)
        4. limitations: Any mentioned limitations (if any)
        5. contributions: The main contributions to the field
        6. keywords: 3-5 key technical terms from the paper

        Output only valid JSON, no other text.
        """

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        data = {
            "model": "deepseek-chat",  # 使用 V3 模型
            "messages": [
                {"role": "system",
                 "content": "You are an academic research assistant. Extract information from paper abstracts accurately."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 2000
        }

        try:
            # 使用 requests 发送同步请求，但在线程池中运行
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: requests.post(self.api_url, headers=headers, json=data)
            )

            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                # 清理可能的 markdown 代码块标记
                content = content.strip()
                if content.startswith('```json'):
                    content = content[7:]
                if content.startswith('```'):
                    content = content[3:]
                if content.endswith('```'):
                    content = content[:-3]

                extracted = json.loads(content.strip())
                paper["extracted"] = extracted
            else:
                logger.warning(f"API 调用失败: {response.status_code}")
                paper["extracted"] = self._get_empty_extraction()

        except Exception as e:
            logger.warning(f"提取失败 {paper['title']}: {e}")
            paper["extracted"] = self._get_empty_extraction()

        return paper

    def _get_empty_extraction(self):
        """返回空的提取结果"""
        return {
            "research_question": "",
            "methodology": "",
            "key_findings": [],
            "limitations": "",
            "contributions": "",
            "keywords": []
        }

    async def extract_all(self, papers: List[Dict]) -> List[Dict]:
        """批量提取论文信息"""
        logger.info(f"📊 正在提取 {len(papers)} 篇论文的关键信息...")

        extracted_papers = []
        for i, paper in enumerate(papers):
            logger.info(f"  处理 {i + 1}/{len(papers)}: {paper['title'][:50]}...")
            extracted = await self.extract_paper_info(paper)
            extracted_papers.append(extracted)
            await asyncio.sleep(1)  # 避免速率限制

        return extracted_papers