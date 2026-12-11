# 测试完整流程：打开 Edge 浏览器，搜索 Excel 教程
import asyncio
from core.agent import PersonalAIAgent

async def test_full_flow():
    print("=== 测试完整流程 ===")
    
    # 初始化代理
    agent = PersonalAIAgent('test_user')
    
    # 测试完整指令
    print("\n1. 执行完整指令:")
    result = await agent.execute("打开 edge 浏览器，搜索 excel 教程")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    print("\n✅ 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_full_flow())