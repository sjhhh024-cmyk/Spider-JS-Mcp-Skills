# 瑞数(Ruishu)动态防护系统技术分析

## ⚠️ 免责声明

本文档仅供技术研究和学习使用，不提供任何绕过方案。

---

## 案例信息

- **目标网站**: 中国药物临床试验登记与信息公示平台
- **URL**: `http://www.chinadrugtrials.org.cn/clinicaltrials.searchlist.dhtml`
- **防护系统**: 瑞数(Ruishu/BotGate) 第五代动态防护
- **分析时间**: 2026-01-28
- **难度等级**: ⭐⭐⭐⭐⭐

---

## 1. HTTP响应特征

### 1.1 基本请求测试

```python
import requests

# 首次请求
response = requests.get('http://www.chinadrugtrials.org.cn/...')
print(response.status_code)  # 输出: 403 Forbidden

# 添加User-Agent
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
response = requests.get(url, headers=headers)
print(response.status_code)  # 仍然是 403
```

**结论**: 基本的HTTP请求头无法通过验证，需要更复杂的机制。

### 1.2 页面结构特征

使用curl获取HTML：

```bash
curl -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64)" \
     "http://www.chinadrugtrials.org.cn/..." \
     -o page.html
```

发现关键元素：

```html
<meta id="9DhefwqGPrzGxEp9hPaoag" content="Lossp+spyHp2Ip2|p|Up-qp..." />
<script src="/4QbVtADbnLVIc/c.FxJzG50F.6152bb9.js?D9PVtGL=6152bb"></script>
```

**关键观察**:
1. Meta标签ID每次访问都不同
2. JS文件路径包含随机字符串（如`6152bb9`）
3. Meta标签content包含加密数据

---

## 2. JavaScript代码分析

### 2.1 混淆特征识别

从外部JS文件提取的代码片段：

```javascript
function _$Al(){
    return "|ha|nro|rene|ttpreeypo|auso|aaAapcEnMom|etsrIdrUeneRtIuljbnc|ot|tvccnOneCiFeDar";
}

function _$zA(){
    var _$aW=_$DJ(_$eO(_$v3()))("9DhefwqGPrzGxEp9hPaoag"),_$lz=0,_$zq={};
    _$zq._$zL=_$CZ;
    _$zq._$kw=_$j5;
    return _$zq;
}
```

**混淆技术**:
- 所有变量名使用 `_$` 前缀 + 2-3个字符
- 字符串以 `|` 分隔存储
- 多层函数嵌套调用
- 无意义的函数命名

### 2.2 字符偏移解码算法

从代码中识别出Caesar密码的变体：

```javascript
function _$eO(_$zq){
    var _$j5,_$CZ=_$zk(_$zq),_$Dr=new _$Hn(_$CZ-1);
    var _$aW=_$Hw.call(_$zq,0)-40;  // 偏移量基准
    
    for (var _$lz=0,_$dk=1;_$dk<_$CZ; ++_$dk){
        _$j5=_$Hw.call(_$zq,_$dk);
        if(_$j5>=40 && _$j5<127){
            _$j5+=_$aW;
            if(_$j5>=127)_$j5=_$j5-87;
        }
        _$Dr[_$lz++]=_$j5;
    }
    return _$FE.apply(null,_$Dr);
}
```

**算法特点**:
- 第一个字符作为偏移基准（减40）
- 对ASCII码40-127范围的字符进行偏移
- 超过127时减87实现循环

### 2.3 Base-87变长编码

Meta标签数据使用自定义的变长编码：

```javascript
function read_len(buf, index){
    var c = buf.charCodeAt(index);
    
    if(c >= 40){
        // 短格式：直接值
        return (c - 40), index + 1;
    }
    
    // 长格式：多字节编码
    var n = 39 - c;
    var val = 0;
    for (var k = 0; k < n; k++){
        val = val * 87 + (buf.charCodeAt(index + 1 + k) - 40);
    }
    return (val + 87), index + 1 + n;
}
```

**编码规则**:
- 值 < 40: 后续n字节按87进制累加
- 值 >= 40: 直接值减40
- 基数为87

### 2.4 自定义Base64实现

发现非标准的Base64编码：

```javascript
function _$if(_$Dr,_$dk){
    if(typeof _$Dr===_$ll())_$Dr=_$E1(_$Dr);
    if(!_$dk)_$dk=_$BP();  // 获取自定义字符表
    
    var _$j5,_$aW=_$Gs=0,_$zq=_$Dr.length,_$CZ,_$lz;
    _$j5=new _$Hn(_$Hm[_$sr()](_$zq*4/3));
    
    while (_$aW<_$zq){
        _$CZ=_$Dr[_$aW++];
        _$j5[_$Gs++]=_$dk[_$CZ>>2];
        _$lz=_$Dr[_$aW++];
        _$j5[_$Gs++]=_$dk[((_$CZ&3)<<4)|(_$lz>>4)];
        // ...
    }
    return _$j5.join('');
}
```

