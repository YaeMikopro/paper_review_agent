import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # DeepSeek配置
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_API_URL = "https://api.deepseek.com/v1"

    # arXiv配置
    ARXIV_MAX_RESULTS = 50
    ARXIV_SORT_BY = "submittedDate"  # submittedDate, lastUpdatedDate, relevance

    # 综述配置
    MAX_PAPERS_FOR_REVIEW = 20
    MIN_CITATION_COUNT = 5  # 最低引用数筛选（可选）


settings = Settings()