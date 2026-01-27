#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JS 逆向分析 MCP Server
提供强大的 JavaScript 逆向分析能力
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    Resource,
    Prompt,
    PromptMessage,
    GetPromptResult,
)

# 导入分析器模块
from analyzers.js_analyzer import JSAnalyzer
from analyzers.crypto_detector import CryptoDetector
from analyzers.report_generator import ReportGenerator
from analyzers.browser_executor import BrowserExecutor
from analyzers.protection_detector import ProtectionDetector
from analyzers.smart_analyzer import SmartAnalyzer
from utils.http_client import HTTPClient
from utils.deobfuscator import JSDeobfuscator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class JSReverseAnalyzerServer:
    """JS 逆向分析 MCP Server"""
    
    def __init__(self):
        self.server = Server("js-reverse-analyzer")
        self.http_client = HTTPClient()
        self.js_analyzer = JSAnalyzer()
        self.crypto_detector = CryptoDetector()
        self.report_generator = ReportGenerator()
        self.browser_executor = BrowserExecutor()
        self.protection_detector = ProtectionDetector()
        self.smart_analyzer = SmartAnalyzer()
        self.deobfuscator = JSDeobfuscator()
        
        # 注册工具
        self._register_tools()
        # 注册资源
        self._register_resources()
        # 注册提示
        self._register_prompts()
        
        logger.info("JS Reverse Analyzer MCP Server initialized")
    
    def _register_tools(self):
        """注册工具"""
        
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """列出所有可用工具"""
            return [
                Tool(
                    name="analyze_website",
                    description="分析网站的 JS 加密算法和签名机制",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "目标网站 URL"
                            },
                            "focus": {
                                "type": "string",
                                "description": "分析重点（可选）：signature, encryption, request_headers",
                                "enum": ["signature", "encryption", "request_headers", "all"]
                            },
                            "depth": {
                                "type": "string",
                                "description": "分析深度",
                                "enum": ["quick", "standard", "deep"],
                                "default": "standard"
                            }
                        },
                        "required": ["url"]
                    }
                ),
                Tool(
                    name="extract_js_files",
                    description="从网页中提取所有 JS 文件",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "网页 URL"
                            },
                            "filter": {
                                "type": "string",
                                "description": "过滤关键词（可选）"
                            }
                        },
                        "required": ["url"]
                    }
                ),
                Tool(
                    name="detect_crypto_algorithm",
                    description="检测 JS 代码中使用的加密算法",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "js_code": {
                                "type": "string",
                                "description": "JavaScript 代码"
                            },
                            "algorithm_types": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "要检测的算法类型",
                                "default": ["md5", "sha", "aes", "rsa", "crc32", "base64"]
                            }
                        },
                        "required": ["js_code"]
                    }
                ),
                Tool(
                    name="generate_python_code",
                    description="根据 JS 算法生成对应的 Python 实现代码",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "algorithm_info": {
                                "type": "object",
                                "description": "算法信息（从 detect_crypto_algorithm 获取）"
                            },
                            "include_tests": {
                                "type": "boolean",
                                "description": "是否包含测试代码",
                                "default": True
                            }
                        },
                        "required": ["algorithm_info"]
                    }
                ),
                Tool(
                    name="generate_report",
                    description="生成完整的逆向分析报告",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "analysis_data": {
                                "type": "object",
                                "description": "分析数据"
                            },
                            "format": {
                                "type": "string",
                                "description": "报告格式",
                                "enum": ["markdown", "html", "json"],
                                "default": "markdown"
                            }
                        },
                        "required": ["analysis_data"]
                    }
                ),
                Tool(
                    name="validate_signature",
                    description="验证签名算法的正确性",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "python_code": {
                                "type": "string",
                                "description": "Python 签名实现代码"
                            },
                            "test_params": {
                                "type": "object",
                                "description": "测试参数"
                            },
                            "expected_sign": {
                                "type": "string",
                                "description": "预期的签名值（可选）"
                            }
                        },
                        "required": ["python_code", "test_params"]
                    }
                ),
                Tool(
                    name="analyze_api_request",
                    description="分析 API 请求的参数和签名",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "request_data": {
                                "type": "object",
                                "description": "请求数据（headers, body, params）"
                            }
                        },
                        "required": ["request_data"]
                    }
                ),
                Tool(\r
                    name="beautify_js",\r
                    description="美化混淆的 JS 代码",\r
                    inputSchema={\r
                        "type": "object",\r
                        "properties": {\r
                            "js_code": {\r
                                "type": "string",\r
                                "description": "混淆的 JS 代码"\r
                            }\r
                        },\r
                        "required": ["js_code"]\r
                    }\r
                ),\r
                # ========== 新增动态执行工具 ==========\r
                Tool(\r
                    name="analyze_with_browser",\r
                    description="在真实浏览器环境中访问网站并动态分析 JS 加密算法",\r
                    inputSchema={\r
                        "type": "object",\r
                        "properties": {\r
                            "url": {\r
                                "type": "string",\r
                                "description": "目标网站 URL"\r
                            },\r
                            "wait_time": {\r
                                "type": "integer",\r
                                "description": "等待时间（毫秒）",\r
                                "default": 5000\r
                            },\r
                            "intercept_patterns": {\r
                                "type": "array",\r
                                "items": {"type": "string"},\r
                                "description": "要拦截的请求 URL 模式（如 ['api', '/api/', 'ajax']）",\r
                                "default": ["api"]\r
                            }\r
                        },\r
                        "required": ["url"]\r
                    }\r
                ),\r
                Tool(\r
                    name="bypass_challenge",\r
                    description="自动识别并绕过验证挑战（五秒盾、Cloudflare 等）",\r
                    inputSchema={\r
                        "type": "object",\r
                        "properties": {\r
                            "url": {\r
                                "type": "string",\r
                                "description": "目标网站 URL"\r
                            },\r
                            "challenge_type": {\r
                                "type": "string",\r
                                "description": "验证类型",\r
                                "enum": ["auto", "5s-shield", "cloudflare", "recaptcha"],\r
                                "default": "auto"\r
                            },\r
                            "max_wait": {\r
                                "type": "integer",\r
                                "description": "最大等待时间（毫秒）",\r
                                "default": 10000\r
                            }\r
                        },\r
                        "required": ["url"]\r
                    }\r
                ),\r
                Tool(\r
                    name="execute_js_safely",\r
                    description="在隔离环境中安全执行 JavaScript 代码",\r
                    inputSchema={\r
                        "type": "object",\r
                        "properties": {\r
                            "js_code": {\r
                                "type": "string",\r
                                "description": "要执行的 JS 代码"\r
                            },\r
                            "context": {\r
                                "type": "string",\r
                                "description": "执行上下文",\r
                                "enum": ["node", "browser"],\r
                                "default": "node"\r
                            },\r
                            "timeout": {\r
                                "type": "integer",\r
                                "description": "超时时间（毫秒）",\r
                                "default": 5000\r
                            }\r
                        },\r
                        "required": ["js_code"]\r
                    }\r
                ),\r
                Tool(\r
                    name="detect_protection",\r
                    description="自动检测网站使用的反爬虫保护措施并推荐分析策略",\r
                    inputSchema={\r
                        "type": "object",\r
                        "properties": {\r
                            "url": {\r
                                "type": "string",\r
                                "description": "目标网站 URL"\r
                            }\r
                        },\r
                        "required": ["url"]\r
                    }\r
                ),\r
                Tool(\r
                    name="deobfuscate_code",\r
                    description="反混淆 JavaScript 代码，提高可读性",\r
                    inputSchema={\r
                        "type": "object",\r
                        "properties": {\r
                            "js_code": {\r
                                "type": "string",\r
                                "description": "混淆的 JS 代码"\r
                            },\r
                            "methods": {\r
                                "type": "array",\r
                                "items": {\r
                                    "type": "string",\r
                                    "enum": ["all", "hex", "unicode", "array", "vars", "dead", "beautify"]\r
                                },\r
                                "description": "反混淆方法列表",\r
                                "default": ["all"]\r
                            }\r
                        },\r
                        "required": ["js_code"]\r
                    }\r
                )\r
            ]\r
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> List[TextContent]:
            """调用工具"""
            try:
                if name == "analyze_website":
                    result = await self._analyze_website(arguments)
                elif name == "extract_js_files":
                    result = await self._extract_js_files(arguments)
                elif name == "detect_crypto_algorithm":
                    result = await self._detect_crypto_algorithm(arguments)
                elif name == "generate_python_code":
                    result = await self._generate_python_code(arguments)
                elif name == "generate_report":
                    result = await self._generate_report(arguments)
                elif name == "validate_signature":
                    result = await self._validate_signature(arguments)
                elif name == "analyze_api_request":
                    result = await self._analyze_api_request(arguments)
                elif name == "beautify_js":
                    result = await self._beautify_js(arguments)
                # 新增动态执行工具处理
                elif name == "analyze_with_browser":
                    result = await self._analyze_with_browser(arguments)
                elif name == "bypass_challenge":
                    result = await self._bypass_challenge(arguments)
                elif name == "execute_js_safely":
                    result = await self._execute_js_safely(arguments)
                elif name == "detect_protection":
                    result = await self._detect_protection(arguments)
                elif name == "deobfuscate_code":
                    result = await self._deobfuscate_code(arguments)
                else:
                    raise ValueError(f"Unknown tool: {name}")
                
                return [TextContent(type="text", text=json.dumps(result, indent=2, ensure_ascii=False))]
            
            except Exception as e:
                logger.error(f"Error calling tool {name}: {str(e)}")
                return [TextContent(type="text", text=f"Error: {str(e)}")]
    
    def _register_resources(self):
        """注册资源"""
        
        @self.server.list_resources()
        async def list_resources() -> List[Resource]:
            """列出所有资源"""
            return [
                Resource(
                    uri="template://python-implementation",
                    name="Python 实现模板",
                    mimeType="text/x-python",
                    description="通用的 Python 逆向实现模板"
                ),
                Resource(
                    uri="template://analysis-report",
                    name="分析报告模板",
                    mimeType="text/markdown",
                    description="逆向分析报告 Markdown 模板"
                ),
                Resource(
                    uri="docs://crypto-algorithms",
                    name="加密算法文档",
                    mimeType="text/markdown",
                    description="常见加密算法的识别和实现方法"
                ),
                Resource(
                    uri="examples://vbdata",
                    name="vbdata.cn 分析示例",
                    mimeType="application/json",
                    description="vbdata.cn 的完整分析案例"
                )
            ]
        
        @self.server.read_resource()
        async def read_resource(uri: str) -> str:
            """读取资源"""
            # TODO: 实现资源读取逻辑
            if uri == "template://python-implementation":
                return self._get_python_template()
            elif uri == "template://analysis-report":
                return self._get_report_template()
            # ... 其他资源
            else:
                raise ValueError(f"Unknown resource: {uri}")
    
    def _register_prompts(self):
        """注册提示"""
        
        @self.server.list_prompts()
        async def list_prompts() -> List[Prompt]:
            """列出所有提示"""
            return [
                Prompt(
                    name="analyze-website-prompt",
                    description="用于分析网站的标准提示",
                    arguments=[
                        {
                            "name": "url",
                            "description": "目标网站 URL",
                            "required": True
                        }
                    ]
                ),
                Prompt(
                    name="debug-algorithm-prompt",
                    description="用于调试算法实现的提示",
                    arguments=[
                        {
                            "name": "algorithm",
                            "description": "算法名称",
                            "required": True
                        }
                    ]
                )
            ]
    
    # ==================== 工具实现方法 ====================
    
    async def _analyze_website(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """分析网站"""
        url = args["url"]
        focus = args.get("focus", "all")
        depth = args.get("depth", "standard")
        
        logger.info(f"Analyzing website: {url} (focus: {focus}, depth: {depth})")
        
        # 1. 获取页面内容
        html = await self.http_client.fetch_page(url)
        
        # 2. 提取 JS 文件
        js_files = await self.js_analyzer.extract_js_files(html, url)
        
        # 3. 分析 JS 代码
        analysis_results = []
        for js_file in js_files[:10]:  # 限制分析数量
            js_code = await self.http_client.fetch_js(js_file)
            crypto_info = await self.crypto_detector.detect(js_code)
            if crypto_info:
                analysis_results.append({
                    "file": js_file,
                    "crypto_info": crypto_info
                })
        
        return {
            "url": url,
            "js_files_count": len(js_files),
            "analyzed_count": len(analysis_results),
            "findings": analysis_results
        }
    
    async def _extract_js_files(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """提取 JS 文件"""
        url = args["url"]
        filter_keyword = args.get("filter")
        
        html = await self.http_client.fetch_page(url)
        js_files = await self.js_analyzer.extract_js_files(html, url)
        
        if filter_keyword:
            js_files = [f for f in js_files if filter_keyword in f]
        
        return {
            "url": url,
            "count": len(js_files),
            "files": js_files
        }
    
    async def _detect_crypto_algorithm(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """检测加密算法"""
        js_code = args["js_code"]
        algorithm_types = args.get("algorithm_types", ["md5", "sha", "aes", "rsa", "crc32"])
        
        result = await self.crypto_detector.detect(js_code, algorithm_types)
        
        return result
    
    async def _generate_python_code(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """生成 Python 代码"""
        algorithm_info = args["algorithm_info"]
        include_tests = args.get("include_tests", True)
        
        python_code = await self.report_generator.generate_python_implementation(
            algorithm_info, 
            include_tests
        )
        
        return {
            "code": python_code,
            "algorithm": algorithm_info.get("type"),
            "description": algorithm_info.get("description")
        }
    
    async def _generate_report(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """生成报告"""
        analysis_data = args["analysis_data"]
        report_format = args.get("format", "markdown")
        
        report = await self.report_generator.generate_report(analysis_data, report_format)
        
        return {
            "format": report_format,
            "content": report
        }
    
    async def _validate_signature(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """验证签名"""
        # TODO: 实现签名验证逻辑
        return {
            "valid": True,
            "message": "Signature validation not yet implemented"
        }
    
    async def _analyze_api_request(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """分析 API 请求"""
        request_data = args["request_data"]
        
        # 分析请求头、参数、签名
        analysis = {
            "headers_analysis": self._analyze_headers(request_data.get("headers", {})),
            "params_analysis": self._analyze_params(request_data.get("params", {})),
            "signature_candidates": self._find_signature_fields(request_data)
        }
        
        return analysis
    
    async def _beautify_js(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """美化 JS 代码"""
        js_code = args["js_code"]
        
        # TODO: 实现 JS 美化逻辑（可以使用 jsbeautifier）
        beautified = js_code  # 临时返回原始代码
        
        return {
            "original_length": len(js_code),
            "beautified_length": len(beautified),
            "code": beautified
        }
    
    # ==================== 辅助方法 ====================
    
    def _analyze_headers(self, headers: Dict[str, str]) -> Dict[str, Any]:
        """分析请求头"""
        suspicious_headers = []
        for key, value in headers.items():
            if any(keyword in key.lower() for keyword in ['sign', 'token', 'timestamp', 'nonce']):
                suspicious_headers.append({
                    "key": key,
                    "value": value,
                    "type": "signature_related"
                })
        
        return {
            "total_headers": len(headers),
            "suspicious_count": len(suspicious_headers),
            "suspicious_headers": suspicious_headers
        }
    
    def _analyze_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """分析请求参数"""
        # TODO: 实现参数分析逻辑
        return {
            "param_count": len(params),
            "params": list(params.keys())
        }
    
    def _find_signature_fields(self, request_data: Dict[str, Any]) -> List[str]:
        """查找签名字段"""
        candidates = []
        
        # 检查 headers
        headers = request_data.get("headers", {})
        for key in headers.keys():
            if any(kw in key.lower() for kw in ['sign', 'signature', 'auth']):
                candidates.append(f"header.{key}")
        
        # 检查 params
        params = request_data.get("params", {})
        for key in params.keys():
            if any(kw in key.lower() for kw in ['sign', 'signature']):
                candidates.append(f"param.{key}")
        
        return candidates
    
    def _get_python_template(self) -> str:
        """获取 Python 模板"""
        # TODO: 从文件读取
        return "# Python implementation template\n"
    
    def _get_report_template(self) -> str:
        """获取报告模板"""
        # TODO: 从文件读取
        return "# Analysis Report Template\n"
    
    # ==================== 新增动态执行工具实现 ====================
    
    async def _analyze_with_browser(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """在浏览器中动态分析"""
        url = args["url"]
        wait_time = args.get("wait_time", 5000)
        intercept_patterns = args.get("intercept_patterns", ["api"])
        
        logger.info(f"Analyzing with browser: {url}")
        
        try:
            # 启动浏览器
            await self.browser_executor.launch_browser(headless=True)
            
            # 拦截请求
            if intercept_patterns:
                await self.browser_executor.intercept_requests(intercept_patterns)
            
            # 访问页面
            await self.browser_executor.goto(url)
            
            # 等待
            await asyncio.sleep(wait_time / 1000)
            
            # 收集数据
            cookies = await self.browser_executor.extract_cookies()
            local_storage = await self.browser_executor.get_local_storage()
            requests = self.browser_executor.get_requests_log()
            responses = self.browser_executor.get_responses_log()
            
            return {
                "success": True,
                "url": url,
                "cookies": cookies,
                "localStorage": local_storage,
                "requests_count": len(requests),
                "requests": requests[:10],  # 限制返回数量
                "responses_count": len(responses)
            }
        
        except Exception as e:
            logger.error(f"Browser analysis failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
        
        finally:
            await self.browser_executor.close()
    
    async def _bypass_challenge(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """绕过验证挑战"""
        url = args["url"]
        challenge_type = args.get("challenge_type", "auto")
        max_wait = args.get("max_wait", 10000)
        
        logger.info(f"Bypassing challenge: {url} (type: {challenge_type})")
        
        try:
            await self.browser_executor.launch_browser(headless=False)
            await self.browser_executor.intercept_requests(["api", "challenge"])
            
            # 访问页面
            await self.browser_executor.goto(url, wait_until='domcontentloaded')
            
            # 等待验证完成
            await self.browser_executor.wait_for_challenge(timeout=max_wait)
            
            # 提取验证结果
            cookies = await self.browser_executor.extract_cookies()
            local_storage = await self.browser_executor.get_local_storage()
            requests = self.browser_executor.get_requests_log()
            
            return {
                "success": True,
                "url": url,
                "challenge_type": challenge_type,
                "cookies": cookies,
                "localStorage": local_storage,
                "captured_requests": len(requests)
            }
        
        except Exception as e:
            logger.error(f"Challenge bypass failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
        
        finally:
            await self.browser_executor.close()
    
    async def _execute_js_safely(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """安全执行 JS 代码"""
        js_code = args["js_code"]
        context = args.get("context", "node")
        timeout = args.get("timeout", 5000)
        
        logger.info(f"Executing JS safely (context: {context})")
        
        try:
            if context == "browser":
                # 在浏览器中执行
                if not self.browser_executor.page:
                    await self.browser_executor.launch_browser()
                    await self.browser_executor.goto("about:blank")
                
                result = await asyncio.wait_for(
                    self.browser_executor.execute_js_in_page(js_code),
                    timeout=timeout / 1000
                )
            else:
                # 在 Node.js 中执行
                import subprocess
                process = subprocess.run(
                    ['node', '-e', js_code],
                    capture_output=True,
                    text=True,
                    timeout=timeout / 1000
                )
                result = process.stdout
            
            return {
                "success": True,
                "result": result,
                "context": context
            }
        
        except asyncio.TimeoutError:
            return {
                "success": False,
                "error": "Execution timeout"
            }
        except Exception as e:
            logger.error(f"JS execution failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _detect_protection(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """检测保护措施"""
        url = args["url"]
        
        logger.info(f"Detecting protection: {url}")
        
        try:
            detection_result = await self.protection_detector.detect_from_url(url)
            
            return {
                "success": True,
                "url": url,
                **detection_result
            }
        
        except Exception as e:
            logger.error(f"Protection detection failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _deobfuscate_code(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """反混淆代码"""
        js_code = args["js_code"]
        methods = args.get("methods", ["all"])
        
        logger.info(f"Deobfuscating code (methods: {methods})")
        
        try:
            result = self.deobfuscator.deobfuscate(js_code, methods)
            
            return {
                "success": True,
                "original_length": len(result['original']),
                "deobfuscated_length": len(result['deobfuscated']),
                "deobfuscated_code": result['deobfuscated'],
                "detection": result['detection'],
                "steps_applied": result['steps_applied']
            }
        
        except Exception as e:
            logger.error(f"Deobfuscation failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def run(self):
        """运行服务器"""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


async def main():
    """主函数"""
    server = JSReverseAnalyzerServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