**特点**:
- 不使用标准Base64字符表
- 通过`_$BP()`动态生成字符表
- 编码逻辑与标准Base64类似（6位分组）

---

## 3. 核心防护机制

### 3.1 动态JS路径

每次请求JS文件路径不同：

```
第1次: /4QbVtADbnLVIc/c.FxJzG50F.6152bb9.js?D9PVtGL=6152bb
第2次: /8RcXvBEgoMWJd/d.TyKaH61G.7263cc8.js?E5QWuHM=7263cc
第3次: /3FmYvCEjoLXKe/e.UzLbI72H.8374dd9.js?F6RXvIM=8374dd
```

**作用**: 防止缓存和直接访问固定JS文件

### 3.2 Meta标签数据流

```mermaid
graph LR
    A[Meta标签] -->|加密数据| B[JS读取]
    B --> C[Base-87解码]
    C --> D[字符偏移解码]
    D --> E[获取配置参数]
    E --> F[驱动后续逻辑]
```

### 3.3 环境检测代码

#### 反调试检测

```javascript
function _$vw(){
    debugger;  // 强制断点
}

// 在关键位置插入反调试
if(some_condition){
    _$vw();
}
```

#### 执行时间检测

```javascript
var _$start_time = new Date().getTime();

// 执行核心逻辑...

var _$end_time = new Date().getTime();
if(_$end_time - _$start_time > 12000){
    // 执行时间超过12秒，标记为异常
    _$GJ(1,1);
    _$d2(13,1);
}
```

#### 调用栈分析

```javascript
function _$ze(_$zq){
    var _$dk = _$BZ && new _$BZ();
    if(_$dk){
        var _$lz = _$dk[_$lv()];
        var _$aW = _$lz[_$aC()]();
        // 分析调用栈，检测是否来自自动化工具
    }
}
```

### 3.4 Cookie生成流程

从Meta到Cookie的完整流程：

```
1. 解析Meta标签 → 获取加密配置
2. 解码配置数据 → 获取参数和密钥
3. 执行环境检测 → 验证运行环境
4. 生成指纹数据 → 浏览器特征
5. 加密指纹数据 → 使用动态算法
6. 设置Cookie → FSSBBIl1UgzbN7N80T
```

---

## 4. 技术细节总结

### 4.1 核心技术栈

| 技术 | 难度 | 说明 |
|------|------|------|
| **字符偏移解码** | ⭐⭐⭐ | Caesar密码变体，偏移量动态 |
| **Base-87编码** | ⭐⭐⭐⭐ | 自定义变长编码，需完整还原 |
| **自定义Base64** | ⭐⭐⭐ | 非标准字符表，动态生成 |
| **VM解释执行** | ⭐⭐⭐⭐⭐ | 字节码虚拟机，极难逆向 |
| **环境指纹** | ⭐⭐⭐⭐ | 多维度检测 |
| **动态混淆** | ⭐⭐⭐⭐⭐ | 每次代码都不同 |

### 4.2 分析工具

**静态分析**:
```bash
# 获取页面
curl -A "Mozilla/5.0..." http://example.com/ -o page.html

# 提取JS URL
grep -oP 'src="\K[^"]*\.js[^"]*' page.html

# 美化JS代码
js-beautify obfuscated.js > formatted.js
```

**动态分析**:
```javascript
// Hook eval
var originalEval = eval;
eval = function(code) {
    console.log('EVAL:', code.substring(0, 100));
    return originalEval(code);
};

// Hook document.cookie
Object.defineProperty(document, 'cookie', {
    set: function(val) {
        console.log('Cookie Set:', val);
        console.trace();
    }
});
```

### 4.3 关键代码定位

使用Chrome DevTools定位关键函数：

1. **Sources面板** → 搜索关键字
   - `"cookie"` - Cookie相关操作
   - `"meta"` - Meta标签读取
   - `"debugger"` - 反调试代码

2. **Network面板** → 查看XHR请求
   - 观察请求参数
   - 提取签名算法线索

3. **Console面板** → 执行Hook代码
   - 捕获eval动态代码
   - 追踪函数调用链

---

## 5. 相关技术文档

### 同类防护系统

- **阿卡迈(Akamai)** Bot Manager
- **PerimeterX** Bot Defender
- **Cloudflare** Bot Management
- **DataDome** Bot Protection

### 技术参考

- [JavaScript混淆](https://en.wikipedia.org/wiki/Obfuscation_(software))
- [浏览器指纹](https://fingerprintjs.com/)
- [Caesar密码](https://en.wikipedia.org/wiki/Caesar_cipher)

---

## 6. 法律声明

本文档仅供技术研究和学术交流使用，不得用于：
- 未经授权的数据采集
- 绕过网站安全防护
- 其他违法行为

请遵守：
- 目标网站服务条款
- 《网络安全法》
- 相关法律法规
