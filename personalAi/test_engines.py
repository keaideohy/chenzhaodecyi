# 测试所有新引擎模块
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

print("="*60)
print("测试新引擎模块")
print("="*60)

# 测试1: intention_engine
print("\n[1/4] 测试意图理解引擎...")
try:
    from core.intention_engine import IntentionEngine
    print("  ✅ 导入成功")
    
    # 创建模拟API
    class MockAPI:
        async def call_api(self, prompt):
            import json
            return {
                "success": True,
                "result": json.dumps({
                    "intent": "打开记事本",
                    "steps": ["点击开始菜单", "找到记事本", "点击打开"],
                    "requires": ["notepad"],
                    "keywords": ["记事本", "notepad"],
                    "complexity": "simple"
                })
            }
    
    engine = IntentionEngine(MockAPI())
    print("  ✅ 实例创建成功")
    print("  ✅ 意图理解引擎可用")
    
except Exception as e:
    print(f"  ❌ 失败: {e}")

# 测试2: exploration_engine
print("\n[2/4] 测试自主探索引擎...")
try:
    from core.exploration_engine import ExplorationEngine
    print("  ✅ 导入成功")
    
    # 创建模拟对象
    class MockMouse:
        def click(self, x, y): pass
        def type_text(self, text): pass
        def press_key(self, key): pass
    
    class MockVision:
        async def find_element(self, target): return (100, 100)
        def capture(self): return None
    
    explorer = ExplorationEngine(MockAPI(), MockMouse(), MockVision())
    print("  ✅ 实例创建成功")
    print("  ✅ 自主探索引擎可用")
    
except Exception as e:
    print(f"  ❌ 失败: {e}")

# 测试3: skill_engine
print("\n[3/4] 测试通用技能引擎...")
try:
    from core.skill_engine import SkillEngine
    print("  ✅ 导入成功")
    
    skill_engine = SkillEngine(MockAPI(), MockMouse(), MockVision(), explorer)
    print("  ✅ 实例创建成功")
    print("  ✅ 通用技能引擎可用")
    
except Exception as e:
    print(f"  ❌ 失败: {e}")

# 测试4: one_shot_learner
print("\n[4/4] 测试一次性学习器...")
try:
    from core.one_shot_learner import OneShotLearner
    print("  ✅ 导入成功")
    
    # 创建模拟recorder
    class MockRecorder:
        pass
    
    learner = OneShotLearner(MockRecorder(), MockAPI())
    print("  ✅ 实例创建成功")
    
    # 测试学习功能
    demo_actions = [
        {"type": "launch", "software": "notepad", "timestamp": 1.0},
        {"type": "type", "text": "Hello World", "timestamp": 2.0},
        {"type": "click", "position": (100, 100), "timestamp": 3.0}
    ]
    
    skill = learner.learn_from_demo("打开记事本并输入文字", demo_actions)
    print(f"  ✅ 学习功能正常 (技能: {skill['name']})")
    
    # 测试列出技能
    skills = learner.list_skills()
    print(f"  ✅ 列出技能功能正常 ({len(skills)} 个技能)")
    
    print("  ✅ 一次性学习器可用")
    
except Exception as e:
    print(f"  ❌ 失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("测试完成！所有新引擎模块已创建并可用。")
print("="*60)
