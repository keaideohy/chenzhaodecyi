# -*- coding: utf-8 -*-
"""
探测器类型定义
"""
from enum import Enum

class ProbeType(Enum):
    """支持的探测器类型"""
    OPENAPI = 1      # REST API (OpenAPI/Swagger)
    GRAPHQL = 2     # GraphQL Schema
    GRPC = 3        # .proto 文件
    CLI = 4         # 命令行参数
    GUI = 5         # UI 元素树
    LOG = 6         # 执行日志反推
    WINDOWS = 7     # Windows 控件 (Win32 API)
    UIAUTOMATION = 8 # UI Automation API