# tests/test_minimal.py
"""最简单的测试"""


def test_always_passes():
    """这个测试总是通过"""
    assert True


def test_always_fails_demo():
    """演示失败（注释掉以避免失败）"""
    # assert False
    pass


class TestCalculator:
    """简单计算器测试"""

    def test_add(self):
        assert 1 + 1 == 2

    def test_multiply(self):
        assert 2 * 3 == 6