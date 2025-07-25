# Step记录功能使用说明

## 概述

为了帮助调试和可视化三消游戏环境的训练过程，我们在 `MatchThreeEnv` 类中添加了详细的step记录功能。这个功能可以记录每个step的输入动作、reward和状态信息，方便进行可视化和调试分析。

## 新增功能

### 1. 自动记录功能

环境现在会自动记录每个step的以下信息：

- **输入动作**: 原始动作值、行、列、操作类型、操作名称
- **输出结果**: observation、reward、terminated状态、truncated状态
- **游戏状态**: 游戏状态码、剩余步数
- **错误信息**: 如果发生异常，会记录错误详情

### 2. 新增方法

#### `save_step_records(path=None)`
保存step记录到JSON文件
- `path`: 可选，指定保存路径，默认为 `./step_records/round_{round}_steps.json`
- 返回: 保存的文件路径

#### `get_step_summary()`
获取step记录的摘要信息
- 返回: 包含总步数、总reward、平均reward、操作分布、最终游戏状态的字典

#### `_get_operation_name(operation_type)`
获取操作类型的名称
- 0: "点击"
- 1: "左移"
- 2: "右移"
- 3: "上移"
- 4: "下移"

## 使用方法

### 1. 基本使用

```python
from game_bot.env.match3_env import MatchThreeEnv

# 创建环境
env = MatchThreeEnv(instance_id="test", level=1, seed=42)

# 重置环境
obs, info = env.reset()

# 执行一些动作
for step in range(10):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        break

# 保存记录
record_path = env.save_step_records()
print(f"记录已保存到: {record_path}")

# 获取摘要
summary = env.get_step_summary()
print(f"总步数: {summary['total_steps']}")
print(f"总Reward: {summary['total_reward']:.4f}")
```

### 2. 可视化分析

使用提供的可视化工具分析记录数据：

```bash
# 生成所有可视化图表
python visualize_step_records.py ./step_records/round_0_steps.json --all

# 交互式选择图表
python visualize_step_records.py ./step_records/round_0_steps.json
```

### 3. 在训练脚本中使用

在你的训练脚本中，可以在每个episode结束后保存记录：

```python
# 训练循环
for episode in range(num_episodes):
    obs, info = env.reset()
    
    while True:
        action = agent.choose_action(obs)
        obs, reward, terminated, truncated, info = env.step(action)
        
        if terminated or truncated:
            break
    
    # 每个episode结束后保存记录
    if episode % save_interval == 0:
        env.save_step_records()
        summary = env.get_step_summary()
        print(f"Episode {episode}: {summary}")
```

## 记录文件格式

保存的JSON文件包含以下结构：

```json
[
  {
    "step": 1,
    "action": {
      "raw_action": 123,
      "row": 5,
      "col": 3,
      "operation_type": 2,
      "operation_name": "右移"
    },
    "observation": {
      "item_type_arr": [...],
      "item_group_arr": [...],
      "board_mask": [...],
      "can_move_arr": [...],
      "target": [...],
      "target_mask": [...],
      "left_steps": [15]
    },
    "reward": 0.5,
    "terminated": false,
    "truncated": false,
    "error": null,
    "response": {...},
    "game_status": 0,
    "left_steps": 15
  }
]
```

## 可视化功能

可视化工具提供以下图表：

1. **Reward趋势图**: 显示单步reward和累积reward的变化
2. **操作类型分布**: 饼图和柱状图显示不同操作类型的使用频率
3. **动作位置热力图**: 显示在棋盘上各个位置的操作频率
4. **游戏状态时间线**: 显示游戏状态和剩余步数的变化

## 文件结构

```
match-game-bot/
├── game_bot/env/match3_env.py          # 修改后的环境文件
├── visualize_step_records.py           # 可视化工具
├── example_usage.py                    # 使用示例
├── step_records/                       # 记录文件目录
│   └── round_0_steps.json
└── visualization_output/               # 可视化输出目录
    ├── reward_trend.png
    ├── operation_distribution.png
    ├── action_heatmap.png
    └── game_status_timeline.png
```

## 注意事项

1. **内存使用**: 记录会占用额外内存，长时间训练时注意内存使用情况
2. **文件大小**: 记录文件可能较大，建议定期清理或压缩
3. **性能影响**: 记录功能对训练性能影响很小，但会略微增加计算开销
4. **错误处理**: 如果API调用失败，会记录错误信息但不会中断训练

## 故障排除

### 常见问题

1. **记录文件为空**: 检查是否正确调用了 `save_step_records()`
2. **可视化工具报错**: 确保安装了 `matplotlib` 和 `seaborn`
3. **中文字体显示问题**: 在可视化脚本中调整字体设置

### 调试建议

1. 使用 `get_step_summary()` 快速查看训练概况
2. 检查操作分布是否合理
3. 观察reward趋势是否正常
4. 分析最常操作的位置是否符合预期

## 扩展功能

你可以根据需要扩展记录功能：

1. 添加时间戳记录
2. 记录更多的游戏状态信息
3. 添加自定义的统计指标
4. 实现实时可视化监控 