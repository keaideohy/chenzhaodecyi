# -*- coding: utf-8 -*-
"""
逐步调试导入问题
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("开始逐步调试导入问题...")

# 测试导入 learning.interactive_learner
try:
    print("\n1. 尝试导入 learning.interactive_learner...")
    from learning.interactive_learner import InteractiveLearner
    print("✅ 成功导入 InteractiveLearner")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

# 测试导入 core.memory
try:
    print("\n2. 尝试导入 core.memory...")
    from core.memory import MemorySystem
    print("✅ 成功导入 MemorySystem")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

# 测试导入 observation.recorder
try:
    print("\n3. 尝试导入 observation.recorder...")
    from observation.recorder import OperationRecorder
    print("✅ 成功导入 OperationRecorder")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

# 测试导入 core.api_manager
try:
    print("\n4. 尝试导入 core.api_manager...")
    from core.api_manager import APIManager
    print("✅ 成功导入 APIManager")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

# 测试导入 core.learning
try:
    print("\n5. 尝试导入 core.learning...")
    from core.learning import LearningEngine
    print("✅ 成功导入 LearningEngine")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n调试完成！")