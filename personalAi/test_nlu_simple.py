# 测试 NLU 模块
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

print("Testing NLU module...")

# 测试导入
try:
    from core.nlu import NaturalLanguageUnderstanding
    print("Import successful")
except Exception as e:
    print(f"Import failed: {e}")
    sys.exit(1)

# 测试初始化
try:
    nlu = NaturalLanguageUnderstanding()
    print("Instance created successfully")
except Exception as e:
    print(f"Initialization failed: {e}")
    sys.exit(1)

# 测试理解功能
tests = [
    ("你好", "greeting"),
    ("打开word", "open_app"),
    ("输入hello", "type_text"),
    ("点击按钮", "click"),
    ("保存", "save"),
    ("关闭", "close"),
    ("未知指令", "unknown")
]

print("\nTesting understanding:")
for text, expected in tests:
    result = nlu.understand(text)
    intent = result.get('intent')
    match = "✓" if intent == expected else "✗"
    print(f"{match} '{text}' -> {intent}")

# 测试学习功能
print("\nTesting learning:")
try:
    nlu.learn("打开文档", "open_app", {"content": "word"})
    result = nlu.understand("打开文档")
    print(f"Learned '打开文档' -> {result.get('intent')}")
except Exception as e:
    print(f"Learning failed: {e}")

# 测试 parse 方法
print("\nTesting parse method:")
try:
    result = nlu.parse("你好")
    print(f"parse('你好') -> {result.get('intent')}")
except Exception as e:
    print(f"Parse failed: {e}")

print("\nAll tests completed!")
