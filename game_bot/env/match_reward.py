import numpy as np


def hamming_distance(mat1: np.ndarray, mat2: np.ndarray) -> int:
    if mat1.shape != mat2.shape:
        raise ValueError("两个矩阵的形状必须相同")
    return int(np.sum(mat1 != mat2))