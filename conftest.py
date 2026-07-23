# conftest.py（放在项目根目录）
"""pytest 配置文件"""

import pytest
import os
import sys
import io
# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(__file__))
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def pytest_configure(config):
    """pytest 配置钩子"""
    # 创建报告目录（使用绝对路径避免权限问题）
    report_dir = os.path.abspath("reports/html")
    log_dir = os.path.abspath("reports/logs")

    os.makedirs(report_dir, exist_ok=True)
    os.makedirs(log_dir, exist_ok=True)

    # 设置报告路径
    html_path = os.path.join(report_dir, "test_report.html")
    config.option.htmlpath = html_path

    print(f"\n📊 测试报告将保存到: {html_path}")


def pytest_collection_modifyitems(config, items):
    """修改测试收集"""
    # 添加自定义标记
    for item in items:
        # 如果测试函数名包含 'device'，自动添加 device 标记
        if 'device' in item.name:
            item.add_marker(pytest.mark.device)


@pytest.fixture(scope="session")
def project_root():
    """项目根目录 fixture"""
    return os.path.dirname(__file__)


@pytest.fixture
def sample_data():
    """示例测试数据"""
    return {
        "username": "test_user",
        "password": "test_pass",
        "search_term": "WLAN"
    }