# -*- coding: utf-8 -*-
"""
测试网络连接
"""
import requests

def test_network():
    """测试网络连接"""
    print("="*60)
    print("测试网络连接")
    print("="*60)
    
    # 测试百度
    print("测试百度...")
    try:
        response = requests.get('https://www.baidu.com', timeout=5)
        print(f"✅ 百度: {response.status_code}")
    except Exception as e:
        print(f"❌ 百度: {e}")
    
    # 测试 DeepSeek API
    print("\n测试 DeepSeek API...")
    try:
        response = requests.get('https://api.deepseek.com', timeout=5)
        print(f"✅ DeepSeek API: {response.status_code}")
    except Exception as e:
        print(f"❌ DeepSeek API: {e}")
    
    # 测试 API 端点
    print("\n测试 API 端点...")
    try:
        response = requests.get('https://api.deepseek.com/v1/chat/completions', timeout=5)
        print(f"✅ API 端点: {response.status_code}")
    except Exception as e:
        print(f"❌ API 端点: {e}")
    
    print("\n" + "="*60)
    print("测试完成！")
    print("="*60)

if __name__ == "__main__":
    test_network()