#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTTP 客户端模块
用于获取网页和 JS 文件
"""

import aiohttp
import asyncio
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class HTTPClient:
    """HTTP 客户端"""
    
    def __init__(self, timeout: int = 30):
        """
        初始化 HTTP 客户端
        
        Args:
            timeout: 请求超时时间（秒）
        """
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                         '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
    
    async def fetch_page(self, url: str) -> str:
        """
        获取网页内容
        
        Args:
            url: 网页 URL
            
        Returns:
            HTML 内容
        """
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        logger.error(f"Failed to fetch {url}: HTTP {response.status}")
                        return ""
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return ""
    
    async def fetch_js(self, url: str) -> str:
        """
        获取 JS 文件内容
        
        Args:
            url: JS 文件 URL
            
        Returns:
            JavaScript 代码
        """
        return await self.fetch_page(url)
    
    async def fetch_multiple(self, urls: list) -> dict:
        """
        批量获取多个 URL 的内容
        
        Args:
            urls: URL 列表
            
        Returns:
            URL 到内容的字典
        """
        tasks = [self.fetch_page(url) for url in urls]
        results = await asyncio.gather(*tasks)
        return dict(zip(urls, results))
