import torch 
import torch.nn as nn
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3.common.torch_layers import BaseFeaturesExtractor



class EmbeddingLayerExtractor(BaseFeaturesExtractor):
    def __init__(self, observation_space: gym.spaces.Dict):
        # We do not know features-dim here before going over all the items,
        # so put something dummy for now. PyTorch requires calling
        # nn.Module.__init__ before adding modules
        super().__init__(observation_space, features_dim=1)

        extractors = {}

        total_concat_size = 0
        # We need to know size of the output of this extractor,
        # so go over all the spaces and compute output feature sizes
        embed_size = 8

        for key, subspace in observation_space.spaces.items():
            if key == "item_type_arr":
                extractors[key] = nn.Embedding(200, embed_size) # TODO: 暂时写死元素个数和embed大小
                total_concat_size += subspace.shape[0] * embed_size 
            elif key == "item_group_arr":
                extractors[key] = nn.Embedding(5, embed_size) # TODO: 暂时写死元素个数和embed大小
                total_concat_size += subspace.shape[0] * embed_size 
            else:
                # mask和数值特征不需要经过embedding layer
                extractors[key] = nn.Identity()
                total_concat_size += subspace.shape[0]
                
        self.extractors = nn.ModuleDict(extractors)

        # Update the features dim manually
        self._features_dim = total_concat_size

    def forward(self, observations) -> torch.Tensor:
        encoded_tensor_list = []

        # self.extractors contain nn.Modules that do all the processing.
        for key, extractor in self.extractors.items():
            if key in ["item_type_arr", "item_group_arr"]:
                observations[key] = observations[key].int()
            elif key == "target":
                observations[key] = observations[key] / 100.
            elif key == "left_steps":
                observations[key] = observations[key] / 100.

            feature = extractor(observations[key])

            if key in ["item_type_arr", "item_group_arr"]:
                feature = feature.contiguous().view(feature.shape[0], -1) # shape: [bs, seq, embed] --> shape: [batchsize, -1]
            # print(f"feature: {key}, shape: {feature.shape}, feature: {feature}")
            encoded_tensor_list.append(feature)
        # Return a (B, self._features_dim) PyTorch tensor, where B is batch dimension.
        # print(">>> encoded_tensor_list: ", encoded_tensor_list)
        return torch.cat(encoded_tensor_list, dim=1)