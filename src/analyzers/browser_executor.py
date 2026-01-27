"""
浏览器自动化执行器

使用 Playwright 在真实浏览器环境中执行 JS 代码和分析网站
"""
import asyncio
import json
from typing import Dict, List, Optional, Any
from playwright.async_api import async_playwright, Browser, Page, Request


class BrowserExecutor:
    """浏览器自动化执行器"""
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.context = None
        self.page: Optional[Page] = None
        self.playwright = None
        self.requests_log: List[Dict] = []
        self.responses_log: List[Dict] = []
    
    async def launch_browser(self, headless: bool = True, **options):
        """
        启动 Playwright 浏览器
        
        Args:
            headless: 是否无头模式
            **options: 其他浏览器选项
        """
        self.playwright = await async_playwright().start()
        
        # 使用 stealth 配置避免被检测
        launch_options = {
            'headless': headless,
            'args': [
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
            ]
        }
        launch_options.update(options)
        
        self.browser = await self.playwright.chromium.launch(**launch_options)
        
        # 创建上下文，模拟真实用户
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='zh-CN',
            timezone_id='Asia/Shanghai'
        )
        
        # 添加 stealth 脚本
        await self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        self.page = await self.context.new_page()
        return self.page
    
    async def goto(self, url: str, wait_until: str = 'networkidle', timeout: int = 30000):
        """
        访问 URL
        
        Args:
            url: 目标 URL
            wait_until: 等待条件 (load/domcontentloaded/networkidle)
            timeout: 超时时间(毫秒)
        """
        if not self.page:
            await self.launch_browser()
        
        response = await self.page.goto(url, wait_until=wait_until, timeout=timeout)
        return response
    
    async def execute_js_in_page(self, js_code: str) -> Any:
        """
        在页面上下文中执行 JS 代码
        
        Args:
            js_code: 要执行的 JavaScript 代码
            
        Returns:
            执行结果
        """
        if not self.page:
            raise RuntimeError("浏览器未启动")
        
        result = await self.page.evaluate(js_code)
        return result
    
    async def intercept_requests(self, patterns: Optional[List[str]] = None):
        """
        拦截网络请求并记录
        
        Args:
            patterns: 要拦截的 URL 模式列表（支持通配符）
        """
        if not self.page:
            raise RuntimeError("浏览器未启动")
        
        async def handle_request(request: Request):
            url = request.url
            
            # 检查是否匹配模式
            if patterns:
                match = any(pattern in url for pattern in patterns)
                if not match:
                    return
            
            # 记录请求
            request_data = {
                'url': url,
                'method': request.method,
                'headers': dict(request.headers),
                'post_data': request.post_data
            }
            self.requests_log.append(request_data)
            
            # 尝试获取响应
            try:
                response = await request.response()
                if response:
                    response_data = {
                        'url': url,
                        'status': response.status,
                        'headers': dict(response.headers),
                        'body': await response.text() if response.ok else None
                    }
                    self.responses_log.append(response_data)
            except Exception as e:
                print(f"获取响应失败: {e}")
        
        self.page.on('request', handle_request)
    
    async def extract_cookies(self) -> List[Dict]:
        """
        提取当前上下文的所有 Cookie
        
        Returns:
            Cookie 列表
        """
        if not self.context:
            return []
        
        cookies = await self.context.cookies()
        return cookies
    
    async def wait_for_selector(self, selector: str, timeout: int = 30000):
        """
        等待元素出现
        
        Args:
            selector: CSS 选择器
            timeout: 超时时间(毫秒)
        """
        if not self.page:
            raise RuntimeError("浏览器未启动")
        
        await self.page.wait_for_selector(selector, timeout=timeout)
    
    async def wait_for_challenge(self, timeout: int = 10000):
        """
        等待验证挑战完成
        
        检测常见的验证挑战元素消失或成功跳转
        
        Args:
            timeout: 超时时间(毫秒)
        """
        if not self.page:
            raise RuntimeError("浏览器未启动")
        
        # 常见验证挑战的特征
        challenge_indicators = [
            '#challenge-form',  # Cloudflare
            '.challenge-running',  # 通用挑战
            '[id*="captcha"]',  # reCAPTCHA
            '[class*="verification"]',  # 验证中
        ]
        
        try:
            # 等待任一挑战元素出现
            await self.page.wait_for_selector(
                ','.join(challenge_indicators),
                state='attached',
                timeout=3000
            )
            
            # 等待挑战元素消失
            await self.page.wait_for_selector(
                ','.join(challenge_indicators),
                state='detached',
                timeout=timeout
            )
        except Exception:
            # 如果没有检测到挑战元素，直接继续
            pass
        
        # 额外等待确保页面稳定
        await self.page.wait_for_load_state('networkidle', timeout=5000)
    
    async def get_local_storage(self) -> Dict:
        """
        获取 localStorage 数据
        
        Returns:
            localStorage 键值对
        """
        if not self.page:
            return {}
        
        storage = await self.page.evaluate("""
            () => {
                let items = {};
                for (let i = 0; i < localStorage.length; i++) {
                    let key = localStorage.key(i);
                    items[key] = localStorage.getItem(key);
                }
                return items;
            }
        """)
        return storage
    
    async def get_session_storage(self) -> Dict:
        """
        获取 sessionStorage 数据
        
        Returns:
            sessionStorage 键值对
        """
        if not self.page:
            return {}
        
        storage = await self.page.evaluate("""
            () => {
                let items = {};
                for (let i = 0; i < sessionStorage.length; i++) {
                    let key = sessionStorage.key(i);
                    items[key] = sessionStorage.getItem(key);
                }
                return items;
            }
        """)
        return storage
    
    async def screenshot(self, path: Optional[str] = None) -> bytes:
        """
        截图
        
        Args:
            path: 保存路径（可选）
            
        Returns:
            截图字节数据
        """
        if not self.page:
            raise RuntimeError("浏览器未启动")
        
        screenshot_bytes = await self.page.screenshot(path=path, full_page=True)
        return screenshot_bytes
    
    async def close(self):
        """关闭浏览器"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    def get_requests_log(self) -> List[Dict]:
        """获取拦截的请求日志"""
        return self.requests_log
    
    def get_responses_log(self) -> List[Dict]:
        """获取拦截的响应日志"""
        return self.responses_log
    
    def clear_logs(self):
        """清空日志"""
        self.requests_log = []
        self.responses_log = []


# 便捷函数
async def quick_analyze(url: str, wait_time: int = 5000, intercept_patterns: Optional[List[str]] = None) -> Dict:
    """
    快速分析网站
    
    Args:
        url: 目标 URL
        wait_time: 等待时间(毫秒)
        intercept_patterns: 要拦截的请求模式
        
    Returns:
        分析结果
    """
    executor = BrowserExecutor()
    
    try:
        # 启动浏览器
        await executor.launch_browser(headless=True)
        
        # 开始拦截
        if intercept_patterns:
            await executor.intercept_requests(intercept_patterns)
        
        # 访问页面
        await executor.goto(url)
        
        # 等待
        await asyncio.sleep(wait_time / 1000)
        
        # 收集数据
        cookies = await executor.extract_cookies()
        local_storage = await executor.get_local_storage()
        session_storage = await executor.get_session_storage()
        requests = executor.get_requests_log()
        responses = executor.get_responses_log()
        
        return {
            'url': url,
            'cookies': cookies,
            'localStorage': local_storage,
            'sessionStorage': session_storage,
            'requests': requests,
            'responses': responses
        }
    
    finally:
        await executor.close()


async def bypass_5s_shield(url: str, max_wait: int = 10000) -> Dict:
    """
    绕过五秒盾
    
    Args:
        url: 目标 URL
        max_wait: 最大等待时间(毫秒)
        
    Returns:
        绕过后的 Cookie 和参数
    """
    executor = BrowserExecutor()
    
    try:
        await executor.launch_browser(headless=False)  # 显示浏览器便于调试
        await executor.intercept_requests(['api', 'challenge'])
        
        # 访问页面
        await executor.goto(url, wait_until='domcontentloaded')
        
        # 等待验证完成
        await executor.wait_for_challenge(timeout=max_wait)
        
        # 提取验证结果
        cookies = await executor.extract_cookies()
        local_storage = await executor.get_local_storage()
        
        return {
            'success': True,
            'url': url,
            'cookies': cookies,
            'localStorage': local_storage,
            'requests': executor.get_requests_log()
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
    
    finally:
        await executor.close()
