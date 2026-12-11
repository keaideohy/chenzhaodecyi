# -*- coding: utf-8 -*-
print("测试基本 Python 功能")
print("Python 版本:")
import sys
print(sys.version)
print("\n当前目录:")
import os
print(os.getcwd())
print("\n测试文件操作:")
try:
    with open('test.txt', 'w') as f:
        f.write('test')
    print("✅ 文件写入成功")
    with open('test.txt', 'r') as f:
        content = f.read()
    print(f"✅ 文件读取成功: {content}")
    os.remove('test.txt')
    print("✅ 文件删除成功")
except Exception as e:
    print(f"❌ 文件操作失败: {e}")
print("\n测试完成！")