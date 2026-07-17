
import allure
from pages.base_page import BasePage


class LoginPage(BasePage):
    """
    登录页面类：封装登录页面的元素定位和操作方法
    """

    # 页面元素定位器
    USERNAME_INPUT = "input[name='username']"  # 用户名输入框
    PASSWORD_INPUT = "input[name='password']"  # 密码输入框
    LOGIN_BUTTON = "button[class='login-button']"  # 登录按钮
    MESSAGE = "p[class='error']"  # 提示信息
    LOGOUT_BUTTON = "button[class='logout-button']"  # 退出按钮

    def __init__(self, page):
        """
        初始化登录页面

        Args:
            page: Playwright的Page对象
        """
        super().__init__(page)
        # 登录页面的URL（从配置中读取或直接写死）
        self.url = "/login"

    def load(self):
        """
        打开登录页面
        """
        with allure.step("打开登录页面"):
            self.logger.info("打开登录页面")
            self.goto(self.url)
            # 等待页面加载完成
            self.logger.info("等待页面加载完成")
            self.page.wait_for_load_state('networkidle')

    def input_username(self, username: str):
        """
        输入用户名

        Args:
            username: 用户名
        """
        with allure.step(f"输入用户名: {username}"):
            self.logger.info(f"输入用户名: {username}")
            self.fill(self.USERNAME_INPUT, username)

    def input_password(self, password: str):
        """
        输入密码

        Args:
            password: 密码
        """
        with allure.step(f"输入密码: {password}"):
            self.logger.info(f"输入密码: {password}")
            self.fill(self.PASSWORD_INPUT, password)

    def click_login_button(self):
        """
        点击登录按钮
        """
        with allure.step("点击登录按钮"):
            self.logger.info("点击登录按钮")
            self.click(self.LOGIN_BUTTON)

    def login(self, username: str, password: str):
        """
        完整的登录操作流程

        Args:
            username: 用户名
            password: 密码
        """
        with allure.step(f"执行登录操作: 用户名={username}"):
            self.logger.info(f"执行登录操作: 用户名={username}")
            self.load()
            self.input_username(username)
            self.input_password(password)
            self.click_login_button()

    def get_message(self) -> str:
        """
        获取提示信息

        Returns:
            提示信息文本
        """
        return self.get_text(self.MESSAGE)

    def assert_login_success(self):
        """
        断言登录成功（退出按钮可见）
        """
        with allure.step("断言登录成功"):
            self.logger.info("断言登录成功")
            self.assert_visible(self.LOGOUT_BUTTON)

    def assert_message_equals(self, expected: str):
        """
        断言提示信息等于期望值

        Args:
            expected: 期望的提示信息
        """
        with allure.step(f"断言提示信息等于: {expected}"):
            self.logger.info(f"断言提示信息等于: {expected}")
            self.assert_text_equals(self.MESSAGE, expected)
