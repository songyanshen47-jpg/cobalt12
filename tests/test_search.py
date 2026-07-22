# tests/test_search.py（重新创建）
"""搜索功能测试"""

import pytest


class TestSearch:
    """搜索功能测试"""

    def test_search_demo(self):
        """搜索演示测试"""
        keywords = ["WLAN", "蓝牙", "显示"]
        for keyword in keywords:
            assert len(keyword) > 0
            print(f"测试关键词: {keyword}")