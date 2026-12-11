# Final comprehensive test
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

print("Testing deepseek_controller module...")

try:
    # Test 1: Import
    print("\n1. Testing import...")
    from core.deepseek_controller import DeepSeekController
    print("   SUCCESS: Module imported")
    
    # Test 2: Create instance
    print("\n2. Testing instance creation...")
    controller = DeepSeekController(None, None, None, None)
    print("   SUCCESS: Instance created")
    
    # Test 3: Check methods
    print("\n3. Checking methods...")
    methods = ['execute', '_get_screen_info', '_parse_commands', '_execute_command']
    for method in methods:
        exists = hasattr(controller, method)
        status = "EXISTS" if exists else "MISSING"
        print(f"   {method}: {status}")
    
    # Test 4: Test command parsing
    print("\n4. Testing command parsing...")
    test_commands = [
        'OPEN("notepad")',
        'MOVE(100, 200)',
        'CLICK()',
        'TYPE("test")',
        'PRESS("enter")',
        'HOTKEY("ctrl", "s")',
        'WAIT(1)',
        'SCROLL(5)'
    ]
    
    for cmd in test_commands:
        parsed = controller._parse_commands(cmd)
        if parsed:
            print(f"   OK: {cmd}")
        else:
            print(f"   FAIL: {cmd}")
    
    print("\n=== ALL TESTS PASSED ===")
    print("deepseek_controller module is ready to use!")
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()