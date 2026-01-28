# JS 逆向分析示例

## 示例 1: vbdata.cn (CRC32 + MD5)

### 用户请求
```
分析 https://vbdata.cn/eventList 返回的 js 文件，分析出所需要的 js 逆向算法
```

### 分析结果

**算法类型**: CRC32 + MD5

**关键步骤**:
1. 获取秒级时间戳
2. 计算 CRC32 并取前3位
3. 组合时间戳 = 原时间戳 + CRC32前3位
4. 签名 = MD5(JSON参数 + 组合时间戳)

**Python 实现**:
```python
def crc32(data):
    crc_table = []
    for i in range(256):
        c = i
        for j in range(8):
            if c & 1:
                c = 0xEDB88320 ^ (c >> 1)
            else:
                c = c >> 1
        crc_table.append(c)
    
    crc = 0xFFFFFFFF
    for byte in data.encode('utf-8'):
        crc = (crc >> 8) ^ crc_table[(crc ^ byte) & 0xFF]
    
    return (crc ^ 0xFFFFFFFF) & 0xFFFFFFFF

def generate_timestamp():
    timestamp_sec = int(time.time())
    crc32_value = crc32(str(timestamp_sec))
    crc32_prefix = str(crc32_value)[:3]
    timestamp = int(str(timestamp_sec) + crc32_prefix)
    return timestamp

def generate_sign(params, timestamp):
    sign_str = json.dumps(params, separators=(',', ':')) + str(timestamp)
    sign = hashlib.md5(sign_str.encode('utf-8')).hexdigest()
    return sign
```

---

## 示例 2: 常见 MD5 签名

### 算法识别

从 JS 代码中找到：
```javascript
function sign(params, timestamp, secret) {
    var str = sortParams(params) + timestamp + secret;
    return md5(str);
}
```

### Python 实现

```python
import hashlib

def sort_params(params):
    """按字典序排序参数"""
    sorted_keys = sorted(params.keys())
    return '&'.join([f"{k}={params[k]}" for k in sorted_keys])

def generate_sign(params, timestamp, secret):
    """生成 MD5 签名"""
    param_str = sort_params(params)
    sign_str = param_str + str(timestamp) + secret
    return hashlib.md5(sign_str.encode('utf-8')).hexdigest()
```

---

## 示例 3: AES 加密参数

### 算法识别

```javascript
var encrypted = CryptoJS.AES.encrypt(
    JSON.stringify(params),
    CryptoJS.enc.Utf8.parse(key),
    {
        iv: CryptoJS.enc.Utf8.parse(iv),
        mode: CryptoJS.mode.CBC,
        padding: CryptoJS.pad.Pkcs7
    }
);
```

### Python 实现

```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import base64
import json

def aes_encrypt(data, key, iv):
    """AES CBC 加密"""
    cipher = AES.new(key.encode('utf-8'), AES.MODE_CBC, iv.encode('utf-8'))
    plaintext = json.dumps(data, separators=(',', ':')).encode('utf-8')
    ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))
    return base64.b64encode(ciphertext).decode('utf-8')
```

---

## 示例 4: 瑞数(Ruishu)动态防护系统 ⭐⭐⭐⭐⭐

> **难度**: 专家级 | **完整案例**: [ruishu_dynamic_protection.md](./ruishu_dynamic_protection.md)

### 简介

瑞数动态防护是中国最先进的反爬虫技术之一，采用：
- 动态JS路径（每次都变化）
- 代码虚拟机 + 多层混淆
- Meta标签加密存储配置
- 多维度环境检测

### 核心技术

1. **字符偏移解码** (Caesar变体)
2. **Base-87变长编码**
3. **自定义Base64**
4. **VM字节码解释执行**

### 学习要点

- ✅ 理解高级混淆技术
- ✅ 掌握动态分析方法
- ✅ 学习浏览器Hook技巧
- ✅ 了解QuickJS使用

> **注意**: 此案例仅提供分析思路和练习，不包含完整绕过方案。适合有JS逆向基础的学习者。

---

## 分析流程总结

1. **获取页面** → `read_url_content`
2. **识别 JS** → 分析 script 标签
3. **下载 JS** → `read_url_content` (JS文件)
4. **提取算法** → 查找关键字和函数
5. **生成报告** → Markdown 格式
6. **Python 实现** → 可运行代码

## 常见问题

### Q: JS 代码太混淆，看不懂怎么办？
A: 重点关注网络请求部分，使用浏览器 Network 面板查看实际请求参数和响应。

### Q: 如何验证逆向的代码是否正确？
A: 对比浏览器实际请求的 headers 和 body，确保 timestamp、sign 等字段一致。

### Q: 遇到动态加载的 JS 怎么办？
A: 查看页面源代码中的动态 script 标签，或使用浏览器 Sources 面板找到实际执行的 JS。

