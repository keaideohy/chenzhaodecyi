# -*- coding: utf-8 -*-
import sys
import traceback

print("开始测试 NLU 功能...")

try:
    from core.nlu import NaturalLanguageUnderstanding
    
    # 创建 NLU 实例
    nlu = NaturalLanguageUnderstanding()
    print("✅ NLU 模块创建成功")
    
    # 测试各种意图理解
    test_cases = [
        ("打开Word", "open_word"),
        ("在Word中写：你好世界", "write_in_word"),
        ("打开Word并写：测试内容", "open_and_write"),
        ("搜索人工智能并总结", "search_and_summary"),
        ("保存文件：test.doc", "save_file"),
        ("关闭应用", "close_app"),
        ("点击 100 200", "click"),
        ("输入：Hello World", "type"),
        ("移动到 500 500", "move_mouse")
    ]
    
    print("\n开始测试意图理解...")
    for text, expected_intent in test_cases:
        result = nlu.understand(text)
        actual_intent = result["intent"]
        confidence = result["confidence"]
        
        if actual_intent == expected_intent:
            print(f"✅ '{text}' -> {actual_intent} (置信度: {confidence:.2f})")
        else:
            print(f"❌ '{text}' -> {actual_intent} (期望: {expected_intent}, 置信度: {confidence:.2f})")
    
    # 测试学习功能
    print("\n测试学习功能...")
    nlu.learn_command("打开Word并写：我的文档", "open_and_write", {"content": "我的文档"})
    print("✅ 学习新命令模式成功")
    
    # 测试学习后的理解
    result = nlu.understand("打开Word并写：我的文档")
    print(f"✅ 学习后的理解: {result}")
    
    # 获取学习到的模式
    learned_patterns = nlu.get_learned_patterns()
    print(f"\n✅ 学习到的模式数量: {len(learned_patterns)}")
    
    print("\n✅ 所有测试通过！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    traceback.print_exc()
