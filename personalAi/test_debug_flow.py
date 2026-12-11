# 详细测试流程，查看完整执行日志
import asyncio
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.agent import PersonalAIAgent
from control.mouse_keyboard import MouseKeyboard

async def test_debug():
    print("=== 详细测试流程 ===")
    
    # 直接测试鼠标键盘
    print("\n1. 直接测试鼠标键盘:")
    mouse = MouseKeyboard()
    
    # 测试鼠标移动
    print("   测试鼠标移动...")
    mouse.move_to(100, 100)
    
    # 测试点击
    print("   测试点击...")
    mouse.click(100, 100)
    
    # 测试键盘
    print("   测试键盘...")
    mouse.type_text("Test")
    
    # 测试代理执行
    print("\n2. 测试代理执行:")
    agent = PersonalAIAgent('test_user')
    
    # 分解指令
    print("   分解指令...")
    steps = agent.deepseek._decompose_instruction("打开 edge 浏览器，搜索 excel 教程")
    print(f"   分解结果: {steps}")
    
    # 执行步骤
    print("\n3. 执行步骤:")
    for i, step in enumerate(steps, 1):
        print(f"   步骤 {i}: {step}")
        result = await agent.deepseek._execute_step(step)
        print(f"   结果: {result}")
        await asyncio.sleep(2)
    
    print("\n✅ 测试完成！")

if __name__ == "__main__":
    asyncio.run(test_debug())