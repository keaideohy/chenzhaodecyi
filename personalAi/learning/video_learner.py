# learning/video_learner.py
import os
import time
import tempfile
import asyncio
from typing import Dict, List, Optional
import json

# 尝试导入可选依赖
try:
    import yt_dlp
    YT_DLP_AVAILABLE = True
except ImportError:
    YT_DLP_AVAILABLE = False
    print("⚠️ yt-dlp 未安装，视频下载功能不可用")

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    print("⚠️ whisper 未安装，语音识别功能不可用")

try:
    import cv2
    import numpy as np
    from PIL import Image
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("⚠️ OpenCV 未安装，视频处理功能受限")

class VideoLearner:
    """
    视频学习器 - 从视频教程中学习知识
    """
    
    def __init__(self, api_manager=None):
        self.api = api_manager
        self.learning_history = []
        self.temp_dir = tempfile.gettempdir()
        
    async def learn_from_video(self, video_url: str, topic: str = None) -> Dict:
        """
        从视频教程中学习
        """
        print(f"🎬 开始学习视频: {video_url}")
        
        knowledge = {
            "topic": topic or "未知",
            "url": video_url,
            "transcript": "",
            "summary": "",
            "key_points": [],
            "steps": [],
            "learned_at": time.time()
        }
        
        # 1. 下载视频（如果有yt-dlp）
        video_path = None
        if YT_DLP_AVAILABLE:
            video_path = await self._download_video(video_url)
        
        # 2. 提取音频并转录（如果有whisper）
        if WHISPER_AVAILABLE and video_path:
            print("🔊 正在转录音频...")
            transcript = await self._transcribe_audio(video_path)
            knowledge["transcript"] = transcript
        
        # 3. 理解视频内容（用API）
        print("🧠 正在理解视频内容...")
        understanding = await self._understand_content(
            knowledge["transcript"], 
            topic
        )
        
        # 4. 提取结构化知识
        print("📚 正在提炼知识...")
        extracted = await self._extract_knowledge(understanding, topic)
        knowledge.update(extracted)
        
        # 5. 清理临时文件
        if video_path and os.path.exists(video_path):
            os.unlink(video_path)
        
        # 6. 记录学习历史
        self.learning_history.append({
            "url": video_url,
            "topic": topic,
            "knowledge": knowledge,
            "timestamp": time.time()
        })
        
        print(f"✅ 视频学习完成！")
        return knowledge
    
    async def _download_video(self, url: str) -> Optional[str]:
        """下载视频"""
        if not YT_DLP_AVAILABLE:
            print("⚠️ yt-dlp 未安装，无法下载视频")
            return None
        
        try:
            # 创建临时文件
            temp_file = os.path.join(self.temp_dir, f"video_{int(time.time())}.mp4")
            
            ydl_opts = {
                'format': 'best[height<=480]',  # 限制分辨率以节省空间
                'outtmpl': temp_file,
                'quiet': True,
                'no_warnings': True
            }
            
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None, 
                lambda: yt_dlp.YoutubeDL(ydl_opts).download([url])
            )
            
            if os.path.exists(temp_file):
                print(f"✅ 视频下载完成: {temp_file}")
                return temp_file
            
        except Exception as e:
            print(f"❌ 视频下载失败: {e}")
        
        return None
    
    async def _transcribe_audio(self, video_path: str) -> str:
        """转录音频"""
        if not WHISPER_AVAILABLE:
            return ""
        
        try:
            # 加载模型（使用base模型，平衡速度和准确率）
            loop = asyncio.get_event_loop()
            model = await loop.run_in_executor(
                None,
                lambda: whisper.load_model("base")
            )
            
            # 转录音频
            result = await loop.run_in_executor(
                None,
                lambda: model.transcribe(video_path)
            )
            
            return result["text"]
            
        except Exception as e:
            print(f"❌ 转录失败: {e}")
            return ""
    
    async def _understand_content(self, transcript: str, topic: str = None) -> str:
        """理解视频内容"""
        if not self.api or not transcript:
            return "无法理解视频内容"
        
        prompt = f"""
        请分析以下视频转录内容：
        
        主题：{topic or '未指定'}
        
        转录文本：
        {transcript[:3000]}  # 限制长度
        
        请总结：
        1. 视频的核心内容是什么？
        2. 主要讲解了哪些知识点？
        3. 如果有操作步骤，请列出
        4. 有什么重要提示或注意事项？
        """
        
        result = await self.api.call_api(prompt)
        if result.get('success'):
            return result.get('result', '')
        
        return "理解失败"
    
    async def _extract_knowledge(self, understanding: str, topic: str = None) -> Dict:
        """提取结构化知识"""
        if not self.api:
            return {
                "summary": understanding[:500],
                "key_points": [],
                "steps": []
            }
        
        prompt = f"""
        从以下视频理解中提取结构化知识，输出JSON格式：
        
        {understanding}
        
        格式：
        {{
            "summary": "简要总结",
            "key_points": ["要点1", "要点2", "要点3"],
            "steps": ["步骤1", "步骤2", "步骤3"],
            "tools": ["工具1", "工具2"],
            "tips": ["技巧1", "技巧2"]
        }}
        
        只输出JSON，不要有其他文字。
        """
        
        result = await self.api.call_api(prompt)
        if result.get('success'):
            try:
                # 尝试解析JSON
                import re
                json_str = result.get('result', '{}')
                # 提取JSON部分
                json_match = re.search(r'\{.*\}', json_str, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
        
        # 返回默认值
        return {
            "summary": understanding[:200],
            "key_points": [],
            "steps": [],
            "tools": [],
            "tips": []
        }
    
    def get_learning_history(self) -> List[Dict]:
        """获取学习历史"""
        return self.learning_history
    
    def get_statistics(self) -> Dict:
        """获取学习统计"""
        return {
            "total_videos": len(self.learning_history),
            "available_features": {
                "yt_dlp": YT_DLP_AVAILABLE,
                "whisper": WHISPER_AVAILABLE,
                "opencv": CV2_AVAILABLE
            }
        }