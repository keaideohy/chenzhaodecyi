# learning/experience_learner.py
import asyncio
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import numpy as np

class ExperienceLearner:
    """
    ����ѧϰ�� - �Ӳ���������ѧϰ�Ż�
    ʵ��"�Դ�-��˼-����"��ѧϰѭ��
    """
    
    def __init__(self, memory_system, llm=None):
        self.memory = memory_system
        self.llm = llm
        self.learning_log = []
        self.success_patterns = []
        
    async def learn_from_execution(self, instruction: str, actions: List[Dict], result: Dict):
        """
        ��һ��ִ����ѧϰ
        """
        success = result.get('success', False)
        
        # 1. ��¼������ϵͳ
        self.memory.learn_from_interaction(instruction, actions, success)
        
        # 2. ����ִ�й���
        analysis = await self._analyze_execution(instruction, actions, result)
        
        # 3. ���ʧ�ܣ�ѧϰ��ѵ
        if not success:
            lessons = await self._learn_from_failure(instruction, actions, result)
            self.learning_log.append({
                "type": "failure_lesson",
                "instruction": instruction,
                "lessons": lessons,
                "timestamp": datetime.now()
            })
        
        # 4. ����ɹ�������ģʽ
        else:
            pattern = await self._extract_success_pattern(instruction, actions)
            if pattern:
                self.success_patterns.append(pattern)
                self.learning_log.append({
                    "type": "success_pattern",
                    "instruction": instruction,
                    "pattern": pattern,
                    "timestamp": datetime.now()
                })
        
        return analysis
    
    async def _analyze_execution(self, instruction: str, actions: List[Dict], result: Dict) -> Dict:
        """����ִ�й���"""
        analysis = {
            "instruction": instruction,
            "action_count": len(actions),
            "success": result.get('success', False),
            "timestamp": datetime.now().isoformat(),
            "key_moments": self._identify_key_moments(actions)
        }
        
        # �����LLM��������ȷ���
        if self.llm:
            prompt = f"""
            �������²������е�ִ��Ч����
            
            ָ��: {instruction}
            ��������: {json.dumps(actions, ensure_ascii=False, indent=2)}
            ���: {'�ɹ�' if result.get('success') else 'ʧ��'}
            ������Ϣ: {result.get('error', '��')}
            
            �������
            1. ��Щ����ִ�еúã�
            2. ��Щ��������Ż���
            3. ����ִ��Ч����Σ�
            """
            
            try:
                llm_analysis = await self.llm.ainvoke(prompt)
                analysis["llm_insights"] = llm_analysis
            except:
                pass
        
        return analysis
    
    def _identify_key_moments(self, actions: List[Dict]) -> List[Dict]:
        """ʶ��ؼ�����ʱ��"""
        key_moments = []
        
        for i, action in enumerate(actions):
            # ʶ����Ҫ�Ĳ�������
            if action.get('type') in ['click', 'type', 'launch']:
                # �ж��Ƿ�Ϊ�ؼ�����
                importance = self._calculate_importance(action)
                if importance > 0.7:
                    key_moments.append({
                        "index": i,
                        "action": action,
                        "importance": importance,
                        "reason": "�ؼ�������"
                    })
        
        return key_moments
    
    def _calculate_importance(self, action: Dict) -> float:
        """�����������Ҫ��"""
        base_importance = 0.5
        
        # ���ݲ������͵���
        if action.get('type') == 'launch':
            base_importance += 0.3  # ����������Ҫ
        elif action.get('type') == 'click' and '����' in str(action.get('element', '')):
            base_importance += 0.2  # �����������Ҫ
        
        # ���������ĵ�����������չ��
        return min(base_importance, 1.0)
    
    async def _learn_from_failure(self, instruction: str, actions: List[Dict], result: Dict) -> List[str]:
        """��ʧ����ѧϰ"""
        lessons = []
        
        # ����ʧ��ԭ��
        error_msg = result.get('error', '').lower()
        
        if 'not found' in error_msg or '�Ҳ���' in error_msg:
            lessons.append("��Ҫ��ȷ��Ŀ��Ԫ���Ƿ����")
            lessons.append("���Գ�����������ʽ��λԪ��")
        
        elif 'timeout' in error_msg or '��ʱ' in error_msg:
            lessons.append("����������Ҫ�����ĵȴ�ʱ��")
            lessons.append("���Էֲ�ִ�У�������ʱ")
        
        elif 'permission' in error_msg or 'Ȩ��' in error_msg:
            lessons.append("��Ҫ����ԱȨ�ޣ����Գ����Թ���Ա��������")
        
        # ͨ��ѧϰ
        lessons.append(f"ʧ�ܵĲ������й���{len(actions)}��")
        
        # �����LLM��������ȷ���
        if self.llm:
            prompt = f"""
            ���²���ִ��ʧ�ܣ������ԭ�򲢸����Ľ����飺
            
            ָ��: {instruction}
            ��������: {json.dumps(actions, ensure_ascii=False, indent=2)}
            ����: {result.get('error', 'δ֪����')}
            
            ���������ĸĽ����顣
            """
            
            try:
                llm_suggestions = await self.llm.ainvoke(prompt)
                lessons.append(f"AI����: {llm_suggestions}")
            except:
                pass
        
        return lessons
    
    async def _extract_success_pattern(self, instruction: str, actions: List[Dict]) -> Optional[Dict]:
        """�ӳɹ���������ȡ�ɸ��õ�ģʽ"""
        
        # ʶ����������
        task_type = self._identify_task_type(instruction)
        
        # ��ȡ�ؼ����裨ȥ��ϸ�ڣ��������ģ�
        core_steps = []
        for action in actions:
            # �򻯶�������
            simplified = {
                "type": action.get('type'),
                "target": self._simplify_target(action)
            }
            if simplified not in core_steps:
                core_steps.append(simplified)
        
        pattern = {
            "task_type": task_type,
            "core_steps": core_steps,
            "original_instruction": instruction,
            "action_count": len(actions),
            "created_at": datetime.now().isoformat(),
            "success_rate": 1.0,
            "use_count": 1
        }
        
        return pattern
    
    def _identify_task_type(self, instruction: str) -> str:
        """ʶ����������"""
        instruction_lower = instruction.lower()
        
        if '��' in instruction_lower or '����' in instruction_lower:
            return '��������'
        elif '����' in instruction_lower or '����' in instruction_lower:
            return '��Ϣ����'
        elif '����' in instruction_lower:
            return '�ļ�����'
        elif '����' in instruction_lower or 'ճ��' in instruction_lower:
            return '�༭����'
        elif '����' in instruction_lower or '�½�' in instruction_lower:
            return '�����ļ�'
        else:
            return 'ͨ������'
    
    def _simplify_target(self, action: Dict) -> str:
        """�򻯲���Ŀ������"""
        if 'element' in action:
            element = action['element']
            if isinstance(element, dict):
                return element.get('text', element.get('type', 'unknown'))
            return str(element)
        elif 'window' in action:
            return action['window']
        else:
            return action.get('type', 'unknown')
    
    def get_relevant_patterns(self, instruction: str) -> List[Dict]:
        """��ȡ��صĳɹ�ģʽ"""
        task_type = self._identify_task_type(instruction)
        
        relevant = []
        for pattern in self.success_patterns:
            if pattern['task_type'] == task_type:
                relevant.append(pattern)
        
        return relevant
    
    def get_learning_summary(self) -> Dict:
        """��ȡѧϰ�ܽ�"""
        return {
            "total_learnings": len(self.learning_log),
            "success_patterns": len(self.success_patterns),
            "recent_learnings": self.learning_log[-5:],
            "patterns_by_type": self._count_patterns_by_type()
        }
    
    def _count_patterns_by_type(self) -> Dict:
        """按类型统计模式数量"""
        counts = {}
        for pattern in self.success_patterns:
            task_type = pattern['task_type']
            counts[task_type] = counts.get(task_type, 0) + 1
        return counts
    
    def learn_from_nlu_success(self, original: str, intent: str, params: Dict):
        """从成功的NLU理解中学习"""
        if not hasattr(self, 'nlu_patterns'):
            self.nlu_patterns = []
        
        # 记录这个命令模式
        self.nlu_patterns.append({
            "original": original,
            "intent": intent,
            "params": params,
            "success_count": 1,
            "timestamp": datetime.now().isoformat()
        })
        
        # 记录到学习日志
        self.learning_log.append({
            "type": "nlu_success",
            "original": original,
            "intent": intent,
            "params": params,
            "timestamp": datetime.now()
        })
        
        return True
    
    def get_nlu_patterns(self) -> List[Dict]:
        """获取学习到的NLU模式"""
        if not hasattr(self, 'nlu_patterns'):
            self.nlu_patterns = []
        return self.nlu_patterns