# -*- coding: utf-8 -*-
"""
简单测试系统知识查询功能
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("开始简单测试系统知识查询功能...")

try:
    # 测试导入 SystemOperationGuide
    print("\n1. 尝试导入 SystemOperationGuide...")
    from knowledge.system_guide import SystemOperationGuide
    print("✅ 成功导入 SystemOperationGuide")
    
    # 创建实例
    print("\n2. 创建 SystemOperationGuide 实例...")
    guide = SystemOperationGuide()
    print("✅ 成功创建 SystemOperationGuide 实例")
    
    # 测试获取综合指南
    print("\n3. 测试获取综合指南...")
    result = guide.get_comprehensive_guide("怎么打开Word")
    print(f"✅ 获取综合指南成功")
    print(f"   任务: {result.get('task')}")
    
    # 格式化输出
    output = f"\n📖 {result['task']} 操作指南:\n" + "="*50 + "\n"
    
    if 'methods' in result:
        for method in result['methods']:
            output += f"\n【方法】{method['method']}:\n"
            for step in method['steps']:
                output += f"  • {step}\n"
    elif 'steps' in result:
        for step in result['steps']:
            output += f"  • {step}\n"
    else:
        output += result.get('suggestion', '暂无具体指导')
    
    print(output)
    
    print("\n✅ 所有测试完成！")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()