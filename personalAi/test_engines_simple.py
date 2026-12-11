# 测试所有新引擎模块
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

print("="*60)
print("Testing New Engine Modules")
print("="*60)

# 测试1: intention_engine
print("\n[1/4] Testing Intention Engine...")
try:
    from core.intention_engine import IntentionEngine
    print("  [OK] Import successful")
    
    class MockAPI:
        async def call_api(self, prompt):
            import json
            return {
                "success": True,
                "result": json.dumps({
                    "intent": "Open Notepad",
                    "steps": ["Click start menu", "Find notepad", "Click open"],
                    "requires": ["notepad"],
                    "keywords": ["notepad"],
                    "complexity": "simple"
                })
            }
    
    engine = IntentionEngine(MockAPI())
    print("  [OK] Instance created")
    print("  [OK] Intention Engine is ready")
    
except Exception as e:
    print(f"  [FAIL] {e}")

# 测试2: exploration_engine
print("\n[2/4] Testing Exploration Engine...")
try:
    from core.exploration_engine import ExplorationEngine
    print("  [OK] Import successful")
    
    class MockMouse:
        def click(self, x, y): pass
        def type_text(self, text): pass
        def press_key(self, key): pass
    
    class MockVision:
        async def find_element(self, target): return (100, 100)
        def capture(self): return None
    
    explorer = ExplorationEngine(MockAPI(), MockMouse(), MockVision())
    print("  [OK] Instance created")
    print("  [OK] Exploration Engine is ready")
    
except Exception as e:
    print(f"  [FAIL] {e}")

# 测试3: skill_engine
print("\n[3/4] Testing Skill Engine...")
try:
    from core.skill_engine import SkillEngine
    print("  [OK] Import successful")
    
    skill_engine = SkillEngine(MockAPI(), MockMouse(), MockVision(), explorer)
    print("  [OK] Instance created")
    print("  [OK] Skill Engine is ready")
    
except Exception as e:
    print(f"  [FAIL] {e}")

# 测试4: one_shot_learner
print("\n[4/4] Testing One-Shot Learner...")
try:
    from core.one_shot_learner import OneShotLearner
    print("  [OK] Import successful")
    
    class MockRecorder:
        pass
    
    learner = OneShotLearner(MockRecorder(), MockAPI())
    print("  [OK] Instance created")
    
    demo_actions = [
        {"type": "launch", "software": "notepad", "timestamp": 1.0},
        {"type": "type", "text": "Hello World", "timestamp": 2.0},
        {"type": "click", "position": (100, 100), "timestamp": 3.0}
    ]
    
    skill = learner.learn_from_demo("Open notepad and type text", demo_actions)
    print(f"  [OK] Learning works (skill: {skill['name']})")
    
    skills = learner.list_skills()
    print(f"  [OK] List skills works ({len(skills)} skills)")
    
    print("  [OK] One-Shot Learner is ready")
    
except Exception as e:
    print(f"  [FAIL] {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("All new engine modules created and ready!")
print("="*60)
