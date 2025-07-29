# API速度测试工具

这是一个用于测试游戏API性能的工具集，提供了批量测试、并发测试和性能分析功能。

## 文件夹结构

```
speed_testing/
├── src/                    # 源代码文件
│   ├── speed_test.py      # 核心测试类
│   ├── main_speed_test.py # 主测试程序（使用配置文件）
│   ├── simple_speed_test.py # 简单测试脚本
│   └── quick_speed_test.py  # 快速测试脚本
├── config/                 # 配置文件
│   └── test_config.py     # 测试参数配置
├── results/               # 测试结果和图表
│   ├── speed_test_results.json
│   ├── 启动游戏_performance.png
│   ├── 游戏操作_performance.png
│   ├── 重置游戏_performance.png
│   └── 并发启动游戏_performance.png
└── README.md              # 说明文档
```

## 功能特性

- **批量测试**: 测试单个API的响应时间
- **并发测试**: 测试API在高并发下的性能
- **性能分析**: 提供详细的统计信息（平均值、中位数、分位数等）
- **图表生成**: 自动生成性能图表（直方图、趋势图、累积分布、箱线图）
- **配置管理**: 通过配置文件管理测试参数
- **日志记录**: 详细的测试日志记录

## 使用方法

### 1. 使用主测试程序（推荐）

```bash
cd speed_testing/src
python main_speed_test.py
```

### 2. 使用原始测试程序

```bash
cd speed_testing/src
python speed_test.py
```

### 3. 修改配置

编辑 `config/test_config.py` 文件来调整测试参数：

```python
# 修改API地址
API_CONFIG = {
    "base_url": "http://your-api-url/api/Algorithm",
    "timeout": 30,
    "headers": {"Content-Type": "application/json"}
}

# 修改测试参数
TEST_CONFIG = {
    "batch_test": {
        "num_requests": 50,  # 请求数量
        "instance_id_start": 100,  # 实例ID起始值
        "level": 1,  # 游戏关卡
        "rand_seed": 42  # 随机种子
    },
    "concurrent_test": {
        "num_requests": 100,  # 并发请求数量
        "max_workers": 10,  # 最大并发数
        "instance_id_start": 200
    }
}
```

## 测试场景

1. **启动游戏**: 测试游戏启动API的性能
2. **游戏操作**: 测试游戏操作API的性能
3. **重置游戏**: 测试游戏重置API的性能
4. **并发启动**: 测试并发启动游戏的性能

## 输出结果

### 性能指标

- 平均响应时间
- 中位数响应时间
- 最小/最大响应时间
- 标准差
- 95%和99%分位数
- 成功率

### 图表文件

- `启动游戏_performance.png`: 启动游戏API性能图表
- `游戏操作_performance.png`: 游戏操作API性能图表
- `重置游戏_performance.png`: 重置游戏API性能图表
- `并发启动游戏_performance.png`: 并发启动游戏性能图表

### 数据文件

- `speed_test_results.json`: 详细的测试结果数据
- `speed_test.log`: 测试日志

## 依赖包

```bash
pip install requests matplotlib numpy
```

## 注意事项

1. 确保API服务器正在运行且可访问
2. 测试前请确认API地址配置正确
3. 大量并发测试可能会对服务器造成压力，请谨慎使用
4. 图表文件会保存在 `results/` 目录下
5. 中文显示需要系统支持中文字体

## 故障排除

### 中文显示问题

如果图表中的中文显示为方框，请确保系统安装了中文字体，或者修改 `speed_test.py` 中的字体配置：

```python
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
```

### 连接错误

如果遇到连接错误，请检查：
1. API地址是否正确
2. 网络连接是否正常
3. 防火墙设置是否允许连接 