# -*- coding: utf-8 -*-
"""
完整测试 NLU 意图合并功能
"""
from core.nlu import NaturalLanguageUnderstanding

nlu = NaturalLanguageUnderstanding()

test_cases = [
    # 测试 Word 相关的 type 合并
    ("在Word中写：测试内容", "write_in_word"),
    ("在word里输入：Hello World", "write_in_word"),
    ("在文档中写：这是文档内容", "write_in_word"),
    
    # 测试记事本相关的 type 合并
    ("在记事本中写：记事本内容", "write_in_notepad"),
    ("记事本里输入：测试", "write_in_notepad"),
    
    # 测试打开和写入合并
    ("打开Word并写：新文档", "open_and_write"),
    ("打开word写：内容", "open_and_write"),
    
    # 测试普通的 type 意图（没有指定软件）
    ("输入：普通文本", "type"),
    ("打字：测试", "type"),
    
    # 测试其他意图
    ("打开Word", "open_word"),
    ("搜索人工智能并总结", "search_and_summary"),
    ("保存文件：test.doc", "save_file"),
    ("关闭应用", "close_app"),
    ("点击 100 200", "click"),
    ("移动到 500 500", "move_mouse"),
]

passed = 0
failed = 0

for text, expected_intent in test_cases:
    result = nlu.understand(text)
    actual_intent = result.get("intent", "unknown")
    
    if actual_intent == expected_intent:
        status = "✅"
        passed += 1
    else:
        status = "❌"
        failed += 1
    
    print(f"{status} '{text}'")
    print(f"   期望: {expected_intent}, 实际: {actual_intent}")
    print(f"   置信度: {result.get('confidence', 0.0):.2f}")
    
    if result.get("merged"):
        print(f"   🔄 意图已合并")
    
    if result.get("params"):
        print(f"   参数: {result['params']}")
    
    print()

print("="*60)
print(f"测试完成！通过: {passed}/{len(test_cases)}, 失败: {failed}/{len(test_cases)}")
print("="*60)