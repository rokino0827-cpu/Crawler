# 📖 获取 Twitter Cookies 完整指南

## 🎯 为什么需要完整的 Cookies？

Twitter 的登录状态需要多个 Cookie 协同工作：

| Cookie 名称 | 作用 | 是否必需 |
|------------|------|---------|
| `auth_token` | 认证令牌 | ✅ 必需 |
| `ct0` | CSRF 令牌 | ✅ 必需 |
| `_twitter_sess` | 会话数据 | ✅ 必需 |
| `guest_id` | 访客标识 | ⚠️ 建议 |
| `personalization_id` | 个性化 ID | ⚠️ 建议 |
| `kdt` | 追踪标识 | ⚠️ 建议 |

**单个 auth_token 是不够的！**

---

## ✅ 方法 1: EditThisCookie 扩展（推荐）

### 步骤 1: 安装扩展

在 Windows 浏览器（Chrome/Edge）中安装：
- Chrome: https://chrome.google.com/webstore/detail/editthiscookie/fngmhnnpilhplaeedifhccceomclgfbg

### 步骤 2: 登录 Twitter

访问 https://twitter.com 并登录您的账号

### 步骤 3: 导出 Cookies

1. 点击浏览器工具栏中的 **EditThisCookie** 图标
2. 点击右上角的 **"Export"** 按钮（像下载图标）
3. 会弹出一个文本框，里面是 JSON 格式的数据
4. 点击 **"Copy All"** 复制所有内容

### 步骤 4: 保存到 WSL

```bash
# 在 WSL 中
cd /home/millenn/crawl4ai
nano twitter_cookies.json
# 粘贴刚才复制的 JSON
# 按 Ctrl+X, 然后 Y, 然后 Enter 保存
```

### ✅ 完整 Cookie JSON 示例

正确的格式应该类似这样（有 15-20 个 Cookie）：

```json
[
  {
    "domain": ".twitter.com",
    "expirationDate": 1767225600,
    "hostOnly": false,
    "httpOnly": true,
    "name": "auth_token",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "你的实际auth_token值"
  },
  {
    "domain": ".twitter.com",
    "expirationDate": 1735689600,
    "hostOnly": false,
    "httpOnly": false,
    "name": "ct0",
    "path": "/",
    "sameSite": "lax",
    "secure": true,
    "session": false,
    "storeId": "0",
    "value": "你的实际ct0值"
  },
  {
    "domain": ".twitter.com",
    "hostOnly": false,
    "httpOnly": true,
    "name": "_twitter_sess",
    "path": "/",
    "sameSite": "no_restriction",
    "secure": true,
    "session": true,
    "storeId": "0",
    "value": "你的实际session值"
  }
  // ... 还有十几个其他 Cookies
]
```

---

## ✅ 方法 2: 浏览器开发者工具

### 步骤 1: 打开开发者工具

在 Twitter 页面按 **F12**

### 步骤 2: 导航到 Cookies

1. 切换到 **"Application"** 标签（有些浏览器是 "Storage"）
2. 左侧展开 **"Cookies"** → **"https://twitter.com"**
3. 会看到所有 Cookie 列表

### 步骤 3: 复制所有 Cookie

**重要的 Cookies（按优先级）:**

1. **auth_token** (最重要)
   - 名称: `auth_token`
   - 值: 一长串字母数字
   - HttpOnly: ✅

2. **ct0** (CSRF token)
   - 名称: `ct0`
   - 值: 一长串十六进制
   - HttpOnly: ❌

3. **_twitter_sess** (Session)
   - 名称: `_twitter_sess`
   - 值: 很长的编码字符串
   - HttpOnly: ✅

### 步骤 4: 手动构建 JSON

将复制的 Cookie 信息构建成 JSON 格式：

```json
[
  {
    "domain": ".twitter.com",
    "name": "auth_token",
    "path": "/",
    "value": "复制的auth_token值",
    "expirationDate": 1767225600,
    "httpOnly": true,
    "secure": true
  },
  {
    "domain": ".twitter.com",
    "name": "ct0",
    "path": "/",
    "value": "复制的ct0值",
    "expirationDate": 1735689600,
    "httpOnly": false,
    "secure": true
  },
  {
    "domain": ".twitter.com",
    "name": "_twitter_sess",
    "path": "/",
    "value": "复制的session值",
    "httpOnly": true,
    "secure": true,
    "session": true
  }
]
```

---

## 🧪 验证 Cookies

保存后测试 Cookies 是否有效：

```bash
python3 twitter_wsl_fixed.py --test
```

**成功输出:**
```
🧪 测试 Twitter 访问...
✅ Cookies 有效 - 成功访问 Twitter!
```

**失败输出:**
```
❌ Cookies 无效 - 被重定向到登录页
```

---

## ⚠️ 常见错误

### ❌ 错误 1: 只有单个 Cookie

```json
[
  {
    "name": "auth_token",
    "value": "f8024da7daf4778be5e15a6cad67de570f1775ec"
  }
]
```

**问题:** Cookie 信息不完整
**解决:** 使用 EditThisCookie 导出完整 JSON

### ❌ 错误 2: Cookie 已过期

**现象:** 测试时提示无效

**解决:**
1. 重新登录 Twitter
2. 重新导出 Cookies
3. Cookie 一般有效期为几周

### ❌ 错误 3: 格式错误

**现象:** JSON 解析失败

**解决:** 确保：
- 使用正确的 JSON 格式
- 每个对象用逗号分隔
- 最后一个对象后面没有逗号

---

## 📝 快速检查清单

导出 Cookies 前确认：

- [ ] 已经登录 Twitter
- [ ] 使用 EditThisCookie 扩展
- [ ] 导出的是完整 JSON（不是单个值）
- [ ] JSON 包含至少 10+ 个 Cookie
- [ ] 包含 auth_token, ct0, _twitter_sess

---

## 🚀 下一步

Cookies 准备好后：

```bash
# 测试
python3 twitter_wsl_fixed.py --test

# 运行爬虫
python3 twitter_wsl_fixed.py "AI"
```

---

**提示:** Cookie 通常有效期为 2-4 周，过期后需要重新导出。
