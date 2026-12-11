# knowledge/system_knowledge.py
# -*- coding: utf-8 -*-
"""
Windows系统操作知识库 - 提供AI系统的操作指导
"""

class WindowsKnowledge:
    """Windows系统操作知识"""
    
    # 软件启动命令映射
    LAUNCH_COMMANDS = {
        "记事本": ["notepad", "notepad.exe"],
        "计算器": ["calc", "calc.exe"],
        "画图": ["mspaint", "mspaint.exe"],
        "Word": ["winword", "WINWORD.EXE"],
        "Excel": ["excel", "EXCEL.EXE"],
        "PowerPoint": ["powerpnt", "POWERPNT.EXE"],
        "浏览器": ["chrome", "msedge", "firefox"],
        "资源管理器": ["explorer", "explorer.exe"],
        "命令提示符": ["cmd", "cmd.exe"],
        "PowerShell": ["powershell", "powershell.exe"],
        "控制面板": ["control", "control.exe"],
        "任务管理器": ["taskmgr", "taskmgr.exe"],
        "注册表编辑器": ["regedit", "regedit.exe"],
        "系统信息": ["msinfo32", "msinfo32.exe"],
        "磁盘清理": ["cleanmgr", "cleanmgr.exe"],
        "磁盘碎片整理": ["dfrgui", "dfrgui.exe"],
        "截图工具": ["snippingtool", "SnippingTool.exe"],
    }
    
    # 常见UI元素的位置和识别方法
    UI_ELEMENTS = {
        "保存按钮": {
            "app": ["word", "excel", "记事本"],
            "location": "左上角",
            "icon": "软盘图标",
            "shortcut": "Ctrl+S",
            "how_to_find": "点击左上角的文件菜单或直接找软盘图标"
        },
        "新建按钮": {
            "app": ["word", "excel", "文件管理"],
            "location": "左上角",
            "icon": "空白文档图标",
            "shortcut": "Ctrl+N",
            "how_to_find": "文件菜单下的第一个选项"
        },
        "关闭按钮": {
            "app": ["所有窗口"],
            "location": "右上角",
            "icon": "X",
            "how_to_find": "窗口右上角的红色X按钮"
        },
        "开始菜单": {
            "app": ["Windows系统"],
            "location": "屏幕左下角",
            "icon": "Windows图标",
            "shortcut": "Win键",
            "how_to_find": "屏幕左下角的Windows图标"
        },
        "搜索框": {
            "app": ["Windows系统"],
            "location": "任务栏",
            "icon": "放大镜",
            "shortcut": "Win+S",
            "how_to_find": "任务栏上的放大镜图标"
        }
    }
    
    # 常用快捷键
    SHORTCUTS = {
        "复制": "Ctrl+C",
        "粘贴": "Ctrl+V",
        "剪切": "Ctrl+X",
        "全选": "Ctrl+A",
        "撤销": "Ctrl+Z",
        "重做": "Ctrl+Y",
        "保存": "Ctrl+S",
        "打开": "Ctrl+O",
        "新建": "Ctrl+N",
        "打印": "Ctrl+P",
        "查找": "Ctrl+F",
        "替换": "Ctrl+H",
        "关闭窗口": "Alt+F4",
        "切换窗口": "Alt+Tab",
        "显示桌面": "Win+D",
        "打开运行": "Win+R",
        "打开搜索": "Win+S",
        "打开文件管理器": "Win+E",
        "锁定电脑": "Win+L",
        "截图": "Win+Shift+S",
        "全屏截图": "PrtScn",
        "窗口截图": "Alt+PrtScn"
    }
    
    # 文件操作知识
    FILE_OPERATIONS = {
        "新建文件夹": {
            "steps": ["右键点击空白处", "选择新建", "选择文件夹", "输入名称"],
            "shortcut": "Ctrl+Shift+N"
        },
        "重命名": {
            "steps": ["右键点击文件", "选择重命名", "输入新名称", "按回车"],
            "shortcut": "F2"
        },
        "删除": {
            "steps": ["选中文件", "按Delete键", "确认删除"],
            "shortcut": "Delete"
        },
        "永久删除": {
            "steps": ["选中文件", "按Shift+Delete", "确认删除"],
            "shortcut": "Shift+Delete"
        },
        "复制文件": {
            "steps": ["选中文件", "按Ctrl+C", "到目标位置", "按Ctrl+V"],
            "shortcut": "Ctrl+C, Ctrl+V"
        },
        "移动文件": {
            "steps": ["选中文件", "按Ctrl+X", "到目标位置", "按Ctrl+V"],
            "shortcut": "Ctrl+X, Ctrl+V"
        }
    }
    
    @classmethod
    def get_launch_command(cls, software: str) -> str:
        """获取软件的启动命令"""
        software_lower = software.lower()
        
        # 直接匹配
        if software in cls.LAUNCH_COMMANDS:
            return cls.LAUNCH_COMMANDS[software][0]
        
        # 模糊匹配
        for name, commands in cls.LAUNCH_COMMANDS.items():
            if software_lower in name.lower() or name.lower() in software_lower:
                return commands[0]
        
        # 如果没有找到，返回原名称
        return software
    
    @classmethod
    def get_ui_element_info(cls, element_name: str) -> dict:
        """获取UI元素信息"""
        return cls.UI_ELEMENTS.get(element_name, {})
    
    @classmethod
    def get_shortcut(cls, action: str) -> str:
        """获取快捷键"""
        return cls.SHORTCUTS.get(action, "")
    
    @classmethod
    def get_file_operation(cls, operation: str) -> dict:
        """获取文件操作步骤"""
        return cls.FILE_OPERATIONS.get(operation, {})
    
    @classmethod
    def search_knowledge(cls, keyword: str) -> list:
        """搜索知识库"""
        results = []
        keyword_lower = keyword.lower()
        
        # 搜索软件
        for name, commands in cls.LAUNCH_COMMANDS.items():
            if keyword_lower in name.lower():
                results.append({
                    "type": "software",
                    "name": name,
                    "command": commands[0]
                })
        
        # 搜索UI元素
        for name, info in cls.UI_ELEMENTS.items():
            if keyword_lower in name.lower():
                results.append({
                    "type": "ui_element",
                    "name": name,
                    "info": info
                })
        
        # 搜索快捷键
        for action, shortcut in cls.SHORTCUTS.items():
            if keyword_lower in action.lower():
                results.append({
                    "type": "shortcut",
                    "action": action,
                    "shortcut": shortcut
                })
        
        return results