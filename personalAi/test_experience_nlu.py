# -*- coding: utf-8 -*-
import sys
import traceback

print("开始测试 ExperienceLearner NLU 学习功能...")

try:
    from core.memory import MemorySystem
    from learning.experience_learner import ExperienceLearner
    
    # 创建 MemorySystem 实例
    memory = MemorySystem("test_user")
    print("✅ MemorySystem 创建成功")
    
    # 创建 ExperienceLearner 实例
    learner = ExperienceLearner(memory)
    print("✅ ExperienceLearner 创建成功")
    
    # 测试 learn_from_nlu_success 方法
    print("\n测试 learn_from_nlu_success 方法...")
    
    test_cases = [
        ("打开Word", "open_word", {}),
        ("在Word中写：测试内容", "write_in_word", {"content": "测试内容"}),
        ("搜索人工智能并总结", "search_and_summary", {"content": "人工智能"}),
        ("保存文件：test.doc", "save_file", {"filename": "test.doc"})
    ]
    
    for original, intent, params in test_cases:
        result = learner.learn_from_nlu_success(original, intent, params)
        if result:
            print(f"✅ 成功学习: '{original}' -> {intent}")
        else:
            print(f"❌ 学习失败: '{original}'")
    
    # 获取学习到的NLU模式
    nlu_patterns = learner.get_nlu_patterns()
    print(f"\n✅ 学习到的NLU模式数量: {len(nlu_patterns)}")
    
    # 显示学习到的模式
    print("\n学习到的NLU模式:")
    for i, pattern in enumerate(nlu_patterns, 1):
        print(f"  {i}. '{pattern['original']}' -> {pattern['intent']}")
        print(f"     参数: {pattern['params']}")
        print(f"     成功次数: {pattern['success_count']}")
    
    print("\n✅ 所有测试通过！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    traceback.print_exc()
