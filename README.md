
# Web UI自动化测试框架

## 框架简介

这是一个基于 **Python + Playwright + Pytest + Allure + PO模式** 的Web UI自动化测试框架，具备以下特性：

- ✅ **PO设计模式**：页面对象模式，提高代码复用性和可维护性
- ✅ **数据驱动**：使用YAML文件管理测试数据
- ✅ **并行执行**：支持pytest-xdist多进程并行执行测试
- ✅ **Allure报告**：生成美观的测试报告
- ✅ **钉钉/企微通知**：测试完成后自动推送测试结果
- ✅ **Jenkins集成**：支持参数化构建
- ✅ **详细日志**：使用loguru记录完整的测试执行日志
- ✅ **失败截图**：测试失败自动截图并附加到Allure报告

## 技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Python | 3.8+ | 编程语言 |
| Playwright | 1.41.2 | Web自动化测试框架 |
| Pytest | 7.4.4 | 测试框架 |
| pytest-xdist | 3.5.0 | 并行执行插件 |
| allure-pytest | 2.13.2 | Allure报告集成 |
| PyYAML | 6.0.1 | YAML数据解析 |
| loguru | 0.7.2 | 日志库 |

## 目录结构

```
playwright/
├── common/              # 公共模块
│   ├── __init__.py
│   ├── config_manager.py    # 配置管理
│   ├── logger.py            # 日志管理
│   ├── notifier.py          # 钉钉/企微通知
│   └── data_driver.py       # 数据驱动
├── pages/               # 页面对象（PO模式）
│   ├── __init__.py
│   ├── base_page.py         # 页面基类
│   └── login_page.py        # 登录页面示例
├── testcases/           # 测试用例
│   ├── __init__.py
│   └── test_login.py        # 登录测试用例示例
├── data/                # 测试数据
│   └── login_data.yaml      # 登录测试数据
├── config/              # 配置文件
│   └── config.yaml          # 项目配置
├── logs/                # 日志目录（自动生成）
├── reports/             # 报告目录（自动生成）
│   ├── allure-results/     # Allure结果
│   └── allure-report/      # Allure报告
├── conftest.py          # Pytest配置
├── pytest.ini           # Pytest配置文件
├── requirements.txt     # 项目依赖
├── Jenkinsfile          # Jenkins Pipeline配置
├── run_tests.bat        # Windows运行脚本
└── README.md            # 说明文档
```

## 快速开始

### 1. 环境准备

#### 1.1 安装Python

确保已安装Python 3.8或更高版本：

```bash
python --version
```

#### 1.2 安装Allure（可选，用于查看报告）

- 下载Allure：https://github.com/allure-framework/allure2/releases
- 解压并配置环境变量
- 验证安装：

```bash
allure --version
```

### 2. 安装依赖

#### Windows用户（推荐）：

直接双击运行 `run_tests.bat`，脚本会自动：
- 创建虚拟环境
- 安装依赖
- 安装Playwright浏览器

#### 手动安装：

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 升级pip
pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt

# 安装Playwright浏览器
playwright install
```

### 3. 配置项目

编辑 `config/config.yaml` 文件，根据需要修改配置：

```yaml
# 浏览器配置
browser:
  type: "chromium"        # 浏览器类型: chromium, firefox, webkit
  headless: false          # 是否无头模式
  slow_mo: 100            # 慢速模式（毫秒）

# 钉钉通知配置（可选）
dingtalk:
  enabled: false           # 是否开启钉钉通知
  webhook: "your_webhook_url"
  keyword: "自动化测试"
  secret: ""

# 企业微信通知配置（可选）
wechat:
  enabled: false
  webhook: "your_webhook_url"
```

### 4. 运行测试

#### 方式一：使用运行脚本（Windows）

```bash
# 双击运行或命令行执行
run_tests.bat
```

#### 方式二：使用pytest命令

```bash
# 运行所有测试用例（串行）
python -m pytest

# 运行所有测试用例（并行，3个进程）
python -m pytest -n 3

# 只运行冒烟测试
python -m pytest -m smoke

