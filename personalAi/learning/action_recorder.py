# learning/action_recorder.py
"""
操作录制器 - 记录用户操作，生成可重放的脚本
"""
import time
import json
import base64
import io
from typing import Dict, List, Optional, Callable
from datetime import datetime
from PIL import Image


class ActionRecorder:
    """
    操作录制器 - 记录用户操作并生成可重放的脚本
    """
    
    def __init__(self, mouse_controller=None, keyboard_controller=None):
        self.mouse = mouse_controller
        self.keyboard = keyboard_controller
        self.recording = False
        self.actions = []
        self.start_time = 0
        self.screenshot_callback = None
        self.on_action_callback = None
        
        # 录制配置
        self.config = {
            "capture_screenshots": True,  # 是否捕获截图
            "screenshot_interval": 1.0,   # 截图间隔（秒）
            "capture_window_info": True,  # 是否捕获窗口信息
            "min_action_interval": 0.1    # 最小动作间隔（秒）
        }
    
    def start_recording(self, name: str = "", description: str = "") -> Dict:
        """
        开始录制
        
        Args:
            name: 录制任务名称
            description: 录制任务描述
        
        Returns:
            录制会话信息
        """
        if self.recording:
            return {"success": False, "error": "已经在录制中"}
        
        self.recording = True
        self.actions = []
        self.start_time = time.time()
        
        session_info = {
            "name": name or f"录制_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "description": description,
            "start_time": self.start_time,
            "start_time_str": datetime.now().isoformat()
        }
        
        print(f"[REC] 开始录制: {session_info['name']}")
        print(f"[REC] 描述: {description or '无'}")
        print("[REC] 按 Ctrl+C 停止录制")
        
        return {"success": True, "session": session_info}
    
    def stop_recording(self) -> Dict:
        """
        停止录制，返回操作序列
        
        Returns:
            录制结果
        """
        if not self.recording:
            return {"success": False, "error": "没有正在进行的录制"}
        
        self.recording = False
        end_time = time.time()
        duration = end_time - self.start_time
        
        recording_data = {
            "name": f"录制_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "duration": duration,
            "duration_formatted": self._format_duration(duration),
            "action_count": len(self.actions),
            "actions": self.actions,
            "end_time": end_time,
            "end_time_str": datetime.now().isoformat()
        }
        
        print(f"[REC] 录制完成")
        print(f"[REC] 时长: {recording_data['duration_formatted']}")
        print(f"[REC] 动作数: {recording_data['action_count']}")
        
        return {"success": True, "recording": recording_data}
    
    def record_click(self, x: int, y: int, button: str = "left", 
                     window_info: Dict = None, screenshot: Image.Image = None):
        """
        记录点击操作
        
        Args:
            x, y: 点击坐标
            button: 鼠标按钮 (left/right/middle)
            window_info: 当前窗口信息
            screenshot: 点击时的屏幕截图
        """
        if not self.recording:
            return
        
        # 检查与上一个动作的时间间隔
        if self._should_skip_due_to_interval():
            return
        
        action = {
            "type": "click",
            "x": x,
            "y": y,
            "button": button,
            "timestamp": time.time() - self.start_time,
            "timestamp_absolute": time.time(),
            "window_info": window_info or self._get_current_window_info()
        }
        
        # 捕获点击区域的截图
        if self.config["capture_screenshots"] and screenshot:
            action["screenshot"] = self._capture_region(screenshot, x-50, y-50, 100, 100)
            action["screenshot_full"] = self._image_to_base64(screenshot) if screenshot else None
        
        self.actions.append(action)
        
        if self.on_action_callback:
            self.on_action_callback(action)
        
        print(f"[REC] 点击: ({x}, {y}) [{button}]")
    
    def record_double_click(self, x: int, y: int, button: str = "left",
                           window_info: Dict = None, screenshot: Image.Image = None):
        """记录双击操作"""
        if not self.recording:
            return
        
        if self._should_skip_due_to_interval():
            return
        
        action = {
            "type": "double_click",
            "x": x,
            "y": y,
            "button": button,
            "timestamp": time.time() - self.start_time,
            "timestamp_absolute": time.time(),
            "window_info": window_info or self._get_current_window_info()
        }
        
        if self.config["capture_screenshots"] and screenshot:
            action["screenshot"] = self._capture_region(screenshot, x-50, y-50, 100, 100)
        
        self.actions.append(action)
        print(f"[REC] 双击: ({x}, {y})")
    
    def record_type(self, text: str, window_info: Dict = None):
        """
        记录输入操作
        
        Args:
            text: 输入的文本
            window_info: 当前窗口信息
        """
        if not self.recording:
            return
        
        action = {
            "type": "type",
            "text": text,
            "text_length": len(text),
            "timestamp": time.time() - self.start_time,
            "timestamp_absolute": time.time(),
            "window_info": window_info or self._get_current_window_info()
        }
        
        self.actions.append(action)
        print(f"[REC] 输入: '{text[:30]}{'...' if len(text) > 30 else ''}'")
    
    def record_key_press(self, key: str, modifiers: List[str] = None, 
                        window_info: Dict = None):
        """
        记录按键操作
        
        Args:
            key: 按键
            modifiers: 修饰键 (ctrl, alt, shift等)
            window_info: 当前窗口信息
        """
        if not self.recording:
            return
        
        action = {
            "type": "key_press",
            "key": key,
            "modifiers": modifiers or [],
            "timestamp": time.time() - self.start_time,
            "timestamp_absolute": time.time(),
            "window_info": window_info or self._get_current_window_info()
        }
        
        self.actions.append(action)
        
        if modifiers:
            mod_str = "+".join(modifiers)
            print(f"[REC] 按键: {mod_str}+{key}")
        else:
            print(f"[REC] 按键: {key}")
    
    def record_scroll(self, x: int, y: int, direction: int, 
                     window_info: Dict = None):
        """
        记录滚动操作
        
        Args:
            x, y: 滚动位置
            direction: 滚动方向 (正数向上，负数向下)
            window_info: 当前窗口信息
        """
        if not self.recording:
            return
        
        action = {
            "type": "scroll",
            "x": x,
            "y": y,
            "direction": direction,
            "lines": abs(direction),
            "timestamp": time.time() - self.start_time,
            "timestamp_absolute": time.time(),
            "window_info": window_info or self._get_current_window_info()
        }
        
        self.actions.append(action)
        print(f"[REC] 滚动: ({x}, {y}) 方向: {'上' if direction > 0 else '下'}")
    
    def record_wait(self, duration: float, reason: str = ""):
        """
        记录等待操作
        
        Args:
            duration: 等待时长（秒）
            reason: 等待原因
        """
        if not self.recording:
            return
        
        action = {
            "type": "wait",
            "duration": duration,
            "reason": reason,
            "timestamp": time.time() - self.start_time,
            "timestamp_absolute": time.time()
        }
        
        self.actions.append(action)
        print(f"[REC] 等待: {duration}秒 ({reason})")
    
    def record_launch(self, software: str, success: bool = True):
        """
        记录启动软件操作
        
        Args:
            software: 软件名称
            success: 是否成功启动
        """
        if not self.recording:
            return
        
        action = {
            "type": "launch",
            "software": software,
            "success": success,
            "timestamp": time.time() - self.start_time,
            "timestamp_absolute": time.time()
        }
        
        self.actions.append(action)
        print(f"[REC] 启动: {software} {'成功' if success else '失败'}")
    
    def replay(self, actions: List[Dict], speed: float = 1.0, 
              interactive: bool = False) -> Dict:
        """
        重放操作序列
        
        Args:
            actions: 操作序列
            speed: 重放速度倍率 (1.0 = 原速)
            interactive: 是否交互式（每步都询问）
        
        Returns:
            重放结果
        """
        if not actions:
            return {"success": False, "error": "没有可重放的操作"}
        
        print(f"[REPLAY] 开始重放 {len(actions)} 个操作")
        print(f"[REPLAY] 速度: {speed}x")
        
        results = []
        last_timestamp = 0
        
        for i, action in enumerate(actions, 1):
            print(f"\n[REPLAY] 步骤 {i}/{len(actions)}: {action['type']}")
            
            if interactive:
                cont = input("执行此步骤？(y/n/skip): ")
                if cont.lower() == 'n':
                    break
                elif cont.lower() == 'skip':
                    continue
            
            # 计算等待时间
            current_timestamp = action['timestamp']
            wait_time = (current_timestamp - last_timestamp) / speed
            
            if wait_time > 0 and i > 1:
                print(f"[REPLAY] 等待 {wait_time:.2f}秒...")
                time.sleep(wait_time)
            
            # 执行动作
            result = self._execute_action(action)
            results.append({"step": i, "action": action['type'], "result": result})
            
            if not result.get('success'):
                print(f"[REPLAY] ⚠️ 步骤 {i} 执行失败: {result.get('error')}")
                if interactive:
                    cont = input("是否继续？(y/n): ")
                    if cont.lower() != 'y':
                        break
            
            last_timestamp = current_timestamp
        
        success_count = sum(1 for r in results if r['result'].get('success'))
        
        print(f"\n[REPLAY] 重放完成: {success_count}/{len(actions)} 成功")
        
        return {
            "success": success_count == len(actions),
            "completed": len(results),
            "total": len(actions),
            "success_count": success_count,
            "results": results
        }
    
    def _execute_action(self, action: Dict) -> Dict:
        """执行单个动作"""
        action_type = action.get('type')
        
        try:
            if action_type == 'click':
                if self.mouse:
                    self.mouse.click(action['x'], action['y'], button=action.get('button', 'left'))
                return {"success": True}
            
            elif action_type == 'double_click':
                if self.mouse:
                    self.mouse.double_click(action['x'], action['y'])
                return {"success": True}
            
            elif action_type == 'type':
                if self.keyboard:
                    self.keyboard.type_text(action['text'])
                return {"success": True}
            
            elif action_type == 'key_press':
                if self.keyboard:
                    if action.get('modifiers'):
                        self.keyboard.hotkey(*action['modifiers'], action['key'])
                    else:
                        self.keyboard.press_key(action['key'])
                return {"success": True}
            
            elif action_type == 'scroll':
                if self.mouse:
                    self.mouse.scroll(action['direction'], action['x'], action['y'])
                return {"success": True}
            
            elif action_type == 'wait':
                time.sleep(action['duration'])
                return {"success": True}
            
            elif action_type == 'launch':
                # 启动软件需要 launcher，这里只是记录
                return {"success": True, "note": "需要手动启动"}
            
            else:
                return {"success": False, "error": f"未知动作类型: {action_type}"}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def save_recording(self, filepath: str, recording_data: Dict = None) -> bool:
        """
        保存录制到文件
        
        Args:
            filepath: 保存路径
            recording_data: 录制数据（如果不提供，使用最后一次录制）
        
        Returns:
            是否成功
        """
        data = recording_data or {"actions": self.actions}
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"[REC] 录制已保存: {filepath}")
            return True
        except Exception as e:
            print(f"[REC] 保存失败: {e}")
            return False
    
    def load_recording(self, filepath: str) -> Dict:
        """
        从文件加载录制
        
        Args:
            filepath: 文件路径
        
        Returns:
            录制数据
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            print(f"[REC] 录制已加载: {filepath}")
            return {"success": True, "recording": data}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _should_skip_due_to_interval(self) -> bool:
        """检查是否应该因为时间间隔跳过"""
        if not self.actions:
            return False
        
        last_action_time = self.actions[-1]['timestamp_absolute']
        current_time = time.time()
        
        return (current_time - last_action_time) < self.config["min_action_interval"]
    
    def _get_current_window_info(self) -> Dict:
        """获取当前窗口信息"""
        # 这里可以实现获取当前活动窗口的信息
        return {
            "title": "未知",
            "class": "未知",
            "process": "未知"
        }
    
    def _capture_region(self, screenshot: Image.Image, x: int, y: int, 
                       width: int, height: int) -> str:
        """捕获屏幕区域并转为base64"""
        try:
            region = screenshot.crop((x, y, x + width, y + height))
            return self._image_to_base64(region)
        except:
            return None
    
    def _image_to_base64(self, image: Image.Image) -> str:
        """图片转base64"""
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode()
    
    def _format_duration(self, seconds: float) -> str:
        """格式化时长"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}分{secs}秒"
    
    def set_screenshot_callback(self, callback: Callable):
        """设置截图回调函数"""
        self.screenshot_callback = callback
    
    def set_on_action_callback(self, callback: Callable):
        """设置动作回调函数"""
        self.on_action_callback = callback
    
    def get_statistics(self) -> Dict:
        """获取录制统计信息"""
        if not self.recording and not self.actions:
            return {"status": "idle"}
        
        return {
            "status": "recording" if self.recording else "stopped",
            "action_count": len(self.actions),
            "duration": time.time() - self.start_time if self.recording else 0,
            "action_types": self._count_action_types()
        }
    
    def _count_action_types(self) -> Dict:
        """统计动作类型"""
        counts = {}
        for action in self.actions:
            action_type = action.get('type', 'unknown')
            counts[action_type] = counts.get(action_type, 0) + 1
        return counts
