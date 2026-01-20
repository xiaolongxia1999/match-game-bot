# CNN特征提取器详解

## 概述

本文档详细解释了三消游戏中CNN特征提取器的输入数据结构和每一步的处理流程。相比传统的Embedding+Flatten方案，CNN架构能够保留棋盘的空间结构，更好地捕捉局部消除模式。

---

## 一、原始输入数据

环境输出的观察空间是一个**字典(Dict)**，包含8个关键特征：

```python
observations = {
    "item_type_arr": [batch, 297],      # 3×11×9=297，物品类型ID (0-157)
    "item_group_arr": [batch, 297],     # 物品分组ID (0-5)
    "board_mask": [batch, 99],          # 11×9=99，棋盘有效位置
    "can_move_arr": [batch, 99],        # 可移动标记
    "target": [batch, 35],              # 关卡目标数值
    "target_mask": [batch, 35],         # 目标有效性
    "left_steps": [batch, 1],           # 剩余步数
    "action_mask": [batch, 495]         # 动作掩码(本层不使用)
}
```

### 输入特征说明

| 特征名 | 形状 | 值域 | 含义 |
|--------|------|------|------|
| `item_type_arr` | (batch, 297) | 0-157 | 3层棋盘上每个位置的物品类型ID |
| `item_group_arr` | (batch, 297) | 0-5 | 物品的大类分组 |
| `board_mask` | (batch, 99) | 0/1 | 标识哪些位置是有效格子 |
| `can_move_arr` | (batch, 99) | 0/1 | 标识哪些位置的元素可移动 |
| `target` | (batch, 35) | 0-22 | 关卡目标剩余数量 |
| `target_mask` | (batch, 35) | 0/1 | 标识哪些目标有效 |
| `left_steps` | (batch, 1) | 0-∞ | 剩余可操作步数 |

**物品分组(item_group)定义**：
- `0`: 空白
- `1`: 普通元素 (1001-1005)
- `2`: 道具元素 (1011-1015)
- `3`: 特殊元素 (其他)

---

## 二、处理流程详解

### 步骤1: 重塑棋盘数据为3D空间

**目的**：将一维向量恢复为3层11×9的棋盘空间结构

```python
# 输入: [batch, 297] 一维向量
item_type = item_type_arr.view(batch, 3, 11, 9)
# 输出: [batch, 3层, 11行, 9列]

item_group = item_group_arr.view(batch, 3, 11, 9)
# 输出: [batch, 3层, 11行, 9列]
```

**示例**（batch=16）：
```
[16, 297] → [16, 3, 11, 9]
   ↓
恢复了"上层/中层/下层"的三层棋盘结构
```

**为什么要这样做？**
- 原始数据被flatten成一维，丢失了空间位置信息
- 重塑后，相邻格子在张量中也相邻，CNN可以感知空间关系
- 保留了三消游戏的棋盘拓扑结构

---

### 步骤2: Embedding转换离散ID为连续向量

**目的**：将离散的物品ID映射到连续的向量空间

```python
# Embedding层配置
self.item_type_embedding = nn.Embedding(200, 16)    # 200种物品 → 16维向量
self.item_group_embedding = nn.Embedding(5, 8)     # 5种分组 → 8维向量

# 应用Embedding
item_type_embedded = self.item_type_embedding(item_type)
# 输入: [batch, 3, 11, 9] 每个元素是0-157的整数
# 输出: [batch, 3, 11, 9, 16] 每个ID变成16维向量

item_group_embedded = self.item_group_embedding(item_group)
# 输入: [batch, 3, 11, 9] 每个元素是0-5的整数
# 输出: [batch, 3, 11, 9, 8] 每个ID变成8维向量
```

**Embedding示例**：
```python
ID=1005 (红宝石) → [0.2, -0.5, 0.8, ..., 0.3]  # 16维向量
ID=1011 (炸弹)   → [0.9, 0.1, -0.3, ..., 0.7]  # 16维向量
```

