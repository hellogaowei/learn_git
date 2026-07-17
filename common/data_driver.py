
import os
import yaml
from common.logger import get_logger

logger = get_logger("DataDriver")


class DataDriver:
    """
    数据驱动类：负责读取和管理测试数据
    注意：每个测试用例独立读取数据，确保数据隔离
    """

    def __init__(self, data_file=None):
        self.data_file = data_file
        self._data = None

        if data_file:
            self.load_data(data_file)

    def load_data(self, data_file):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        if os.path.isabs(data_file):
            file_path = data_file
        else:
            file_path = os.path.join(project_root, 'data', data_file)

        if not os.path.exists(file_path):
            logger.error(f"数据文件不存在: {file_path}")
            raise FileNotFoundError(f"数据文件不存在: {file_path}")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self._data = yaml.safe_load(f)

            if isinstance(self._data, dict):
                self._data = [self._data]

            logger.info(f"成功加载数据文件: {file_path}, 共 {len(self._data)} 条数据")
            return self._data

        except Exception as e:
            logger.error(f"读取数据文件失败: {e}")
            raise Exception(f"读取数据文件失败: {e}")

    def get_data(self):
        if self._data is None:
            logger.warning("未加载任何数据，请先调用load_data()")
            return []
        return self._data

    def get_data_by_index(self, index):
        data = self.get_data()
        if 0 <= index < len(data):
            return data[index]
        else:
            logger.error(f"数据索引超出范围: {index}, 数据总数: {len(data)}")
            raise IndexError(f"数据索引超出范围: {index}")

    def get_data_by_key(self, key, value):
        data = self.get_data()
        filtered_data = [item for item in data if item.get(key) == value]
        logger.info(f"根据 {key}={value} 筛选到 {len(filtered_data)} 条数据")
        return filtered_data


def load_test_data(data_file):
    driver = DataDriver(data_file)
    return driver.get_data()


def pytest_data_driver(data_file):
    """
    pytest数据驱动装饰器
    使用示例:
        @pytest_data_driver('login_data.yaml')
        def test_login(self, data):
            pass
    """
    import pytest

    def decorator(func):
        data = load_test_data(data_file)

        ids = [f"case_{i+1}: {item.get('case_name', f'case_{i+1}')}" for i, item in enumerate(data)]

        return pytest.mark.parametrize('data', data, ids=ids)(func)

    return decorator
