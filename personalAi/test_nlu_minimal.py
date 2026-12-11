# 最小化测试 NLU 模块
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

# 测试导入
print("1. Testing import...")
try:
    from core.nlu import NaturalLanguageUnderstanding
    print("   ✓ Import successful")
except Exception as e:
    print("   ✗ Import failed:", e)
    sys.exit(1)

# 测试初始化
print("2. Testing initialization...")
try:
    nlu = NaturalLanguageUnderstanding()
    print("   ✓ Initialization successful")
except Exception as e:
    print("   ✗ Initialization failed:", e)
    sys.exit(1)

# 测试基本功能
print("3. Testing basic understanding...")
try:
    result = nlu.understand("你好")
    print("   ✓ understand() works")
    print("   Result:", result)
except Exception as e:
    print("   ✗ understand() failed:", e)
    sys.exit(1)

print("4. Testing parse method...")
try:
    result = nlu.parse("你好")
    print("   ✓ parse() works")
except Exception as e:
    print("   ✗ parse() failed:", e)
    sys.exit(1)

print("5. Testing learn method...")
try:
    nlu.learn("打开文档", "open_app", {"content": "word"})
    print("   ✓ learn() works")
except Exception as e:
    print("   ✗ learn() failed:", e)
    sys.exit(1)

print("\nAll tests passed! NLU module is working correctly.")
