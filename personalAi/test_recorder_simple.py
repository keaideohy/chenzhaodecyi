# -*- coding: utf-8 -*-
print("开始测试...")
from observation.recorder import OperationRecorder
from core.memory import MemorySystem

memory = MemorySystem("test_user")
recorder = OperationRecorder(memory)

print("记录器创建成功")

# 测试基本功能
recorder.record_launch("notepad")
print("记录启动软件")

recorder.record_keyboard("Hello")
print("记录键盘输入")

recorder.record_click("按钮", "left")
print("记录点击")

# 测试任务记录
recorder.record_task_start("测试任务")
print("开始记录任务")

recorder.record_keyboard("测试内容")
print("记录任务中的操作")

recorder.record_task_end()
print("结束记录任务")

# 获取统计
stats = recorder.get_statistics()
print(f"统计: {stats}")

# 获取学到的任务
tasks = recorder.get_learned_tasks()
print(f"学到的任务: {len(tasks)}个")

print("✅ 测试完成")