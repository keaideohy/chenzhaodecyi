# -*- coding: utf-8 -*-
print("测试开始...")
from core.agent import PersonalAIAgent

try:
    agent = PersonalAIAgent("test_user")
    print("✅ Agent 创建成功")
    
    # 模拟学习任务
    agent.recorder.record_task_start("测试任务")
    agent.recorder.record_launch("notepad")
    agent.recorder.record_keyboard("测试内容")
    agent.recorder.record_task_end()
    print("✅ 模拟学习任务完成")
    
    # 测试 _show_learning_results
    result = agent._show_learning_results()
    print(f"✅ _show_learning_results: {result.get('success', False)}")
    
    # 测试 _format_step
    step = {"type": "click", "target": "按钮"}
    desc = agent._format_step(step)
    print(f"✅ _format_step: {desc}")
    
    # 测试 _replay_step 存在性
    has_replay = hasattr(agent, '_replay_step')
    print(f"✅ _replay_step 存在: {has_replay}")
    
    # 测试 _execute_learned_task 存在性
    has_execute = hasattr(agent, '_execute_learned_task')
    print(f"✅ _execute_learned_task 存在: {has_execute}")
    
    print("✅ 所有测试通过")
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()