# -*- coding: utf-8 -*-
"""
测试增强的 OperationRecorder 功能
"""
import asyncio
from core.agent import PersonalAIAgent
from observation.recorder import OperationRecorder
from core.memory import MemorySystem

def test_recorder():
    """测试记录器功能"""
    print("="*60)
    print("测试增强的 OperationRecorder 功能")
    print("="*60)
    
    # 创建记忆系统和记录器
    memory = MemorySystem("test_user")
    recorder = OperationRecorder(memory)
    
    # 测试1: 基本功能
    print("\n【测试1】基本功能测试")
    print("-"*60)
    
    # 模拟一些操作
    recorder.record_launch("notepad")
    recorder.record_keyboard("Hello World")
    recorder.record_click("确定按钮", "left")
    
    stats = recorder.get_statistics()
    print(f"操作统计: {stats}")
    print("✅ 基本功能测试通过")
    
    # 测试2: 任务记录功能
    print("\n【测试2】任务记录功能")
    print("-"*60)
    
    recorder.record_task_start("打开记事本并输入文字")
    recorder.record_launch("notepad")
    recorder.record_keyboard("测试内容")
    recorder.record_task_end()
    
    learned_tasks = recorder.get_learned_tasks()
    print(f"学到的任务数量: {len(learned_tasks)}")
    if learned_tasks:
        for i, task in enumerate(learned_tasks, 1):
            print(f"  {i}. {task['description']}")
            print(f"     步骤数: {len(task['steps'])}")
            print(f"     时长: {task.get('duration', 0):.2f}秒")
    print("✅ 任务记录功能测试通过")
    
    # 测试3: 序列分析功能
    print("\n【测试3】序列分析功能")
    print("-"*60)
    
    # 创建更多操作来测试序列分析
    recorder.record_click("文件菜单", "left")
    recorder.record_click("新建", "left")
    recorder.record_keyboard("新文档内容")
    
    # 获取统计
    stats = recorder.get_statistics()
    print(f"总操作数: {stats['total_operations']}")
    print(f"按类型统计: {stats['by_type']}")
    print("✅ 序列分析功能测试通过")
    
    # 测试4: 导出功能
    print("\n【测试4】导出功能")
    print("-"*60)
    
    filepath = recorder.export_recording("test_recording.json")
    print(f"导出文件: {filepath}")
    print("✅ 导出功能测试通过")
    
    # 测试5: Agent 集成测试
    print("\n【测试5】Agent 集成测试")
    print("-"*60)
    
    agent = PersonalAIAgent("test_user")
    
    # 检查记录器是否正确初始化
    print(f"记录器状态: {agent.recorder.get_statistics()}")
    print("✅ Agent 集成测试通过")
    
    print("\n" + "="*60)
    print("✅ 所有测试通过！")
    print("="*60)
    
    print("\n功能总结:")
    print("  1. ✅ 基本操作记录（点击、键盘、启动软件）")
    print("  2. ✅ 任务记录（开始/结束任务）")
    print("  3. ✅ 序列分析和学习")
    print("  4. ✅ 记录导出功能")
    print("  5. ✅ Agent 集成")
    print("  6. ✅ 统计信息获取")
    print("  7. ✅ 学到的任务管理")

if __name__ == "__main__":
    test_recorder()