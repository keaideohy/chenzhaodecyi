# knowledge/action_mapping.py
"""
操作-动作映射库 - 告诉AI每个操作对应什么键鼠动作
"""

class ActionMapping:
    """将人类语言操作映射为具体键鼠动作"""
    
    # 基础操作映射
    BASIC_ACTIONS = {
        # 软件操作
        "打开": {
            "method": "launch",
            "description": "通过开始菜单或运行窗口打开软件",
            "steps": [
                "按 Win 键打开开始菜单",
                "输入软件名称",
                "按 Enter 键"
            ]
        },
        
        # 鼠标操作
        "点击": {
            "method": "click",
            "description": "在指定位置点击鼠标左键",
            "steps": [
                "移动鼠标到目标位置",
                "按下左键后松开"
            ]
        },
        "右键点击": {
            "method": "right_click",
            "description": "在指定位置点击鼠标右键",
            "steps": [
                "移动鼠标到目标位置",
                "按下右键后松开"
            ]
        },
        "双击": {
            "method": "double_click",
            "description": "快速点击两次左键",
            "steps": [
                "移动鼠标到目标位置",
                "快速连续点击两次左键"
            ]
        },
        
        # 键盘操作
        "输入": {
            "method": "type",
            "description": "输入文字",
            "steps": [
                "确保光标在输入框内",
                "依次按下每个字符对应的键",
                "按 Shift 切换大小写"
            ]
        },
        "按": {
            "method": "press",
            "description": "按下单个按键",
            "steps": [
                "找到要按的键",
                "按下后立即松开"
            ]
        },
        "组合键": {
            "method": "hotkey",
            "description": "同时按下多个键",
            "steps": [
                "先按住修饰键（Ctrl/Alt/Shift）",
                "再按主键",
                "依次松开"
            ]
        },
        
        # 窗口操作
        "关闭窗口": {
            "method": "close_window",
            "description": "关闭当前窗口",
            "steps": [
                "按 Alt+F4",
                "或点击右上角的X按钮"
            ]
        },
        "最小化": {
            "method": "minimize",
            "description": "最小化窗口",
            "steps": [
                "点击右上角的下划线图标",
                "或按 Win+D"
            ]
        },
        "最大化": {
            "method": "maximize",
            "description": "最大化窗口",
            "steps": [
                "点击右上角的方框图标",
                "或双击标题栏"
            ]
        },
        "切换窗口": {
            "method": "switch_window",
            "description": "切换活动窗口",
            "steps": [
                "按 Alt+Tab",
                "按 Tab 选择窗口",
                "松开 Alt"
            ]
        },
        
        # 文件操作
        "保存": {
            "method": "save",
            "description": "保存当前文件",
            "steps": [
                "按 Ctrl+S",
                "如果第一次保存，输入文件名",
                "按 Enter 确认"
            ]
        },
        "复制": {
            "method": "copy",
            "description": "复制选中内容",
            "steps": [
                "先选中要复制的内容",
                "按 Ctrl+C"
            ]
        },
        "粘贴": {
            "method": "paste",
            "description": "粘贴内容",
            "steps": [
                "将光标移到目标位置",
                "按 Ctrl+V"
            ]
        },
        "剪切": {
            "method": "cut",
            "description": "剪切选中内容",
            "steps": [
                "先选中要剪切的内容",
                "按 Ctrl+X"
            ]
        },
        
        # 滚动操作
        "滚动": {
            "method": "scroll",
            "description": "滚动页面",
            "steps": [
                "移动鼠标到要滚动的区域",
                "滚动鼠标滚轮",
                "向上滚 = 向上滚动，向下滚 = 向下滚动"
            ]
        },
        
        # 系统操作
        "刷新": {
            "method": "refresh",
            "description": "刷新当前页面",
            "steps": [
                "按 F5",
                "或右键点击选择刷新"
            ]
        },
        "返回": {
            "method": "back",
            "description": "返回上一页",
            "steps": [
                "按 Alt+左箭头",
                "或点击浏览器后退按钮"
            ]
        }
    }
    
    # 应用特定操作
    APP_ACTIONS = {
        "word": {
            "新建文档": ["按 Ctrl+N", "或点击文件菜单中的新建"],
            "加粗": ["按 Ctrl+B", "或点击开始菜单的B按钮"],
            "斜体": ["按 Ctrl+I", "或点击开始菜单的I按钮"],
            "下划线": ["按 Ctrl+U", "或点击开始菜单的U按钮"],
            "居中对齐": ["按 Ctrl+E", "或点击开始菜单的对齐按钮"],
            "插入图片": ["点击插入菜单", "点击图片", "选择图片文件", "点击插入"],
            "打印": ["按 Ctrl+P", "或点击文件菜单中的打印"]
        },
        "excel": {
            "求和": ["点击公式菜单", "点击自动求和", "选择求和区域", "按 Enter"],
            "排序": ["选中数据区域", "点击数据菜单", "点击排序", "选择排序方式"],
            "筛选": ["点击数据菜单", "点击筛选", "点击列标题的下拉箭头", "选择筛选条件"]
        },
        "浏览器": {
            "新建标签页": ["按 Ctrl+T", "或点击标签栏的+号"],
            "关闭标签页": ["按 Ctrl+W", "或点击标签上的X"],
            "刷新页面": ["按 F5", "或点击地址栏旁的刷新按钮"],
            "后退": ["按 Alt+左箭头", "或点击后退按钮"],
            "前进": ["按 Alt+右箭头", "或点击前进按钮"],
            "书签": ["按 Ctrl+D", "或点击地址栏旁的五角星"],
            "历史记录": ["按 Ctrl+H", "或点击菜单中的历史记录"]
        },
        "记事本": {
            "新建": ["按 Ctrl+N"],
            "打开": ["按 Ctrl+O"],
            "保存": ["按 Ctrl+S"],
            "查找": ["按 Ctrl+F"],
            "替换": ["按 Ctrl+H"],
            "全选": ["按 Ctrl+A"]
        }
    }
    
    @classmethod
    def get_action(cls, action_name: str) -> dict:
        """获取操作的详细说明"""
        action_name = action_name.lower()
        
        # 直接匹配
        if action_name in cls.BASIC_ACTIONS:
            return cls.BASIC_ACTIONS[action_name]
        
        # 模糊匹配
        for key, value in cls.BASIC_ACTIONS.items():
            if key in action_name or action_name in key:
                return value
        
        return {"method": "unknown", "description": "无法识别的操作"}
    
    @classmethod
    def get_app_action(cls, app: str, action: str) -> list:
        """获取应用特定的操作步骤"""
        app = app.lower()
        
        # 检查应用是否在映射中
        if app in cls.APP_ACTIONS:
            app_actions = cls.APP_ACTIONS[app]
            
            # 直接匹配
            if action in app_actions:
                return app_actions[action]
            
            # 模糊匹配
            for key, value in app_actions.items():
                if key in action or action in key:
                    return value
        
        return []
    
    @classmethod
    def get_all_actions(cls) -> dict:
        """获取所有基础操作"""
        return cls.BASIC_ACTIONS
    
    @classmethod
    def get_all_app_actions(cls) -> dict:
        """获取所有应用特定操作"""
        return cls.APP_ACTIONS
    
    @classmethod
    def add_action(cls, action_name: str, method: str, description: str, steps: list):
        """添加新的基础操作"""
        cls.BASIC_ACTIONS[action_name] = {
            "method": method,
            "description": description,
            "steps": steps
        }
    
    @classmethod
    def add_app_action(cls, app: str, action: str, steps: list):
        """添加应用特定操作"""
        app = app.lower()
        if app not in cls.APP_ACTIONS:
            cls.APP_ACTIONS[app] = {}
        cls.APP_ACTIONS[app][action] = steps


