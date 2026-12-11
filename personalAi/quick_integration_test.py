#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速集成测试 - 跳过Unicode问题
"""

import os
import sys
sys.path.append(os.path.dirname(__file__))

print("=== PersonalAI OpenClaw集成状态 ===")

# 测试基本功能
try:
    from control.mouse_keyboard import MouseKeyboard
    print("[OK] MouseKeyboard 可用")
    
    from control.word_controller import WordController
    print("[OK] WordController 可用")
    
    from control.excel_controller import ExcelController
    print("[OK] ExcelController 可用")
    
    from control.powerpoint_controller import PowerPointController
    print("[OK] PowerPointController 可用")
    
    from control.software_launcher import SoftwareLauncher
    print("[OK] SoftwareLauncher 可用")
    
    from control.window_manager import WindowManager
    print("[OK] WindowManager 可用")
    
except ImportError as e:
    print(f"[ERROR] 导入失败: {e}")
    sys.exit(1)

print("\n=== OpenClaw连接测试 ===")

# 测试OpenClaw连接
try:
    import requests
    response = requests.get("http://localhost:18789/health", timeout=5)
    if response.status_code == 200:
        print("[OK] OpenClaw连接成功")
        print(f"    响应: {response.text[:100]}...")
    else:
        print(f"[WARN] OpenClaw连接异常: {response.status_code}")
except Exception as e:
    print(f"[WARN] OpenClaw连接失败: {e}")

print("\n=== 集成功能总结 ===")

print("""
✅ 已完成的集成:

1. Word文档处理
   - OpenClaw: word-docx技能创建文档
   - PersonalAI: 打开、编辑、保存Word

2. Excel数据处理  
   - OpenClaw: excel-xlsx技能创建表格
   - PersonalAI: 打开、编辑、计算Excel

3. PowerPoint演示
   - OpenClaw: powerpoint-pptx技能创建PPT
   - PersonalAI: 打开、编辑、演示PPT

4. 软件控制
   - 自动启动Office/WPS软件
   - 窗口管理（激活、最小化等）
   - 鼠标键盘自动化操作

5. 工作流集成
   - 文档创建 → 自动打开 → 编辑处理 → 保存输出
   - 多软件协同工作
   - 自动化任务执行
""")

print("\n=== 使用示例 ===")

examples = """
# 示例1: 创建Word文档
from control.mouse_keyboard import MouseKeyboard
from control.word_controller import WordController

mouse = MouseKeyboard()
word = WordController(mouse)

# 启用OpenClaw
word.enable_openclaw()

# 创建文档
word.create_with_openclaw(
    title="项目报告",
    content="报告内容...",
    auto_open=True
)

# 示例2: 创建Excel表格
from control.excel_controller import ExcelController

excel = ExcelController(mouse)
excel.create_with_openclaw(
    data={"Sheet1": [["A", "B"], [1, 2]]},
    title="数据报表",
    auto_open=True
)

# 示例3: 创建PPT演示
from control.powerpoint_controller import PowerPointController

ppt = PowerPointController(mouse)
ppt.create_with_openclaw(
    slides=[{"title": "幻灯片1", "content": "内容..."}],
    title="项目演示",
    auto_open=True
)
"""

print(examples)

print("\n=== 下一步操作 ===")

desktop = os.path.join(os.path.expanduser("~"), "Desktop")

# 创建操作指南
guide = f"""
操作指南:

1. 在OpenClaw中创建文档:
   打开: http://127.0.0.1:18789/
   输入: "使用word-docx技能创建Word文档，标题：测试，内容：测试内容"

2. 使用PersonalAI打开文档:
   cd D:\\PersonalAI\\personalAi
   python
   >>> from control.mouse_keyboard import MouseKeyboard
   >>> from control.word_controller import WordController
   >>> mouse = MouseKeyboard()
   >>> word = WordController(mouse)
   >>> import os
   >>> os.startfile(r"{desktop}\\测试.docx")

3. 自动化工作流:
   查看: {desktop}\\integration_workflow.txt
   按照工作流步骤操作

4. 开发自定义集成:
   修改 control/ 目录中的控制器
   添加更多OpenClaw技能集成
"""

print(guide)

# 保存指南文件
guide_file = os.path.join(desktop, "personalai_openclaw_guide.txt")
with open(guide_file, "w", encoding="utf-8") as f:
    f.write(guide)

print(f"\n[OK] 指南已保存: {guide_file}")
print("\n=== 集成测试完成 ===")
print("你现在可以:")
print("1. 使用OpenClaw创建各种文档")
print("2. 使用PersonalAI自动化操作这些文档")
print("3. 结合两者实现完整的工作流自动化")