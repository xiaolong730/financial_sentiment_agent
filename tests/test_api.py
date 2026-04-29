import requests

# 测试API
url = "http://localhost:8000/analyze"

# 测试请求
payload = {
    "user_input": "帮我分析 2026 年 Q1 新能源行业金融舆情趋势"
}

response = requests.post(url, json=payload)

if response.status_code == 200:
    result = response.json()
    print("测试成功!")
    print("\n报告摘要:")
    print(result["report"][:500] + "...")
    print("\n日志条数:", len(result["logs"]))
else:
    print(f"测试失败: {response.status_code}")
    print(response.text)
