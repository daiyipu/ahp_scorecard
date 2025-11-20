import numpy as np
from typing import List, Dict, Tuple
import warnings

class AHPWeightCalculator:
    """
    AHP权重计算器
    用于计算层次分析法中的权重向量
    """
    
    def __init__(self):
        # 1-9标度法的定义
        self.scale_descriptions = {
            1: "同等重要",
            3: "稍微重要",
            5: "明显重要",
            7: "强烈重要",
            9: "极端重要",
            2: "介于同等与稍微之间",
            4: "介于稍微与明显之间",
            6: "介于明显与强烈之间",
            8: "介于强烈与极端之间"
        }
    
    def validate_matrix(self, matrix: np.ndarray) -> bool:
        """
        验证判断矩阵的有效性
        检查是否为正互反矩阵（a[i][j] = 1/a[j][i]）
        """
        n = matrix.shape[0]
        if matrix.shape[0] != matrix.shape[1]:
            raise ValueError("判断矩阵必须是方阵")
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    if abs(matrix[i][j] * matrix[j][i] - 1) > 1e-6:
                        raise ValueError(f"矩阵不是正互反矩阵: a[{i}][{j}] * a[{j}][{i}] ≠ 1")
                else:
                    if matrix[i][i] != 1:
                        raise ValueError(f"矩阵对角线元素必须为1: a[{i}][{i}] = {matrix[i][i]}")
        
        return True
    
    def calculate_weights(self, matrix: np.ndarray) -> Tuple[np.ndarray, float, float]:
        """
        计算权重向量和一致性指标
        使用特征向量法计算权重
        """
        self.validate_matrix(matrix)
        n = matrix.shape[0]
        
        # 计算特征值和特征向量
        eigenvalues, eigenvectors = np.linalg.eig(matrix)
        
        # 找到最大特征值和对应的特征向量
        max_eigenvalue = np.real(eigenvalues).max()
        max_idx = np.argmax(np.real(eigenvalues))
        max_eigenvector = np.real(eigenvectors[:, max_idx])
        
        # 取绝对值并标准化（权重向量所有元素之和为1）
        weights = np.abs(max_eigenvector)
        weights = weights / weights.sum()
        
        # 计算一致性指标CI
        ci = (max_eigenvalue - n) / (n - 1)
        
        # 随机一致性指标RI（根据矩阵阶数）
        ri_values = {
            1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24,
            7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49, 11: 1.51, 12: 1.48
        }
        ri = ri_values.get(n, 1.48)  # 如果n大于12，使用1.48作为近似值
        
        # 计算一致性比率CR
        cr = ci / ri if ri != 0 else 0
        
        return weights, ci, cr
    
    def check_consistency(self, cr: float, threshold: float = 0.1) -> bool:
        """
        检查一致性比率是否在可接受范围内
        一般认为CR < 0.1时，判断矩阵具有满意的一致性
        """
        return cr < threshold
    
    def get_scaled_matrix(self, comparisons: List[List[float]]) -> np.ndarray:
        """
        将成对比较的标度值转换为判断矩阵
        comparisons: 二维列表，表示上三角矩阵的比较值
        """
        n = len(comparisons)
        matrix = np.eye(n)  # 初始化为单位矩阵
        
        # 填充上三角矩阵
        for i in range(n):
            for j in range(i+1, n):
                value = comparisons[i][j-i-1] if j-i-1 < len(comparisons[i]) else 1
                matrix[i][j] = value
                matrix[j][i] = 1 / value
        
        return matrix