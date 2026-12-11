# Final validation test
print("="*50)
print("DEEPSEEK CONTROLLER MODULE VALIDATION")
print("="*50)

try:
    # Test 1: Module import
    print("\n[1/4] Testing module import...")
    from core.deepseek_controller import DeepSeekController
    print("       PASS: Module imported successfully")
    
    # Test 2: Instance creation
    print("\n[2/4] Testing instance creation...")
    controller = DeepSeekController(None, None, None, None)
    print("       PASS: Instance created successfully")
    
    # Test 3: Method availability
    print("\n[3/4] Testing method availability...")
    required_methods = ['execute', '_get_screen_info', '_parse_commands', '_execute_command']
    all_methods_present = True
    for method in required_methods:
        if hasattr(controller, method):
            print(f"       PASS: {method} method exists")
        else:
            print(f"       FAIL: {method} method missing")
            all_methods_present = False
    
    # Test 4: Command parsing functionality
    print("\n[4/4] Testing command parsing...")
    test_cases = [
        ('OPEN("notepad")', True),
        ('MOVE(100, 200)', True),
        ('CLICK()', True),
        ('TYPE("hello")', True),
        ('PRESS("enter")', True),
        ('HOTKEY("ctrl", "c")', True),
        ('WAIT(2)', True),
        ('SCROLL(5)', True),
        ('INVALID_COMMAND', False)
    ]
    
    parse_tests_passed = 0
    for cmd, should_parse in test_cases:
        result = controller._parse_commands(cmd)
        parsed = len(result) > 0
        if parsed == should_parse:
            parse_tests_passed += 1
            print(f"       PASS: {cmd}")
        else:
            print(f"       FAIL: {cmd} (expected: {should_parse}, got: {parsed})")
    
    # Summary
    print("\n" + "="*50)
    print("VALIDATION SUMMARY")
    print("="*50)
    
    if all_methods_present and parse_tests_passed == len(test_cases):
        print("RESULT: ALL TESTS PASSED")
        print("STATUS: deepseek_controller module is READY TO USE")
        print("\nAvailable commands:")
        print("  - OPEN(\"software\")")
        print("  - MOVE(x, y)")
        print("  - CLICK(x, y) or CLICK()")
        print("  - TYPE(\"text\")")
        print("  - PRESS(\"key\")")
        print("  - HOTKEY(\"key1\", \"key2\")")
        print("  - WAIT(seconds)")
        print("  - SCROLL(lines)")
    else:
        print(f"RESULT: SOME TESTS FAILED")
        print(f"Methods: {'PASS' if all_methods_present else 'FAIL'}")
        print(f"Parse tests: {parse_tests_passed}/{len(test_cases)}")
        print("STATUS: deepseek_controller module needs fixes")
    
    print("="*50)
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    print("\nSTATUS: deepseek_controller module is NOT usable")