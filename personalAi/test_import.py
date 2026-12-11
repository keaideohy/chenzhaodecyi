# -*- coding: utf-8 -*-
"""
简单测试导入
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("开始测试导入...")

# 测试导入
try:
    from core.agent import PersonalAIAgent
    print("✅ 成功导入 PersonalAIAgent")
except Exception as e:
    print(f"❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n测试完成！")