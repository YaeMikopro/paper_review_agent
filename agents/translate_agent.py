import requests
import json
import asyncio
from typing import List, Dict
import logging
import re

logger = logging.getLogger(__name__)


class TranslateAgent:
    """翻译Agent - 负责将英文文献综述翻译成中文"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.deepseek.com/chat/completions"

    async def translate_review(self,
                               english_review: str,
                               topic: str,
                               chunk_size: int = 3000,
                               max_retries: int = 3) -> str:
        """
        将英文文献综述翻译成中文
        支持长文本分块翻译
        """
        logger.info("🌐 开始翻译文献综述为中文...")

        # 如果文本较长，分块翻译
        if len(english_review) > chunk_size:
            logger.info(f"文本较长({len(english_review)}字符)，将分块翻译...")
            return await self._translate_long_text(english_review, topic, chunk_size, max_retries)
        else:
            return await self._translate_chunk(english_review, topic, max_retries)

    async def _translate_long_text(self,
                                   text: str,
                                   topic: str,
                                   chunk_size: int,
                                   max_retries: int) -> str:
        """分块翻译长文本"""
        # 按段落分块，保持完整性
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = []
        current_length = 0

        for para in paragraphs:
            para_length = len(para)
            if current_length + para_length > chunk_size and current_chunk:
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_length = para_length
            else:
                current_chunk.append(para)
                current_length += para_length

        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))

        logger.info(f"📦 文本分为 {len(chunks)} 块进行翻译")

        # 翻译每个块
        translated_chunks = []
        for i, chunk in enumerate(chunks, 1):
            logger.info(f"  翻译块 {i}/{len(chunks)}...")

            # 添加上下文提示
            context = f"这是文献综述的第{i}部分，共{len(chunks)}部分。请保持术语一致性。"
            translated = await self._translate_chunk(chunk, topic, max_retries, context)
            translated_chunks.append(translated)

            # 避免请求过快
            await asyncio.sleep(1)

        return '\n\n'.join(translated_chunks)

    async def _translate_chunk(self,
                               text: str,
                               topic: str,
                               max_retries: int = 3,
                               context: str = "") -> str:
        """翻译单个文本块"""

        prompt = f"""
        You are a professional academic translator. Please translate the following English literature review into Chinese.

        Topic: {topic}

        {context}

        Translation Requirements:
        1. Use formal academic Chinese
        2. Maintain the original structure (headings, paragraphs, lists)
        3. Keep academic terminology accurate and consistent
        4. Preserve all section titles and formatting
        5. Don't add or omit any content
        6. Translate references as "作者, 年份" format

        English text to translate:

        {text}

        Please provide ONLY the Chinese translation, no additional comments.
        """

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        data = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system",
                 "content": "You are a professional academic translator specializing in scientific literature translation from English to Chinese."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 4000
        }

        for attempt in range(max_retries):
            try:
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: requests.post(
                        self.api_url,
                        headers=headers,
                        json=data,
                        timeout=(10, 120)
                    )
                )

                if response.status_code == 200:
                    result = response.json()
                    translation = result['choices'][0]['message']['content']
                    return translation
                else:
                    logger.warning(f"翻译API错误 (尝试 {attempt + 1}/{max_retries}): {response.status_code}")

            except Exception as e:
                logger.warning(f"翻译失败 (尝试 {attempt + 1}/{max_retries}): {e}")

            if attempt < max_retries - 1:
                delay = 2 ** attempt
                await asyncio.sleep(delay)

        logger.error("翻译失败，返回原文")
        return f"[翻译失败]\n{text}"


class BilingualOutputFormatter:
    """双语输出格式化器"""

    @staticmethod
    def create_bilingual_markdown(english_review: str,
                                  chinese_review: str,
                                  topic: str,
                                  papers_count: int,
                                  timestamp: str) -> str:
        """创建双语对照的Markdown文件"""

        bilingual = f"""# 文献综述（双语对照）
## Literature Review (Bilingual)

**研究主题 / Topic**: {topic}

**综述论文数 / Papers Reviewed**: {papers_count}

**生成时间 / Generated**: {timestamp}

---

## 中文版本 / Chinese Version

{chinese_review}

---

## 英文版本 / English Version

{english_review}

---

## 说明 / Notes

- 中文翻译由 DeepSeek API 自动生成，仅供参考
- 学术术语翻译可能因上下文而异
- 建议在引用时参考英文原文

*The Chinese translation is automatically generated by DeepSeek API for reference only. Academic terminology may vary by context. Please refer to the English original when citing.*
"""
        return bilingual

    @staticmethod
    def create_side_by_side(english_paragraphs: List[str],
                            chinese_paragraphs: List[str]) -> str:
        """创建中英文逐段对照格式"""

        side_by_side = "# 中英文逐段对照\n\n"

        for i, (eng_para, chi_para) in enumerate(zip(english_paragraphs, chinese_paragraphs), 1):
            side_by_side += f"## 段落 {i}\n\n"
            side_by_side += "### English\n\n"
            side_by_side += f"{eng_para}\n\n"
            side_by_side += "### 中文\n\n"
            side_by_side += f"{chi_para}\n\n"
            side_by_side += "---\n\n"

        return side_by_side