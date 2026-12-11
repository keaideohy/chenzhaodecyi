# -*- coding: utf-8 -*-
from observation.recorder import OperationRecorder
from core.memory import MemorySystem

try:
    memory = MemorySystem("test_user")
    print("1. 记忆系统创建成功")
    
    recorder = OperationRecorder(memory)
    print("2. 记录器创建成功")
    
    recorder.record_launch("notepad")
    print("3. 记录启动软件成功")
    
    recorder.record_keyboard("Hello")
    print("4. 记录键盘输入成功")
    
    recorder.record_click("按钮", "left")
    print("5. 记录点击成功")
    
    stats = recorder.get_statistics()
    print(f"6. 统计信息: {stats}")
    
    print("✅ 所有测试通过")
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()