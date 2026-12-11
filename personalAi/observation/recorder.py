# observation/recorder.py
import time
import json
import threading
from typing import List, Dict, Any, Optional
from datetime import datetime
import pyautogui

class OperationRecorder:
    """
    操作记录器 - 实时记录用户的操作
    """
    
    def __init__(self, memory_system):
        self.memory = memory_system
        self.is_recording = False
        self.operations = []
        self.learned_tasks = []  # 存储学到的任务
        self.recording_thread = None
        self.last_mouse_pos = (0, 0)
        self.current_task = None
        self.task_start_time = None
        
    def start_recording(self):
        """开始记录操作"""
        self.is_recording = True
        self.operations = []
        self.last_mouse_pos = pyautogui.position()
        self.recording_thread = threading.Thread(target=self._record_loop)
        self.recording_thread.daemon = True
        self.recording_thread.start()
        print("🎥 开始记录您的操作...")
        print("💡 提示: 执行您想让AI学习的操作，完成后输入'结束学习'")
    
    def stop_recording(self):
        """停止记录"""
        self.is_recording = False
        if self.recording_thread:
            self.recording_thread.join(timeout=2)
        
        # 分析并学习记录的操作
        learned_tasks = self._analyze_and_learn()
        
        print(f"✅ 记录完成，共 {len(self.operations)} 步操作")
        if learned_tasks:
            print(f"📚 学到了 {len(learned_tasks)} 个新任务!")
            for task in learned_tasks:
                print(f"  • {task['description']}")
        
        return self.operations
    
    def _record_loop(self):
        """记录循环"""
        while self.is_recording:
            try:
                current_pos = pyautogui.position()
                current_time = time.time()
                
                # 记录鼠标移动（如果移动超过阈值）
                distance = ((current_pos.x - self.last_mouse_pos[0]) ** 2 + 
                          (current_pos.y - self.last_mouse_pos[1]) ** 2) ** 0.5
                if distance > 10:
                    self.operations.append({
                        "type": "mouse_move",
                        "from": (self.last_mouse_pos[0], self.last_mouse_pos[1]),
                        "to": (current_pos.x, current_pos.y),
                        "timestamp": current_time
                    })
                    self.last_mouse_pos = (current_pos.x, current_pos.y)
                
                time.sleep(0.1)
            except:
                break
    
    def record_click(self, target: str, button: str = "left"):
        """记录点击操作"""
        pos = pyautogui.position()
        # 尝试获取点击位置的文字
        try:
            import pyperclip
            old_clip = pyperclip.paste()
            pyautogui.hotkey('ctrl', 'c')
            time.sleep(0.1)
            clicked_text = pyperclip.paste()
            pyperclip.copy(old_clip)
        except:
            clicked_text = ""
        
        operation = {
            "type": "click",
            "target": target,
            "button": button,
            "position": (pos.x, pos.y),
            "text": clicked_text,
            "timestamp": time.time()
        }
        self.operations.append(operation)
        
        # 存入记忆
        self.memory.remember_habit(
            context=f"点击{target}",
            action={"type": "click", "target": target, "button": button}
        )
    
    def record_keyboard(self, text: str):
        """记录键盘输入"""
        operation = {
            "type": "keyboard",
            "text": text,
            "timestamp": time.time()
        }
        self.operations.append(operation)
        
        # 存入记忆
        self.memory.remember_habit(
            context="键盘输入",
            action={"type": "type", "text": text[:20]}
        )
    
    def record_launch(self, software: str):
        """记录启动软件"""
        operation = {
            "type": "launch",
            "software": software,
            "timestamp": time.time()
        }
        self.operations.append(operation)
        
        # 存入记忆
        self.memory.remember_habit(
            context=f"启动{software}",
            action={"type": "launch", "software": software}
        )
    
    def record_task_start(self, task_description: str):
        """开始记录一个任务"""
        self.current_task = {
            "description": task_description,
            "start_time": time.time(),
            "operations": []
        }
        self.task_start_time = time.time()
        print(f"📝 开始记录任务: {task_description}")
    
    def record_task_end(self):
        """结束记录当前任务"""
        if self.current_task:
            self.current_task["end_time"] = time.time()
            self.current_task["duration"] = self.current_task["end_time"] - self.current_task["start_time"]
            self.current_task["operations"] = self.operations[-10:]  # 只保存最近的操作
            self.learned_tasks.append(self.current_task)
            print(f"✅ 任务记录完成: {self.current_task['description']}")
            self.current_task = None
    
    def _analyze_and_learn(self) -> List[Dict]:
        """分析记录的操作，学习新任务"""
        if len(self.operations) < 2:
            return []
        
        learned = []
        
        # 识别可能的任务序列
        sequences = self._extract_sequences()
        
        for seq in sequences:
            # 为序列生成描述
            description = self._generate_sequence_description(seq)
            
            # 创建可重用的任务模板
            task_template = {
                "description": description,
                "steps": seq,
                "learned_at": datetime.now().isoformat(),
                "use_count": 0
            }
            
            # 存入记忆
            self.memory.remember_habit(
                context=f"任务_{description}",
                action={"type": "task", "steps": seq}
            )
            
            learned.append(task_template)
        
        return learned
    
    def _extract_sequences(self) -> List[List[Dict]]:
        """提取操作序列"""
        if len(self.operations) < 2:
            return []
        
        sequences = []
        
        # 查找常见的操作模式
        for i in range(len(self.operations) - 1):
            # 检查连续的点击操作
            if (self.operations[i]["type"] == "click" and 
                self.operations[i+1]["type"] == "click"):
                sequences.append(self.operations[i:i+2])
            
            # 检查启动后输入
            if (i < len(self.operations) - 2 and
                self.operations[i]["type"] == "launch" and
                self.operations[i+1]["type"] == "keyboard"):
                sequences.append(self.operations[i:i+2])
            
            # 检查点击后输入
            if (self.operations[i]["type"] == "click" and
                i < len(self.operations) - 1 and
                self.operations[i+1]["type"] == "keyboard"):
                sequences.append(self.operations[i:i+2])
        
        return sequences
    
    def _generate_sequence_description(self, sequence: List[Dict]) -> str:
        """为操作序列生成描述"""
        descriptions = []
        
        for op in sequence:
            if op["type"] == "click":
                target = op.get("target", "未知目标")
                descriptions.append(f"点击{target}")
            elif op["type"] == "keyboard":
                text = op.get("text", "")
                descriptions.append(f"输入'{text[:10]}...'")
            elif op["type"] == "launch":
                software = op.get("software", "未知软件")
                descriptions.append(f"打开{software}")
            elif op["type"] == "mouse_move":
                descriptions.append("移动鼠标")
        
        return " -> ".join(descriptions)
    
    def record_task(self, instruction: str, result: Dict):
        """记录任务执行"""
        self.operations.append({
            "type": "task",
            "instruction": instruction,
            "success": result.get('success', False),
            "timestamp": time.time()
        })
        
        # 存入记忆
        self.memory.remember_habit(
            context=f"执行任务",
            action={"type": "task", "instruction": instruction[:50]}
        )
    
    def get_statistics(self) -> Dict:
        """获取记录统计"""
        if not self.operations:
            return {"message": "暂无记录"}
        
        type_count = {}
        for op in self.operations:
            op_type = op.get('type', 'unknown')
            type_count[op_type] = type_count.get(op_type, 0) + 1
        
        return {
            "total_operations": len(self.operations),
            "by_type": type_count,
            "learned_tasks": len(self.learned_tasks),
            "recording": self.is_recording
        }
    
    def get_learned_tasks(self) -> List[Dict]:
        """获取所有学到的任务"""
        return self.learned_tasks
    
    def export_recording(self, filepath: str = None):
        """导出记录到文件"""
        if not filepath:
            filepath = f"recording_{int(time.time())}.json"
        
        data = {
            "timestamp": datetime.now().isoformat(),
            "operations": self.operations,
            "learned_tasks": self.learned_tasks
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"📁 记录已导出到: {filepath}")
        return filepath