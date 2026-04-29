import asyncio
import pytest
from backend.agent import FinancialSentimentAgent
from backend.tools import FinancialTools

@pytest.mark.asyncio
async def test_agent_process_request():
    """测试智能体处理请求"""
    agent = FinancialSentimentAgent()
    user_input = "帮我分析 2026 年 Q1 新能源行业金融舆情趋势"
    result = await agent.process_request(user_input)
    assert "report" in result
    assert "logs" in result
    assert len(result["logs"]) > 0

@pytest.mark.asyncio
async def test_crawl_financial_news():
    """测试网页抓取工具"""
    tools = FinancialTools()
    urls = [
        "https://www.eastmoney.com/news/1353,20260423263456789.html"
    ]
    result = await tools.crawl_financial_news(urls)
    assert len(result) == 1
    assert list(result.keys())[0] in urls

@pytest.mark.asyncio
async def test_analyze_financial_sentiment():
    """测试情感分析工具"""
    tools = FinancialTools()
    texts = ["新能源行业发展前景广阔，政策支持力度大"]
    result = tools.analyze_financial_sentiment(texts)
    assert len(result) == 1
    assert "keywords" in result["text_0"]
    assert "sentiment" in result["text_0"]
    assert "events" in result["text_0"]

if __name__ == "__main__":
    asyncio.run(test_agent_process_request())
    asyncio.run(test_crawl_financial_news())
    asyncio.run(test_analyze_financial_sentiment())
    print("All tests passed!")
