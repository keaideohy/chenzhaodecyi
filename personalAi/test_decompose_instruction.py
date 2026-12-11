# -*- coding: utf-8 -*-
"""
测试 _decompose_instruction 方法的修改
"""
import asyncio
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.agent import PersonalAIAgent

async def test_decompose_instruction():
    """测试指令分解功能"""
    print("="*60)
    print("测试 _decompose_instruction 方法")
    print("="*60)
    
    # 创建 Agent 实例
    agent = PersonalAIAgent("test_user")
    print("✅ Agent 创建成功")
    
    # 测试指令列表
    test_instructions = [
        "打开Word并搜索北京大学的资料，然后写一篇介绍",
        "获取屏幕上的文字",
        "复制'测试文本'到剪贴板并粘贴",
        "打开浏览器并搜索人工智能最新进展"
    ]
    
    for i, instruction in enumerate(test_instructions, 1):
        print(f"\n【测试{i}】指令: {instruction}")
        print("-"*60)
        
        try:
            # 调用分解方法
            result = await agent.deepseek._decompose_instruction(instruction)
            print(f"✅ 分解成功: {result.get('success')}")
            
            # 打印步骤
            steps = result.get('steps', [])
            print(f"生成的步骤数: {len(steps)}")
            for j, step in enumerate(steps, 1):
                print(f"  步骤{j}: {step.get('description')} (action: {step.get('action')})")
                if step.get('params'):
                    print(f"    参数: {step.get('params')}")
                    
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_decompose_instruction())