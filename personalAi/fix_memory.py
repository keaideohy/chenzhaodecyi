# fix_memory.py
import os
import re

def patch_memory_file():
    """给 memory.py 打补丁，添加 search 方法"""
    memory_path = "core/memory.py"
    
    if not os.path.exists(memory_path):
        print(f"❌ 找不到 {memory_path}")
        return
    
    with open(memory_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已有 search 方法
    if 'def search(self' in content:
        print("✅ search 方法已存在")
        return
    
    # 在 class 结束前添加 search 方法
    search_method = '''
    def search(self, query: str, limit: int = 5) -> List[Dict]:
        """
        通用搜索方法 - 整合多种搜索
        """
        results = []
        
        # 搜索习惯
        habits = self.search_habits(query, limit)
        results.extend(habits)
        
        # 搜索经验
        experiences = self.search_experiences(query, limit)
        results.extend(experiences)
        
        return results[:limit]
'''
    
    # 在最后一个方法后面插入
    # 找到类定义的结束位置
    lines = content.split('\n')
    for i in range(len(lines)-1, -1, -1):
        if lines[i].strip() and not lines[i].startswith(' '):
            # 找到最后一个非缩进行（类方法的结束）
            insert_pos = i + 1
            break
    else:
        insert_pos = len(lines)
    
    # 插入新方法
    lines.insert(insert_pos, search_method)
    new_content = '\n'.join(lines)
    
    # 备份原文件
    backup_path = memory_path + '.bak'
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ 已备份原文件到 {backup_path}")
    
    # 写入新文件
    with open(memory_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ 已添加 search 方法到 memory.py")

if __name__ == "__main__":
    patch_memory_file()



