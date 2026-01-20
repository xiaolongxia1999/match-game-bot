# Match-3 Game Bot

基于强化学习的三消游戏AI智能体训练和调试平台。

## 🏗 系统架构

本项目采用前后端分离的架构：

- **游戏服务器（Docker）**: 运行在服务器上的游戏逻辑服务，通过HTTP API提供游戏环境
  - 部署方式：Docker容器
  - API地址：通过 `MATCH_API_BASE_URL` 环境变量配置
  - 默认地址：`http://172.28.164.242:32766/api/Algorithm`
  
  1、克隆 https://code.yalla.live/match3/backend/match.algorithm.webapi.git dev分支代码
2、在Match.Algorithm.WebApi.sln文件层 运行 docker  build -t  webapi . 构建镜像
3、然后 docker run -d -p 32766:5000 webapi 

- **训练客户端（本项目）**: 本地运行的强化学习训练程序
  - 通过API与游戏服务器通信
  - 负责模型训练、评估和推理
  
- **Web调试工具（可选）**: 用于可视化调试强化学习结果
  - 查看AI决策过程
  - 分析游戏状态和奖励变化
  - 回放历史游戏记录

## 📋 目录

- [系统架构](#系统架构)
- [环境要求](#环境要求)
- [游戏服务器配置](#游戏服务器配置)
- [启动训练](#启动训练)
- [模型评估](#模型评估)
- [调试工具](#调试工具)
- [项目结构](#项目结构)

## 🔧 环境要求

### 必需依赖
- Python 3.10+
- Conda 环境管理器
- Node.js 和 npm (用于Web客户端)

### Python 依赖包
```bash
# 强化学习框架
stable-baselines3
sb3-contrib
gymnasium

# 深度学习
torch
numpy

# 其他工具
loguru
flask
```

### 环境配置
```bash
# 1. 创建并激活conda环境
conda create -n match3-bot python=3.10
conda activate match3-bot

# 2. 安装Python依赖（根据实际需求安装）
pip install stable-baselines3 sb3-contrib gymnasium torch numpy loguru flask
```

## 🎮 游戏服务器配置

### 游戏服务器部署（服务器端）

游戏逻辑运行在独立的服务器上，通过Docker部署：

```bash
# 在游戏服务器上部署（通常由运维团队负责）
docker run -d -p 32766:8080 match3-game-server:latest
```

### 配置游戏服务器地址（训练客户端）

在本地训练环境中，需要配置游戏服务器的API地址：

```bash
# 设置游戏服务器API地址
export MATCH_API_BASE_URL=http://172.28.164.242:32766/api/Algorithm

# 或在训练脚本中设置
# export MATCH_API_BASE_URL=http://your-server-ip:port/api/Algorithm
```

**注意**: 确保你的训练机器能够访问游戏服务器的网络地址。

## 🛠 Web调试工具（可选）

Web可视化工具**仅用于调试强化学习训练结果**，不是游戏服务本身。功能包括查看AI决策、分析游戏状态、回放历史记录等。

### 1. 启动后端服务

```bash
cd webapp
pip Web工具功能
- 🎯 **棋盘可视化**: 查看游戏棋盘状态，支持三层item_type_arr切换
- 📊 **步骤回放**: 拖动滑块切换不同步骤，查看游戏进程
- 🔍 **详细信息**: 查看每步的observation详细数据
- 🎨 **直观展示**: 彩色方块显示不同类型的游戏元素
- 🐛 **调试分析**: 分析AI决策是否合理，定位训练问题

**重要**: Web工具是独立的调试工具，训练过程不依赖它。

## 🚀 启动训练

### 前置条件

确保游戏服务器已经在远程服务器上部署并运行，且网络可达。端（开发模式）

```bash
cd webapp/frontend
npm install  # 首次运行需要安装依赖
npm start
```

前端开发服务器默认运行在 `http://localhost:3000`

### 3. 构建前端（生产模式）

```bash
cd webapp/frontend
npm run build
```

构建后的静态文件会自动被Flask后端托管，直接访问 `http://localhost:5000` 即可。

### 客户端功能
- 🎯 **棋盘可视化**: 查看游戏棋盘状态，支持三层item_type_arr切换
- 📊 **步骤回放**: 拖动滑块切换不同步骤，查看游戏进程
- 🔍 **详细信息**: 查看每步的observation详细数据
- 🎨 **直观展示**: 彩色方块显示不同类型的游戏元素

## 🚀 启动训练

### 方法1：使用脚本启动（推荐）

```bash
# 在项目根目录执行
bash script/run_train.sh
```

脚本内容：
```bash
# 激活conda环境
conda activate jiangzhiqiang-py310

# 设置游戏API地址
export MATCH_API_BASE_URL=http://172.28.164.242:32766/api/Algorithm

# 运行训练
python ./train.py
```

### 方法2：直接运行

```bash
# 设置环境变量
export MATCH_API_BASE_URL=http://your-api-server:port/api/Algorithm

# 激活环境
conda activate match3-bot

# 运行训练
python train.py
```

### 训练配置说明

训练脚本 `train.py` 中的主要配置参数：

```python
# 并行环境数量
num_envs = 16  

# 每个环境的步数
n_steps = 512  

# 批次大小
batch_size = 128

# 学习率
learning_rate = 3e-4

# 训练轮数
n_epochs = 10

# 最大episode步数
max_episode_steps = 50
```

### 训练输出

- **日志目录**: `./sb3_log/exp_level-1000/`
  - `train.log`: 详细训练日志
  - `progress.csv`: 训练指标CSV文件
  - `events.out.tfevents.*`: TensorBoard事件文件
  
- **模型保存**: `./weights/`
  - `match3_ppo_model_0.zip`
  - `match3_ppo_model_1.zip`
  - ...

### 使用TensorBoard查看训练进度

```bash
tensorboard --logdir=./sb3_log/exp_level-1000/
```

访问 `http://localhost:6006` 查看训练曲线。

## 📈 模型评估

评估训练好的模型在测试集上的表现：

```bash
python evaluation.py
```

评估脚本会：
- 加载指定的模型权重
- 在测试关卡上运行游戏
- 统Web调试工具](#web调试工具可选) 章节

**重要说明**: Web工具仅用于**调试强化学习结果**，不是游戏服务本身。游戏逻辑运行在服务器端的Docker容器中。

**使用场景**:
- 查看AI在每一步的决策
- 分析游戏状态和奖励变化
- 调试特定关卡的问题
- 验证模型训练效果视化调试工具

见 [启动游戏客户端](#启动游戏客户端) 章节

**使用场景**:
- 查看AI在每一步的决策
- 分析游戏状态和奖励变化
- 调试特定关卡的问题

### 2. Jupyter Notebook

项目提供了多个调试用的Notebook：

```bash
cd notebook/

# 启动Jupyter
jupyter notebook
```

可用的Notebooks:
- `api.ipynb`: 游戏API接口测试
- `space.ipynb`: 观察空间和动作空间分析
- `visualize_obs_history.ipynb`: 观察历史可视化

### 3. 步骤记录查看工具

查看保存的游戏步骤记录：

```bash
python visualize_step_records.py
```

这会读取 `step_records/` 或 `evaluate_step_records/` 中保存的游戏记录并生成可视化。

### 4. API性能测试

测试游戏API的响应速度：

```bash
cd api_speed_testing
python run_test.py
```

测试结果会保存在 `api_speed_testing/results/` 目录。

### 5. 单元测试

运行测试用例：

```bash
pytest tests/
```

或者运行特定测试：

```bash
python tests/test_match3_env.py
```

## 📁 项目结构

```
match-game-bot/
├── game_bot/                      # 游戏环境和网络模块
│   ├── env/                       # 游戏环境定义
│   │   ├── match3_env.py         # 主环境类
│   │   ├── match_api.py          # 游戏API接口
│   │   ├── match_reward.py       # 奖励计算
│   │   └── action_mask.py        # 动作掩码
│   └── networks/                  # 神经网络模块
│       ├── cnn_feature_extractor.py  # CNN特征提取器
│       └── feature_extractor.py   # 特征提取器基类
│
├── webapp/                        # Web可视化客户端
│   ├── app.py                    # Flask后端服务
│   └── frontend/                 # React前端
│
├── script/                        # 运行脚本
│   └── run_train.sh              # 训练启动脚本
│
├── notebook/                      # Jupyter调试笔记本
│   ├── api.ipynb
│   ├── space.ipynb
│   └── visualize_obs_history.ipynb
│
├── tests/                         # 单元测试
│   └── test_match3_env.py
│
├── api_speed_testing/            # API性能测试
│   └── run_test.py
│
├── docs/                          # 文档
│   └── CNN_Feature_Extractor_详解.md
│
├── level_splits/                 # 关卡分割
│   ├── train_levels.json        # 训练集关卡
│   ├── val_levels.json          # 验证集关卡
│   └── test_levels.json         # 测试集关卡
│
├── sb3_log/                      # 训练日志
├── step_records/                 # 游戏步骤记录
├── evaluate_step_records/        # 评估步骤记录
├── weights/                      # 模型权重
│确认游戏服务器已部署**
   ```bash
   # 确保游戏服务器Docker容器在远程服务器上运行
   # 通常由运维团队负责维护
   ```

2. **本地环境准备**
   ```bash
   conda activate match3-bot
   export MATCH_API_BASE_URL=http://your-game-server:32766/api/Algorithm
   ```
4. **监控训练**
   ```bash
   # 方式1: 查看实时日志
   tail -f ./sb3_log/exp_level-1000/train.log
   
   # 方式2: 使用TensorBoard
   tensorboard --logdir=./sb3_log/exp_level-1000/
   ```

5. **评估模型**
   ```bash
   python evaluation.py
   ```

6. **调试分析（可选）**
   ```bash
   # 启动Web调试工具查看AI决策过程
   cd webapp && python app.py
   
   # 或使用Jupyter Notebook进行数据分析_level-1000/train.log
   
   # 方式2: 使用TensorBoard
   tensorboard --logdir=./sb3_log/exp_level-1000/
   ```

4. **评估模型**
   ```bash
   python evaluation.py
   ```

5. **可视化调试**
   ```bash
   # 启动游戏服务器在哪里运行？
A: 游戏服务器运行在独立的服务器上（通过Docker部署），不在本地。训练程序通过HTTP API与游戏服务器通信。

### Q: Web工具是必须的吗？
A: 不是。Web工具仅用于调试强化学习结果，训练过程不依赖它。游戏逻辑在服务器端的Docker中运行。

### Q: 训练过程中出现API连接错误？
A: 检查以下几点：
   - `MATCH_API_BASE_URL` 环境变量是否正确设置
   - 游戏服务器Docker容器是否正在运行
   - 网络连接是否正常（ping服务器地址）
   - 防火墙是否允许访问相应端口
   
   # 或使用Jupyter Notebook
   cd notebook && jupyter notebook
   ```

## 🔍 常见问题

### Q: 训练过程中出现API连接错误？
A: 检查 `MATCH_API_BASE_URL` 环境变量是否正确设置，确保API服务器可访问。

### Q: 如何调整训练参数？
A: 编辑 `train.py` 文件中的参数，包括 `num_envs`、`n_steps`、`learning_rate` 等。

### Q: 模型保存在哪里？
A: 模型权重保存在 `weights/` 目录，训练日志保存在 `sb3_log/` 目录。

### Q: 如何使用训练好的模型？
A: 在 `evaluation.py` 中加载模型并运行评估，或在自定义脚本中使用：
```python
from sb3_contrib.ppo_mask import MaskablePPO
model = MaskablePPO.load("weights/match3_ppo_model_10")
```

## 📚 相关文档

- [CNN特征提取器详解](docs/CNN_Feature_Extractor_详解.md)
- [Web客户端说明](webapp/README.md)
- [API速度测试说明](api_speed_testing/README.md)

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📝 许可证

[添加你的许可证信息]
