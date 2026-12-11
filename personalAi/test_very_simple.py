# -*- coding: utf-8 -*-
from core.nlu import NaturalLanguageUnderstanding
nlu = NaturalLanguageUnderstanding()

result1 = nlu.understand('在Word中写：测试内容')
print("测试1:", result1['intent'], result1['params'], result1.get('merged', False))

result2 = nlu.understand('打开Word并写：新文档')
print("测试2:", result2['intent'], result2['params'], result2.get('merged', False))

result3 = nlu.understand('输入：普通文本')
print("测试3:", result3['intent'], result3['params'], result3.get('merged', False))