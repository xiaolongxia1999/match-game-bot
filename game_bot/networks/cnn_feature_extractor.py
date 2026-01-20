import torch 
import torch.nn as nn
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3.common.torch_layers import BaseFeaturesExtractor


class CNNFeatureExtractor(BaseFeaturesExtractor):
    """
    使用CNN提取三消游戏棋盘的空间特征
    相比Embedding+Flatten，CNN能更好地捕捉棋盘上的局部消除模式
    """
    def __init__(self, observation_space: gym.spaces.Dict, features_dim: int = 256):
        super().__init__(observation_space, features_dim=features_dim)
        
        # 棋盘参数
        self.board_layers = 3  # 3层棋盘
        self.board_rows = 11
        self.board_cols = 9
        
        # Embedding层配置
        self.item_type_embed_dim = 16  # 增加embed维度以携带更多信息
        self.item_group_embed_dim = 8
        
        # Embedding层
        self.item_type_embedding = nn.Embedding(200, self.item_type_embed_dim)
        self.item_group_embedding = nn.Embedding(5, self.item_group_embed_dim)
        
        # 计算CNN输入通道数
        # 每个格子的特征: item_type_embed(16) + item_group_embed(8) = 24
        # 3层棋盘: 24 * 3 = 72通道
        # 额外的mask特征: board_mask(1) + can_move_arr(1) = 2
        # 总通道数: 72 + 2 = 74
        cnn_input_channels = (self.item_type_embed_dim + self.item_group_embed_dim) * self.board_layers + 2
        
        # CNN网络 - 多尺度特征提取
        self.conv_layers = nn.Sequential(
            # 第一层: 捕捉3x3局部模式 (识别三连消除)
            nn.Conv2d(cnn_input_channels, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm2d(64),
            
            # 第二层: 捕捉5x5中等范围模式 (连锁反应)
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm2d(128),
            
            # 第三层: 捕捉更大范围的棋盘状态
            nn.Conv2d(128, 128, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm2d(128),
            
            # 第四层: 压缩特征
            nn.Conv2d(128, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.BatchNorm2d(64),
        )
        
        # 全局平均池化 - 将空间特征压缩为固定维度
        self.global_pool = nn.AdaptiveAvgPool2d((1, 1))
        
        # 计算CNN输出维度
        cnn_output_dim = 64  # 全局池化后的通道数
        
        # 处理非空间特征 (target, left_steps)
        target_dim = 35
        target_mask_dim = 35
        left_steps_dim = 1
        scalar_features_dim = target_dim + target_mask_dim + left_steps_dim
        
        # 融合层: 将CNN特征和标量特征融合
        self.fusion_layer = nn.Sequential(
            nn.Linear(cnn_output_dim + scalar_features_dim, 512),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(512, features_dim),
            nn.ReLU()
        )
        
    def forward(self, observations) -> torch.Tensor:
        batch_size = next(iter(observations.values())).shape[0]
        
        # === 1. 处理棋盘特征 (空间特征) ===
        # item_type: [batch, 297] -> [batch, 3, 11, 9]
        item_type = observations["item_type_arr"].long()
        item_type = item_type.view(batch_size, self.board_layers, self.board_rows, self.board_cols)
        
        # item_group: [batch, 297] -> [batch, 3, 11, 9]
        item_group = observations["item_group_arr"].long()
        item_group = item_group.view(batch_size, self.board_layers, self.board_rows, self.board_cols)
        
        # Embedding
        item_type_embedded = self.item_type_embedding(item_type)  # [batch, 3, 11, 9, 16]
        item_group_embedded = self.item_group_embedding(item_group)  # [batch, 3, 11, 9, 8]
        
        # 拼接embedding并重排维度: [batch, 3, 11, 9, 24] -> [batch, 72, 11, 9]
        board_features = torch.cat([item_type_embedded, item_group_embedded], dim=-1)
        board_features = board_features.permute(0, 1, 4, 2, 3)  # [batch, 3, 24, 11, 9]
        board_features = board_features.reshape(batch_size, -1, self.board_rows, self.board_cols)  # [batch, 72, 11, 9]
        
        # board_mask: [batch, 99] -> [batch, 1, 11, 9]
        board_mask = observations["board_mask"].float()
        board_mask = board_mask.view(batch_size, 1, self.board_rows, self.board_cols)
        
        # can_move_arr: [batch, 99] -> [batch, 1, 11, 9]
        can_move = observations["can_move_arr"].float()
        can_move = can_move.view(batch_size, 1, self.board_rows, self.board_cols)
        
        # 拼接所有空间特征: [batch, 74, 11, 9]
        spatial_features = torch.cat([board_features, board_mask, can_move], dim=1)
        
        # === 2. CNN提取空间特征 ===
        conv_features = self.conv_layers(spatial_features)  # [batch, 64, 11, 9]
        conv_features = self.global_pool(conv_features)  # [batch, 64, 1, 1]
        conv_features = conv_features.view(batch_size, -1)  # [batch, 64]
        
        # === 3. 处理标量特征 ===
        target = observations["target"] / 100.0  # 归一化
        target_mask = observations["target_mask"].float()
        left_steps = observations["left_steps"].float() / 100.0  # 归一化
        
        scalar_features = torch.cat([target, target_mask, left_steps], dim=1)  # [batch, 71]
        
        # === 4. 特征融合 ===
        all_features = torch.cat([conv_features, scalar_features], dim=1)  # [batch, 64+71=135]
        output = self.fusion_layer(all_features)  # [batch, features_dim]
        
        return output


class ResidualCNNFeatureExtractor(BaseFeaturesExtractor):
    """
    使用残差CNN提取特征，适合更深的网络
    ResNet风格的架构可以学习更复杂的棋盘模式
    """
    def __init__(self, observation_space: gym.spaces.Dict, features_dim: int = 256):
        super().__init__(observation_space, features_dim=features_dim)
        
        # 棋盘参数
        self.board_layers = 3
        self.board_rows = 11
        self.board_cols = 9
        
        # Embedding层
        self.item_type_embed_dim = 16
        self.item_group_embed_dim = 8
        self.item_type_embedding = nn.Embedding(200, self.item_type_embed_dim)
        self.item_group_embedding = nn.Embedding(5, self.item_group_embed_dim)
        
        cnn_input_channels = (self.item_type_embed_dim + self.item_group_embed_dim) * self.board_layers + 2
        
        # 初始卷积
        self.initial_conv = nn.Sequential(
            nn.Conv2d(cnn_input_channels, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU()
        )
        
        # 残差块
        self.res_block1 = self._make_residual_block(64, 64)
        self.res_block2 = self._make_residual_block(64, 128, stride=1)
        self.res_block3 = self._make_residual_block(128, 128)
        
        # 全局池化
        self.global_pool = nn.AdaptiveAvgPool2d((1, 1))
        
        # 融合层
        scalar_features_dim = 35 + 35 + 1
        self.fusion_layer = nn.Sequential(
            nn.Linear(128 + scalar_features_dim, 512),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(512, features_dim),
            nn.ReLU()
        )
    
    def _make_residual_block(self, in_channels, out_channels, stride=1):
        """创建一个残差块"""
        return ResidualBlock(in_channels, out_channels, stride)
    
    def forward(self, observations) -> torch.Tensor:
        batch_size = next(iter(observations.values())).shape[0]
        
        # === 处理棋盘特征 (与CNNFeatureExtractor相同) ===
        item_type = observations["item_type_arr"].long()
        item_type = item_type.view(batch_size, self.board_layers, self.board_rows, self.board_cols)
        
        item_group = observations["item_group_arr"].long()
        item_group = item_group.view(batch_size, self.board_layers, self.board_rows, self.board_cols)
        
        item_type_embedded = self.item_type_embedding(item_type)
        item_group_embedded = self.item_group_embedding(item_group)
        
        board_features = torch.cat([item_type_embedded, item_group_embedded], dim=-1)
        board_features = board_features.permute(0, 1, 4, 2, 3)
        board_features = board_features.reshape(batch_size, -1, self.board_rows, self.board_cols)
        
        board_mask = observations["board_mask"].float().view(batch_size, 1, self.board_rows, self.board_cols)
        can_move = observations["can_move_arr"].float().view(batch_size, 1, self.board_rows, self.board_cols)
        
        spatial_features = torch.cat([board_features, board_mask, can_move], dim=1)
        
        # === ResNet风格的特征提取 ===
        x = self.initial_conv(spatial_features)
        x = self.res_block1(x)
        x = self.res_block2(x)
        x = self.res_block3(x)
        
        conv_features = self.global_pool(x).view(batch_size, -1)
        
        # === 处理标量特征 ===
        target = observations["target"] / 100.0
        target_mask = observations["target_mask"].float()
        left_steps = observations["left_steps"].float() / 100.0
        scalar_features = torch.cat([target, target_mask, left_steps], dim=1)
        
        # === 特征融合 ===
        all_features = torch.cat([conv_features, scalar_features], dim=1)
        output = self.fusion_layer(all_features)
        
        return output


class ResidualBlock(nn.Module):
    """残差块"""
    def __init__(self, in_channels, out_channels, stride=1):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size=3, 
                               stride=stride, padding=1, bias=False)
        self.bn1 = nn.BatchNorm2d(out_channels)
        self.relu = nn.ReLU(inplace=True)
        self.conv2 = nn.Conv2d(out_channels, out_channels, kernel_size=3,
                               stride=1, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(out_channels)
        
        # 如果输入输出通道数不同，需要1x1卷积调整
        self.shortcut = nn.Sequential()
        if stride != 1 or in_channels != out_channels:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_channels, out_channels, kernel_size=1, 
                         stride=stride, bias=False),
                nn.BatchNorm2d(out_channels)
            )
    
    def forward(self, x):
        residual = x
        
        out = self.conv1(x)
        out = self.bn1(out)
        out = self.relu(out)
        
        out = self.conv2(out)
        out = self.bn2(out)
        
        out += self.shortcut(residual)
        out = self.relu(out)
        
        return out
