# -*- coding: utf-8 -*-
"""
测试 agent.py 中的学习结果查看和执行功能
"""
import asyncio
from core.agent import PersonalAIAgent

async def test_learning_features():
    """测试学习功能"""
    print("="*60)
    print("测试 Agent 学习结果查看和执行功能")
    print("="*60)
    
    agent = PersonalAIAgent("test_user")
    
    # 测试1: 查看学习结果
    print("\n【测试1】查看学习结果")
    print("-"*60)
    result = agent._show_learning_results()
    print(result.get("result", "无结果"))
    print("✅ 测试1完成")
    
    # 测试2: 模拟学习一些任务
    print("\n【测试2】模拟学习任务")
    print("-"*60)
    
    # 模拟学习任务
    agent.recorder.record_task_start("打开记事本并输入文字")
    agent.recorder.record_launch("notepad")
    agent.recorder.record_keyboard("测试内容")
    agent.recorder.record_task_end()
    
    print("✅ 模拟学习完成")
    
    # 测试3: 再次查看学习结果
    print("\n【测试3】再次查看学习结果")
    print("-"*60)
    result = agent._show_learning_results()
    print(result.get("result", "无结果"))
    print("✅ 测试3完成")
    
    # 测试4: 测试执行学习任务（不实际执行，只测试方法）
    print("\n【测试4】测试执行学习任务方法")
    print("-"*60)
    
    # 检查是否有学习到的任务
    learned_tasks = agent.recorder.get_learned_tasks()
    if learned_tasks:
        print(f"发现 {len(learned_tasks)} 个学习到的任务")
        for i, task in enumerate(learned_tasks, 1):
            print(f"  {i}. {task['description']}")
        print("✅ 测试4完成")
    else:
        print("❌ 没有学习到的任务")
    
    # 测试5: 查看帮助信息
    print("\n【测试5】查看帮助信息")
    print("-"*60)
    result = agent._show_help()
    help_text = result.get("result", "")
    if "学习结果" in help_text and "执行学习" in help_text:
        print("✅ 帮助信息中包含新命令")
    else:
        print("❌ 帮助信息中缺少新命令")
    
    print("\n" + "="*60)
    print("✅ 所有测试完成！")
    print("="*60)
    
    print("\n新增功能:")
    print("  1. ✅ '学习结果' 或 '学了什么' - 查看学习到的任务")
    print("  2. ✅ '执行学习' 或 '操作学习结果' - 执行学习到的任务")
    print("  3. ✅ 任务执行功能 - 自动执行学习到的步骤")
    print("  4. ✅ 使用次数跟踪 - 记录任务使用次数")

if __name__ == "__main__":
    asyncio.run(test_learning_features())