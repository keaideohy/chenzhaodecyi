# -*- coding: utf-8 -*-
import sys
print("开始测试...")
sys.stdout.flush()

from core.nlu import NaturalLanguageUnderstanding
print("NLU 导入成功")
sys.stdout.flush()

nlu = NaturalLanguageUnderstanding()
print("NLU 创建成功")
sys.stdout.flush()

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
    sys.stdout.flush()

print("测试完成")
sys.stdout.flush()