# 只运行回归测试
python -m pytest -m regression

# 指定浏览器运行
python -m pytest --browser=firefox

# 使用无头模式
python -m pytest --headless=true
```

### 5. 查看Allure报告

```bash
# 生成Allure报告
allure generate reports/allure-results -o reports/allure-report --clean

# 打开Allure报告
allure open reports/allure-report
```

## 框架核心模块详解

### 1. 并行执行（pytest-xdist）

#### 关键设计：用例独立性

为了确保并行执行时多个浏览器互不干扰，框架采用了以下设计：

✅ **Fixture scope="function"**：每个测试用例都有独立的浏览器实例
✅ **独立的浏览器上下文**：每个用例使用独立的context，Cookie、缓存完全隔离
✅ **不使用全局变量**：所有数据通过fixture传递，不共享状态
✅ **独立的日志器**：每个测试用例有独立的日志实例

#### 使用方法

```bash
# 使用3个进程并行执行
python -m pytest -n 3

# 使用CPU核心数（自动检测）
python -m pytest -n auto
```

### 2. PO模式（页面对象模式）

#### 页面基类 (base_page.py)

封装了通用的页面操作方法：

```python
class BasePage:
    def goto(self, url):           # 打开页面
    def click(self, locator):       # 点击元素
    def fill(self, locator, value): # 输入文本
    def get_text(self, locator):    # 获取文本
    def assert_visible(self, locator): # 断言可见
    # ... 更多方法
```

#### 示例页面类 (login_page.py)

```python
class LoginPage(BasePage):
    # 元素定位器
    USERNAME_INPUT = "#username"
    PASSWORD_INPUT = "#password"
    LOGIN_BUTTON = "#login-btn"

    def login(self, username, password):
        self.input_username(username)
        self.input_password(password)
        self.click_login_button()
```

### 3. 数据驱动（YAML）

#### 测试数据文件 (data/login_data.yaml)

```yaml
- case_name: 正常登录
  username: "admin"
  password: "123456"
  expected: "登录成功"

- case_name: 用户名错误
  username: "wrong_user"
  password: "123456"
  expected: "用户名或密码错误"
```

#### 使用数据驱动

```python
from common.data_driver import pytest_data_driver

@allure.story("登录场景测试")
@pytest_data_driver("login_data.yaml")
def test_login_scenarios(self, login_page, data):
    login_page.login(data['username'], data['password'])
    login_page.assert_message_equals(data['expected'])
```

### 4. Allure报告

#### 常用装饰器

```python
import allure

@allure.feature("登录功能")          # 功能模块
@allure.story("登录场景测试")         # 子功能
@allure.title("用例标题")             # 用例标题
@allure.description("用例描述")        # 用例描述
@allure.severity(allure.severity_level.CRITICAL) # 严重级别
def test_example():
    with allure.step("步骤1"):        # 测试步骤
        pass
```

#### 严重级别

- `BLOCKER`：阻塞缺陷
- `CRITICAL`：严重缺陷
- `NORMAL`：一般缺陷
- `MINOR`：次要缺陷
- `TRIVIAL`：轻微缺陷

## Playwright API 详解

### 1. 选择器（Selectors）

Playwright支持多种选择器策略：

#### CSS选择器

```python
# ID选择器
page.click("#username")

# 类选择器
page.click(".btn-primary")

# 属性选择器
page.click("[name='password']")

# 组合选择器
page.click("form.login-form input[type='submit']")
```

#### XPath选择器

```python
# 使用xpath=前缀
page.click("xpath=//button[contains(text(),'登录')]")

# 简写方式（默认就是XPath）
page.click("//button[contains(text(),'登录')]")
```

#### 文本选择器

```python
# 精确匹配文本
page.click("text=登录")

# 模糊匹配（使用引号）
page.click("text='登录'")

# 正则表达式
page.click("text=/登录|Login/")
```

#### 测试ID选择器（推荐）

```python
# 使用data-testid属性
page.click("data-testid=login-button")
```

#### 链式选择器

```python
# 先找form，再找里面的input
page.locator("form").locator("input[name='username']").click()
```

### 2. 页面操作（Page Actions）

#### 导航

```python
# 打开URL
page.goto("https://www.example.com")

