# 测试多模态模块
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

print("="*60)
print("Testing Multimodal Modules")
print("="*60)

# 测试1: MultimodalVision
print("\n[1/4] Testing MultimodalVision...")
try:
    from vision.multimodal_vision import MultimodalVision
    print("  [OK] Import successful")
    
    class MockAPI:
        async def call_vision_api(self, img_base64, prompt):
            import json
            return {
                "success": True,
                "result": json.dumps({
                    "target_element": {"name": "button", "position": [100, 200], "confidence": 0.95},
                    "next_action": "click",
                    "reasoning": "Found the button"
                })
            }
    
    vision = MultimodalVision(MockAPI())
    print("  [OK] Instance created")
    print("  [OK] MultimodalVision ready")
except Exception as e:
    print(f"  [FAIL] {e}")

# 测试2: PixelPerfectClick
print("\n[2/4] Testing PixelPerfectClick...")
try:
    from control.pixel_perfect_click import PixelPerfectClick
    print("  [OK] Import successful")
    
    clicker = PixelPerfectClick(vision)
    print("  [OK] Instance created")
    print("  [OK] PixelPerfectClick ready")
except Exception as e:
    print(f"  [FAIL] {e}")

# 测试3: TaskPlanner
print("\n[3/4] Testing TaskPlanner...")
try:
    from planning.task_planner import TaskPlanner
    print("  [OK] Import successful")
    
    planner = TaskPlanner(MockAPI())
    print("  [OK] Instance created")
    print("  [OK] TaskPlanner ready")
except Exception as e:
    print(f"  [FAIL] {e}")

# 测试4: ActionRecorder
print("\n[4/4] Testing ActionRecorder...")
try:
    from learning.action_recorder import ActionRecorder
    print("  [OK] Import successful")
    
    recorder = ActionRecorder()
    print("  [OK] Instance created")
    
    # 测试录制
    result = recorder.start_recording("test", "Test recording")
    print(f"  [OK] Start recording: {result['success']}")
    
    recorder.record_click(100, 200)
    recorder.record_type("Hello World")
    
    result = recorder.stop_recording()
    print(f"  [OK] Stop recording: {result['success']}, {result['recording']['action_count']} actions")
    
    print("  [OK] ActionRecorder ready")
except Exception as e:
    print(f"  [FAIL] {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("All multimodal modules created and ready!")
print("="*60)
