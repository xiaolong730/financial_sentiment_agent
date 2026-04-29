import os
import asyncio
import time
import requests
from dotenv import load_dotenv
from typing import Dict, Any, List

# 加载环境变量
load_dotenv()

class LLMAPI:
    """LLM API调用封装类"""
    
    def __init__(self):
        self.api_keys = {
            "deepseek": os.getenv("DEEPSEEK_API_KEY"),
            "kimi": os.getenv("KIMI_API_KEY")
        }
        self.default_model = os.getenv("DEFAULT_LLM", "deepseek")
        self.temperature = float(os.getenv("TEMPERATURE", "0.3"))
        self.max_tokens = int(os.getenv("MAX_TOKENS", "8000"))
        self.concurrent_limit = int(os.getenv("CONCURRENT_LIMIT", "10"))
        self.retry_attempts = int(os.getenv("RETRY_ATTEMPTS", "3"))
        self.semaphore = asyncio.Semaphore(self.concurrent_limit)
    
    async def generate(self, prompt: str, model: str = None, **kwargs) -> Dict[str, Any]:
        """生成文本"""
        if model is None:
            model = self.default_model
        
        if model not in self.api_keys:
            raise ValueError(f"Unsupported model: {model}")
        
        if not self.api_keys[model]:
            raise ValueError(f"API key not set for model: {model}")
        
        async with self.semaphore:
            for attempt in range(self.retry_attempts):
                try:
                    if model == "deepseek":
                        return await self._call_deepseek(prompt, **kwargs)
                    elif model == "kimi":
                        return await self._call_kimi(prompt, **kwargs)
                except Exception as e:
                    if attempt == self.retry_attempts - 1:
                        raise
                    # 指数退避策略
                    wait_time = 1 * (3 ** attempt)
                    print(f"API call failed, retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
    
    async def _call_deepseek(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """调用DeepSeek API"""
        url = "https://api.deepseek.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_keys['deepseek']}"
        }
        
        data = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": kwargs.get("temperature", self.temperature),
            "max_tokens": kwargs.get("max_tokens", self.max_tokens)
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        return response.json()
    
    async def _call_kimi(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """调用Kimi API"""
        url = "https://api.moonshot.cn/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_keys['kimi']}"
        }
        
        data = {
            "model": "kimi",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": kwargs.get("temperature", self.temperature),
            "max_tokens": kwargs.get("max_tokens", self.max_tokens)
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        return response.json()
    
    def split_text(self, text: str, max_tokens: int = 4000) -> List[str]:
        """文本分片"""
        # 简单实现，按句子分割
        sentences = text.split('。')
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            if current_length + sentence_length > max_tokens:
                if current_chunk:
                    chunks.append('。'.join(current_chunk) + '。')
                current_chunk = [sentence]
                current_length = sentence_length
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        if current_chunk:
            chunks.append('。'.join(current_chunk) + '。')
        
        return chunks