**Embedding的作用**：
1. 将离散ID映射到连续向量空间
2. 让语义相似的物品（如不同颜色的宝石）在向量空间中也接近
3. 网络可以学习到物品之间的关系
4. 提供更丰富的语义信息

---

### 步骤3: 拼接Embedding特征

**目的**：将物品类型和分组的特征合并

```python
board_features = torch.cat([item_type_embedded, item_group_embedded], dim=-1)
# 输入: 
#   item_type_embedded:  [batch, 3, 11, 9, 16]
#   item_group_embedded: [batch, 3, 11, 9, 8]
# 输出: [batch, 3, 11, 9, 24]
#              ↑   ↑   ↑   ↑   ↑
#           batch 层  行  列  特征维度(16+8=24)
```

**每个棋盘格子现在有24维特征向量**：
- 前16维: 物品类型的语义特征（是红宝石？蓝宝石？炸弹？）
- 后8维: 物品分组的语义特征（是普通元素？道具？特殊元素？）

---

### 步骤4: 维度重排，适配CNN输入格式

**目的**：将数据格式转换为PyTorch CNN要求的 `[batch, channels, height, width]`

```python
# PyTorch CNN标准输入格式: [batch, channels, height, width]

# 第一步：调整维度顺序
board_features = board_features.permute(0, 1, 4, 2, 3)
# [batch, 3, 11, 9, 24] → [batch, 3, 24, 11, 9]
#         ↓   ↓   ↓   ↓           ↓   ↓   ↓   ↓
#       batch 层  行  列  →    batch 层 通道 行  列

# 第二步：合并层和通道维度
board_features = board_features.reshape(batch, -1, 11, 9)
# [batch, 3, 24, 11, 9] → [batch, 72, 11, 9]
#                                  ↑
#                          3层×24维=72通道
```

**关键转换**：
- 将3层棋盘的特征合并为 **72个通道**
- 每个通道可以理解为一种"特征图"
- CNN将在这72个特征图上提取空间模式

---

### 步骤5: 添加Mask特征

**目的**：为CNN提供棋盘的结构信息和操作约束

```python
# 重塑mask为2D格式
board_mask = board_mask.view(batch, 1, 11, 9)    # [batch, 1, 11, 9]
can_move = can_move_arr.view(batch, 1, 11, 9)    # [batch, 1, 11, 9]

# 拼接所有空间特征
spatial_features = torch.cat([board_features, board_mask, can_move], dim=1)
# 输入: 
#   board_features: [batch, 72, 11, 9]
#   board_mask:     [batch, 1, 11, 9]
#   can_move:       [batch, 1, 11, 9]
# 输出: [batch, 74, 11, 9]
#              ↑
#       72个embedding特征 + 1个mask + 1个can_move
```

**最终空间特征张量**: `[batch, 74通道, 11行, 9列]`

**通道分布可视化**：
```
通道 0-15:   第1层(top)物品类型embedding
通道 16-23:  第1层(top)物品分组embedding
通道 24-39:  第2层(middle)物品类型embedding
通道 40-47:  第2层(middle)物品分组embedding
通道 48-63:  第3层(bottom)物品类型embedding
通道 64-71:  第3层(bottom)物品分组embedding
通道 72:     棋盘mask (哪些位置有效)
通道 73:     可移动mask (哪些格子可以操作)
```

---

### 步骤6: CNN卷积提取空间特征

**目的**：通过多层卷积提取不同尺度的空间模式

