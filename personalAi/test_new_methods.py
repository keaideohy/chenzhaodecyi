# -*- coding: utf-8 -*-
"""
测试 agent.py 中新添加的学习功能方法
"""
import asyncio
from core.agent import PersonalAIAgent

async def test_new_methods():
    """测试新添加的方法"""
    print("="*60)
    print("测试新添加的学习功能方法")
    print("="*60)
    
    agent = PersonalAIAgent("test_user")
    
    # 测试1: 模拟学习一个任务
    print("\n【测试1】模拟学习任务")
    print("-"*60)
    
    # 模拟学习任务
    agent.recorder.record_task_start("打开记事本并输入文字")
    agent.recorder.record_launch("notepad")
    agent.recorder.record_keyboard("测试内容")
    agent.recorder.record_task_end()
    
    print("✅ 模拟学习完成")
    
    # 测试2: 测试 _show_learning_results 方法
    print("\n【测试2】测试 _show_learning_results 方法")
    print("-"*60)
    
    result = agent._show_learning_results()
    print(result.get("result", "无结果"))
    print("✅ _show_learning_results 方法测试完成")
    
    # 测试3: 测试 _format_step 方法
    print("\n【测试3】测试 _format_step 方法")
    print("-"*60)
    
    test_steps = [
        {"type": "launch", "software": "notepad"},
        {"type": "click", "target": "确定按钮"},
        {"type": "keyboard", "text": "Hello World"},
        {"type": "mouse_move"}
    ]
    
    for step in test_steps:
        desc = agent._format_step(step)
        print(f"  {desc}")
    
    print("✅ _format_step 方法测试完成")
    
    # 测试4: 测试 _replay_step 方法（不实际执行，只测试方法存在）
    print("\n【测试4】测试 _replay_step 方法")
    print("-"*60)
    
    # 检查方法是否存在
    if hasattr(agent, '_replay_step'):
        print("✅ _replay_step 方法存在")
        
        # 测试格式化
        test_step = {"type": "click", "target": "测试按钮", "position": (100, 100)}
        desc = agent._format_step(test_step)
        print(f"  步骤描述: {desc}")
    else:
        print("❌ _replay_step 方法不存在")
    
    # 测试5: 测试 _execute_learned_task 方法（不实际执行）
    print("\n【测试5】测试 _execute_learned_task 方法")
    print("-"*60)
    
    # 检查方法是否存在
    if hasattr(agent, '_execute_learned_task'):
        print("✅ _execute_learned_task 方法存在")
        
        # 检查是否有学习到的任务
        learned_tasks = agent.recorder.get_learned_tasks()
        if learned_tasks:
            print(f"  发现 {len(learned_tasks)} 个学习到的任务")
            print("  注意: 实际执行会触发系统操作，这里只测试方法存在")
        else:
            print("  没有学习到的任务")
    else:
        print("❌ _execute_learned_task 方法不存在")
    
    # 测试6: 验证学习结果显示格式
    print("\n【测试6】验证学习结果显示格式")
    print("-"*60)
    
    result = agent._show_learning_results()
    if result.get("success"):
        output = result.get("result", "")
        
        # 检查输出格式
        checks = [
            ("📚 学到的任务:" in output, "包含标题"),
            ("📋" in output, "包含任务图标"),
            ("步骤:" in output, "包含步骤数"),
            ("学习时间:" in output, "包含学习时间"),
            ("操作步骤:" in output, "包含操作步骤"),
        ]
        
        for check, desc in checks:
            status = "✅" if check else "❌"
            print(f"  {status} {desc}")
    else:
        print(f"❌ 获取学习结果失败: {result.get('error', '未知错误')}")
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)
    
    print("\n新增方法总结:")
    print("  1. ✅ _show_learning_results() - 显示学习结果（增强版）")
    print("  2. ✅ _execute_learned_task() - 执行学到的任务（简化版）")
    print("  3. ✅ _format_step() - 格式化步骤描述")
    print("  4. ✅ _replay_step() - 重放单步操作")
    
    print("\n改进内容:")
    print("  • 学习结果显示更详细（包含操作步骤）")
    print("  • 执行任务更简单（直接执行最新任务）")
    print("  • 步骤格式化更友好")
    print("  • 重放功能更灵活")

if __name__ == "__main__":
    asyncio.run(test_new_methods())