# 后退
page.go_back()

# 前进
page.go_forward()

# 刷新
page.reload()
```

#### 点击

```python
# 普通点击
page.click("#button")

# 强制点击（忽略元素状态）
page.click("#button", force=True)

# 点击位置（相对于元素左上角）
page.click("#button", position={"x": 10, "y": 10})

# 点击并按住（毫秒）
page.click("#button", delay=100)

# 右键点击
page.click("#button", button="right")

# 双击
page.dblclick("#button")
```

#### 输入

```python
# 填充输入框（清空后输入）
page.fill("#username", "admin")

# 逐字输入（模拟真实用户）
page.type("#username", "admin", delay=100)

# 按键操作
page.press("#username", "Enter")
page.press("#username", "Control+A")  # 全选
page.press("#username", "Backspace")   # 退格
```

#### 复选框和单选框

```python
# 勾选复选框
page.check("#agree")

# 取消勾选
page.uncheck("#agree")

# 选择单选框
page.check("#option1")
```

#### 下拉框

```python
# 按值选择
page.select_option("#city", value="beijing")

# 按文本选择
page.select_option("#city", label="北京")

# 按索引选择
page.select_option("#city", index=0)

# 多选
page.select_option("#hobby", value=["reading", "swimming"])
```

#### 文件上传

```python
# 上传单个文件
page.set_input_files("#upload", "path/to/file.txt")

# 上传多个文件
page.set_input_files("#upload", ["file1.txt", "file2.txt"])

# 清除已选文件
page.set_input_files("#upload", [])
```

### 3. 断言（Assertions）

Playwright自带expect API，支持自动等待：

```python
from playwright.sync_api import expect

# 断言元素可见
expect(page.locator("#element")).to_be_visible()

# 断言元素隐藏
expect(page.locator("#element")).to_be_hidden()

# 断言元素包含文本
expect(page.locator("#element")).to_contain_text("登录成功")

# 断言元素文本等于
expect(page.locator("#element")).to_have_text("登录成功")

# 断言元素属性
expect(page.locator("#element")).to_have_attribute("disabled", "true")

# 断言输入框的值
expect(page.locator("#input")).to_have_value("admin")

# 断言URL
expect(page).to_have_url("https://example.com/home")

# 断言标题
expect(page).to_have_title("首页")

# 断言元素数量
expect(page.locator(".item")).to_have_count(5)
```

### 4. 等待（Waiting）

```python
# 等待元素可见
page.wait_for_selector("#element", state="visible")

# 等待元素隐藏
page.wait_for_selector("#element", state="hidden")

# 等待元素附加到DOM
page.wait_for_selector("#element", state="attached")

# 等待导航完成
page.wait_for_url("**/home")

# 等待网络空闲
page.wait_for_load_state("networkidle")

# 等待指定时间（不推荐，尽量使用自动等待）
page.wait_for_timeout(3000)  # 等待3秒
```

### 5. 弹窗处理

#### Alert/Confirm/Prompt

```python
# 监听弹窗事件
page.on("dialog", lambda dialog: dialog.accept())  # 接受
page.on("dialog", lambda dialog: dialog.dismiss()) # 拒绝

# 带输入的Prompt
page.on("dialog", lambda dialog: dialog.accept("输入内容"))
```

#### 新标签页

```python
# 等待新页面打开
with page.expect_popup() as popup_info:
    page.click("#open-new-tab")
new_page = popup_info.value

# 在新页面操作
new_page.fill("#username", "admin")
```

### 6. 截图和录屏

```python
# 截图
page.screenshot(path="screenshot.png")

# 全屏截图
page.screenshot(path="fullpage.png", full_page=True)

# 截取元素
page.locator("#element").screenshot(path="element.png")

# 录屏（需要在context中启用）
context = browser.new_context(record_video_dir="videos/")
# 测试完成后视频会自动保存到videos目录
```

### 7. Cookie和存储

```python
# 获取Cookie
cookies = context.cookies()

