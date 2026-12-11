# 测试完整工作流
import asyncio
from core.agent import PersonalAIAgent

async def test_workflow():
    print("=== 测试完整工作流 ===")
    
    # 初始化代理
    agent = PersonalAIAgent('test_user')
    
    # 测试1: 研究并生成Word文档
    print("\n1. 测试研究并生成Word文档:")
    result = await agent.execute("研究人工智能发展趋势")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    # 等待完成
    await asyncio.sleep(5)
    
    # 测试2: 研究并生成PowerPoint演示文稿
    print("\n2. 测试研究并生成PowerPoint演示文稿:")
    result = await agent.execute("研究人工智能发展趋势 PPT")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    # 等待完成
    await asyncio.sleep(5)
    
    # 测试3: 研究并生成Excel表格
    print("\n3. 测试研究并生成Excel表格:")
    result = await agent.execute("研究人工智能发展趋势 Excel")
    print(f"结果: {result.get('success')}")
    print(f"详细信息: {result.get('result')}")
    
    print("\n✅ 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_workflow())