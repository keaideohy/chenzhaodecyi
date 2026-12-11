# core/deepseek_controller.py
"""
DeepSeek 控制器 - 让AI真正控制电脑
"""
import re
import time
from typing import Dict, List

class DeepSeekController:
    def __init__(self, api_manager, mouse, launcher, window_manager):
        self.api = api_manager
        self.mouse = mouse
        self.launcher = launcher
        self.window = window_manager
        
    async def execute(self, instruction: str) -> Dict:
        """
        让 DeepSeek 直接输出控制命令，我们执行
        """
        print(f"🤖 让 DeepSeek 控制电脑: {instruction}")
        
        # 1. 获取屏幕信息（让AI知道当前状态）
        screen_info = self._get_screen_info()
        
        # 2. 构建提示词，让AI输出控制命令
        prompt = f"""
你是一个可以直接控制Windows电脑的AI助手。

【当前屏幕信息】
{screen_info}

【可用的控制命令】
1. 打开软件: OPEN("软件名")
   例如: OPEN("notepad")  # 打开记事本
         OPEN("winword")   # 打开Word
         OPEN("chrome")    # 打开浏览器

2. 移动鼠标: MOVE(x, y)
   例如: MOVE(500, 300)  # 移动鼠标到坐标

3. 点击: CLICK(x, y) 或 CLICK()
   例如: CLICK(800, 400)  # 点击指定位置
         CLICK()          # 点击当前位置

4. 输入文字: TYPE("文字内容")
   例如: TYPE("你好世界")

5. 按键: PRESS("键名")
   例如: PRESS("enter")  # 按回车
         PRESS("tab")    # 按Tab

6. 组合键: HOTKEY("键1", "键2")
   例如: HOTKEY("ctrl", "s")  # 保存
         HOTKEY("ctrl", "c")   # 复制

7. 等待: WAIT(秒数)
   例如: WAIT(2)  # 等待2秒

8. 滚动: SCROLL(行数)
   例如: SCROLL(-3)  # 向下滚动3行

【用户指令】
{instruction}

【要求】
请直接输出控制命令序列，每行一个命令，不要有其他解释。
如果用户指令是打开抖音，你应该输出：
OPEN("chrome")
WAIT(2)
TYPE("douyin.com")
PRESS("enter")

开始输出命令：
"""
        
        # 3. 调用DeepSeek API
        response = await self.api.call_api(prompt)
        
        if not response.get('success'):
            return {"success": False, "error": "AI思考失败"}
        
        # 4. 解析并执行命令
        commands = self._parse_commands(response['result'])
        print(f"\n📋 AI生成的命令序列:")
        for i, cmd in enumerate(commands, 1):
            print(f"  {i}. {cmd}")
        
        # 5. 执行命令
        results = []
        for cmd in commands:
            result = await self._execute_command(cmd)
            results.append(result)
            if not result.get('success'):
                print(f"⚠️ 命令执行失败: {result.get('error')}")
                break
        
        return {
            "success": all(r.get('success') for r in results),
            "commands": commands,
            "results": results
        }
    
    def _get_screen_info(self) -> str:
        """获取屏幕信息"""
        width, height = self.mouse.get_screen_size()
        pos = self.mouse.get_position()
        
        # 获取当前活动窗口
        active = self.window.get_active_window()
        window_info = f"当前窗口: {active.get('title', '未知')}" if active else "无活动窗口"
        
        return f"""
屏幕尺寸: {width}x{height}
鼠标位置: ({pos[0]}, {pos[1]})
{window_info}
"""
    
    def _parse_commands(self, text: str) -> List[str]:
        """解析AI输出的命令"""
        commands = []
        for line in text.strip().split('\n'):
            line = line.strip()
            # 过滤空行和注释
            if line and not line.startswith('#') and not line.startswith('//'):
                # 检查是否是有效命令（支持大小写）
                line_upper = line.upper()
                if any(line_upper.startswith(cmd) for cmd in ['OPEN', 'MOVE', 'CLICK', 'TYPE', 'PRESS', 'HOTKEY', 'WAIT', 'SCROLL']):
                    commands.append(line)
        return commands
    
    async def _execute_command(self, command: str) -> Dict:
        """执行单个命令"""
        cmd_lower = command.lower()
        
        try:
            # OPEN("软件名")
            if cmd_lower.startswith('open'):
                match = re.search(r'open\s*\(\s*["\']([^"\']+)["\']\s*\)', cmd_lower)
                if match:
                    software = match.group(1)
                    success = self.launcher.launch(software)
                    return {"success": success, "command": command, "result": f"打开{software}"}
                return {"success": False, "error": "命令格式错误: OPEN(\"软件名\")"}
            
            # MOVE(x, y)
            if cmd_lower.startswith('move'):
                nums = re.findall(r'\d+', command)
                if len(nums) >= 2:
                    x, y = int(nums[0]), int(nums[1])
                    self.mouse.move_to(x, y)
                    return {"success": True, "command": command, "result": f"移动到({x},{y})"}
                return {"success": False, "error": "命令格式错误: MOVE(x, y)"}
            
            # CLICK(x, y) 或 CLICK()
            if cmd_lower.startswith('click'):
                nums = re.findall(r'\d+', command)
                if len(nums) >= 2:
                    x, y = int(nums[0]), int(nums[1])
                    self.mouse.click(x, y)
                    return {"success": True, "command": command, "result": f"点击({x},{y})"}
                else:
                    self.mouse.click()
                    return {"success": True, "command": command, "result": "点击当前位置"}
            
            # TYPE("文字")
            if cmd_lower.startswith('type'):
                match = re.search(r'type\s*\(\s*["\']([^"\']+)["\']\s*\)', command, re.IGNORECASE)
                if match:
                    text = match.group(1)
                    self.mouse.type_text(text)
                    return {"success": True, "command": command, "result": f"输入: {text}"}
                return {"success": False, "error": "命令格式错误: TYPE(\"文字\")"}
            
            # PRESS("键名")
            if cmd_lower.startswith('press'):
                match = re.search(r'press\s*\(\s*["\']([^"\']+)["\']\s*\)', command)
                if match:
                    key = match.group(1)
                    self.mouse.press_key(key)
                    return {"success": True, "command": command, "result": f"按键: {key}"}
                return {"success": False, "error": "命令格式错误: PRESS(\"键名\")"}
            
            # HOTKEY("键1", "键2")
            if cmd_lower.startswith('hotkey'):
                keys = re.findall(r'["\']([^"\']+)["\']', command)
                if keys:
                    self.mouse.hotkey(*keys)
                    return {"success": True, "command": command, "result": f"组合键: {'+'.join(keys)}"}
                return {"success": False, "error": "命令格式错误: HOTKEY(\"键1\", \"键2\")"}
            
            # WAIT(秒数)
            if cmd_lower.startswith('wait'):
                nums = re.findall(r'\d+', command)
                if nums:
                    seconds = float(nums[0])
                    time.sleep(seconds)
                    return {"success": True, "command": command, "result": f"等待{seconds}秒"}
                return {"success": False, "error": "命令格式错误: WAIT(秒数)"}
            
            # SCROLL(行数)
            if cmd_lower.startswith('scroll'):
                nums = re.findall(r'-?\d+', command)
                if nums:
                    lines = int(nums[0])
                    self.mouse.scroll(lines)
                    return {"success": True, "command": command, "result": f"滚动{lines}行"}
                return {"success": False, "error": "命令格式错误: SCROLL(行数)"}
            
            else:
                return {"success": False, "error": f"未知命令: {command}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}