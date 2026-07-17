
import os
import yaml


class ConfigManager:
    """
    配置管理类：负责读取和管理项目配置
    注意：在并行执行时，每个进程都会独立读取配置，确保配置独立性
    """

    _instance = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._config is None:
            self._load_config()

    def _load_config(self):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_path = os.path.join(project_root, 'config', 'config.yaml')

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)
        except Exception as e:
            raise Exception(f"读取配置文件失败: {e}")

    def get(self, key, default=None):
        keys = key.split('.')
        value = self._config

        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def get_project_config(self):
        return self.get('project', {})

    def get_browser_config(self):
        return self.get('browser', {})

    def get_dingtalk_config(self):
        return self.get('dingtalk', {})

    def get_wechat_config(self):
        return self.get('wechat', {})

    def get_log_config(self):
        return self.get('log', {})

    def get_allure_config(self):
        return self.get('allure', {})


config = ConfigManager()