```python
# 输入: [batch, 74, 11, 9]

# === 卷积层架构 ===

# 第1层卷积: 3×3卷积核识别局部模式
Conv2d(74 → 64, kernel_size=3, padding=1)
→ [batch, 64, 11, 9]  # 保持空间尺寸
→ ReLU + BatchNorm

# 第2层卷积: 扩展感受野
Conv2d(64 → 128, kernel_size=3, padding=1)
→ [batch, 128, 11, 9]
→ ReLU + BatchNorm

# 第3层卷积: 提取更高级特征
Conv2d(128 → 128, kernel_size=3, padding=1)
→ [batch, 128, 11, 9]
→ ReLU + BatchNorm

# 第4层卷积: 压缩特征
Conv2d(128 → 64, kernel_size=3, padding=1)
→ [batch, 64, 11, 9]
→ ReLU + BatchNorm
```

**CNN各层学习的模式**：

| 层数 | 感受野 | 学习的模式 |
|------|--------|-----------|
| 第1层 | 3×3 | 基础局部模式（相邻格子的颜色/类型组合） |
| 第2层 | 5×5 | 三连消除、L型组合 |
| 第3层 | 7×7 | 特殊元素连锁、更大范围的消除组合 |
| 第4层 | 9×9 | 整体棋盘状态（接近整个棋盘宽度） |

**感受野的增长**：
```
Layer 1: 3×3 感受野 → 能看到直接相邻的格子
Layer 2: 5×5 感受野 → 能看到更大范围的消除模式
Layer 3: 7×7 感受野 → 能看到连锁反应的可能性
Layer 4: 9×9 感受野 → 接近整个棋盘宽度，全局视野
```

**为什么使用padding=1？**
- 保持空间尺寸不变（11×9 → 11×9）
- 避免边界信息丢失
- 让卷积核能够处理棋盘边缘的格子

---

### 步骤7: 全局平均池化

**目的**：将空间特征压缩为固定维度的向量

```python
conv_features = self.global_pool(conv_features)
# 输入: [batch, 64, 11, 9]
# 输出: [batch, 64, 1, 1]

conv_features = conv_features.view(batch, -1)
# 输出: [batch, 64]
```

**全局平均池化的作用**：
1. 将空间维度(11×9)压缩成单个值
2. 每个通道用一个数字总结整个棋盘的该特征
3. 提供位置不变性（无论模式在哪里出现，都能被捕捉）

**通道语义示例**：
- 通道0: 整体消除潜力（全局平均激活值）
- 通道1: 死局风险（低激活值表示可操作空间大）
- 通道2: 特殊元素密度
- ...
- 通道63: 某种高级抽象特征

---

### 步骤8: 处理标量特征

**目的**：提取不依赖空间位置的全局信息

```python
# 归一化目标数值
target = observations["target"] / 100.0        # [batch, 35]

# 目标有效性
target_mask = observations["target_mask"].float()  # [batch, 35]

# 归一化剩余步数
left_steps = observations["left_steps"].float() / 100.0  # [batch, 1]

# 拼接所有标量特征
scalar_features = torch.cat([target, target_mask, left_steps], dim=1)
# 输出: [batch, 71]  (35 + 35 + 1 = 71)
```

**标量特征说明**：

| 特征 | 维度 | 含义 |
|------|------|------|
| `target` | 35 | 需要消除的目标数量（如"消除20个红宝石"） |
| `target_mask` | 35 | 哪些目标在当前关卡有效 |
| `left_steps` | 1 | 还剩多少步可以操作 |

**为什么要归一化？**
- 目标数值可能在0-22范围内，归一化到0-0.22
- 剩余步数通常在0-50范围，归一化到0-0.5
- 归一化后的数值更适合神经网络训练（梯度稳定）

---

### 步骤9: 特征融合

**目的**：将CNN提取的空间特征和标量特征融合

```python
# 拼接所有特征
all_features = torch.cat([conv_features, scalar_features], dim=1)
# 输入: 
#   conv_features:   [batch, 64]  CNN提取的棋盘空间特征
#   scalar_features: [batch, 71]  全局信息
# 输出: [batch, 135]

# 经过MLP融合层
fusion_layer = nn.Sequential(
    nn.Linear(135, 512),
    nn.ReLU(),
    nn.Dropout(0.1),       # 防止过拟合
    nn.Linear(512, 256),   # 输出256维特征
    nn.ReLU()
)

output = fusion_layer(all_features)
# 输出: [batch, 256]
```

