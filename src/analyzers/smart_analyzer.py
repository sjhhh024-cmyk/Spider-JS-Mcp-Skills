"""
智能分析编排器

自动选择最优分析策略 (静态/动态/混合)
"""
import asyncio
from typing import Dict, Optional, List
from .protection_detector import ProtectionDetector
from .browser_executor import BrowserExecutor
from .crypto_detector import CryptoDetector
from .js_analyzer import JSAnalyzer
from ..utils.deobfuscator import JSDeobfuscator


class SmartAnalyzer:
    """智能分析编排器"""
    
    def __init__(self):
        self.protection_detector = ProtectionDetector()
        self.crypto_detector = CryptoDetector()
        self.js_analyzer = JSAnalyzer()
        self.deobfuscator = JSDeobfuscator()
        self.browser_executor = None
    
    async def analyze(self, url: str, force_strategy: Optional[str] = None) -> Dict:
        """
        智能分析网站
        
        根据网站特征自动选择最优策略
        
        Args:
            url: 目标 URL
            force_strategy: 强制使用的策略 (static/dynamic/hybrid)
            
        Returns:
            分析结果
        """
        # 1. 检测保护措施
        detection = await self.protection_detector.detect_from_url(url)
        
        # 2. 决定策略
        if force_strategy:
            strategy = force_strategy
        else:
            strategy = detection['recommended_strategy']
        
        # 3. 执行分析
        if strategy == 'dynamic':
            result = await self._dynamic_analyze(url, detection)
        elif strategy == 'hybrid':
            result = await self._hybrid_analyze(url, detection)
        else:  # static
            result = await self._static_analyze(url, detection)
        
        # 添加元信息
        result['meta'] = {
            'url': url,
            'strategy_used': strategy,
            'detection': detection,
            'auto_selected': not bool(force_strategy)
        }
        
        return result
    
    async def _static_analyze(self, url: str, detection: Dict) -> Dict:
        """
        静态分析
        
        仅通过 HTTP 请求获取并分析 JS 代码
        """
        # 1. 获取 JS 文件列表
        js_files = await self.js_analyzer.extract_js_files(url)
        
        # 2. 分析每个文件
        algorithms = []
        for js_file in js_files[:5]:  # 限制分析前 5 个
            # 获取 JS 内容
            js_content = await self.js_analyzer.fetch_js_content(js_file['url'])
            
            # 检测加密算法
            crypto_info = self.crypto_detector.detect(js_content)
            if crypto_info['algorithms']:
                algorithms.extend(crypto_info['algorithms'])
        
        return {
            'method': 'static',
            'js_files': js_files,
            'algorithms': algorithms,
            'success': len(algorithms) > 0
        }
    
    async def _dynamic_analyze(self, url: str, detection: Dict) -> Dict:
        """
        动态分析
        
        使用浏览器执行并拦截请求
        """
        self.browser_executor = BrowserExecutor()
        
        try:
            # 启动浏览器
            await self.browser_executor.launch_browser(headless=True)
            
            # 拦截 API 请求
            await self.browser_executor.intercept_requests(['api', '/api/', 'ajax'])
            
            # 访问页面
            await self.browser_executor.goto(url)
            
            # 如果有验证挑战，等待完成
            if detection['has_challenge']:
                await self.browser_executor.wait_for_challenge(timeout=15000)
            else:
                # 等待页面稳定
                await asyncio.sleep(3)
            
            # 收集数据
            cookies = await self.browser_executor.extract_cookies()
            local_storage = await self.browser_executor.get_local_storage()
            requests = self.browser_executor.get_requests_log()
            
            # 分析请求中的签名算法
            algorithms = self._analyze_requests(requests)
            
            return {
                'method': 'dynamic',
                'cookies': cookies,
                'localStorage': local_storage,
                'requests_captured': len(requests),
                'algorithms': algorithms,
                'success': True
            }
        
        finally:
            if self.browser_executor:
                await self.browser_executor.close()
    
    async def _hybrid_analyze(self, url: str, detection: Dict) -> Dict:
        """
        混合分析
        
        先静态分析，再用动态验证
        """
        # 1. 先静态分析
        static_result = await self._static_analyze(url, detection)
        
        # 2. 如果混淆程度高，尝试反混淆
        if detection['obfuscation_level'] > 0.5:
            # TODO: 反混淆 JS 并重新分析
            pass
        
        # 3. 动态验证签名算法
        dynamic_result = await self._dynamic_analyze(url, detection)
        
        # 4. 合并结果
        return {
            'method': 'hybrid',
            'static_analysis': static_result,
            'dynamic_analysis': dynamic_result,
            'algorithms': list(set(static_result.get('algorithms', []) + 
                                  dynamic_result.get('algorithms', []))),
            'success': True
        }
    
    def _analyze_requests(self, requests: List[Dict]) -> List[str]:
        """
        分析请求日志，识别签名算法
        
        Args:
            requests: 请求日志列表
            
        Returns:
            识别出的算法列表
        """
        algorithms = []
        
        for req in requests:
            headers = req.get('headers', {})
            
            # 检查常见签名头
            if 'sign' in headers or 'signature' in headers:
                algorithms.append('custom_signature')
            
            if 'timestamp' in headers:
                algorithms.append('timestamp')
            
            # 检查 MD5 长度的签名 (32 字符)
            for key, value in headers.items():
                if isinstance(value, str) and len(value) == 32 and value.isalnum():
                    if 'md5' not in algorithms:
                        algorithms.append('md5')
                
                # 检查 SHA256 (64 字符)
                if isinstance(value, str) and len(value) == 64 and value.isalnum():
                    if 'sha256' not in algorithms:
                        algorithms.append('sha256')
        
        return list(set(algorithms))
    
    async def quick_test(self, url: str) -> str:
        """
        快速测试并返回摘要
        
        Args:
            url: 目标 URL
            
        Returns:
            分析摘要文本
        """
        result = await self.analyze(url)
        
        meta = result.get('meta', {})
        detection = meta.get('detection', {})
        
        summary = f"""
智能分析结果：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
URL: {url}
策略: {meta.get('strategy_used', 'unknown')} {'(自动选择)' if meta.get('auto_selected') else '(手动指定)'}

保护检测:
- 验证挑战: {'是 (' + ', '.join(detection.get('challenge_types', [])) + ')' if detection.get('has_challenge') else '否'}
- 混淆程度: {detection.get('obfuscation_level', 0)}/1.0
- 保护措施: {', '.join(detection.get('protection_types', [])) or '无'}

分析结果:
- 方法: {result.get('method', 'unknown')}
- 识别算法: {', '.join(result.get('algorithms', [])) or '无'}
- 状态: {'✅ 成功' if result.get('success') else '❌ 失败'}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
        
        return summary.strip()


# 便捷函数
async def smart_analyze(url: str, strategy: Optional[str] = None) -> Dict:
    """
    智能分析（便捷函数）
    
    Args:
        url: 目标 URL
        strategy: 策略 (可选)
        
    Returns:
        分析结果
    """
    analyzer = SmartAnalyzer()
    return await analyzer.analyze(url, force_strategy=strategy)
