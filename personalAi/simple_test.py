# Simple test for deepseek_controller
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

try:
    from core.deepseek_controller import DeepSeekController
    print("Import successful!")
    
    # Test basic functionality
    controller = DeepSeekController(None, None, None, None)
    print("Controller created!")
    
    # Test command parsing
    test_cmd = 'OPEN("notepad")'
    result = controller._parse_commands(test_cmd)
    print(f"Parse test: {result}")
    
    print("All tests passed!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()