**融合层的作用**：
1. 结合空间特征和全局信息
2. 学习两类特征之间的交互关系
3. 将特征压缩到256维，传给Policy和Value网络

**最终输出**: 256维特征向量，包含：
- 棋盘的空间模式（消除机会、连锁潜力）
- 关卡目标信息（需要完成什么）
- 资源约束（剩余步数）

---

## 三、完整数据流总结

```
环境输出
  ↓
[batch, 297] item_type_arr (一维向量)
  ↓
[batch, 3, 11, 9] 重塑为3D空间
  ↓
[batch, 3, 11, 9, 16] Embedding转换
  ↓
[batch, 72, 11, 9] 拼接+重排为CNN格式
  ↓
[batch, 74, 11, 9] 添加mask特征
  ↓
[batch, 64, 11, 9] 4层卷积提取空间模式
  ↓
[batch, 64] 全局平均池化
  ↓
[batch, 135] 与标量特征拼接
  ↓
[batch, 256] MLP融合层
  ↓
输入到Policy/Value网络
```

---

## 四、CNN vs Embedding+Flatten对比

| 对比维度 | Embedding+Flatten (旧方案) | CNN (新方案) |
|----------|---------------------------|--------------|
| **空间结构** | ❌ 丢失（flatten成一维） | ✅ 保留（3D张量） |
| **局部模式识别** | ❌ 需要全连接层暴力学习 | ✅ 卷积核天然捕捉 |
| **参数量** | 大（4971→256需要大量参数） | 小（135→256，参数共享） |
| **感受野** | ❌ 无概念 | ✅ 逐层增长（3×3→9×9） |
| **平移不变性** | ❌ 无 | ✅ 有（同样模式在任何位置都能识别） |
| **特征维度** | 4971维输入 | 135维输入（压缩96%） |
| **训练难度** | 困难（高维空间） | 容易（结构化输入） |

---

## 五、关键设计优势

### 1. 保留空间拓扑结构
- 三消游戏的核心是"相邻格子"的关系
- CNN能够识别"横向三连"、"纵向三连"、"L型组合"等空间模式
- 人类玩家也是通过观察棋盘的2D结构来决策

### 2. 参数共享与泛化
- 同样的消除规则可以应用到棋盘的任何位置
- CNN的卷积核在整个棋盘上共享，天然实现了这一特性
- 提高了模型的泛化能力

### 3. 多尺度特征提取
- 浅层捕捉局部模式（3×3三连）
- 深层捕捉全局状态（整体布局）
- 类似人类"既看局部又看全局"的思维方式

### 4. 计算效率
- 相比全连接层，卷积层参数量更少
- BatchNorm提高训练稳定性
- 全局池化避免了空间维度过大的问题

---

## 六、使用示例

### 在训练脚本中使用CNN特征提取器

```python
import torch.nn as nn
from game_bot.networks.cnn_feature_extractor import CNNFeatureExtractor

# 定义policy参数
policy_kwargs = dict(
    features_extractor_class=CNNFeatureExtractor,
    features_extractor_kwargs=dict(features_dim=256),  # 输出256维特征
    activation_fn=nn.ReLU,
    net_arch=[
        dict(
            pi=[256, 128],  # Policy网络: 256→128→动作概率
            vf=[256, 128]   # Value网络: 256→128→状态价值
        )
    ]
)

# 创建模型
model = MaskablePPO(
    MaskableMultiInputActorCriticPolicy,
    env,
    policy_kwargs=policy_kwargs,
    verbose=1
)
```

### ResNet风格的特征提取器

对于更复杂的关卡，可以使用残差CNN：

