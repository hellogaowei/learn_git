
import allure
from playwright.sync_api import Page, expect
from common.logger import get_logger
from common.config_manager import config


class BasePage:
    """
    页面对象基类：封装通用的页面操作方法
    所有页面类都应该继承这个基类
    """

    def __init__(self, page: Page):
        self.page = page
        self.logger = get_logger(self.__class__.__name__)

    def goto(self, url):
        """
        打开页面，支持相对路径和绝对URL
        
        Args:
            url: 页面URL，可以是相对路径（如'/login'）或完整URL（如'https://example.com/login'）
        """
        # 如果是相对路径，拼接base_url
        if not url.startswith(('http://', 'https://')):
            base_url = config.get('project.base_url', '')
            # 确保base_url不以/结尾，url以/开头
            if base_url.endswith('/'):
                base_url = base_url.rstrip('/')
            if not url.startswith('/'):
                url = '/' + url
            url = base_url + url
        
        with allure.step(f"打开页面: {url}"):
            self.logger.info(f"打开页面: {url}")
            self.page.goto(url, wait_until='load')
            self.logger.info("页面加载完成，等待网络空闲")
            self.page.wait_for_load_state('networkidle')

    def click(self, locator):
        with allure.step(f"点击元素: {locator}"):
            self.logger.info(f"点击元素: {locator}")
            self.page.click(locator)

    def fill(self, locator, value):
        with allure.step(f"在输入框 {locator} 中输入: {value}"):
            self.logger.info(f"在输入框 {locator} 中输入: {value}")
            self.page.fill(locator, value)

    def type(self, locator, value, delay=0):
        with allure.step(f"在输入框 {locator} 中键入: {value}"):
            self.logger.info(f"在输入框 {locator} 中键入: {value}")
            self.page.type(locator, value, delay=delay)

    def get_text(self, locator):
        text = self.page.text_content(locator)
        self.logger.info(f"获取元素 {locator} 的文本: {text}")
        return text

    def get_attribute(self, locator, name):
        value = self.page.get_attribute(locator, name)
        self.logger.info(f"获取元素 {locator} 的属性 {name}: {value}")
        return value

    def wait_for_selector(self, locator, timeout=30000, state="visible"):
        with allure.step(f"等待元素 {locator} {state}"):
            self.logger.info(f"等待元素 {locator} {state}")
            self.page.wait_for_selector(locator, timeout=timeout, state=state)

    def is_visible(self, locator):
        visible = self.page.is_visible(locator)
        self.logger.info(f"元素 {locator} 可见性: {visible}")
        return visible

    def is_enabled(self, locator):
        enabled = self.page.is_enabled(locator)
        self.logger.info(f"元素 {locator} 可用性: {enabled}")
        return enabled

    def select_option(self, locator, value):
        with allure.step(f"下拉框 {locator} 选择选项: {value}"):
            self.logger.info(f"下拉框 {locator} 选择选项: {value}")
            self.page.select_option(locator, value)

    def check(self, locator):
        with allure.step(f"勾选复选框: {locator}"):
            self.logger.info(f"勾选复选框: {locator}")
            self.page.check(locator)

    def uncheck(self, locator):
        with allure.step(f"取消勾选复选框: {locator}"):
            self.logger.info(f"取消勾选复选框: {locator}")
            self.page.uncheck(locator)

    def hover(self, locator):
        with allure.step(f"鼠标悬停在元素上: {locator}"):
            self.logger.info(f"鼠标悬停在元素上: {locator}")
            self.page.hover(locator)

    def scroll_into_view_if_needed(self, locator):
        with allure.step(f"滚动到元素: {locator}"):
            self.logger.info(f"滚动到元素: {locator}")
            self.page.locator(locator).scroll_into_view_if_needed()

    def screenshot(self, name="screenshot"):
        with allure.step(f"截图: {name}"):
            self.logger.info(f"截图: {name}")
            screenshot_bytes = self.page.screenshot()
            allure.attach(
                screenshot_bytes,
                name=name,
                attachment_type=allure.attachment_type.PNG
            )

    def assert_text_equals(self, locator, expected):
        with allure.step(f"断言元素 {locator} 文本等于: {expected}"):
            self.logger.info(f"断言元素 {locator} 文本等于: {expected}")
            expect(self.page.locator(locator)).to_have_text(expected)

    def assert_visible(self, locator):
        with allure.step(f"断言元素 {locator} 可见"):
            self.logger.info(f"断言元素 {locator} 可见")
            expect(self.page.locator(locator)).to_be_visible()

    def assert_hidden(self, locator):
        with allure.step(f"断言元素 {locator} 隐藏"):
            self.logger.info(f"断言元素 {locator} 隐藏")
            expect(self.page.locator(locator)).to_be_hidden()