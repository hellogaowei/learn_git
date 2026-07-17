import os
import time
import allure
import pytest
from playwright.sync_api import sync_playwright
from common.config_manager import config
from common.logger import get_logger
from common.notifier import notifier

logger = get_logger("conftest")

_test_start_time = None
_test_results = {
    "total": 0,
    "passed": 0,
    "failed": 0,
    "skipped": 0
}


def pytest_addoption(parser):
    """
    添加pytest命令行参数
    支持Jenkins参数化构建
    """
    parser.addoption(
        "--browser-type",
        action="store",
        default=None,
        help="指定浏览器类型: chromium, firefox, webkit"
    )
    parser.addoption(
        "--headless",
        action="store",
        default=None,
        help="是否使用无头模式: true, false"
    )
    parser.addoption(
        "--env",
        action="store",
        default=None,
        help="指定测试环境: test, staging, prod"
    )


def pytest_configure(config):
    """
    pytest配置钩子函数
    """
    config.addinivalue_line(
        "markers",
        "smoke: 冒烟测试用例"
    )
    config.addinivalue_line(
        "markers",
        "regression: 回归测试用例"
    )


def pytest_sessionstart(session):
    """
    测试会话开始前执行
    """
    global _test_start_time
    _test_start_time = time.time()
    logger.info("=" * 50)
    logger.info("测试会话开始")
    logger.info("=" * 50)


def pytest_sessionfinish(session, exitstatus):
    """
    测试会话结束后执行
    """
    global _test_start_time
    duration = time.time() - _test_start_time

    logger.info("=" * 50)
    logger.info("测试会话结束")
    logger.info(f"总用例数: {_test_results['total']}")
    logger.info(f"通过: {_test_results['passed']}")
    logger.info(f"失败: {_test_results['failed']}")
    logger.info(f"跳过: {_test_results['skipped']}")
    logger.info(f"执行时长: {duration:.2f}秒")
    logger.info("=" * 50)

    try:
        notifier.send_test_result(
            total=_test_results['total'],
            passed=_test_results['passed'],
            failed=_test_results['failed'],
            skipped=_test_results['skipped'],
            duration=duration
        )
    except Exception as e:
        logger.error(f"发送测试结果通知失败: {e}")


def pytest_runtest_setup(item):
    """
    每个测试用例执行前执行
    """
    _test_results['total'] += 1
    logger.info(f"开始执行测试用例: {item.name}")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    钩子函数：获取测试用例执行结果并更新统计
    用于在page fixture中判断测试是否失败，同时记录测试结果
    """
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)

    # 更新测试结果统计
    if call.when == "call":
        if call.excinfo is None:
            _test_results['passed'] += 1
            logger.info(f"测试用例通过: {item.name}")
        else:
            _test_results['failed'] += 1
            logger.error(f"测试用例失败: {item.name}")
            logger.error(f"错误信息: {call.excinfo}")


@pytest.fixture(scope="function")
def page(request):
    """
    Playwright Page对象的fixture
    scope="function" 表示每个测试用例都有独立的浏览器和页面
    这是实现并行执行的关键！每个用例都有独立的浏览器实例，互不干扰
    """
    browser_config = config.get_browser_config()

    browser_type = request.config.getoption("--browser-type") or browser_config.get('type', 'chromium')

    headless_option = request.config.getoption("--headless")
    if headless_option is not None:
        headless = headless_option.lower() == 'true'
    else:
        headless = browser_config.get('headless', False)

    slow_mo = browser_config.get('slow_mo', 0)
    viewport = browser_config.get('viewport', {'width': 1920, 'height': 1080})
    timeout = browser_config.get('timeout', 30000)

    logger.info(f"启动浏览器: {browser_type}, 无头模式: {headless}")

    with sync_playwright() as p:
        if browser_type == 'chromium':
            browser = p.chromium.launch(
                headless=headless,
                slow_mo=slow_mo
            )
        elif browser_type == 'firefox':
            browser = p.firefox.launch(
                headless=headless,
                slow_mo=slow_mo
            )
        elif browser_type == 'webkit':
            browser = p.webkit.launch(
                headless=headless,
                slow_mo=slow_mo
            )
        else:
            raise ValueError(f"不支持的浏览器类型: {browser_type}")

        context = browser.new_context(
            viewport=viewport,
            accept_downloads=True
        )

        context.set_default_timeout(timeout)

        page = context.new_page()

        test_name = request.node.name
        page.logger = get_logger(test_name)

        try:
            yield page
        finally:
            try:
                if request.node.rep_call.failed:
                    try:
                        screenshot_bytes = page.screenshot()
                        allure.attach(
                            screenshot_bytes,
                            name=f"失败截图_{test_name}",
                            attachment_type=allure.attachment_type.PNG
                        )
                        page.logger.info(f"测试失败，已截图: {test_name}")
                    except Exception as e:
                        page.logger.error(f"截图失败: {e}")
            finally:
                page.close()
                context.close()
                browser.close()
                logger.info(f"浏览器已关闭: {browser_type}")


@pytest.fixture(scope="function")
def login_page(page):
    """
    登录页面对象的fixture
    每个测试用例都有独立的登录页面对象
    """
    from pages.login_page import LoginPage
    return LoginPage(page)