```python
from game_bot.networks.cnn_feature_extractor import ResidualCNNFeatureExtractor

policy_kwargs = dict(
    features_extractor_class=ResidualCNNFeatureExtractor,
    features_extractor_kwargs=dict(features_dim=256),
    activation_fn=nn.ReLU,
    net_arch=[dict(pi=[256, 128], vf=[256, 128])]
)
```

---

## 七、预期改进效果

### 1. 更快的收敛速度
- 结构化输入降低学习难度
- 参数共享减少需要学习的独立权重
- 预计训练时间减少30-50%

### 2. 更高的最终胜率
- 更好的空间感知能力
- 能识别复杂的消除组合
- 预计胜率提升10-20%

### 3. 更好的泛化能力
- 在未见过的关卡上表现更好
- 对不同棋盘布局的适应性更强

### 4. 更稳定的训练过程
- BatchNorm减少梯度爆炸/消失
- 残差连接（ResNet版本）进一步提升稳定性

---

## 八、调试与监控

### 可视化卷积特征图

```python
# 在训练过程中提取并可视化卷积层的输出
def visualize_conv_features(model, observation):
    feature_extractor = model.policy.features_extractor
    
    # 提取卷积层输出
    with torch.no_grad():
        spatial_features = prepare_spatial_features(observation)
        conv_output = feature_extractor.conv_layers(spatial_features)
    
    # 可视化前几个通道
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(4, 4, figsize=(12, 12))
    for i in range(16):
        ax = axes[i // 4, i % 4]
        ax.imshow(conv_output[0, i].cpu(), cmap='viridis')
        ax.set_title(f'Channel {i}')
        ax.axis('off')
    plt.show()
```

### 监控特征分布

```python
# 记录特征的统计信息
def log_feature_stats(features, step):
    stats = {
        'mean': features.mean().item(),
        'std': features.std().item(),
        'min': features.min().item(),
        'max': features.max().item()
    }
    logger.info(f"Step {step} - Feature stats: {stats}")
```

---

## 九、常见问题

### Q1: 为什么要用3×3卷积核而不是更大的？
**A**: 
- 3×3卷积核足以捕捉相邻格子的关系（三消的基本单位）
- 通过堆叠多层，感受野会逐渐扩大
- 参数量更少，计算效率更高

### Q2: 为什么使用全局平均池化而不是展平？
**A**:
- 全局平均池化提供位置不变性
- 避免了空间维度固定的限制（可以处理不同大小的棋盘）
- 减少参数量，防止过拟合

### Q3: 能否使用更深的网络？
**A**:
- 可以，ResidualCNNFeatureExtractor使用了残差连接
- 对于复杂关卡，更深的网络可能效果更好
- 需要平衡模型复杂度和训练效率

### Q4: BatchNorm的作用是什么？
**A**:
- 归一化每层的输入分布
- 加速训练，提高稳定性
- 允许使用更大的学习率

---

## 十、参考资料

### 相关文件
- 实现代码: `game_bot/networks/cnn_feature_extractor.py`
- 环境定义: `game_bot/env/match3_env.py`
- 训练脚本: `train.py`

### 相关概念
- **卷积神经网络 (CNN)**: 专门处理网格状数据的神经网络
- **感受野 (Receptive Field)**: 神经元能"看到"的输入区域
- **平移不变性 (Translation Invariance)**: 无论模式在哪里出现都能识别
- **全局平均池化 (Global Average Pooling)**: 对每个通道计算平均值

---

## 总结

CNN特征提取器通过以下关键步骤处理三消游戏的输入：

1. **重塑空间结构**: 将一维数据恢复为3D棋盘
2. **Embedding编码**: 将离散ID转换为连续向量
3. **维度重排**: 适配CNN输入格式
4. **卷积提取**: 多层卷积捕捉空间模式
5. **全局池化**: 压缩空间维度
6. **特征融合**: 结合空间特征和全局信息

**核心创新**：保留了棋盘的2D空间结构，让网络能够像人类一样"看"棋盘，而不是把它当成一串无序的数字！
