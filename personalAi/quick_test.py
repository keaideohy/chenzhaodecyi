import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

print("Testing deepseek_controller module...")
print()

try:
    from core.deepseek_controller import DeepSeekController
    print("Import: OK")
    
    controller = DeepSeekController(None, None, None, None)
    print("Instance: OK")
    
    test_cmd = 'OPEN("notepad")'
    result = controller._parse_commands(test_cmd)
    print(f"Parse test ({test_cmd}): {result}")
    
    if result and len(result) > 0:
        print("Parse function: OK")
    else:
        print("Parse function: FAILED")
    
    print()
    print("Module is usable!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()