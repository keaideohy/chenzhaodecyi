# 自动学习插件
import os
import json
import asyncio
from typing import Dict, List, Optional, Any
from plugin_base import SoftwarePlugin

class AutoLearnPlugin(SoftwarePlugin):
    """自动学习插件 - 自动识别和学习软件"""
    
    def __init__(self):
        self.learned_software = {}
        self.software_patterns = {}
        self.load_learned_data()
    
    @property
    def name(self) -> str:
        return "AutoLearn"
    
    @property
    def aliases(self) -> List[str]:
        return ["自动学习", "AutoLearn", "智能识别"]
    
    @property
    def supported_extensions(self) -> List[str]:
        return [".exe", ".lnk", ".app"]
    
    def can_handle(self, instruction: str) -> bool:
        """判断是否能处理该指令"""
        # 检查是否包含学习关键词
        learn_keywords = ["学习", "认识", "了解", "识别", "分析"]
        return any(keyword in instruction for keyword in learn_keywords)
    
    async def execute(self, instruction: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行指令"""
        # 提取软件名称
        software_name = self._extract_software_name(instruction)
        
        if not software_name:
            return {
                "success": False,
                "error": "无法从指令中提取软件名称"
            }
        
        # 学习软件
        result = await self._learn_software(software_name, context)
        
        return result
    
    def _extract_software_name(self, instruction: str) -> Optional[str]:
        """从指令中提取软件名称"""
        # 移除学习相关关键词
        learn_keywords = ["学习", "认识", "了解", "识别", "分析", "如何", "怎么", "使用"]
        clean_instruction = instruction
        
        for keyword in learn_keywords:
            clean_instruction = clean_instruction.replace(keyword, "")
        
        # 清理空格和标点
        clean_instruction = clean_instruction.strip(" ，。！？、")
        
        return clean_instruction if clean_instruction else None
    
    async def _learn_software(self, software_name: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """学习软件"""
        print(f"\n{'='*60}")
        print(f"🧠 开始学习软件: {software_name}")
        print(f"{'='*60}")
        
        # 1. 查找软件路径
        software_path = await self._find_software_path(software_name)
        
        if not software_path:
            return {
                "success": False,
                "error": f"找不到软件: {software_name}"
            }
        
        print(f"✅ 找到软件路径: {software_path}")
        
        # 2. 分析软件特征
        features = await self._analyze_software_features(software_name, software_path)
        
        # 3. 生成软件知识
        knowledge = self._generate_software_knowledge(software_name, software_path, features)
        
        # 4. 保存学习结果
        self._save_learned_software(software_name, knowledge)
        
        print(f"\n{'='*60}")
        print(f"✅ 学习完成！")
        print(f"{'='*60}")
        print(f"软件名称: {software_name}")
        print(f"软件路径: {software_path}")
        print(f"识别特征: {len(features)} 个")
        print(f"操作建议: {len(knowledge.get('operations', []))} 条")
        
        return {
            "success": True,
            "software": software_name,
            "path": software_path,
            "features": features,
            "knowledge": knowledge
        }
    
    async def _find_software_path(self, software_name: str) -> Optional[str]:
        """查找软件路径"""
        # 常见安装路径
        search_paths = [
            rf"C:\Program Files\{software_name}\{software_name}.exe",
            rf"C:\Program Files (x86)\{software_name}\{software_name}.exe",
            rf"C:\Program Files\{software_name}\*.exe",
            rf"C:\Program Files (x86)\{software_name}\*.exe",
            rf"%APPDATA%\Microsoft\Windows\Start Menu\Programs\{software_name}\*.lnk",
            rf"%LOCALAPPDATA%\{software_name}\*.exe",
        ]
        
        import glob
        for pattern in search_paths:
            expanded_pattern = os.path.expandvars(pattern)
            matches = glob.glob(expanded_pattern)
            if matches:
                return matches[0]
        
        return None
    
    async def _analyze_software_features(self, software_name: str, software_path: str) -> Dict[str, Any]:
        """分析软件特征"""
        features = {
            "name": software_name,
            "path": software_path,
            "type": self._detect_software_type(software_name),
            "common_operations": self._get_common_operations(software_name),
            "ui_elements": self._get_ui_elements(software_name),
            "shortcuts": self._get_shortcuts(software_name)
        }
        
        return features
    
    def _detect_software_type(self, software_name: str) -> str:
        """检测软件类型"""
        software_lower = software_name.lower()
        
        type_mapping = {
            "浏览器": ["chrome", "firefox", "edge", "safari", "browser"],
            "办公软件": ["word", "excel", "powerpoint", "wps", "office"],
            "媒体播放": ["vlc", "potplayer", "qq音乐", "网易云音乐", "douyin"],
            "开发工具": ["vscode", "pycharm", "idea", "git"],
            "聊天工具": ["qq", "wechat", "telegram", "slack"],
            "设计工具": ["photoshop", "illustrator", "figma", "sketch"],
        }
        
        for software_type, keywords in type_mapping.items():
            if any(keyword in software_lower for keyword in keywords):
                return software_type
        
        return "通用软件"
    
    def _get_common_operations(self, software_name: str) -> List[str]:
        """获取常见操作"""
        operations = []
        software_type = self._detect_software_type(software_name)
        
        type_operations = {
            "浏览器": ["打开网页", "搜索", "新建标签页", "书签", "历史记录"],
            "办公软件": ["新建文档", "打开文件", "保存", "编辑", "格式调整"],
            "媒体播放": ["播放", "暂停", "音量调节", "全屏", "播放列表"],
            "通用软件": ["启动", "关闭", "最小化", "最大化", "设置"]
        }
        
        return type_operations.get(software_type, type_operations["通用软件"])
    
    def _get_ui_elements(self, software_name: str) -> List[str]:
        """获取UI元素"""
        software_type = self._detect_software_type(software_name)
        
        type_elements = {
            "浏览器": ["地址栏", "搜索框", "标签页", "菜单", "工具栏"],
            "办公软件": ["菜单栏", "工具栏", "编辑区", "状态栏", "格式工具"],
            "媒体播放": ["播放控制", "进度条", "音量控制", "播放列表", "全屏按钮"],
            "通用软件": ["菜单", "按钮", "输入框", "窗口", "对话框"]
        }
        
        return type_elements.get(software_type, type_elements["通用软件"])
    
    def _get_shortcuts(self, software_name: str) -> Dict[str, str]:
        """获取快捷键"""
        software_type = self._detect_software_type(software_name)
        
        type_shortcuts = {
            "浏览器": {
                "Ctrl+T": "新建标签页",
                "Ctrl+W": "关闭标签页",
                "Ctrl+L": "定位地址栏",
                "F5": "刷新"
            },
            "办公软件": {
                "Ctrl+N": "新建",
                "Ctrl+O": "打开",
                "Ctrl+S": "保存",
                "Ctrl+Z": "撤销"
            },
            "媒体播放": {
                "Space": "播放/暂停",
                "F": "全屏",
                "M": "静音",
                "Esc": "退出全屏"
            },
            "通用软件": {
                "Alt+F4": "关闭",
                "Alt+Tab": "切换窗口",
                "Win+D": "显示桌面",
                "Ctrl+C": "复制"
            }
        }
        
        return type_shortcuts.get(software_type, type_shortcuts["通用软件"])
    
    def _generate_software_knowledge(self, software_name: str, software_path: str, features: Dict[str, Any]) -> Dict[str, Any]:
        """生成软件知识"""
        knowledge = {
            "name": software_name,
            "path": software_path,
            "type": features["type"],
            "operations": features["common_operations"],
            "ui_elements": features["ui_elements"],
            "shortcuts": features["shortcuts"],
            "aliases": self._generate_aliases(software_name),
            "launch_command": f'"{software_path}"'
        }
        
        return knowledge
    
    def _generate_aliases(self, software_name: str) -> List[str]:
        """生成别名"""
        aliases = [software_name.lower()]
        
        # 添加常见变体
        software_lower = software_name.lower()
        if " " in software_lower:
            # 如果有空格，添加无空格版本
            aliases.append(software_lower.replace(" ", ""))
        
        return aliases
    
    def _save_learned_software(self, software_name: str, knowledge: Dict[str, Any]):
        """保存学习结果"""
        self.learned_software[software_name.lower()] = knowledge
        
        # 保存到文件
        try:
            data_dir = os.path.join(os.path.dirname(__file__), "data")
            os.makedirs(data_dir, exist_ok=True)
            
            data_file = os.path.join(data_dir, "learned_software.json")
            
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(self.learned_software, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 已保存学习数据到: {data_file}")
        except Exception as e:
            print(f"❌ 保存学习数据失败: {e}")
    
    def load_learned_data(self):
        """加载学习数据"""
        try:
            data_file = os.path.join(os.path.dirname(__file__), "data", "learned_software.json")
            
            if os.path.exists(data_file):
                with open(data_file, 'r', encoding='utf-8') as f:
                    self.learned_software = json.load(f)
                
                print(f"✅ 已加载 {len(self.learned_software)} 个软件的学习数据")
        except Exception as e:
            print(f"❌ 加载学习数据失败: {e}")
    
    def get_help(self) -> str:
        """获取帮助信息"""
        return """
自动学习插件功能：
- 自动识别和学习新软件
- 分析软件特征和操作
- 生成软件知识库
- 支持多种软件类型

使用方法：
- "学习 [软件名]" - 学习新软件
- "认识 [软件名]" - 了解软件
- "识别 [软件名]" - 识别软件

示例：
- "学习 抖音"
- "认识 VSCode"
- "识别 微信"
        """
    
    def get_launch_commands(self) -> List[str]:
        """获取启动命令"""
        commands = []
        for software_name, knowledge in self.learned_software.items():
            commands.append(knowledge.get("launch_command", ""))
        return commands
    
    def get_ui_elements(self) -> Dict[str, Any]:
        """获取UI元素信息"""
        elements = {}
        for software_name, knowledge in self.learned_software.items():
            elements[software_name] = knowledge.get("ui_elements", [])
        return elements