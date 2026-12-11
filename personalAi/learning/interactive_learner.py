# learning/interactive_learner.py
import time
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class InteractiveLearner:
    """
    交互式学习器 - 改进版
    流程：理解任务 → 搜集资料 → 实践验证
    """
    
    def __init__(self, memory_system, recorder, api_manager=None):
        self.memory = memory_system
        self.recorder = recorder
        self.api = api_manager
        self.learning_sessions = []
        self.current_session = None
        self.waiting_for_demo = False
        self.learning_stage = "idle"  # idle, understanding, researching, practicing, completed
        
    async def start_learning(self, task_description: str):
        """
        开始学习一个新任务
        流程：理解任务 → 搜集资料 → 实践验证
        """
        print(f"\n{'='*60}")
        print(f"🎓 启动智能学习流程")
        print(f"{'='*60}")
        print(f"\n📚 学习任务: {task_description}")
        
        # 初始化学习会话
        self.current_session = {
            "task": task_description,
            "start_time": datetime.now(),
            "stage": "understanding",
            "understanding": None,
            "research": None,
            "practice": None,
            "recorded_operations": [],
            "status": "learning"
        }
        
        # ========== 阶段1：理解任务 ==========
        print(f"\n🔍 阶段1/3: 理解任务...")
        understanding = await self._understand_task(task_description)
        self.current_session["understanding"] = understanding
        
        print(f"\n✅ 任务理解完成:")
        print(f"   目标: {understanding.get('goal', 'N/A')}")
        print(f"   关键步骤: {len(understanding.get('steps', []))} 步")
        for i, step in enumerate(understanding.get('steps', [])[:5], 1):
            print(f"   {i}. {step}")
        
        # ========== 阶段2：搜集资料 ==========
        print(f"\n📖 阶段2/3: 搜集相关资料...")
        research = await self._research_task(understanding)
        self.current_session["research"] = research
        
        print(f"\n✅ 资料搜集完成:")
        print(f"   找到 {len(research.get('tips', []))} 条操作建议")
        print(f"   找到 {len(research.get('shortcuts', []))} 个快捷键")
        
        if research.get('tips'):
            print(f"\n💡 操作建议:")
            for tip in research['tips'][:3]:
                print(f"   • {tip}")
        
        # ========== 阶段3：准备实践 ==========
        print(f"\n🎯 阶段3/3: 准备实践验证...")
        print(f"\n根据搜集的资料，建议的执行步骤:")
        for i, step in enumerate(understanding.get('execution_plan', []), 1):
            print(f"   {i}. {step}")
        
        print(f"\n{'='*60}")
        print("🚀 准备开始实践！")
        print("💡 请手动演示操作，我会观察并学习")
        print("💡 完成后请输入 '演示结束'")
        print(f"{'='*60}\n")
        
        # 开始记录操作
        self.recorder.start_recording()
        self.waiting_for_demo = True
        self.learning_stage = "practicing"
        
        # 不自动执行，等待用户演示
        # await self._execute_learning_plan()
        
        return {"success": True, "message": f"开始学习: {task_description}", "stage": "practicing"}
    
    async def _understand_task(self, task_description: str) -> Dict:
        """使用AI理解任务目标和步骤"""
        if not self.api:
            # 如果没有API，使用简单的规则解析
            return self._rule_based_understanding(task_description)
        
        prompt = f'''
        请分析以下任务，理解其目标和执行步骤：
        
        任务: {task_description}
        
        请以JSON格式返回分析结果：
        {{
            "goal": "任务的主要目标",
            "difficulty": "难度等级 (简单/中等/困难)",
            "estimated_time": "预计完成时间",
            "prerequisites": ["前置条件1", "前置条件2"],
            "steps": ["步骤1", "步骤2", "步骤3"],
            "execution_plan": ["具体执行动作1", "具体执行动作2"],
            "key_points": ["关键点1", "关键点2"],
            "potential_issues": ["可能遇到的问题1"]
        }}
        
        只返回JSON，不要其他说明。
        '''
        
        try:
            response = await self.api.call_api(prompt)
            if response.get('success'):
                result_text = response.get('result', '{}')
                # 提取JSON
                import re
                json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
                if json_match:
                    result_text = json_match.group(0)
                return json.loads(result_text)
        except Exception as e:
            print(f"AI理解任务失败: {e}")
        
        # 如果AI分析失败，使用规则解析
        return self._rule_based_understanding(task_description)
    
    def _rule_based_understanding(self, task_description: str) -> Dict:
        """基于规则的任务理解（备用方案）"""
        understanding = {
            "goal": task_description,
            "difficulty": "中等",
            "estimated_time": "5分钟",
            "prerequisites": [],
            "steps": [],
            "execution_plan": [],
            "key_points": [],
            "potential_issues": []
        }
        
        # 解析关键词
        if "打开" in task_description or "启动" in task_description:
            understanding["steps"].append("打开目标软件")
            understanding["execution_plan"].append("launch: 打开软件")
        
        if "写" in task_description or "输入" in task_description or "打字" in task_description:
            understanding["steps"].append("输入文字内容")
            understanding["execution_plan"].append("type: 输入文字")
            understanding["key_points"].append("确保光标在正确的输入框")
        
        if "保存" in task_description:
            understanding["steps"].append("保存文件")
            understanding["execution_plan"].append("hotkey: Ctrl+S")
            understanding["key_points"].append("选择合适的保存位置")
        
        if "搜索" in task_description or "查找" in task_description:
            understanding["steps"].append("搜索信息")
            understanding["execution_plan"].append("click: 点击搜索框")
            understanding["execution_plan"].append("type: 输入关键词")
        
        if "点击" in task_description:
            understanding["steps"].append("点击指定元素")
            understanding["execution_plan"].append("click: 点击目标")
        
        if not understanding["steps"]:
            understanding["steps"].append("执行指定任务")
            understanding["execution_plan"].append("execute: 执行任务")
        
        return understanding
    
    async def _research_task(self, understanding: Dict) -> Dict:
        """搜集任务相关的资料和建议"""
        research = {
            "tips": [],
            "shortcuts": [],
            "best_practices": [],
            "common_mistakes": [],
            "references": []
        }
        
        # 根据任务类型搜集资料
        task_goal = understanding.get('goal', '').lower()
        
        # Word相关
        if 'word' in task_goal or '文档' in task_goal:
            research["tips"].extend([
                "打开Word后等待3秒确保完全加载",
                "输入前点击文档区域确保焦点",
                "使用Ctrl+S快速保存",
                "按Ctrl+N新建空白文档"
            ])
            research["shortcuts"].extend([
                "Ctrl+N: 新建文档",
                "Ctrl+S: 保存",
                "Ctrl+O: 打开",
                "Ctrl+Z: 撤销"
            ])
        
        # Excel相关
        elif 'excel' in task_goal or '表格' in task_goal:
            research["tips"].extend([
                "单元格输入完成后按Enter确认",
                "使用Tab键在单元格间移动",
                "Ctrl+Shift+End选中所有数据"
            ])
            research["shortcuts"].extend([
                "Ctrl+Home: 回到A1单元格",
                "Ctrl+End: 到最后一个单元格",
                "F2: 编辑单元格"
            ])
        
        # 浏览器相关
        elif '浏览器' in task_goal or '网页' in task_goal or '搜索' in task_goal:
            research["tips"].extend([
                "使用Ctrl+L快速定位到地址栏",
                "搜索时直接输入关键词按Enter",
                "Ctrl+T打开新标签页"
            ])
            research["shortcuts"].extend([
                "Ctrl+T: 新标签页",
                "Ctrl+W: 关闭标签页",
                "Ctrl+L: 地址栏",
                "F5: 刷新"
            ])
        
        # 通用建议
        research["best_practices"].extend([
            "操作前确保窗口已激活",
            "关键操作后等待0.5秒",
            "出错时尝试使用快捷键",
            "不确定时先截图确认"
        ])
        
        research["common_mistakes"].extend([
            "窗口未激活就开始操作",
            "操作速度过快导致失败",
            "没有等待软件加载完成"
        ])
        
        # 如果有API，可以搜索更多信息
        if self.api:
            try:
                search_prompt = f'''
                请提供关于"{understanding.get('goal')}"的操作建议和技巧。
                包括：快捷键、最佳实践、常见错误。
                用简洁的列表形式返回。
                '''
                response = await self.api.call_api(search_prompt)
                if response.get('success'):
                    # 解析AI返回的建议
                    ai_tips = response.get('result', '').split('\n')
                    research["tips"].extend([t.strip('- ') for t in ai_tips if t.strip()][:5])
            except:
                pass
        
        return research
    
    async def _execute_learning_plan(self):
        """根据学习资料执行实践计划"""
        if not self.current_session:
            return
        
        understanding = self.current_session.get("understanding", {})
        research = self.current_session.get("research", {})
        execution_plan = understanding.get("execution_plan", [])
        
        if not execution_plan:
            print("⚠️ 没有可执行的计划")
            return
        
        print("\n🤖 开始自动执行...\n")
        
        # 这里可以集成实际的执行逻辑
        # 目前只是演示流程
        for i, step in enumerate(execution_plan, 1):
            print(f"   步骤 {i}/{len(execution_plan)}: {step}")
            await asyncio.sleep(0.5)
        
        print("\n✅ 自动执行演示完成")
        print("💡 现在你可以:")
        print("   1. 观察我的操作是否正确")
        print("   2. 手动演示正确的操作")
        print("   3. 输入 '演示结束' 完成学习")
    
    def stop_learning(self):
        """
        结束学习，分析学到的内容
        """
        if not self.current_session:
            return {"success": False, "error": "没有正在进行的学习"}
        
        # 停止记录
        operations = self.recorder.stop_recording()
        self.current_session["recorded_operations"] = operations
        self.current_session["end_time"] = datetime.now()
        self.current_session["status"] = "completed"
        
        # 分析学到的内容
        analysis = self._analyze_learning()
        
        # 保存到记忆系统
        self._save_to_memory(analysis)
        
        # 添加到历史
        self.learning_sessions.append(self.current_session)
        
        # 生成学习报告
        report = self._generate_learning_report()
        
        result = {
            "success": True,
            "task": self.current_session["task"],
            "operations": len(operations),
            "analysis": analysis,
            "report": report,
            "message": f"✅ 学习完成！记录了 {len(operations)} 步操作"
        }
        
        self.current_session = None
        self.waiting_for_demo = False
        self.learning_stage = "idle"
        
        return result
    
    def _generate_learning_report(self) -> str:
        """生成学习报告"""
        if not self.learning_sessions:
            return "暂无学习记录"
        
        session = self.learning_sessions[-1]
        understanding = session.get("understanding", {})
        research = session.get("research", {})
        operations = session.get("recorded_operations", [])
        
        report = f"""
{'='*60}
📊 学习报告: {session['task']}
{'='*60}

🎯 任务理解:
   目标: {understanding.get('goal', 'N/A')}
   难度: {understanding.get('difficulty', 'N/A')}
   预计时间: {understanding.get('estimated_time', 'N/A')}

📖 搜集的资料:
   操作建议: {len(research.get('tips', []))} 条
   快捷键: {len(research.get('shortcuts', []))} 个
   最佳实践: {len(research.get('best_practices', []))} 条

🎬 实践记录:
   操作步骤: {len(operations)} 步
   学习时长: {(session['end_time'] - session['start_time']).total_seconds():.1f} 秒

💡 关键要点:
"""
        for point in understanding.get('key_points', [])[:3]:
            report += f"   • {point}\n"
        
        report += f"\n{'='*60}"
        return report
    
    def _parse_expected_steps(self, task_description: str) -> List[str]:
        """解析任务描述，提取预期的步骤"""
        steps = []
        if "打开" in task_description:
            steps.append("打开软件")
        if "写" in task_description or "输入" in task_description:
            steps.append("输入文字")
        if "保存" in task_description:
            steps.append("保存文件")
        if "搜索" in task_description:
            steps.append("搜索信息")
        
        return steps
    
    def _analyze_learning(self) -> Dict:
        """分析学到的内容"""
        session = self.current_session
        if not session:
            return {}
        
        operations = session.get("recorded_operations", [])
        
        # 提取关键步骤
        key_steps = []
        for op in operations:
            if op["type"] in ["launch", "click", "keyboard", "type"]:
                key_steps.append({
                    "type": op["type"],
                    "description": self._describe_operation(op),
                    "timestamp": op.get("timestamp", 0)
                })
        
        # 生成可重用的任务模板
        task_template = {
            "task": session["task"],
            "understanding": session.get("understanding", {}),
            "research": session.get("research", {}),
            "steps": key_steps,
            "total_steps": len(key_steps),
            "duration": (session["end_time"] - session["start_time"]).total_seconds(),
            "learned_at": datetime.now().isoformat()
        }
        
        return task_template
    
    def _describe_operation(self, op: Dict) -> str:
        """描述操作"""
        if op["type"] == "launch":
            return f"打开 {op.get('software', '软件')}"
        elif op["type"] == "click":
            return f"点击 {op.get('target', '位置')}"
        elif op["type"] == "keyboard" or op["type"] == "type":
            text = op.get('text', '')
            return f"输入 '{text[:20]}...'" if len(text) > 20 else f"输入 '{text}'"
        elif op["type"] == "mouse_move":
            return "移动鼠标"
        else:
            return str(op)
    
    def _save_to_memory(self, analysis: Dict):
        """保存学到的内容到记忆系统"""
        # 保存为习惯
        self.memory.remember_habit(
            context=f"任务_{analysis.get('task', 'unknown')}",
            action={
                "type": "learned_task",
                "understanding": analysis.get('understanding', {}),
                "research": analysis.get('research', {}),
                "steps": analysis.get('steps', [])
            }
        )
        
        # 保存为模式
        if hasattr(self.memory, 'save_pattern'):
            self.memory.save_pattern({
                "type": "interactive_learning_v2",
                "task": analysis.get('task', ''),
                "understanding": analysis.get('understanding', {}),
                "research": analysis.get('research', {}),
                "steps": analysis.get('steps', [])
            })
    
    def get_learned_tasks(self) -> List[Dict]:
        """获取所有学到的任务"""
        return self.learning_sessions
    
    def get_learning_report(self, task_index: int = -1) -> str:
        """获取指定任务的学习报告"""
        if not self.learning_sessions:
            return "还没有学到任何任务"
        
        try:
            session = self.learning_sessions[task_index]
        except IndexError:
            return "任务索引无效"
        
        understanding = session.get("understanding", {})
        research = session.get("research", {})
        
        report = f"""
{'='*60}
📚 任务: {session['task']}
{'='*60}

🎯 理解:
   {understanding.get('goal', 'N/A')}

📖 资料:
   操作建议: {len(research.get('tips', []))} 条
   快捷键: {len(research.get('shortcuts', []))} 个

🎬 执行计划:
"""
        for i, step in enumerate(understanding.get('execution_plan', []), 1):
            report += f"   {i}. {step}\n"
        
        if research.get('tips'):
            report += "\n💡 操作建议:\n"
            for tip in research['tips'][:5]:
                report += f"   • {tip}\n"
        
        report += f"\n{'='*60}"
        return report
    
    async def replay_task(self, task_index: int = -1) -> Dict:
        """重放学到的任务"""
        if not self.learning_sessions:
            return {"success": False, "error": "还没有学到任何任务"}
        
        try:
            session = self.learning_sessions[task_index]
        except IndexError:
            return {"success": False, "error": "任务索引无效"}
        
        print(f"\n{'='*60}")
        print(f"🔄 重放学到的任务: {session['task']}")
        print(f"{'='*60}")
        
        understanding = session.get("understanding", {})
        research = session.get("research", {})
        
        print(f"\n🎯 任务目标: {understanding.get('goal', 'N/A')}")
        print(f"\n📖 参考资料:")
        for tip in research.get('tips', [])[:3]:
            print(f"   • {tip}")
        
        print(f"\n🎬 执行步骤:")
        for i, step in enumerate(understanding.get('execution_plan', []), 1):
            print(f"   {i}. {step}")
        
        print(f"\n{'='*60}")
        print("💡 提示: 使用 '执行任务' 来自动执行")
        print(f"{'='*60}\n")
        
        return {"success": True, "task": session['task']}
