# Simple module test
print("Testing deepseek_controller module...")

try:
    from core.deepseek_controller import DeepSeekController
    print("Import: OK")
    
    controller = DeepSeekController(None, None, None, None)
    print("Instance: OK")
    
    # Test parsing
    result = controller._parse_commands('OPEN("test")')
    print(f"Parse result: {result}")
    
    if result and 'OPEN("test")' in result:
        print("Parse function: OK")
    else:
        print("Parse function: FAILED")
    
    print("\nModule is usable!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()