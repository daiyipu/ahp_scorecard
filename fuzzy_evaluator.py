import numpy as np
from typing import List, Dict, Tuple
import warnings

class FuzzyEvaluator:
    """
    模糊综合评价器
    用于根据隶属度和权重进行模糊综合评价
    """
    
    def __init__(self):
        # 评分选项的隶属度定义（100%, 90%, 80%, 70%, 60%）
        self.membership_degrees = {
            5: 1.0,  # 最优选项，隶属度100%
            4: 0.9,  # 较好选项，隶属度90%
            3: 0.8,  # 中等选项，隶属度80%
            2: 0.7,  # 较差选项，隶属度70%
            1: 0.6   # 最差选项，隶属度60%
        }
    
    def evaluate_single_indicator(self, score: int, weight: float) -> float:
        """
        计算单个指标的模糊评价得分
        score: 评分 (1-5)
        weight: 该指标的权重
        """
        if score not in self.membership_degrees:
            raise ValueError(f"评分必须在1-5之间，当前评分: {score}")
        
        membership = self.membership_degrees[score]
        return membership * weight
    
    def evaluate_multiple_indicators(self, scores: List[int], weights: List[float]) -> Tuple[float, List[float]]:
        """
        计算多个指标的模糊综合评价
        scores: 各指标的评分列表
        weights: 各指标的权重列表
        """
        if len(scores) != len(weights):
            raise ValueError("评分列表和权重列表长度必须相同")
        
        individual_scores = []
        total_score = 0.0
        
        for score, weight in zip(scores, weights):
            indicator_score = self.evaluate_single_indicator(score, weight)
            individual_scores.append(indicator_score)
            total_score += indicator_score
        
        return total_score, individual_scores
    
    def normalize_weights(self, weights: List[float]) -> List[float]:
        """
        标准化权重，使权重之和为1
        """
        weight_sum = sum(weights)
        if weight_sum == 0:
            raise ValueError("权重之和不能为0")
        
        return [w / weight_sum for w in weights]
    
    def evaluate_with_membership_matrix(self, evaluation_matrix: np.ndarray, weights: np.ndarray) -> np.ndarray:
        """
        使用隶属度矩阵进行综合评价
        evaluation_matrix: n*m矩阵，n为评价对象数，m为评价等级数
        weights: m维权重向量
        """
        if evaluation_matrix.shape[1] != len(weights):
            raise ValueError("评价矩阵的列数必须与权重向量长度相同")
        
        # 矩阵乘法：(n*m) * (m*1) = (n*1)
        result = np.dot(evaluation_matrix, weights)
        return result