# memory/conversation_memory.py
"""
对话记忆管理器 - 让AI记住整个对话历史
"""
import time
import json
import sqlite3
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

class ConversationMemory:
    """
    对话记忆管理器
    - 短期记忆：当前对话的完整上下文
    - 长期记忆：历史对话的摘要和关键信息
    """
    
    def __init__(self, user_id: str, db_path: str = "./data/conversations.db"):
        self.user_id = user_id
        self.db_path = db_path
        
        # 短期记忆（当前对话）
        self.short_term = []
        self.session_id = int(time.time())
        self.session_start = datetime.now()
        
        # 初始化数据库
        self._init_database()
        
        print(f"💬 对话记忆系统初始化，用户: {user_id}")
    
    def _init_database(self):
        """初始化SQLite数据库"""
        import sqlite3
        import os
        
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 对话历史表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                session_id INTEGER,
                role TEXT,  -- 'user' 或 'assistant'
                message TEXT,
                timestamp REAL,
                created_at TIMESTAMP
            )
        ''')
        
        # 对话摘要表（用于快速回顾）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                session_id INTEGER,
                summary TEXT,
                start_time REAL,
                end_time REAL,
                message_count INTEGER,
                topics TEXT,
                created_at TIMESTAMP
            )
        ''')
        
        # 重要信息表（用户提到的关键信息）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS important_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                info_type TEXT,  -- 'name', 'preference', 'fact', etc.
                info_key TEXT,
                info_value TEXT,
                context TEXT,
                mentioned_at REAL,
                confidence REAL,
                created_at TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user_message(self, message: str):
        """添加用户消息到记忆"""
        self.short_term.append({
            "role": "user",
            "content": message,
            "timestamp": time.time()
        })
        
        self._save_to_db("user", message)
        
        # 尝试提取重要信息
        self._extract_important_info(message)
    
    def add_assistant_message(self, message: str):
        """添加AI回复到记忆"""
        self.short_term.append({
            "role": "assistant",
            "content": message,
            "timestamp": time.time()
        })
        
        self._save_to_db("assistant", message)
    
    def _save_to_db(self, role: str, message: str):
        """保存到数据库"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO conversations (user_id, session_id, role, message, timestamp, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (self.user_id, self.session_id, role, message, time.time(), datetime.now()))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"保存对话失败: {e}")
    
    def get_conversation_history(self, limit: int = 50) -> List[Dict]:
        """获取最近的对话历史"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT role, message, timestamp FROM conversations
                WHERE user_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (self.user_id, limit))
            
            rows = cursor.fetchall()
            conn.close()
            
            history = []
            for row in reversed(rows):  # 反转成时间正序
                history.append({
                    "role": row[0],
                    "content": row[1],
                    "timestamp": row[2]
                })
            
            return history
        except:
            return self.short_term[-limit:]
    
    def get_current_session_history(self) -> List[Dict]:
        """获取当前对话的所有内容"""
        return self.short_term
    
    def get_conversation_context(self, max_messages: int = 10) -> str:
        """获取格式化的对话上下文（用于提示词）"""
        recent = self.short_term[-max_messages:] if len(self.short_term) > max_messages else self.short_term
        
        context = ""
        for msg in recent:
            role = "用户" if msg["role"] == "user" else "AI"
            context += f"{role}: {msg['content']}\n"
        
        return context
    
    def get_conversation_summary(self) -> str:
        """生成当前对话的摘要"""
        if len(self.short_term) < 2:
            return "对话刚开始"
        
        # 取前几条和后几条
        start_msgs = self.short_term[:3]
        end_msgs = self.short_term[-3:]
        
        summary = f"对话共 {len(self.short_term)} 条消息"
        if start_msgs:
            summary += f"，开始于: {start_msgs[0]['content'][:50]}..."
        if end_msgs:
            summary += f"，最近: {end_msgs[-1]['content'][:50]}..."
        
        return summary
    
    def _extract_important_info(self, message: str):
        """从用户消息中提取重要信息"""
        import re
        
        # 提取名字
        name_match = re.search(r'我叫(\w+)|我是(\w+)|名字是(\w+)', message)
        if name_match:
            name = name_match.group(1) or name_match.group(2) or name_match.group(3)
            self.save_important_info("user_name", name, message)
        
        # 提取偏好
        like_match = re.search(r'我喜欢(\w+)|我爱(\w+)|偏好(\w+)', message)
        if like_match:
            preference = like_match.group(1) or like_match.group(2) or like_match.group(3)
            self.save_important_info("preference", preference, message)
    
    def save_important_info(self, key: str, value: str, context: str = ""):
        """保存重要信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 检查是否已存在
            cursor.execute('''
                SELECT id FROM important_info
                WHERE user_id = ? AND info_key = ? AND info_value = ?
            ''', (self.user_id, key, value))
            
            if cursor.fetchone():
                # 更新置信度
                cursor.execute('''
                    UPDATE important_info
                    SET confidence = confidence + 0.1,
                        mentioned_at = ?,
                        context = ?
                    WHERE user_id = ? AND info_key = ? AND info_value = ?
                ''', (time.time(), context, self.user_id, key, value))
            else:
                # 新增
                cursor.execute('''
                    INSERT INTO important_info (user_id, info_type, info_key, info_value, context, mentioned_at, confidence, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (self.user_id, "user_info", key, value, context, time.time(), 0.5, datetime.now()))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"保存重要信息失败: {e}")
    
    def get_important_info(self, key: str = None) -> List[Dict]:
        """获取保存的重要信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if key:
                cursor.execute('''
                    SELECT info_key, info_value, context, confidence FROM important_info
                    WHERE user_id = ? AND info_key = ?
                    ORDER BY confidence DESC
                ''', (self.user_id, key))
            else:
                cursor.execute('''
                    SELECT info_key, info_value, context, confidence FROM important_info
                    WHERE user_id = ?
                    ORDER BY confidence DESC
                ''', (self.user_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [{"key": r[0], "value": r[1], "context": r[2], "confidence": r[3]} for r in rows]
        except:
            return []
    
    def end_session(self):
        """结束当前对话会话"""
        if not self.short_term:
            return
        
        # 生成会话摘要
        summary = self.get_conversation_summary()
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO conversation_summaries (user_id, session_id, summary, start_time, end_time, message_count, topics, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.user_id, 
                self.session_id, 
                summary,
                self.session_start.timestamp(),
                time.time(),
                len(self.short_term),
                "",
                datetime.now()
            ))
            conn.commit()
            conn.close()
        except:
            pass
        
        print(f"📝 对话会话结束，共 {len(self.short_term)} 条消息")
    
    def search_conversations(self, keyword: str, limit: int = 10) -> List[Dict]:
        """搜索历史对话"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT role, message, timestamp FROM conversations
                WHERE user_id = ? AND message LIKE ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (self.user_id, f'%{keyword}%', limit))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [{"role": r[0], "content": r[1], "time": r[2]} for r in rows]
        except:
            return []
    
    def clear_current_session(self):
        """清空当前对话（开始新对话）"""
        self.short_term = []
        self.session_id = int(time.time())
        self.session_start = datetime.now()
        print("🔄 开始新的对话")