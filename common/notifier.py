
import time
import hmac
import hashlib
import base64
import json
import requests
from common.config_manager import config
from common.logger import get_logger

logger = get_logger("Notifier")


class DingTalkNotifier:
    """
    钉钉机器人通知类
    """

    def __init__(self):
        dingtalk_config = config.get_dingtalk_config()
        self.enabled = dingtalk_config.get('enabled', False)
        self.webhook = dingtalk_config.get('webhook', '')
        self.keyword = dingtalk_config.get('keyword', '')
        self.secret = dingtalk_config.get('secret', '')

    def _generate_sign(self):
        if not self.secret:
            return None, None

        timestamp = str(round(time.time() * 1000))
        secret_enc = self.secret.encode('utf-8')
        string_to_sign = '{}\n{}'.format(timestamp, self.secret)
        string_to_sign_enc = string_to_sign.encode('utf-8')
        hmac_code = hmac.new(secret_enc, string_to_sign_enc, digestmod=hashlib.sha256).digest()
        sign = base64.b64encode(hmac_code).decode('utf-8')
        return timestamp, sign

    def send_text(self, content):
        if not self.enabled:
            logger.info("钉钉通知未启用，跳过发送")
            return False

        if not self.webhook:
            logger.warning("钉钉Webhook地址未配置")
            return False

        if self.keyword and self.keyword not in content:
            content = f"{self.keyword}\n{content}"

        message = {
            "msgtype": "text",
            "text": {
                "content": content
            }
        }

        return self._send_request(message)

    def send_markdown(self, title, text):
        if not self.enabled:
            logger.info("钉钉通知未启用，跳过发送")
            return False

        if not self.webhook:
            logger.warning("钉钉Webhook地址未配置")
            return False

        if self.keyword:
            text = f"### {self.keyword}\n{text}"

        message = {
            "msgtype": "markdown",
            "markdown": {
                "title": title,
                "text": text
            }
        }

        return self._send_request(message)

    def _send_request(self, message):
        try:
            url = self.webhook

            timestamp, sign = self._generate_sign()
            if timestamp and sign:
                url = f"{url}&timestamp={timestamp}&sign={sign}"

            headers = {
                'Content-Type': 'application/json'
            }

            response = requests.post(
                url=url,
                data=json.dumps(message),
                headers=headers,
                timeout=10
            )

            result = response.json()
            if result.get('errcode') == 0:
                logger.info("钉钉消息发送成功")
                return True
            else:
                logger.error(f"钉钉消息发送失败: {result}")
                return False

        except Exception as e:
            logger.error(f"发送钉钉消息异常: {e}")
            return False


class WeChatNotifier:
    """
    企业微信机器人通知类
    """

    def __init__(self):
        wechat_config = config.get_wechat_config()
        self.enabled = wechat_config.get('enabled', False)
        self.webhook = wechat_config.get('webhook', '')

    def send_text(self, content):
        if not self.enabled:
            logger.info("企业微信通知未启用，跳过发送")
            return False

        if not self.webhook:
            logger.warning("企业微信Webhook地址未配置")
            return False

        message = {
            "msgtype": "text",
            "text": {
                "content": content
            }
        }

        return self._send_request(message)

    def send_markdown(self, content):
        if not self.enabled:
            logger.info("企业微信通知未启用，跳过发送")
            return False

        if not self.webhook:
            logger.warning("企业微信Webhook地址未配置")
            return False

        message = {
            "msgtype": "markdown",
            "markdown": {
                "content": content
            }
        }

        return self._send_request(message)

    def _send_request(self, message):
        try:
            headers = {
                'Content-Type': 'application/json'
            }

            response = requests.post(
                url=self.webhook,
                data=json.dumps(message),
                headers=headers,
                timeout=10
            )

            result = response.json()
            if result.get('errcode') == 0:
                logger.info("企业微信消息发送成功")
                return True
            else:
                logger.error(f"企业微信消息发送失败: {result}")
                return False

        except Exception as e:
            logger.error(f"发送企业微信消息异常: {e}")
            return False


class TestResultNotifier:
    """
    测试结果通知类：统一管理钉钉和企业微信通知
    """

    def __init__(self):
        self.dingtalk = DingTalkNotifier()
        self.wechat = WeChatNotifier()

    def send_test_result(self, total, passed, failed, skipped, duration):
        pass_rate = (passed / total * 100) if total > 0 else 0

        title = "自动化测试执行报告"
        content = f"""
## 📊 自动化测试执行报告

### 📋 基本信息
- **测试环境**: {config.get('project.env', 'test')}
- **执行时间**: {time.strftime('%Y-%m-%d %H:%M:%S')}

### 📈 测试结果统计
| 指标 | 数值 |
|------|------|
| 📦 总用例数 | **{total}** |
| ✅ 通过 | <font color="green">**{passed}**</font> |
| ❌ 失败 | <font color="red">**{failed}**</font> |
| ⏭️ 跳过 | <font color="orange">**{skipped}**</font> |
| 📊 通过率 | <font color="{'green' if pass_rate >= 90 else 'orange' if pass_rate >= 70 else 'red'}">**{pass_rate:.2f}%**</font> |
| ⏱️ 执行时长 | **{duration:.2f}秒** |

---
> {'🎉 测试通过率优秀！' if pass_rate >= 90 else '⚠️ 测试通过率需要关注' if pass_rate >= 70 else '🔴 测试通过率较低，请及时检查'}
        """

        self.dingtalk.send_markdown(title, content)
        self.wechat.send_markdown(content)


notifier = TestResultNotifier()
