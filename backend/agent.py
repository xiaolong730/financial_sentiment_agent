import asyncio
import json
import time
from typing import Dict, Any, List
from langchain import LLMChain, PromptTemplate
from langchain.agents import AgentType, initialize_agent, load_tools
from langchain.chat_models import ChatOpenAI
from tools import FinancialTools
from llm_api import LLMAPI

class FinancialSentimentAgent:
    """金融舆情分析智能体"""
    
    def __init__(self):
        self.tools = FinancialTools()
        self.llm_api = LLMAPI()
        self.system_prompt = self._build_system_prompt()
        self.logs = []
    
    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        return """
你是专业金融舆情分析智能体，擅长自主规划任务、调用工具提取关键信息、生成结构化报告。

你的能力包括：
1. 理解用户舆情分析需求（如特定行业、时间范围、关键词）
2. 规划分步执行逻辑
3. 自主选择工具调用
4. 处理工具返回结果（去重、提炼核心）
5. 汇总生成报告

异常处理规则：
- 工具调用失败时自动重试（最多3次）
- 重试失败则告知用户并提供替代方案

请严格按照以下步骤执行任务：
1. 解析用户需求
2. 规划执行步骤
3. 调用相应工具
4. 处理工具返回结果
5. 生成结构化报告
        """
    
    async def process_request(self, user_input: str) -> Dict[str, Any]:
        """处理用户请求"""
        start_time = time.time()
        self.logs = []
        
        # 1. 解析用户需求
        step_start = time.time()
        self._add_log("需求解析", f"用户输入: {user_input}")
        step_end = time.time()
        self._add_log("需求解析", f"耗时: {step_end - step_start:.2f}s")
        
        # 2. 规划执行步骤
        step_start = time.time()
        self._add_log("任务规划", "开始生成执行计划")
        plan = await self._generate_plan(user_input)
        step_end = time.time()
        self._add_log("任务规划", f"执行计划: {plan}")
        self._add_log("任务规划", f"耗时: {step_end - step_start:.2f}s")
        
        # 3. 执行计划（这里简化处理，实际项目中应根据计划动态执行）
        # 模拟获取URL列表（实际项目中应通过搜索获取）
        urls = [
            "https://www.eastmoney.com/news/1353,20260423263456789.html",
            "https://www.10jqka.com.cn/article/600000/1",
            "https://www.stcn.com/news/20260423/1353263456789.shtml"
        ]
        
        # 4. 调用网页抓取工具
        step_start = time.time()
        self._add_log("工具调用", f"网页抓取: URL={urls}")
        crawl_result = await self.tools.crawl_financial_news(urls)
        success_count = sum(1 for v in crawl_result.values() if v['success'])
        step_end = time.time()
        self._add_log("工具结果", f"抓取成功: {success_count} 条正文")
        self._add_log("工具结果", f"耗时: {step_end - step_start:.2f}s")
        
        # 5. 提取正文内容
        texts = [v['content'] for v in crawl_result.values() if v['success'] and v['content']]
        self._add_log("数据处理", f"提取到 {len(texts)} 条有效正文")
        
        # 6. 调用情感分析工具
        step_start = time.time()
        self._add_log("工具调用", f"情感分析: 分析 {len(texts)} 条正文")
        sentiment_result = self.tools.analyze_financial_sentiment(texts)
        step_end = time.time()
        
        # 提取关键信息
        keywords = []
        sentiment_dist = {"正面": 0, "负面": 0, "中性": 0}
        events = []
        for item in sentiment_result.values():
            keywords.extend(item['keywords'])
            sentiment_type = item['sentiment']['type']
            if sentiment_type in sentiment_dist:
                sentiment_dist[sentiment_type] += 1
            events.extend(item['events'])
        
        self._add_log("工具结果", f"情感分析完成: 提取关键词 {len(keywords)} 个, 关键事件 {len(events)} 个")
        self._add_log("工具结果", f"情感分布: 正面 {sentiment_dist['正面']}, 负面 {sentiment_dist['负面']}, 中性 {sentiment_dist['中性']}")
        self._add_log("工具结果", f"耗时: {step_end - step_start:.2f}s")
        
        # 7. 生成报告
        step_start = time.time()
        self._add_log("报告生成", "开始生成结构化报告")
        report = self._generate_report(user_input, crawl_result, sentiment_result)
        step_end = time.time()
        self._add_log("报告生成", "结构化报告已生成")
        self._add_log("报告生成", f"耗时: {step_end - step_start:.2f}s")
        
        end_time = time.time()
        self._add_log("任务完成", f"总耗时: {end_time - start_time:.2f}s")
        
        return {
            "report": report,
            "logs": self.logs
        }
    
    async def _generate_plan(self, user_input: str) -> str:
        """生成执行计划"""
        prompt = f"""
用户需求: {user_input}

请生成金融舆情分析的执行计划，包括：
1. 信息收集步骤
2. 分析步骤
3. 报告生成步骤

执行计划应该具体、可操作，符合金融舆情分析的专业流程。
        """
        
        result = await self.llm_api.generate(prompt)
        return result['choices'][0]['message']['content']
    
    def _generate_report(self, user_input: str, crawl_result: Dict[str, Any], sentiment_result: Dict[str, Any]) -> str:
        """生成结构化报告"""
        # 提取关键词
        all_keywords = []
        for item in sentiment_result.values():
            all_keywords.extend(item['keywords'])
        
        # 提取情感分布
        sentiment_dist = {"正面": 0, "负面": 0, "中性": 0}
        for item in sentiment_result.values():
            sentiment_type = item['sentiment']['type']
            if sentiment_type in sentiment_dist:
                sentiment_dist[sentiment_type] += 1
        
        # 提取关键事件
        events = []
        for item in sentiment_result.values():
            events.extend(item['events'])
        
        # 计算情感分布百分比
        total_sentiment = len(sentiment_result)
        positive_percent = f"{sentiment_dist['正面']/total_sentiment*100:.1f}" if total_sentiment > 0 else "0.0"
        negative_percent = f"{sentiment_dist['负面']/total_sentiment*100:.1f}" if total_sentiment > 0 else "0.0"
        neutral_percent = f"{sentiment_dist['中性']/total_sentiment*100:.1f}" if total_sentiment > 0 else "0.0"
        
        # 生成Markdown报告
        report = f"""
# 金融舆情分析报告

## 舆情概述
- **分析需求**: {user_input}
- **分析时间**: {time.strftime('%Y-%m-%d %H:%M:%S')}
- **数据来源**: {len(crawl_result)} 个网页
- **有效数据**: {sum(1 for v in crawl_result.values() if v['success'])} 条正文

## 关键词分析

### 核心关键词
{', '.join(all_keywords[:20])}

## 情感分析

### 情感分布
| 情感倾向 | 数量 | 占比 |
|---------|------|------|
| 正面 | {sentiment_dist['正面']} | {positive_percent}% |
| 负面 | {sentiment_dist['负面']} | {negative_percent}% |
| 中性 | {sentiment_dist['中性']} | {neutral_percent}% |

## 关键事件

"""
        
        for i, event in enumerate(events):
            report += f"- **事件 {i+1}**\n"
            report += f"  - 时间: {event['time']}\n"
            report += f"  - 主体: {event['subject']}\n"
            report += f"  - 影响: {event['impact']}\n"
        
        report += "\n## 风险提示\n- 数据来源可能存在偏差\n- 情感分析结果仅供参考\n- 建议结合其他数据进行综合分析\n"
        
        return report
    
    def _add_log(self, stage: str, message: str):
        """添加执行日志"""
        self.logs.append({
            "timestamp": time.time(),
            "stage": stage,
            "message": message
        })
