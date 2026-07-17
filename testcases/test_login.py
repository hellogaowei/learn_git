
import allure
import pytest
from common.data_driver import DataDriver
from common.logger import get_logger

logger = get_logger("TestLogin")


@allure.epic("用户模块")
@allure.feature("登录功能")
class TestLogin:

    @pytest.fixture(autouse=True)
    def setup(self, login_page):
        self.login_page = login_page

    @allure.story("登录成功测试")
    @allure.title("测试登录成功")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.parametrize('data', DataDriver('login_data.yaml').get_data_by_key('case_type', 'success'))
    def test_login_success(self, data):
        username = data.get('username')
        password = data.get('password')

        with allure.step("1. 执行登录操作"):
            self.login_page.login(username, password)

        with allure.step("2. 验证登录成功"):
            self.login_page.assert_login_success()

    @allure.story("登录失败测试")
    @allure.title("测试登录失败")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.parametrize('data', DataDriver('login_data.yaml').get_data_by_key('case_type', 'failure'))
    def test_login_failure(self, data):
        username = data.get('username')
        password = data.get('password')
        expected_message = data.get('expected')

        with allure.step("1. 执行登录操作"):
            self.login_page.login(username, password)

        with allure.step("2. 验证错误提示"):
            self.login_page.assert_message_equals(expected_message)
