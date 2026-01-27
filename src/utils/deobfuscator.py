"""
JS 反混淆工具

提供多种 JS 代码反混淆和美化功能
"""
import re
import jsbeautifier
from typing import Dict, Optional


class JSDeobfuscator:
    """JS 反混淆器"""
    
    def __init__(self):
        self.beautifier_options = jsbeautifier.default_options()
        self.beautifier_options.indent_size = 2
        self.beautifier_options.preserve_newlines = True
        self.beautifier_options.max_preserve_newlines = 2
   
    def beautify(self, js_code: str) -> str:
        """
        美化 JS 代码
        
        Args:
            js_code: 原始 JS 代码
            
        Returns:
            美化后的代码
        """
        try:
            return jsbeautifier.beautify(js_code, self.beautifier_options)
        except Exception as e:
            return f"// 美化失败: {str(e)}\n{js_code}"
    
    def decode_hex_strings(self, js_code: str) -> str:
        """
        解码十六进制字符串
        
        Args:
            js_code: 包含十六进制编码的代码
            
        Returns:
            解码后的代码
        """
        def replace_hex(match):
            try:
                hex_str = match.group(1)
                decoded = bytes.fromhex(hex_str).decode('utf-8')
                return f'"{decoded}"'
            except:
                return match.group(0)
        
        # 匹配类似 "\x48\x65\x6c\x6c\x6f" 的模式
        pattern = r'"((?:\\x[0-9a-fA-F]{2})+)"'
        result = re.sub(pattern, replace_hex, js_code)
        return result
    
    def decode_unicode_strings(self, js_code: str) -> str:
        """
        解码 Unicode 字符串
        
        Args:
            js_code: 包含 Unicode 编码的代码
            
        Returns:
            解码后的代码
        """
        def replace_unicode(match):
            try:
                unicode_str = match.group(1)
                # 替换 \u 为实际字符
                decoded = unicode_str.encode().decode('unicode_escape')
                return f'"{decoded}"'
            except:
                return match.group(0)
        
        # 匹配类似 "\u0048\u0065\u006c\u006c\u006f" 的模式
        pattern = r'"((?:\\u[0-9a-fA-F]{4})+)"'
        result = re.sub(pattern, replace_unicode, js_code)
        return result
    
    def simplify_array_access(self, js_code: str) -> str:
        """
        简化数组访问混淆
        
        将 arr["0"] 转换为 arr[0]
        将 obj["prop"] 转换为 obj.prop
        
        Args:
            js_code: 原始代码
            
        Returns:
            简化后的代码
        """
        # arr["123"] -> arr[123]
        js_code = re.sub(r'\[\"(\d+)\"\]', r'[\1]', js_code)
        
        # obj["validProp"] -> obj.validProp
        js_code = re.sub(r'\[\"([a-zA-Z_$][a-zA-Z0-9_$]*)\"\]', r'.\1', js_code)
        
        return js_code
    
    def rename_obfuscated_vars(self, js_code: str) -> str:
        """
        重命名混淆的变量名
        
        将 _0x1234 类型的变量重命名为更可读的形式
        
        Args:
            js_code: 原始代码
            
        Returns:
            重命名后的代码
        """
        # 查找所有 _0x 开头的变量
        pattern = r'_0x[0-9a-f]+'
        matches = re.findall(pattern, js_code)
        
        # 创建映射
        var_map = {}
        for i, var in enumerate(set(matches)):
            var_map[var] = f'var_{i}'
        
        # 替换
        for old_var, new_var in var_map.items():
            js_code = js_code.replace(old_var, new_var)
        
        return js_code
    
    def remove_dead_code(self, js_code: str) -> str:
        """
        移除死代码
        
        移除明显不会执行的代码
        
        Args:
            js_code: 原始代码
            
        Returns:
            清理后的代码
        """
        # 移除 if (false) { ... }
        js_code = re.sub(r'if\s*\(\s*false\s*\)\s*\{[^}]*\}', '', js_code)
        
        # 移除 while (false) { ... }
        js_code = re.sub(r'while\s*\(\s*false\s*\)\s*\{[^}]*\}', '', js_code)
        
        return js_code
    
    def detect_obfuscation_type(self, js_code: str) -> Dict:
        """
        检测混淆类型
        
        Args:
            js_code: JS 代码
            
        Returns:
            检测结果
        """
        types = []
        
        # 检测十六进制编码
        if re.search(r'\\x[0-9a-fA-F]{2}', js_code):
            types.append('hex_encoding')
        
        # 检测 Unicode 编码
        if re.search(r'\\u[0-9a-fA-F]{4}', js_code):
            types.append('unicode_encoding')
        
        # 检测变量名混淆
        if re.search(r'_0x[0-9a-f]+', js_code):
            types.append('variable_obfuscation')
        
        # 检测 eval 混淆
        if re.search(r'eval\s*\(', js_code):
            types.append('eval_obfuscation')
        
        # 检测 Function 构造器
        if re.search(r'Function\s*\(', js_code):
            types.append('function_constructor')
        
        # 检测数组索引混淆
        if re.search(r'\[\"[^\"]+\"\]', js_code):
            types.append('array_index_obfuscation')
        
        # 检测控制流平坦化
        if re.search(r'switch\s*\(\s*\w+\s*\[\s*\w+\s*\+\+\s*\]\s*\)', js_code):
            types.append('control_flow_flattening')
        
        return {
            'types': types,
            'count': len(types),
            'is_obfuscated': len(types) > 0
        }
    
    def deobfuscate(self, js_code: str, methods: Optional[list] = None) -> Dict:
        """
        自动反混淆
        
        Args:
            js_code: 混淆的 JS 代码
            methods: 要应用的方法列表 (默认全部)
            
        Returns:
            反混淆结果
        """
        original = js_code
        
        # 检测混淆类型
        detection = self.detect_obfuscation_type(js_code)
        
        # 默认应用所有方法
        if methods is None:
            methods = ['all']
        
        steps = []
        
        if 'all' in methods or 'hex' in methods:
            js_code = self.decode_hex_strings(js_code)
            steps.append('decode_hex')
        
        if 'all' in methods or 'unicode' in methods:
            js_code = self.decode_unicode_strings(js_code)
            steps.append('decode_unicode')
        
        if 'all' in methods or 'array' in methods:
            js_code = self.simplify_array_access(js_code)
            steps.append('simplify_array_access')
        
        if 'all' in methods or 'vars' in methods:
            js_code = self.rename_obfuscated_vars(js_code)
            steps.append('rename_vars')
        
        if 'all' in methods or 'dead' in methods:
            js_code = self.remove_dead_code(js_code)
            steps.append('remove_dead_code')
        
        if 'all' in methods or 'beautify' in methods:
            js_code = self.beautify(js_code)
            steps.append('beautify')
        
        return {
            'original': original,
            'deobfuscated': js_code,
            'detection': detection,
            'steps_applied': steps,
            'improvement': len(js_code) - len(original)
        }


# 便捷函数
def quick_deobfuscate(js_code: str) -> str:
    """
    快速反混淆
    
    Args:
        js_code: 混淆的代码
        
    Returns:
        反混淆后的代码
    """
    deobfuscator = JSDeobfuscator()
    result = deobfuscator.deobfuscate(js_code)
    return result['deobfuscated']


def beautify_js(js_code: str) -> str:
    """
    美化 JS 代码
    
    Args:
        js_code: 原始代码
        
    Returns:
        美化后的代码
    """
    deobfuscator = JSDeobfuscator()
    return deobfuscator.beautify(js_code)
