# learning/fixed_whisper.py
"""
Whisper 兼容层 - 解决 Python 3.13 的导入问题
"""
import sys
import warnings

# 尝试导入 whisper，如果失败则提供模拟版本
try:
    import whisper
    HAS_WHISPER = True
except ImportError:
    HAS_WHISPER = False
    warnings.warn("whisper 未安装，视频学习功能将受限")
    
    # 创建模拟的 whisper 模块
    class MockWhisper:
        @staticmethod
        def load_model(*args, **kwargs):
            print("⚠️ whisper 未安装，无法加载模型")
            return None
    
    whisper = MockWhisper()

def get_whisper():
    """获取 whisper 模块"""
    return whisper

def is_available():
    """检查 whisper 是否可用"""
    return HAS_WHISPER