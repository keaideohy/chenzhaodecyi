from core.deepseek_controller import DeepSeekController
c = DeepSeekController(None, None, None, None)
r = c._parse_commands('OPEN("test")')
if r and len(r) > 0:
    print("SUCCESS")
else:
    print("FAILED")