# 设置Cookie
context.add_cookies([{
    "name": "session",
    "value": "abc123",
    "url": "https://example.com"
}])

# 清除Cookie
context.clear_cookies()

# LocalStorage
local_storage = page.evaluate("() => localStorage")

# 设置LocalStorage
page.evaluate("key => localStorage.setItem('key', key)", "value")
```

## Jenkins配置指南

### 1. 必要插件

确保Jenkins已安装以下插件：

- Pipeline
- Git
- Allure
- NodeJS（可选，用于Allure）
- HTML Publisher（可选）

### 2. 参数化配置

在Jenkins中创建Pipeline任务，配置参数：

| 参数名 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| BROWSER | Choice | chromium | 浏览器类型 |
| HEADLESS | Boolean | true | 是否无头模式 |
| ENV | Choice | test | 测试环境 |
| MARKER | Choice | all | 测试标记 |
| WORKERS | String | 3 | 并行进程数 |

### 3. Pipeline配置

使用项目根目录的 `Jenkinsfile`，配置Pipeline script from SCM：

- Repository URL：你的Git仓库地址
- Credentials：Git凭证（如需要）
- Branch：分支名
- Script Path：`Jenkinsfile`

### 4. 手动配置示例

如果不使用Jenkinsfile，也可以使用以下命令：

```bash
# 安装依赖
pip install -r requirements.txt
playwright install

# 运行测试
python -m pytest -n 3 \
    --browser=${BROWSER} \
    --headless=${HEADLESS} \
    --env=${ENV} \
    ${MARKER}

# 生成Allure报告
allure generate reports/allure-results -o reports/allure-report --clean
```

## 编写测试用例指南

### 1. 创建页面对象

```python
# pages/my_page.py
from pages.base_page import BasePage

class MyPage(BasePage):
    # 元素定位器
    SOME_BUTTON = "#some-button"
    SOME_INPUT = "#some-input"

    def click_some_button(self):
        self.click(self.SOME_BUTTON)

    def input_something(self, value):
        self.fill(self.SOME_INPUT, value)
```

### 2. 添加fixture到conftest.py

```python
@pytest.fixture(scope="function")
def my_page(page):
    from pages.my_page import MyPage
    return MyPage(page)
```

### 3. 创建测试数据

```yaml
# data/my_test_data.yaml
- case_name: 测试场景1
  input: "value1"
  expected: "result1"
```

### 4. 编写测试用例

```python
# testcases/test_my_feature.py
import allure
import pytest
from common.data_driver import pytest_data_driver

@allure.feature("我的功能")
class TestMyFeature:

    @allure.story("测试场景")
    @pytest_data_driver("my_test_data.yaml")
    def test_my_scenario(self, my_page, data):
        my_page.input_something(data['input'])
        my_page.click_some_button()
```

## 常见问题

### 1. 并行执行时测试互相干扰？

确保：
- 每个测试用例使用独立的测试账号
- 不使用全局变量
- 每个测试用例有独立的fixture（scope="function"）

### 2. 如何调试测试？

```python
# 修改config.yaml
browser:
  headless: false      # 关闭无头模式
  slow_mo: 500         # 减慢操作速度

# 或者在测试中添加断点
import pdb; pdb.set_trace()
```

### 3. 元素定位不到怎么办？

```python
# 1. 增加等待时间
page.wait_for_selector("#element", timeout=10000)

# 2. 使用更稳定的选择器
# 推荐: data-testid > id > css > text > xpath

# 3. 打印页面HTML（调试用）
print(page.content())
```

## 最佳实践

1. **元素定位**：优先使用data-testid或id属性
2. **测试独立**：每个测试用例可以独立运行，不依赖其他用例
3. **数据隔离**：使用独立的测试账号和数据
4. **Page Object**：页面逻辑封装在Page类中，测试用例只调用方法
5. **Allure装饰**：合理使用feature、story、step装饰器
6. **日志记录**：重要操作添加日志输出
7. **失败重试**：不稳定的用例可以添加重试机制

## 许可证

MIT License

## 联系方式

如有问题，请联系项目维护者。
