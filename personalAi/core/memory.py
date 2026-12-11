# core/memory.py
import os
import json
import time
import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime
import numpy as np

class MemorySystem:
    """
    记忆系统 - 存储用户习惯、操作经验、软件知识
    使用SQLite作为本地存储，后续可扩展为向量数据库
    """
    
    def __init__(self, user_id: str, db_path: str = "./data/memory.db"):
        self.user_id = user_id
        self.db_path = db_path
        self.short_term = []  # 短期记忆（当前会话）
        
        # 初始化数据库
        self._init_database()
        
        print(f"✅ 记忆系统初始化完成，用户: {user_id}")
    
    def _init_database(self):
        """初始化SQLite数据库"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 用户习惯表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                context TEXT,
                action TEXT,
                frequency INTEGER DEFAULT 1,
                last_used TIMESTAMP,
                created_at TIMESTAMP
            )
        ''')
        
        # 操作经验表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS experiences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                task TEXT,
                actions TEXT,
                success BOOLEAN,
                feedback TEXT,
                duration REAL,
                created_at TIMESTAMP
            )
        ''')
        
        # 软件知识表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS software_knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                software TEXT,
                element_type TEXT,
                element_text TEXT,
                element_function TEXT,
                position TEXT,
                shortcut TEXT,
                created_at TIMESTAMP
            )
        ''')
        
        # 操作模式表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                pattern_type TEXT,
                pattern_data TEXT,
                success_rate REAL,
                use_count INTEGER DEFAULT 1,
                created_at TIMESTAMP
            )
        ''')
        
        # 用户偏好表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                pref_key TEXT,
                pref_value TEXT,
                updated_at TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def remember_habit(self, context: str, action: Dict[str, Any]):
        """记住用户习惯"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 检查是否已存在相似习惯
        cursor.execute('''
            SELECT id, frequency FROM habits 
            WHERE user_id = ? AND context = ? AND action = ?
        ''', (self.user_id, context, json.dumps(action)))
        
        existing = cursor.fetchone()
        
        if existing:
            # 更新频率
            cursor.execute('''
                UPDATE habits 
                SET frequency = ?, last_used = ? 
                WHERE id = ?
            ''', (existing[1] + 1, datetime.now(), existing[0]))
        else:
            # 新增习惯
            cursor.execute('''
                INSERT INTO habits (user_id, context, action, frequency, last_used, created_at)
                VALUES (?, ?, ?, 1, ?, ?)
            ''', (self.user_id, context, json.dumps(action), datetime.now(), datetime.now()))
        
        conn.commit()
        conn.close()
        
        # 也存入短期记忆
        self.short_term.append({
            "type": "habit",
            "context": context,
            "action": action,
            "time": datetime.now()
        })
    
    def remember_experience(self, task: str, actions: List[Dict], success: bool, 
                           feedback: str = "", duration: float = 0):
        """记住操作经验"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO experiences (user_id, task, actions, success, feedback, duration, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (self.user_id, task, json.dumps(actions), success, feedback, duration, datetime.now()))
        
        conn.commit()
        conn.close()
        
        # 如果成功，尝试提取模式
        if success:
            self._extract_pattern(task, actions)
    
    def _extract_pattern(self, task: str, actions: List[Dict]):
        """从成功经验中提取模式"""
        pattern_type = self._categorize_task(task)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO patterns (user_id, pattern_type, pattern_data, success_rate, created_at)
            VALUES (?, ?, ?, 1.0, ?)
        ''', (self.user_id, pattern_type, json.dumps(actions), datetime.now()))
        
        conn.commit()
        conn.close()
    
    def _categorize_task(self, task: str) -> str:
        """任务分类"""
        task_lower = task.lower()
        if "打开" in task_lower or "启动" in task_lower:
            return "software_launch"
        elif "搜索" in task_lower or "查找" in task_lower:
            return "information_search"
        elif "保存" in task_lower:
            return "file_save"
        elif "复制" in task_lower or "粘贴" in task_lower:
            return "edit_operation"
        else:
            return "general"
    
    def remember_software_element(self, software: str, element: Dict[str, Any]):
        """记住软件界面元素"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO software_knowledge 
            (user_id, software, element_type, element_text, element_function, position, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            self.user_id, 
            software,
            element.get('type', 'unknown'),
            element.get('text', ''),
            element.get('function', ''),
            json.dumps(element.get('bbox', [])),
            datetime.now()
        ))
        
        conn.commit()
        conn.close()
    
    def search_habits(self, context: str, limit: int = 5) -> List[Dict]:
        """搜索相关习惯"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT context, action, frequency FROM habits
            WHERE user_id = ? AND context LIKE ?
            ORDER BY frequency DESC, last_used DESC
            LIMIT ?
        ''', (self.user_id, f'%{context}%', limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                "context": row[0],
                "action": json.loads(row[1]),
                "frequency": row[2]
            })
        
        conn.close()
        return results
    
    def search_experiences(self, task: str, success_only: bool = True, limit: int = 5) -> List[Dict]:
        """搜索相关经验"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if success_only:
            cursor.execute('''
                SELECT task, actions, success, duration FROM experiences
                WHERE user_id = ? AND task LIKE ? AND success = 1
                ORDER BY created_at DESC
                LIMIT ?
            ''', (self.user_id, f'%{task}%', limit))
        else:
            cursor.execute('''
                SELECT task, actions, success, duration FROM experiences
                WHERE user_id = ? AND task LIKE ?
                ORDER BY created_at DESC
                LIMIT ?
            ''', (self.user_id, f'%{task}%', limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                "task": row[0],
                "actions": json.loads(row[1]),
                "success": bool(row[2]),
                "duration": row[3]
            })
        
        conn.close()
        return results
    
    def search_software_elements(self, software: str, function_hint: str = None) -> List[Dict]:
        """搜索软件元素"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if function_hint:
            cursor.execute('''
                SELECT software, element_type, element_text, element_function, position
                FROM software_knowledge
                WHERE user_id = ? AND software = ? AND element_function LIKE ?
                ORDER BY created_at DESC
            ''', (self.user_id, software, f'%{function_hint}%'))
        else:
            cursor.execute('''
                SELECT software, element_type, element_text, element_function, position
                FROM software_knowledge
                WHERE user_id = ? AND software = ?
                ORDER BY created_at DESC
            ''', (self.user_id, software))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                "software": row[0],
                "type": row[1],
                "text": row[2],
                "function": row[3],
                "position": json.loads(row[4]) if row[4] else None
            })
        
        conn.close()
        return results
    
    def get_patterns(self, pattern_type: str = None) -> List[Dict]:
        """获取操作模式"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if pattern_type:
            cursor.execute('''
                SELECT pattern_type, pattern_data, success_rate, use_count, created_at
                FROM patterns
                WHERE user_id = ? AND pattern_type = ?
                ORDER BY success_rate DESC, use_count DESC
            ''', (self.user_id, pattern_type))
        else:
            cursor.execute('''
                SELECT pattern_type, pattern_data, success_rate, use_count, created_at
                FROM patterns
                WHERE user_id = ?
                ORDER BY success_rate DESC, use_count DESC
            ''', (self.user_id,))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                "type": row[0],
                "data": json.loads(row[1]) if row[1] else {},
                "success_rate": row[2],
                "use_count": row[3],
                "created_at": row[4]
            })
        
        conn.close()
        return results
    
    def get_statistics(self) -> Dict:
        """获取记忆统计"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        cursor.execute("SELECT COUNT(*) FROM habits WHERE user_id = ?", (self.user_id,))
        stats['habits'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM experiences WHERE user_id = ?", (self.user_id,))
        stats['experiences'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM software_knowledge WHERE user_id = ?", (self.user_id,))
        stats['software_knowledge'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM patterns WHERE user_id = ?", (self.user_id,))
        stats['patterns'] = cursor.fetchone()[0]
        
        conn.close()
        return stats

    def get_all_habits(self, limit: int = 50) -> List[Dict]:
        """获取所有习惯"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT context, action, frequency, last_used, created_at
            FROM habits
            WHERE user_id = ?
            ORDER BY frequency DESC, last_used DESC
            LIMIT ?
        ''', (self.user_id, limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                "context": row[0],
                "action": json.loads(row[1]) if row[1] else {},
                "frequency": row[2],
                "last_used": row[3],
                "created_at": row[4]
            })
        
        conn.close()
        return results
    
    def get_all_patterns(self, limit: int = 50) -> List[Dict]:
        """获取所有模式"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT pattern_type, pattern_data, success_rate, use_count, created_at
            FROM patterns
            WHERE user_id = ?
            ORDER BY success_rate DESC, use_count DESC
            LIMIT ?
        ''', (self.user_id, limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                "type": row[0],
                "data": json.loads(row[1]) if row[1] else {},
                "success_rate": row[2],
                "use_count": row[3],
                "created_at": row[4]
            })
        
        conn.close()
        return results
    
    def remember_workflow_preference(self, workflow_type: str, format_pref: str):
        """记住用户对工作流的偏好"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO preferences (user_id, pref_key, pref_value, updated_at)
            VALUES (?, ?, ?, ?)
        ''', (self.user_id, f"workflow_{workflow_type}", format_pref, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_preference(self, pref_key: str) -> Optional[str]:
        """获取用户偏好"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT pref_value FROM preferences
            WHERE user_id = ? AND pref_key = ?
        ''', (self.user_id, pref_key))
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
