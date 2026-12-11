# -*- coding: utf-8 -*-
"""
简单测试 NLU 意图合并功能
"""
from core.nlu import NaturalLanguageUnderstanding

def test_intent_combination():
    """测试意图合并功能"""
    print("="*60)
    print("测试 NLU 意图合并功能")
    print("="*60)
    
    # 创建 NLU 实例
    nlu = NaturalLanguageUnderstanding()
    
    # 测试用例
    test_cases = [
        ("在Word中写：测试内容", "write_in_word"),
        ("打开Word并写：新文档", "open_and_write"),
        ("输入：普通文本", "type"),
    ]
    
    print("\n开始测试意图合并...\n")
    
    for text, expected_intent in test_cases:
        result = nlu.understand(text)
        actual_intent = result.get("intent", "unknown")
        
        # 检查是否匹配
        if actual_intent == expected_intent:
            status = "✅"
        else:
            status = "❌"
        
        # 显示结果
        print(f"{status} '{text}'")
        print(f"   期望意图: {expected_intent}")
        print(f"   实际意图: {actual_intent}")
        print(f"   置信度: {result.get('confidence', 0.0):.2f}")
        
        if result.get("merged"):
            print(f"   🔄 意图已合并")
        
        if result.get("params"):
            print(f"   参数: {result['params']}")
        
        print()
    
    print("="*60)
    print("✅ 测试完成！")
    print("="*60)

if __name__ == "__main__":
    test_intent_combination()