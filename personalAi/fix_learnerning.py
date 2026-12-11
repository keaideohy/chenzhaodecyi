# fix_learning.py
import os

def patch_learning_file():
    """给 learning.py 打补丁，添加 get_relevant_patterns 方法"""
    learning_path = "core/learning.py"
    
    if not os.path.exists(learning_path):
        print(f"❌ 找不到 {learning_path}")
        return
    
    with open(learning_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已有 get_relevant_patterns 方法
    if 'def get_relevant_patterns' in content:
        print("✅ get_relevant_patterns 方法已存在")
        return
    
    # 要添加的方法
    new_method = '''
    def get_relevant_patterns(self, instruction: str) -> List[Dict]:
        """
        获取与指令相关的成功模式
        """
        # 从记忆系统获取所有模式
        patterns = self.memory.get_patterns()
        
        if not patterns:
            return []
        
        # 根据指令过滤相关模式
        relevant = []
        instruction_lower = instruction.lower()
        
        for pattern in patterns:
            pattern_type = pattern.get('type', '').lower()
            pattern_data = pattern.get('data', {})
            
            # 检查模式类型是否匹配
            if instruction_lower in pattern_type:
                relevant.append(pattern)
                continue
            
            # 检查模式数据中的关键词
            if isinstance(pattern_data, dict):
                task_type = pattern_data.get('task_type', '').lower()
                if task_type and instruction_lower in task_type:
                    relevant.append(pattern)
                    continue
        
        return relevant[:5]
'''
    
    # 在类定义的末尾添加方法
    # 找到最后一个方法的结束位置
    lines = content.split('\n')
    
    # 找到 class 定义的末尾
    class_end = -1
    brace_count = 0
    for i in range(len(lines)-1, -1, -1):
        if 'class LearningEngine:' in lines[i]:
            class_end = i
            break
    
    if class_end == -1:
        print("❌ 找不到 LearningEngine 类定义")
        return
    
    # 找到类的最后一个方法
    last_method = -1
    for i in range(len(lines)-1, class_end, -1):
        if lines[i].strip().startswith('def '):
            last_method = i
            break
    
    if last_method == -1:
        print("❌ 找不到类方法")
        return
    
    # 找到方法的结束位置
    method_end = last_method
    for i in range(last_method + 1, len(lines)):
        if lines[i].strip() and not lines[i].startswith(' '):
            method_end = i - 1
            break
    
    # 在方法结束后插入新方法
    indent = ' ' * 4  # 4个空格缩进
    new_lines = new_method.split('\n')
    new_lines = [indent + line if line.strip() else line for line in new_lines]
    
    # 插入新方法
    lines[method_end+1:method_end+1] = new_lines
    
    # 备份原文件
    backup_path = learning_path + '.bak'
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ 已备份原文件到 {backup_path}")
    
    # 写入新文件
    with open(learning_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    
    print("✅ 已添加 get_relevant_patterns 方法到 learning.py")

if __name__ == "__main__":
    from typing import List, Dict
    patch_learning_file()

