#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JS 逆向分析 - Python 实现模板

这是一个通用的 Python 实现模板，用于逆向网站的加密算法。
根据具体的网站需求修改相应的函数。
"""

import json
import time
import hashlib
import requests
from typing import Dict, Any


class JSReverseAnalyzer:
    """JS 逆向分析器基类"""
    
    def __init__(self, base_url: str):
        """
        初始化分析器
        
        Args:
            base_url: API 基础 URL
        """
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def generate_timestamp(self) -> int:
        """
        生成时间戳
        
        Returns:
            时间戳（根据具体需求可能是毫秒或秒）
        """
        # 示例：返回毫秒级时间戳
        return int(time.time() * 1000)
    
    def generate_signature(self, params: Dict[str, Any], timestamp: int) -> str:
        """
        生成签名
        
        Args:
            params: 请求参数字典
            timestamp: 时间戳
            
        Returns:
            签名字符串
        """
        # TODO: 实现具体的签名算法
        # 这里是一个示例：MD5(JSON参数 + 时间戳)
        sign_str = json.dumps(params, separators=(',', ':'), ensure_ascii=False)
        sign_str += str(timestamp)
        
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest()
    
    def encrypt_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        加密参数（如果需要）
        
        Args:
            params: 原始参数
            
        Returns:
            加密后的参数
        """
        # TODO: 如果需要对参数进行加密，在这里实现
        return params
    
    def make_request(self, 
                     endpoint: str, 
                     params: Dict[str, Any], 
                     method: str = 'POST') -> Dict[str, Any]:
        """
        发送请求
        
        Args:
            endpoint: API 端点
            params: 请求参数
            method: 请求方法（GET/POST）
            
        Returns:
            响应 JSON 数据
        """
        # 生成时间戳
        timestamp = self.generate_timestamp()
        
        # 生成签名
        signature = self.generate_signature(params, timestamp)
        
        # 加密参数（如果需要）
        encrypted_params = self.encrypt_params(params)
        
        # 构造请求头
        headers = {
            'Content-Type': 'application/json; charset=UTF-8',
            'timestamp': str(timestamp),
            'sign': signature
        }
        
        # 发送请求
        url = f"{self.base_url}{endpoint}"
        
        if method.upper() == 'POST':
            response = self.session.post(url, json=encrypted_params, headers=headers)
        else:
            response = self.session.get(url, params=encrypted_params, headers=headers)
        
        # 返回 JSON 响应
        return response.json()


# ============================================
# 以下是具体算法的实现示例
# ============================================

def md5_hash(data: str) -> str:
    """MD5 哈希"""
    return hashlib.md5(data.encode('utf-8')).hexdigest()


def sha256_hash(data: str) -> str:
    """SHA256 哈希"""
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def crc32_custom(data: str) -> int:
    """
    自定义 CRC32 算法
    
    Args:
        data: 输入字符串
        
    Returns:
        CRC32 值
    """
    # 生成 CRC32 查找表
    crc_table = []
    for i in range(256):
        c = i
        for j in range(8):
            if c & 1:
                c = 0xEDB88320 ^ (c >> 1)
            else:
                c = c >> 1
        crc_table.append(c)
    
    # 计算 CRC32
    crc = 0xFFFFFFFF
    for byte in data.encode('utf-8'):
        crc = (crc >> 8) ^ crc_table[(crc ^ byte) & 0xFF]
    
    return (crc ^ 0xFFFFFFFF) & 0xFFFFFFFF


def sort_params_by_key(params: Dict[str, Any]) -> str:
    """
    按键名排序参数并拼接
    
    Args:
        params: 参数字典
        
    Returns:
        拼接后的字符串（key1=value1&key2=value2）
    """
    sorted_keys = sorted(params.keys())
    return '&'.join([f"{k}={params[k]}" for k in sorted_keys])


# ============================================
# 使用示例
# ============================================

def example_usage():
    """使用示例"""
    
    # 创建分析器实例
    analyzer = JSReverseAnalyzer(base_url='https://api.example.com')
    
    # 准备请求参数
    params = {
        'page': 1,
        'pageSize': 20,
        'keyword': '测试'
    }
    
    try:
        # 发送请求
        result = analyzer.make_request('/api/list', params)
        
        # 打印结果
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
    except Exception as e:
        print(f"请求失败: {e}")


if __name__ == '__main__':
    example_usage()
