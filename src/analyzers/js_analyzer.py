#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JS 文件分析器
用于提取和分析 JavaScript 文件
"""

import re
from urllib.parse import urljoin, urlparse
from typing import List
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)


class JSAnalyzer:
    """JS 文件分析器"""
    
    async def extract_js_files(self, html: str, base_url: str) -> List[str]:
        """
        从 HTML 中提取所有 JS 文件链接
        
        Args:
            html: HTML 内容
            base_url: 页面基础 URL
            
        Returns:
            JS 文件 URL 列表
        """
        js_files = []
        
        try:
            soup = BeautifulSoup(html, 'lxml')
            
            # 查找 script 标签
            script_tags = soup.find_all('script', src=True)
            
            for tag in script_tags:
                src = tag.get('src')
                if src:
                    # 转换为绝对 URL
                    absolute_url = urljoin(base_url, src)
                    
                    # 过滤掉非 JS 文件
                    if self._is_js_file(absolute_url):
                        js_files.append(absolute_url)
            
            # 去重
            js_files = list(set(js_files))
            
            logger.info(f"Extracted {len(js_files)} JS files from {base_url}")
            
        except Exception as e:
            logger.error(f"Error extracting JS files: {str(e)}")
        
        return js_files
    
    def _is_js_file(self, url: str) -> bool:
        """判断是否为 JS 文件"""
        parsed = urlparse(url)
        path = parsed.path.lower()
        
        # 排除常见的非 JS 文件
        exclude_patterns = [
            '.css', '.png', '.jpg', '.jpeg', '.gif', 
            '.svg', '.woff', '.ttf', '.eot'
        ]
        
        for pattern in exclude_patterns:
            if path.endswith(pattern):
                return False
        
        # 检查是否包含 .js 或者看起来像 JS 文件
        return '.js' in path or '/js/' in path
    
    def find_suspicious_patterns(self, js_code: str) -> dict:
        """
        查找可疑模式
        
        Args:
            js_code: JavaScript 代码
            
        Returns:
            可疑模式字典
        """
        patterns = {
            'ajax_calls': [],
            'crypto_usage': [],
            'obfuscation': []
        }
        
        # 查找 AJAX 调用
        ajax_patterns = [
            r'\.ajax\s*\(',
            r'\.post\s*\(',
            r'\.get\s*\(',
            r'fetch\s*\(',
            r'XMLHttpRequest'
        ]
        
        for pattern in ajax_patterns:
            matches = re.finditer(pattern, js_code, re.IGNORECASE)
            for match in matches:
                patterns['ajax_calls'].append({
                    'pattern': pattern,
                    'position': match.start()
                })
        
        return patterns
