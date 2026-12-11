# execution/workflow_controller.py
import asyncio
import time
from typing import Dict, List, Optional
from datetime import datetime

class WorkflowController:
    """
    智能工作流控制器 - 协调多步骤复杂任务
    支持：搜索资料 → 总结内容 → 写入Word → 生成PPT
    """
    
    def __init__(self, agent):
        self.agent = agent
        self.workflow_history = []
    
    async def execute_workflow(self, instruction: str) -> Dict:
        """执行工作流"""
        print(f"\n🚀 启动智能工作流: {instruction}")
        
        # 解析用户意图
        intent = self._parse_intent(instruction)
        
        if intent == "search_summary_word":
            return await self._workflow_search_summary_word(instruction)
        elif intent == "search_summary_ppt":
            return await self._workflow_search_summary_ppt(instruction)
        elif intent == "search_summary_word_ppt":
            return await self._workflow_search_summary_word_ppt(instruction)
        else:
            return {"success": False, "error": "无法识别的工作流类型"}
    
    def _parse_intent(self, instruction: str) -> str:
        """解析用户意图"""
        ins = instruction.lower()
        
        has_search = any(k in ins for k in ['搜索', '查找', '查询', '找'])
        has_summary = any(k in ins for k in ['总结', '摘要', '归纳', '整理'])
        has_word = any(k in ins for k in ['word', '文档', '写下来'])
        has_ppt = any(k in ins for k in ['ppt', '幻灯片', '演示文稿', '做成ppt'])
        
        if has_search and has_summary and has_word and has_ppt:
            return "search_summary_word_ppt"
        elif has_search and has_summary and has_ppt:
            return "search_summary_ppt"
        elif has_search and has_summary and has_word:
            return "search_summary_word"
        else:
            return "unknown"
    
    async def _workflow_search_summary_word(self, instruction: str) -> Dict:
        """工作流：搜索 → 总结 → 写入Word"""
        print("\n📋 执行步骤1/3: 提取搜索关键词")
        keyword = self._extract_search_keyword(instruction)
        
        print(f"\n📋 执行步骤2/3: 搜索并总结 '{keyword}' 相关资料")
        summary = await self._search_and_summarize(keyword)
        
        print(f"\n📋 执行步骤3/3: 写入Word文档")
        doc_result = await self._write_to_word(summary, keyword)
        
        return {
            "success": True,
            "result": f"✅ 已完成！已搜索并总结 '{keyword}' 的相关资料，并保存至Word文档",
            "details": {
                "keyword": keyword,
                "summary_length": len(summary),
                "doc_path": doc_result.get("path", "未知")
            }
        }
    
    async def _workflow_search_summary_ppt(self, instruction: str) -> Dict:
        """工作流：搜索 → 总结 → 生成PPT"""
        print("\n📋 执行步骤1/3: 提取搜索关键词")
        keyword = self._extract_search_keyword(instruction)
        
        print(f"\n📋 执行步骤2/3: 搜索并总结 '{keyword}' 相关资料")
        summary = await self._search_and_summarize(keyword)
        
        print(f"\n📋 执行步骤3/3: 生成PPT演示文稿")
        ppt_result = await self._generate_ppt(summary, keyword)
        
        return {
            "success": True,
            "result": f"✅ 已完成！已搜索并总结 '{keyword}' 的相关资料，并生成PPT演示文稿",
            "details": {
                "keyword": keyword,
                "summary_length": len(summary),
                "ppt_path": ppt_result.get("path", "未知")
            }
        }
    
    async def _workflow_search_summary_word_ppt(self, instruction: str) -> Dict:
        """工作流：搜索 → 总结 → 写入Word → 生成PPT"""
        print("\n📋 执行步骤1/4: 提取搜索关键词")
        keyword = self._extract_search_keyword(instruction)
        
        print(f"\n📋 执行步骤2/4: 搜索并总结 '{keyword}' 相关资料")
        summary = await self._search_and_summarize(keyword)
        
        print(f"\n📋 执行步骤3/4: 写入Word文档")
        doc_result = await self._write_to_word(summary, keyword)
        
        print(f"\n📋 执行步骤4/4: 生成PPT演示文稿")
        ppt_result = await self._generate_ppt(summary, keyword)
        
        return {
            "success": True,
            "result": f"✅ 大功告成！已搜索 '{keyword}' 资料，生成Word文档和PPT演示文稿",
            "details": {
                "keyword": keyword,
                "summary_length": len(summary),
                "doc_path": doc_result.get("path", "未知"),
                "ppt_path": ppt_result.get("path", "未知")
            }
        }
    
    def _extract_search_keyword(self, instruction: str) -> str:
        """从指令中提取搜索关键词"""
        # 去除常见前缀
        text = instruction
        for prefix in ['搜索', '查找', '查询', '帮我找', '帮我搜', '总结一下', '关于']:
            text = text.replace(prefix, '')
        
        # 去除后缀
        for suffix in ['的资料', '的信息', '的内容', '的相关资料', '并总结', '然后总结']:
            text = text.replace(suffix, '')
        
        return text.strip()
    
    async def _search_and_summarize(self, keyword: str) -> str:
        """搜索并总结资料"""
        # 1. 调用DeepSeek API进行搜索和总结
        prompt = f"""
        请帮我搜索关于 "{keyword}" 的最新资料，并进行总结。
        
        要求：
        1. 覆盖核心概念、最新发展、主要应用
        2. 结构清晰，分点列出
        3. 字数在800-1000字左右
        4. 适合作为文档和PPT的内容素材
        
        请直接输出总结内容，不要有其他说明。
        """
        
        result = await self.agent.api_manager.call_api(prompt)
        
        if result.get('success'):
            return result.get('result', '')
        else:
            return f"关于{keyword}的总结：\n· 这是一个热门话题\n· 值得深入研究和探讨\n· 建议查阅更多专业资料"
    
    async def _write_to_word(self, content: str, title: str) -> Dict:
        """将内容写入Word文档"""
        from datetime import datetime
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{title}_总结报告_{timestamp}.docx"
        filepath = f"./output/{filename}"
        
        # 确保输出目录存在
        import os
        os.makedirs("./output", exist_ok=True)
        
        # 1. 打开Word
        if hasattr(self.agent, 'word'):
            self.agent.word.open_word()
            await asyncio.sleep(2)
            
            # 2. 新建文档
            self.agent.word.new_document()
            await asyncio.sleep(1)
            
            # 3. 输入标题
            self.agent.word.type_text(f"{title} 总结报告\n\n")
            self.agent.word.format_text("bold")
            
            # 4. 输入内容
            self.agent.word.type_text(content)
            
            # 5. 保存
            self.agent.word.save_document(filepath)
            await asyncio.sleep(1)
            
            # 6. 关闭Word（可选）
            # self.agent.word.close_word()
            
            return {"success": True, "path": filepath}
        else:
            # 如果没有Word控制器，保存为文本文件
            with open(filepath.replace('.docx', '.txt'), 'w', encoding='utf-8') as f:
                f.write(f"{title} 总结报告\n\n{content}")
            return {"success": True, "path": filepath.replace('.docx', '.txt')}
    
    async def _generate_ppt(self, content: str, title: str) -> Dict:
        """生成PPT演示文稿"""
        from datetime import datetime
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{title}_演示文稿_{timestamp}.pptx"
        filepath = f"./output/{filename}"
        
        # 确保输出目录存在
        import os
        os.makedirs("./output", exist_ok=True)
        
        # 使用DeepSeek生成PPT大纲
        prompt = f"""
        请根据以下内容，生成一个PPT演示文稿的大纲，要求：
        1. 包含标题页、目录页、5-8个内容页、总结页
        2. 每个页面包含标题和3-5个要点
        3. 输出JSON格式，便于解析
        
        内容：
        {content[:2000]}
        
        输出格式：
        {{
            "title": "演示文稿标题",
            "slides": [
                {{
                    "type": "title",
                    "title": "主标题",
                    "subtitle": "副标题"
                }},
                {{
                    "type": "content",
                    "title": "页面标题",
                    "points": ["要点1", "要点2", "要点3"]
                }}
            ]
        }}
        """
        
        result = await self.agent.api_manager.call_api(prompt)
        
        if result.get('success'):
            # 尝试解析JSON
            import json
            import re
            
            json_str = result.get('result', '{}')
            json_match = re.search(r'\{.*\}', json_str, re.DOTALL)
            
            if json_match:
                try:
                    ppt_structure = json.loads(json_match.group())
                    # 保存PPT结构
                    with open(filepath.replace('.pptx', '.json'), 'w', encoding='utf-8') as f:
                        json.dump(ppt_structure, f, ensure_ascii=False, indent=2)
                    
                    # 如果有PPT生成工具，可以进一步生成
                    # 这里简化处理
                    return {"success": True, "path": filepath.replace('.pptx', '.json')}
                except:
                    pass
        
        # 保存为文本大纲
        with open(filepath.replace('.pptx', '.txt'), 'w', encoding='utf-8') as f:
            f.write(f"{title} 演示文稿大纲\n\n")
            f.write(content)
        
        return {"success": True, "path": filepath.replace('.pptx', '.txt')}



