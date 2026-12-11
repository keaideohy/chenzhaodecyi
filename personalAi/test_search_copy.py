# 测试搜索资料并复制到Word文档
import asyncio
from core.agent import PersonalAIAgent

async def test_search_copy():
    print("=== 测试搜索资料并复制到Word文档 ===")
    
    # 初始化代理
    agent = PersonalAIAgent('test_user')
    
    # 测试指令
    instruction = "找北京大学的介绍资料，复制到word的文档里"
    print(f"\n测试指令: {instruction}")
    
    # 执行指令
    result = await agent.execute(instruction)
    print(f"\n执行结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    print("\n✅ 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_search_copy())