class ActionExecutor:
    """执行具体的键鼠动作"""
    
    def __init__(self, mouse_controller):
        self.mouse = mouse_controller
    
    def execute(self, action_type: str, params: dict) -> dict:
        """执行动作"""
        try:
            if action_type == "click":
                x = params.get("x")
                y = params.get("y")
                if x is not None and y is not None:
                    self.mouse.click(int(x), int(y))
                else:
                    self.mouse.click()
                return {"success": True, "message": f"点击 ({x}, {y})"}
            
            elif action_type == "right_click":
                x = params.get("x")
                y = params.get("y")
                if x is not None and y is not None:
                    self.mouse.right_click(int(x), int(y))
                else:
                    self.mouse.right_click()
                return {"success": True, "message": f"右键点击 ({x}, {y})"}
            
            elif action_type == "double_click":
                x = params.get("x")
                y = params.get("y")
                if x is not None and y is not None:
                    self.mouse.double_click(int(x), int(y))
                else:
                    self.mouse.double_click()
                return {"success": True, "message": f"双击 ({x}, {y})"}
            
            elif action_type == "type":
                text = params.get("text", "")
                self.mouse.type_text(text)
                return {"success": True, "message": f"输入: {text}"}
            
            elif action_type == "press":
                key = params.get("key", "")
                self.mouse.press_key(key)
                return {"success": True, "message": f"按键: {key}"}
            
            elif action_type == "hotkey":
                keys = params.get("keys", [])
                if keys:
                    self.mouse.hotkey(*keys)
                return {"success": True, "message": f"组合键: {'+'.join(keys)}"}
            
            elif action_type == "scroll":
                lines = params.get("lines", 3)
                self.mouse.scroll(int(lines))
                return {"success": True, "message": f"滚动: {lines}"}
            
            elif action_type == "launch":
                software = params.get("software", "")
                from control.software_launcher import SoftwareLauncher
                launcher = SoftwareLauncher()
                success = launcher.launch(software)
                return {"success": success, "message": f"打开: {software}"}
            
            elif action_type == "close_window":
                self.mouse.hotkey("alt", "f4")
                return {"success": True, "message": "关闭窗口"}
            
            elif action_type == "minimize":
                self.mouse.hotkey("win", "d")
                return {"success": True, "message": "最小化"}
            
            elif action_type == "maximize":
                self.mouse.hotkey("win", "up")
                return {"success": True, "message": "最大化"}
            
            elif action_type == "switch_window":
                self.mouse.hotkey("alt", "tab")
                return {"success": True, "message": "切换窗口"}
            
            elif action_type == "save":
                self.mouse.hotkey("ctrl", "s")
                return {"success": True, "message": "保存"}
            
            elif action_type == "copy":
                self.mouse.hotkey("ctrl", "c")
                return {"success": True, "message": "复制"}
            
            elif action_type == "paste":
                self.mouse.hotkey("ctrl", "v")
                return {"success": True, "message": "粘贴"}
            
            elif action_type == "cut":
                self.mouse.hotkey("ctrl", "x")
                return {"success": True, "message": "剪切"}
            
            elif action_type == "refresh":
                self.mouse.press_key("f5")
                return {"success": True, "message": "刷新"}
            
            elif action_type == "back":
                self.mouse.hotkey("alt", "left")
                return {"success": True, "message": "返回"}
            
            else:
                return {"success": False, "error": f"未知的动作类型: {action_type}"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
