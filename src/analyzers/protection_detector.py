"""
保护检测器

智能检测网站使用的反爬虫保护措施，并推荐分析策略
"""
import re
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
import aiohttp


class ProtectionDetector:
    """保护检测器"""
    
    # 常见验证挑战的特征
    CHALLENGE_PATTERNS = {
        'cloudflare': [
            r'cf-browser-verification',
            r'cf_clearance',
            r'__cf_bm',
            r'Checking your browser',
        ],
        '5s-shield': [
            r'__jsluid',
            r'__jsl_clearance',
            r'5秒后跳转',
            r'正在验证',
        ],
        'recaptcha': [
            r'recaptcha',
            r'g-recaptcha',
            r'grecaptcha',
        ],
        'aliyun': [
            r'aliyundun',
            r'_uab_collina',
        ],
    }
    
    # 混淆特征
    OBFUSCATION_PATTERNS = [
        r'eval\s*\(',  # eval 混淆
        r'Function\s*\(',  # Function 构造器
        r'\\x[0-9a-fA-F]{2}',  # 十六进制编码
        r'\\u[0-9a-fA-F]{4}',  # Unicode 编码
        r'_0x[0-9a-f]+',  # 常见混淆变量名
        r'\[\'\\x',  # 数组索引混淆
    ]
    
    def __init__(self):
        self.html_content = ""
        self.js_content = ""
        self.headers = {}
    
    async def detect_from_url(self, url: str) -> Dict:
        """
        从 URL 检测保护措施
        
        Args:
            url: 目标 URL
            
        Returns:
            检测结果
        """
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    self.html_content = await response.text()
                    self.headers = dict(response.headers)
                    status_code = response.status
            except Exception as e:
                return {
                    'error': str(e),
                    'accessible': False
                }
        
        return self.analyze_content(status_code)
    
    def detect_from_html(self, html: str, headers: Optional[Dict] = None) -> Dict:
        """
        从 HTML 内容检测保护措施
        
        Args:
            html: HTML 内容
            headers: HTTP 响应头
            
        Returns:
            检测结果
        """
        self.html_content = html
        self.headers = headers or {}
        return self.analyze_content(200)
    
    def analyze_content(self, status_code: int) -> Dict:
        """
        分析内容并检测保护措施
        
        Args:
            status_code: HTTP 状态码
            
        Returns:
            检测结果
        """
        result = {
            'status_code': status_code,
            'accessible': status_code == 200,
            'has_challenge': False,
            'challenge_types': [],
            'obfuscation_level': 0.0,
            'obfuscation_signs': [],
            'protection_types': [],
            'recommended_strategy': 'static',
            'confidence': 0.0,
        }
        
        # 检测验证挑战
        challenge_info = self._detect_challenge()
        result['has_challenge'] = challenge_info['detected']
        result['challenge_types'] = challenge_info['types']
        
        # 检测混淆
        obfuscation_info = self._detect_obfuscation()
        result['obfuscation_level'] = obfuscation_info['level']
        result['obfuscation_signs'] = obfuscation_info['signs']
        
        # 检测其他保护措施
        protection_info = self._detect_other_protections()
        result['protection_types'].extend(protection_info)
        
        # 推荐策略
        strategy_info = self._recommend_strategy(result)
        result['recommended_strategy'] = strategy_info['strategy']
        result['confidence'] = strategy_info['confidence']
        result['reasoning'] = strategy_info['reasoning']
        
        return result
    
    def _detect_challenge(self) -> Dict:
        """
        检测验证挑战
        
        Returns:
            检测结果
        """
        detected = False
        types = []
        
        content = self.html_content.lower()
        
        for challenge_type, patterns in self.CHALLENGE_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern.lower(), content):
                    detected = True
                    types.append(challenge_type)
                    break
        
        # 检查 HTTP 头
        if 'cf-ray' in self.headers:
            detected = True
            if 'cloudflare' not in types:
                types.append('cloudflare')
        
        return {
            'detected': detected,
            'types': list(set(types))  # 去重
        }
    
    def _detect_obfuscation(self) -> Dict:
        """
        检测 JS 混淆程度
        
        Returns:
            混淆信息
        """
        signs = []
        score = 0.0
        
        # 提取所有 script 标签
        soup = BeautifulSoup(self.html_content, 'html.parser')
        scripts = soup.find_all('script')
        
        total_js_length = 0
        for script in scripts:
            if script.string:
                total_js_length += len(script.string)
                
                # 检测混淆特征
                for pattern in self.OBFUSCATION_PATTERNS:
                    matches = re.findall(pattern, script.string)
                    if matches:
                        signs.append(pattern)
                        score += len(matches) * 0.1
        
        # 归一化分数
        if total_js_length > 0:
            level = min(score / (total_js_length / 1000), 1.0)
        else:
            level = 0.0
        
        return {
            'level': round(level, 2),
            'signs': list(set(signs))
        }
    
    def _detect_other_protections(self) -> List[str]:
        """
        检测其他保护措施
        
        Returns:
            保护类型列表
        """
        protections = []
        
        content = self.html_content.lower()
        
        # 检测自定义签名
        if re.search(r'sign|signature|token', content):
            protections.append('custom_signature')
        
        # 检测加密
        if re.search(r'encrypt|crypto|aes|rsa|md5|sha', content):
            protections.append('encryption')
        
        # 检测时间戳
        if re.search(r'timestamp|nonce', content):
            protections.append('timestamp')
        
        # 检测指纹
        if re.search(r'fingerprint|canvas|webgl', content):
            protections.append('fingerprint')
        
        # 检测反调试
        if re.search(r'debugger|devtools', content):
            protections.append('anti_debug')
        
        return protections
    
    def _recommend_strategy(self, detection_result: Dict) -> Dict:
        """
        推荐分析策略
        
        Args:
            detection_result: 检测结果
            
        Returns:
            策略推荐
        """
        has_challenge = detection_result['has_challenge']
        obfuscation_level = detection_result['obfuscation_level']
        
        strategy = 'static'
        confidence = 0.8
        reasoning = []
        
        # 如果有验证挑战，必须使用动态分析
        if has_challenge:
            strategy = 'dynamic'
            confidence = 0.95
            reasoning.append(f"检测到验证挑战: {', '.join(detection_result['challenge_types'])}")
        
        # 如果混淆程度高，推荐动态或混合
        elif obfuscation_level > 0.7:
            strategy = 'hybrid'
            confidence = 0.85
            reasoning.append(f"混淆程度较高 ({obfuscation_level}), 推荐混合分析")
        
        elif obfuscation_level > 0.4:
            strategy = 'hybrid'
            confidence = 0.7
            reasoning.append(f"存在中等混淆 ({obfuscation_level}), 可能需要动态验证")
        
        # 如果只有简单签名，静态分析即可
        else:
            strategy = 'static'
            confidence = 0.9
            reasoning.append("未检测到复杂保护，可使用静态分析")
        
        return {
            'strategy': strategy,
            'confidence': confidence,
            'reasoning': '; '.join(reasoning)
        }
    
    def get_summary(self) -> str:
        """
        获取检测摘要
        
        Returns:
            摘要文本
        """
        result = self.analyze_content(200)
        
        summary = f"""
保护检测摘要：
- 验证挑战: {'是' if result['has_challenge'] else '否'}
  {f"类型: {', '.join(result['challenge_types'])}" if result['challenge_types'] else ''}
- 混淆程度: {result['obfuscation_level']} (0-1)
- 保护措施: {', '.join(result['protection_types']) if result['protection_types'] else '无'}
- 推荐策略: {result['recommended_strategy']}
- 置信度: {result['confidence']}
- 理由: {result.get('reasoning', '')}
        """
        
        return summary.strip()


# 便捷函数
async def quick_detect(url: str) -> Dict:
    """
    快速检测网站保护
    
    Args:
        url: 目标 URL
        
    Returns:
        检测结果
    """
    detector = ProtectionDetector()
    return await detector.detect_from_url(url)
