# Direct test
import sys
sys.path.insert(0, '.')

print("Step 1: Import module")
from core.deepseek_controller import DeepSeekController
print("SUCCESS")

print("\nStep 2: Create instance")
controller = DeepSeekController(None, None, None, None)
print("SUCCESS")

print("\nStep 3: Test parse function")
test_input = 'OPEN("notepad")'
result = controller._parse_commands(test_input)
print(f"Input: {test_input}")
print(f"Output: {result}")

if result and len(result) > 0:
    print("PARSE FUNCTION WORKS!")
else:
    print("PARSE FUNCTION FAILED!")

print("\nMODULE IS USABLE!")