#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成器
用于生成逆向分析报告和 Python 代码
"""

import json
from typing import Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ReportGenerator:
    """报告生成器"""
    
    async def generate_report(self, 
                             analysis_data: Dict[str, Any], 
                             report_format: str = "markdown") -> str:
        """
        生成分析报告
        
        Args:
            analysis_data: 分析数据
            report_format: 报告格式 (markdown/html/json)
            
        Returns:
            报告内容
        """
        if report_format == "markdown":
            return self._generate_markdown_report(analysis_data)
        elif report_format == "html":
            return self._generate_html_report(analysis_data)
        elif report_format == "json":
            return json.dumps(analysis_data, indent=2, ensure_ascii=False)
        else:
            raise ValueError(f"Unsupported format: {report_format}")
    
    def _generate_markdown_report(self, data: Dict[str, Any]) -> str:
        """生成 Markdown 报告"""
        report = []
        
        # 标题
        report.append(f"# {data.get('site_name', 'Website')} JS 逆向分析报告\n")
        report.append(f"**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        report.append(f"**目标 URL**: {data.get('url', 'N/A')}\n")
        report.append("---\n")
        
        # 概述
        report.append("## 1. 分析概述\n")
        findings = data.get('findings', [])
        report.append(f"- 分析的 JS 文件数量: {data.get('analyzed_count', 0)}\n")
        report.append(f"- 发现的加密算法: {len(findings)}\n\n")
        
        # 发现的算法
        if findings:
            report.append("## 2. 检测到的加密算法\n")
            for i, finding in enumerate(findings, 1):
                crypto_info = finding.get('crypto_info', {})
                algorithms = crypto_info.get('detected_algorithms', [])
                
                report.append(f"### 2.{i} 文件: {finding.get('file', 'Unknown')}\n")
                
                for algo in algorithms:
                    report.append(f"#### {algo.get('type', 'Unknown').upper()}\n")
                    report.append(f"- **置信度**: {algo.get('confidence', 'unknown')}\n")
                    
                    snippets = algo.get('code_snippets', [])
                    if snippets:
                        report.append("- **代码片段**:\n")
                        report.append(f"```javascript\n{snippets[0].get('snippet', '')}\n```\n")
                    
                    report.append("\n")
        
        # 加密库
        crypto_libs = data.get('crypto_libraries', [])
        if crypto_libs:
            report.append("## 3. 检测到的加密库\n")
            for lib in crypto_libs:
                report.append(f"- {lib}\n")
            report.append("\n")
        
        # Python 实现
        report.append("## 4. Python 逆向实现\n")
        report.append("请使用 `generate_python_code` 工具生成具体的实现代码。\n\n")
        
        # 建议
        report.append("## 5. 分析建议\n")
        report.append("- 使用浏览器开发者工具验证算法\n")
        report.append("- 对比实际请求的签名值\n")
        report.append("- 注意时间戳和随机数的处理\n")
        
        return "".join(report)
    
    def _generate_html_report(self, data: Dict[str, Any]) -> str:
        """生成 HTML 报告"""
        # TODO: 实现 HTML 报告生成
        return "<html><body><h1>HTML Report (Coming Soon)</h1></body></html>"
    
    async def generate_python_implementation(self, 
                                            algorithm_info: Dict[str, Any],
                                            include_tests: bool = True) -> str:
        """
        生成 Python 实现代码
        
        Args:
            algorithm_info: 算法信息
            include_tests: 是否包含测试代码
            
        Returns:
            Python 代码
        """
        algo_type = algorithm_info.get('type', 'unknown')
        
        code_generators = {
            'md5': self._generate_md5_code,
            'sha256': self._generate_sha256_code,
            'crc32': self._generate_crc32_code,
            'aes': self._generate_aes_code,
        }
        
        generator = code_generators.get(algo_type, self._generate_generic_code)
        code = generator(algorithm_info, include_tests)
        
        return code
    
    def _generate_md5_code(self, info: Dict[str, Any], include_tests: bool) -> str:
        """生成 MD5 实现代码"""
        code = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MD5 签名算法实现
"""

import hashlib
import json


def md5_sign(data: str) -> str:
    """
    MD5 签名
    
    Args:
        data: 输入数据
        
    Returns:
        MD5 哈希值（32位十六进制）
    """
    return hashlib.md5(data.encode('utf-8')).hexdigest()


def generate_signature(params: dict, timestamp: int, secret: str = "") -> str:
    """
    生成请求签名
    
    Args:
        params: 请求参数
        timestamp: 时间戳
        secret: 密钥（可选）
        
    Returns:
        签名字符串
    """
    # 拼接签名字符串
    sign_str = json.dumps(params, separators=(',', ':'), ensure_ascii=False)
    sign_str += str(timestamp)
    if secret:
        sign_str += secret
    
    # 计算 MD5
    return md5_sign(sign_str)
'''
        
        if include_tests:
            code += '''

# 测试代码
if __name__ == '__main__':
    # 示例参数
    params = {'key': 'value', 'page': 1}
    timestamp = 1706345678
    
    # 生成签名
    sign = generate_signature(params, timestamp)
    print(f"Signature: {sign}")
'''
        
        return code
    
    def _generate_sha256_code(self, info: Dict[str, Any], include_tests: bool) -> str:
        """生成 SHA256 实现代码"""
        return "# SHA256 implementation (TODO)"
    
    def _generate_crc32_code(self, info: Dict[str, Any], include_tests: bool) -> str:
        """生成 CRC32 实现代码"""
        code = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CRC32 算法实现
"""


def crc32(data: str) -> int:
    """
    CRC32 算法
    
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
'''
        
        if include_tests:
            code += '''

# 测试代码
if __name__ == '__main__':
    test_data = "1706345678"
    result = crc32(test_data)
    print(f"CRC32({test_data}) = {result}")
    print(f"First 3 digits: {str(result)[:3]}")
'''
        
        return code
    
    def _generate_aes_code(self, info: Dict[str, Any], include_tests: bool) -> str:
        """生成 AES 实现代码"""
        return "# AES implementation (TODO)"
    
    def _generate_generic_code(self, info: Dict[str, Any], include_tests: bool) -> str:
        """生成通用代码模板"""
        return f"# {info.get('type', 'Unknown')} implementation (TODO)"
