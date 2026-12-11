from core.deepseek_controller import DeepSeekController
c = DeepSeekController(None, None, None, None)
r = c._parse_commands('OPEN("test")')
print("Result:", r)