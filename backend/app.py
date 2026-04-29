from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
from agent import FinancialSentimentAgent

app = FastAPI(title="金融舆情分析智能体")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化智能体
agent = FinancialSentimentAgent()

# 请求模型
class AnalysisRequest(BaseModel):
    user_input: str

# 响应模型
class AnalysisResponse(BaseModel):
    report: str
    logs: list

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest):
    """分析金融舆情"""
    try:
        result = await agent.process_request(request.user_input)
        return AnalysisResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """根路径"""
    return {"message": "金融舆情分析智能体服务运行中"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
