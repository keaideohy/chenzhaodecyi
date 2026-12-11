# knowledge/system_guide.py
# -*- coding: utf-8 -*-
from .system_knowledge import WindowsKnowledge

class SystemOperationGuide:
    """
    系统操作指南 - 提供AI系统的操作指导
    """
    
    def __init__(self):
        self.knowledge = WindowsKnowledge()
    
    def guide_launch(self, software: str) -> list:
        """指导如何启动软件"""
        steps = []
        
        # 方法1: 通过运行对话框
        cmd = self.knowledge.get_launch_command(software)
        steps.append({
            "method": "运行对话框",
            "steps": [
                "按 Win+R 打开运行对话框",
                f"输入 {cmd}",
                "按回车"
            ]
        })
        
        # 方法2: 通过开始菜单
        steps.append({
            "method": "开始菜单",
            "steps": [
                "点击屏幕左下角的开始菜单（Windows图标）",
                f"搜索 {software} 应用",
                "点击搜索结果中的应用图标"
            ]
        })
        
        # 方法3: 通过搜索
        steps.append({
            "method": "搜索",
            "steps": [
                "按 Win+S 打开搜索",
                f"输入 {software}",
                "点击搜索结果"
            ]
        })
        
        return steps
    
    def guide_save_file(self) -> list:
        """指导如何保存文件"""
        return [
            {
                "method": "快捷键",
                "steps": [
                    "按 Ctrl+S 打开保存对话框",
                    "选择保存位置",
                    "输入文件名",
                    "点击保存"
                ]
            },
            {
                "method": "菜单",
                "steps": [
                    "点击文件菜单",
                    "选择保存或另存为",
                    "选择保存位置",
                    "输入文件名",
                    "点击保存"
                ]
            }
        ]
    
    def guide_screenshot(self) -> list:
        """指导如何截图"""
        return [
            {
                "method": "全屏截图",
                "steps": [
                    "按 PrtScn 键截取全屏",
                    "打开画图或其他图像编辑软件",
                    "按 Ctrl+V 粘贴",
                    "保存图片"
                ]
            },
            {
                "method": "活动窗口截图",
                "steps": [
                    "按 Alt+PrtScn 截取当前窗口",
                    "打开画图或其他图像编辑软件",
                    "按 Ctrl+V 粘贴",
                    "保存图片"
                ]
            },
            {
                "method": "截图工具",
                "steps": [
                    "按 Win+Shift+S 打开截图工具",
                    "选择截图区域",
                    "截图会自动保存到剪贴板",
                    "粘贴到需要的地方"
                ]
            }
        ]
    
    def guide_copy_paste(self) -> list:
        """指导如何复制粘贴"""
        return [
            {
                "method": "复制",
                "steps": [
                    "选中要复制的内容",
                    "按 Ctrl+C 复制"
                ]
            },
            {
                "method": "粘贴",
                "steps": [
                    "将光标移动到目标位置",
                    "按 Ctrl+V 粘贴"
                ]
            },
            {
                "method": "剪切",
                "steps": [
                    "选中要剪切的内容",
                    "按 Ctrl+X 剪切"
                ]
            }
        ]
    
    def get_comprehensive_guide(self, task: str) -> dict:
        """获取综合操作指南"""
        task_lower = task.lower()
        
        # 启动软件相关
        if any(keyword in task_lower for keyword in ['打开', '启动', '运行', 'launch', 'open', 'start']):
            software = self._extract_software_name(task)
            methods = self.guide_launch(software)
            return {
                "task": f"打开{software}",
                "methods": methods
            }
        
        # 保存文件相关
        elif any(keyword in task_lower for keyword in ['保存', 'save', '存储']):
            methods = self.guide_save_file()
            return {
                "task": "保存文件",
                "methods": methods
            }
        
        # 截图相关
        elif any(keyword in task_lower for keyword in ['截图', '截屏', 'snapshot', 'screenshot', 'screen']):
            methods = self.guide_screenshot()
            return {
                "task": "截图",
                "methods": methods
            }
        
        # 复制粘贴相关
        elif any(keyword in task_lower for keyword in ['复制', '粘贴', '剪切', 'copy', 'paste', 'cut']):
            methods = self.guide_copy_paste()
            return {
                "task": "复制粘贴",
                "methods": methods
            }
        
        # 默认返回通用建议
        else:
            return {
                "task": task,
                "suggestion": "这是一个通用任务，建议:\n1. 先明确任务目标\n2. 分解为具体步骤\n3. 逐步执行\n4. 验证结果"
            }
    
    def _extract_software_name(self, task: str) -> str:
        """从任务描述中提取软件名称"""
        # 常见的软件名称映射
        software_map = {
            'word': 'winword',
            'excel': 'excel',
            'powerpoint': 'powerpnt',
            'ppt': 'powerpnt',
            '记事本': 'notepad',
            '计算器': 'calc',
            '画图': 'mspaint',
            '浏览器': 'chrome',
            'chrome': 'chrome',
            'edge': 'msedge',
            '文件管理器': 'explorer',
            '资源管理器': 'explorer',
            '命令提示符': 'cmd',
            'cmd': 'cmd',
            'powershell': 'powershell',
            '任务管理器': 'taskmgr',
            '设置': 'ms-settings',
            '控制面板': 'control'
        }
        
        task_lower = task.lower()
        
        # 尝试匹配软件名称
        for name, cmd in software_map.items():
            if name in task_lower:
                return name
        
        # 如果没有匹配到，返回原始任务的一部分
        # 移除常见的动词
        verbs = ['打开', '启动', '运行', 'launch', 'open', 'start', '怎么', '如何']
        result = task
        for verb in verbs:
            result = result.replace(verb, '').strip()
        
        return result if result else '软件'