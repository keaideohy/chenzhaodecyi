# learning/tutorial_learner.py
import asyncio
import re
from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup

class TutorialLearner:
    """
    教程学习器 - 从网页教程中学习
    """
    
    def __init__(self, api_manager=None):
        self.api = api_manager
        self.learned_topics = []
    
    async def learn_from_url(self, url: str, topic: str = None):
        """
        从网页教程学习
        """
        print(f"📚 开始学习: {url}")
        
        # 1. 获取网页内容
        content = await self._fetch_url(url)
        
        # 2. 提取教程内容
        tutorial = self._extract_tutorial(content)
        
        # 3. 理解内容
        understanding = await self._understand_tutorial(tutorial, topic)
        
        # 4. 提取知识点
        knowledge = self._extract_knowledge(understanding)
        
        # 5. 存储学到的知识
        self.learned_topics.append({
            "url": url,
            "topic": topic,
            "knowledge": knowledge,
            "learned_at": time.time()
        })
        
        return knowledge
    
    async def _fetch_url(self, url: str) -> str:
        """获取网页内容"""
        try:
            response = requests.get(url, timeout=10)
            response.encoding = 'utf-8'
            return response.text
        except Exception as e:
            print(f"❌ 获取网页失败: {e}")
            return ""
    
    def _extract_tutorial(self, html: str) -> Dict:
        """提取教程内容"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # 移除脚本和样式
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 获取标题
        title = soup.title.string if soup.title else ""
        
        # 获取主要内容（通常在article或main标签内）
        main_content = soup.find('article') or soup.find('main') or soup.find('body')
        
        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        else:
            text = soup.get_text(separator='\n', strip=True)
        
        # 获取代码块
        code_blocks = []
        for code in soup.find_all('code'):
            code_blocks.append(code.get_text())
        
        return {
            "title": title,
            "text": text[:5000],  # 限制长度
            "code_blocks": code_blocks[:5],
            "links": [a.get('href') for a in soup.find_all('a', href=True)][:10]
        }
    
    async def _understand_tutorial(self, tutorial: Dict, topic: str) -> str:
        """理解教程内容"""
        if not self.api:
            return tutorial['text']
        
        prompt = f"""
        请分析以下教程内容：
        
        主题：{topic or tutorial['title']}
        
        教程文本：
        {tutorial['text'][:2000]}
        
        代码示例：
        {chr(10).join(tutorial['code_blocks'][:3])}
        
        请总结：
        1. 这个教程主要教什么？
        2. 核心知识点有哪些？
        3. 操作步骤是什么？
        4. 有什么注意事项？
        """
        
        result = await self.api.call_api(prompt)
        if result.get('success'):
            return result.get('result')
        
        return tutorial['text']
    
    def _extract_knowledge(self, understanding: str) -> Dict:
        """提取结构化知识"""
        # 简单解析，实际可用AI
        knowledge = {
            "summary": understanding[:200],
            "steps": [],
            "tips": []
        }
        
        # 提取步骤（假设以数字开头的行为步骤）
        lines = understanding.split('\n')
        for line in lines:
            line = line.strip()
            if re.match(r'^\d+[\.\、]', line):
                knowledge['steps'].append(line)
            elif '提示' in line or '注意' in line:
                knowledge['tips'].append(line)
        
        return knowledge
    
    def get_learning_history(self) -> List[Dict]:
        """获取学习历史"""
        return self.learned_topics


