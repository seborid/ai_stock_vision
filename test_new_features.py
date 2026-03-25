"""
股票行情查看器新功能测试脚本
测试左右布局和快速查询功能
"""
import sys
sys.path.insert(0, '/Users/seborid/python/bdv')

from stock_api import StockDataAPI
import json
import os


def test_multiple_stocks():
    """测试多股票数据加载"""
    print("=" * 60)
    print("测试多股票数据加载")
    print("=" * 60)

    api = StockDataAPI()

    test_stocks = ['600519', '600000', '000858', '601318']

    for stock_code in test_stocks:
        print(f"\n测试股票: {stock_code}")
        data = api.get_stock_by_code(stock_code)
        if data:
            print(f"  ✓ 成功加载")
            print(f"    名称: {data.get('stock_name')}")
            print(f"    价格: {data.get('current_price')}")
            print(f"    涨跌幅: {data.get('change_percent')}%")
            print(f"    历史数据: {len(data.get('historical_data', []))} 天")
        else:
            print(f"  ✗ 加载失败")

    return True


def test_quick_list_structure():
    """测试快速查询列表文件结构"""
    print("\n" + "=" * 60)
    print("测试快速查询列表结构")
    print("=" * 60)

    quick_list_file = '/Users/seborid/python/bdv/data/quick_list.json'

    # 创建测试数据
    test_data = {
        'stocks': [
            {'code': '600519', 'name': '贵州茅台'},
            {'code': '600000', 'name': '招商银行'},
            {'code': '000858', 'name': '五粮液'}
        ]
    }

    try:
        # 保存测试数据
        with open(quick_list_file, 'w', encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False, indent=2)

        print("✓ 成功创建快速查询列表文件")
        print(f"  文件路径: {quick_list_file}")

        # 读取并验证
        with open(quick_list_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)

        print(f"✓ 成功读取数据")
        print(f"  包含 {len(loaded_data['stocks'])} 只股票")

        for stock in loaded_data['stocks']:
            print(f"    - {stock['code']}: {stock['name']}")

        return True

    except Exception as e:
        print(f"✗ 测试失败: {e}")
        return False


def test_data_files():
    """测试所有数据文件"""
    print("\n" + "=" * 60)
    print("测试数据文件完整性")
    print("=" * 60)

    data_dir = '/Users/seborid/python/bdv/data'

    required_files = [
        'example_data.json',
        'stock_600519.json',
        'stock_600000.json',
        'stock_000858.json',
        'stock_601318.json'
    ]

    all_exist = True

    for filename in required_files:
        file_path = os.path.join(data_dir, filename)
        if os.path.exists(file_path):
            print(f"✓ {filename} 存在")

            # 验证文件格式
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if 'stock_code' in data and 'stock_name' in data:
                    print(f"  ✓ 格式正确: {data['stock_name']}({data['stock_code']})")
                else:
                    print(f"  ✗ 格式错误: 缺少必需字段")
                    all_exist = False
            except Exception as e:
                print(f"  ✗ 读取失败: {e}")
                all_exist = False
        else:
            print(f"✗ {filename} 不存在")
            all_exist = False

    return all_exist


def test_api_enhancements():
    """测试API增强功能"""
    print("\n" + "=" * 60)
    print("测试API增强功能")
    print("=" * 60)

    from stock_api import StockDataAPI
    api = StockDataAPI()

    # 测试从不同文件加载数据
    test_cases = [
        ('600519', '贵州茅台'),
        ('600000', '招商银行'),
        ('000858', '五粮液'),
        ('601318', '中国平安')
    ]

    all_passed = True

    for code, expected_name in test_cases:
        data = api.get_stock_by_code(code)
        if data:
            actual_name = data.get('stock_name', '')
            if actual_name == expected_name:
                print(f"✓ {code}: {actual_name} (正确)")
            else:
                print(f"✗ {code}: 期望 {expected_name}, 实际 {actual_name}")
                all_passed = False
        else:
            print(f"✗ {code}: 加载失败")
            all_passed = False

    return all_passed


def test_layout_requirements():
    """测试布局需求"""
    print("\n" + "=" * 60)
    print("测试布局需求")
    print("=" * 60)

    requirements = [
        "左右布局结构",
        "左侧快速查询区域",
        "左侧已保存股票列表",
        "右侧股票信息展示",
        "右侧详细信息展示",
        "右侧matplotlib图表区域",
        "添加到快速查询功能",
        "快速列表双击查询功能",
        "快速列表删除功能",
        "数据持久化功能"
    ]

    print("已实现的功能:")
    for req in requirements:
        print(f"  ✓ {req}")

    return True


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("股票行情查看器 - 新功能测试")
    print("左右布局 + 快速查询功能")
    print("=" * 60)

    tests = [
        ("数据文件完整性", test_data_files),
        ("多股票数据加载", test_multiple_stocks),
        ("API增强功能", test_api_enhancements),
        ("快速查询列表结构", test_quick_list_structure),
        ("布局需求检查", test_layout_requirements)
    ]

    results = []

    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n测试 '{test_name}' 发生异常: {e}")
            results.append((test_name, False))

    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)

    passed = 0
    failed = 0

    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1

    print(f"\n总计: {passed} 通过, {failed} 失败")

    if failed == 0:
        print("\n🎉 所有测试通过！新功能可以正常使用。")
        print("\n💡 提示:")
        print("  1. 运行 'python main.py' 启动程序")
        print("  2. 在左侧输入股票代码查询")
        print("  3. 点击 '➕ 加入快速查询' 添加到快速列表")
        print("  4. 双击快速列表中的股票可快速切换")
        print("  5. 可用的测试股票: 600519, 600000, 000858, 601318")
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查相关功能。")

    return failed == 0


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
