# utils/config.py
# -*- coding: utf-8 -*-
import os
from dotenv import load_dotenv

class Config:
    """
    配置管理类
    """
    
    def __init__(self):
        # 加载环境变量
        load_dotenv()
        
        # API 配置
        self.deepseek_api_key = os.getenv('DEEPSEEK_API_KEY', '')
        self.openai_api_key = os.getenv('OPENAI_API_KEY', '')
        
        # 日志配置
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        
        # 其他配置
        self.data_dir = './data'
        self.logs_dir = './logs'
        self.temp_dir = './temp'
        
    def get(self, key, default=None):
        """
        获取配置值
        """
        return getattr(self, key, default)
    
    def set(self, key, value):
        """
        设置配置值
        """
        setattr(self, key, value)
