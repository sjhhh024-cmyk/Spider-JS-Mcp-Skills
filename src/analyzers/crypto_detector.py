#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
加密算法检测器
用于检测 JS 代码中使用的加密算法
"""

import re
from typing import Dict, List, Any, Optional


class CryptoDetector:
    """加密算法检测器"""
    
    # 算法特征模式
    PATTERNS = {
        "md5": [
            r"md5\s*\(",
            r"MD5\s*\(",
            r"crypto\.MD5",
            r"CryptoJS\.MD5",
            r"\.digest\s*\(\s*['\"]hex['\"]\s*\)"
        ],
        "sha1": [
            r"sha1\s*\(",
            r"SHA1\s*\(",
            r"crypto\.SHA1",
            r"CryptoJS\.SHA1"
        ],
        "sha256": [
            r"sha256\s*\(",
            r"SHA256\s*\(",
            r"crypto\.SHA256",
            r"CryptoJS\.SHA256"
        ],
        "aes": [
            r"AES\.encrypt",
            r"CryptoJS\.AES",
            r"aes\s*\.",
            r"AES\.MODE\.(CBC|ECB|CTR)"
        ],
        "des": [
            r"DES\.encrypt",
            r"CryptoJS\.DES",
            r"TripleDES"
        ],
        "rsa": [
            r"RSA\s*\.",
            r"setPublicKey",
            r"\.encrypt\s*\(\s*[^)]*publicKey",
            r"JSEncrypt"
        ],
        "base64": [
            r"btoa\s*\(",
            r"atob\s*\(",
            r"Base64\.encode",
            r"Base64\.decode",
            r"CryptoJS\.enc\.Base64"
        ],
        "crc32": [
            r"crc32\s*\(",
            r"CRC32\s*\(",
            r"0xEDB88320",
            r"3988292384"
        ],
        "hmac": [
            r"HmacSHA\d+",
            r"HMAC\s*\.",
            r"CryptoJS\.HmacSHA"
        ]
    }
    
    # 常见加密库
    CRYPTO_LIBRARIES = {
        "CryptoJS": r"CryptoJS",
        "forge": r"forge\.",
        "jsencrypt": r"JSEncrypt",
        "crypto-js": r"crypto-js",
        "node-crypto": r"require\s*\(\s*['\"]crypto['\"]\s*\)"
    }
    
    def __init__(self):
        """初始化检测器"""
        self.compiled_patterns = {}
        for algo, patterns in self.PATTERNS.items():
            self.compiled_patterns[algo] = [
                re.compile(pattern, re.IGNORECASE) for pattern in patterns
            ]
        
        self.library_patterns = {
            lib: re.compile(pattern, re.IGNORECASE)
            for lib, pattern in self.CRYPTO_LIBRARIES.items()
        }
    
    async def detect(self, 
                     js_code: str, 
                     algorithm_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        检测 JS 代码中的加密算法
        
        Args:
            js_code: JavaScript 代码
            algorithm_types: 要检测的算法类型（None 表示检测所有）
            
        Returns:
            检测结果字典
        """
        if algorithm_types is None:
            algorithm_types = list(self.PATTERNS.keys())
        
        results = {
            "detected_algorithms": [],
            "crypto_libraries": [],
            "signatures": [],
            "suspicious_functions": []
        }
        
        # 检测算法
        for algo in algorithm_types:
            if algo in self.compiled_patterns:
                if self._detect_algorithm(js_code, algo):
                    algo_info = self._extract_algorithm_details(js_code, algo)
                    results["detected_algorithms"].append(algo_info)
        
        # 检测加密库
        for lib, pattern in self.library_patterns.items():
            if pattern.search(js_code):
                results["crypto_libraries"].append(lib)
        
        # 检测签名相关函数
        signatures = self._detect_signature_functions(js_code)
        results["signatures"] = signatures
        
        # 检测可疑函数
        suspicious = self._detect_suspicious_functions(js_code)
        results["suspicious_functions"] = suspicious
        
        return results
    
    def _detect_algorithm(self, js_code: str, algorithm: str) -> bool:
        """检测特定算法"""
        patterns = self.compiled_patterns.get(algorithm, [])
        for pattern in patterns:
            if pattern.search(js_code):
                return True
        return False
    
    def _extract_algorithm_details(self, js_code: str, algorithm: str) -> Dict[str, Any]:
        """提取算法详细信息"""
        details = {
            "type": algorithm,
            "confidence": "high",
            "locations": [],
            "code_snippets": []
        }
        
        # 查找代码片段
        patterns = self.compiled_patterns.get(algorithm, [])
        for pattern in patterns:
            matches = pattern.finditer(js_code)
            for match in matches:
                start = max(0, match.start() - 50)
                end = min(len(js_code), match.end() + 50)
                snippet = js_code[start:end]
                details["code_snippets"].append({
                    "position": match.start(),
                    "snippet": snippet.strip()
                })
        
        # 提取特定信息
        if algorithm == "crc32":
            details["crc32_info"] = self._extract_crc32_info(js_code)
        elif algorithm in ["aes", "des"]:
            details["encryption_mode"] = self._extract_encryption_mode(js_code)
        elif algorithm == "rsa":
            details["key_info"] = self._extract_rsa_key_info(js_code)
        
        return details
    
    def _extract_crc32_info(self, js_code: str) -> Dict[str, Any]:
        """提取 CRC32 特定信息"""
        info = {}
        
        # 查找 CRC32 多项式
        poly_pattern = re.compile(r"(0x[0-9A-Fa-f]{8}|\d{10})")
        matches = poly_pattern.findall(js_code)
        if matches:
            info["polynomial_candidates"] = matches[:5]
        
        # 查找查找表生成
        table_pattern = re.compile(r"(crc_?table|table)\s*=\s*\[\]", re.IGNORECASE)
        if table_pattern.search(js_code):
            info["uses_lookup_table"] = True
        
        return info
    
    def _extract_encryption_mode(self, js_code: str) -> List[str]:
        """提取加密模式"""
        modes = []
        mode_pattern = re.compile(r"MODE\.(CBC|ECB|CTR|OFB|CFB|GCM)", re.IGNORECASE)
        matches = mode_pattern.findall(js_code)
        return list(set(matches))
    
    def _extract_rsa_key_info(self, js_code: str) -> Dict[str, Any]:
        """提取 RSA 密钥信息"""
        info = {}
        
        # 查找公钥
        pubkey_pattern = re.compile(r"-----BEGIN PUBLIC KEY-----[^-]+-----END PUBLIC KEY-----")
        matches = pubkey_pattern.findall(js_code)
        if matches:
            info["has_embedded_public_key"] = True
            info["key_count"] = len(matches)
        
        return info
    
    def _detect_signature_functions(self, js_code: str) -> List[Dict[str, Any]]:
        """检测签名相关函数"""
        signatures = []
        
        # 查找签名函数
        sign_patterns = [
            r"function\s+(\w*sign\w*)\s*\(",
            r"(\w*sign\w*)\s*[:=]\s*function",
            r"(\w*signature\w*)\s*[:=]\s*function"
        ]
        
        for pattern in sign_patterns:
            matches = re.finditer(pattern, js_code, re.IGNORECASE)
            for match in matches:
                func_name = match.group(1)
                # 提取函数体
                func_body = self._extract_function_body(js_code, match.start())
                if func_body:
                    signatures.append({
                        "name": func_name,
                        "position": match.start(),
                        "body_preview": func_body[:200]
                    })
        
        return signatures
    
    def _detect_suspicious_functions(self, js_code: str) -> List[Dict[str, Any]]:
        """检测可疑函数"""
        suspicious = []
        
        # 查找包含加密相关关键词的函数
        keywords = ["encrypt", "decrypt", "hash", "sign", "verify", "encode", "decode"]
        
        for keyword in keywords:
            pattern = re.compile(rf"function\s+(\w*{keyword}\w*)\s*\(", re.IGNORECASE)
            matches = pattern.finditer(js_code)
            for match in matches:
                suspicious.append({
                    "name": match.group(1),
                    "keyword": keyword,
                    "position": match.start()
                })
        
        return suspicious[:20]  # 限制返回数量
    
    def _extract_function_body(self, js_code: str, start_pos: int) -> Optional[str]:
        """提取函数体"""
        try:
            # 简单的括号匹配
            brace_count = 0
            in_function = False
            body_start = -1
            
            for i in range(start_pos, min(len(js_code), start_pos + 5000)):
                char = js_code[i]
                if char == '{':
                    if not in_function:
                        in_function = True
                        body_start = i
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0 and in_function:
                        return js_code[body_start:i+1]
            
            return None
        except:
            return None
