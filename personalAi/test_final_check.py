# -*- coding: utf-8 -*-
from core.nlu import NaturalLanguageUnderstanding

nlu = NaturalLanguageUnderstanding()

test_cases = [
    ("在Word中写：测试内容", "write_in_word"),
    ("打开Word并写：新文档", "open_and_write"),
    ("输入：普通文本", "type"),
]

for text, expected in test_cases:
    result = nlu.understand(text)
    actual = result.get("intent", "unknown")
    status = "✅" if actual == expected else "❌"
    print(f"{status} '{text}' -> {actual} (期望: {expected})")
    print(f"   参数: {result.get('params', {})}")
    print(f"   置信度: {result.get('confidence', 0.0):.2f}")
    if result.get('merged'):
        print(f"   合并: 是")
    print()