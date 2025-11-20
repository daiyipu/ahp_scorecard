import numpy as np
from typing import List, Dict, Tuple, Optional
from ahp_weight_calculator import AHPWeightCalculator
from fuzzy_evaluator import FuzzyEvaluator


class Scorecard:
    """
    层次综合模糊法评分卡
    整合AHP权重计算和模糊综合评价
    """
    
    def __init__(self, total_score: float = 100.0):
        self.total_score = total_score
        self.ahp_calculator = AHPWeightCalculator()
        self.fuzzy_evaluator = FuzzyEvaluator()
        
        # 初始化5个维度和每个维度下5个指标
        self.dimensions = [f"维度{i+1}" for i in range(5)]
        self.indicators = {f"维度{i+1}": [f"指标{j+1}" for j in range(5)] for i in range(5)}  # 每个维度的指标列表
        self.total_indicators = len(self.dimensions) * 5  # 25个指标
        
        # 初始化权重（等额分配）
        self.dimension_weights = [1.0/len(self.dimensions)] * len(self.dimensions)
        self.indicator_weights = [
            [1.0/5] * 5
            for _ in range(len(self.dimensions))
        ]
        
        # 存储评分
        self.scores = [
            [3] * 5  # 默认所有指标评分为3（中等）
            for _ in range(len(self.dimensions))
        ]
        
        # 评级映射（默认设置）
        self.rating_mapping = {
            "优秀": (90, 100),
            "良好": (80, 89.99),
            "中等": (70, 79.99),
            "较差": (60, 69.99),
            "极差": (0, 59.99)
        }
    
    def set_dimension_weights(self, weights: List[float]):
        """设置维度权重"""
        if len(weights) != len(self.dimensions):
            raise ValueError(f"维度权重数量必须等于维度数量({len(self.dimensions)})")
        
        # 标准化权重使和为1
        weight_sum = sum(weights)
        self.dimension_weights = [w/weight_sum for w in weights]
    
    def set_indicator_weights(self, dimension_idx: int, weights: List[float]):
        """设置指定维度下指标的权重"""
        if dimension_idx >= len(self.dimensions):
            raise ValueError(f"维度索引超出范围，最大索引为{len(self.dimensions)-1}")
        
        if len(weights) != len(self.indicators[self.dimensions[dimension_idx]]):
            raise ValueError(f"指标权重数量必须等于指标数量({len(self.indicators[self.dimensions[dimension_idx]])})")
        
        # 标准化权重使和为1
        weight_sum = sum(weights)
        self.indicator_weights[dimension_idx] = [w/weight_sum for w in weights]
    
    def update_weights_by_ahp(self, dimension_matrix: np.ndarray, 
                             indicator_matrices: List[np.ndarray]):
        """
        使用AHP方法更新维度和指标权重
        dimension_matrix: 维度间比较矩阵
        indicator_matrices: 每个维度下指标的比较矩阵列表
        """
        # 计算维度权重
        dim_weights, dim_ci, dim_cr = self.ahp_calculator.calculate_weights(dimension_matrix)
        self.dimension_weights = dim_weights.tolist()
        
        # 计算各维度下指标的权重
        for i, matrix in enumerate(indicator_matrices):
            ind_weights, ind_ci, ind_cr = self.ahp_calculator.calculate_weights(matrix)
            self.indicator_weights[i] = ind_weights.tolist()
    
    def set_scores(self, scores: List[List[int]]):
        """设置所有指标的评分"""
        if len(scores) != len(self.dimensions):
            raise ValueError(f"评分维度数量必须等于维度数量({len(self.dimensions)})")
        
        for i, dim_scores in enumerate(scores):
            if len(dim_scores) != len(self.indicators[self.dimensions[i]]):
                raise ValueError(
                    f"维度{i}的评分数量必须等于指标数量({len(self.indicators[self.dimensions[i]])})"
                )
            
            for score in dim_scores:
                if score < 1 or score > 5:
                    raise ValueError("评分必须在1-5之间")
        
        self.scores = scores
    
    def set_single_score(self, dimension_idx: int, indicator_idx: int, score: int):
        """设置单个指标的评分"""
        if dimension_idx >= len(self.dimensions):
            raise ValueError(f"维度索引超出范围")
        
        if indicator_idx >= len(self.indicators[self.dimensions[dimension_idx]]):
            raise ValueError(f"指标索引超出范围")
        
        if score < 1 or score > 5:
            raise ValueError("评分必须在1-5之间")
        
        self.scores[dimension_idx][indicator_idx] = score
    
    def calculate_dimension_score(self, dimension_idx: int) -> float:
        """计算单个维度的得分"""
        # 检查维度索引是否在维度权重列表范围内
        if dimension_idx >= len(self.dimension_weights):
            # 如果不在范围内，扩展维度权重列表
            while len(self.dimension_weights) <= dimension_idx:
                # 为新维度分配平均权重
                avg_weight = 1.0 / len(self.dimensions) if self.dimensions else 1.0
                self.dimension_weights.append(avg_weight)
        
        # 检查维度索引是否在指标权重列表范围内
        if dimension_idx >= len(self.indicator_weights):
            # 如果不在范围内，扩展指标权重列表
            while len(self.indicator_weights) <= dimension_idx:
                # 为新维度的指标分配平均权重
                num_indicators = len(self.indicators[self.dimensions[len(self.indicator_weights)]]) if len(self.indicators) > len(self.indicator_weights) else 5
                avg_weights = [1.0 / num_indicators if num_indicators > 0 else 1.0] * num_indicators
                self.indicator_weights.append(avg_weights)
        
        # 检查维度索引是否在评分列表范围内
        if dimension_idx >= len(self.scores):
            # 如果不在范围内，扩展评分列表
            while len(self.scores) <= dimension_idx:
                num_indicators = len(self.indicators[self.dimensions[len(self.scores)]]) if len(self.indicators) > len(self.scores) else 5
                self.scores.append([3] * num_indicators)  # 默认评分为3
        
        dim_weight = self.dimension_weights[dimension_idx]
        indicator_scores = self.scores[dimension_idx]
        indicator_weights = self.indicator_weights[dimension_idx]
        
        # 计算该维度下各指标的模糊评价得分
        dim_total = 0.0
        for score, weight in zip(indicator_scores, indicator_weights):
            indicator_contribution = self.fuzzy_evaluator.evaluate_single_indicator(score, weight)
            dim_total += indicator_contribution
        
        # 乘以维度权重
        return dim_total * self.total_score * dim_weight
    
    def calculate_ahp_weights(self, dimension_matrix: np.ndarray,
                             indicator_matrices: List[np.ndarray]):
        """
        使用AHP方法计算维度和指标权重（不直接更新）
        返回计算得到的权重和一致性检验结果
        dimension_matrix: 维度间比较矩阵
        indicator_matrices: 每个维度下指标的比较矩阵列表
        """
        # 计算维度权重
        dim_weights, dim_ci, dim_cr = self.ahp_calculator.calculate_weights(dimension_matrix)
        
        # 计算各维度下指标的权重
        calculated_indicator_weights = []
        indicator_consistency_results = []
        
        for matrix in indicator_matrices:
            ind_weights, ind_ci, ind_cr = self.ahp_calculator.calculate_weights(matrix)
            calculated_indicator_weights.append(ind_weights.tolist())
            indicator_consistency_results.append((ind_ci, ind_cr))
        
        return {
            'dimension_weights': dim_weights.tolist(),
            'dimension_ci': dim_ci,
            'dimension_cr': dim_cr,
            'indicator_weights': calculated_indicator_weights,
            'indicator_consistency_results': indicator_consistency_results
        }

    def update_weights_by_calculation_result(self, calculation_result: Dict):
        """
        根据AHP计算结果更新权重
        calculation_result: calculate_ahp_weights方法返回的结果
        """
        self.dimension_weights = calculation_result['dimension_weights']
        self.indicator_weights = calculation_result['indicator_weights']

    def update_weights_from_db(self, dimension_weights: List[float], indicator_weights: List[List[float]]):
        """
        从数据库加载权重
        dimension_weights: 维度权重列表
        indicator_weights: 指标权重二维列表
        """
        # 验证维度权重数量
        if len(dimension_weights) != len(self.dimensions):
            raise ValueError(f"维度权重数量({len(dimension_weights)})必须等于维度数量({len(self.dimensions)})")
        
        # 验证指标权重数量
        if len(indicator_weights) != len(self.dimensions):
            raise ValueError(f"指标权重组数({len(indicator_weights)})必须等于维度数量({len(self.dimensions)})")
        
        for i, ind_weights in enumerate(indicator_weights):
            if len(ind_weights) != len(self.indicators[self.dimensions[i]]):
                raise ValueError(f"维度{self.dimensions[i]}的指标权重数量({len(ind_weights)})必须等于指标数量({len(self.indicators[self.dimensions[i]])})")
        
        self.dimension_weights = dimension_weights
        self.indicator_weights = indicator_weights

    def set_rating_mapping(self, mapping: Dict[str, Tuple[float, float]]):
        """
        设置评分评级映射
        mapping: 评级名称到(最低分, 最高分)的映射，如 {"优秀": (90, 100), "良好": (80, 90)}
        """
        self.rating_mapping = mapping

    def get_rating_by_score(self, score: float) -> str:
        """
        根据得分获取评级
        score: 得分
        """
        for rating, (min_score, max_score) in self.rating_mapping.items():
            if min_score <= score <= max_score:
                return rating
        return "未知评级"

    def calculate_total_score(self) -> float:
        """计算总分"""
        total = 0.0
        for i in range(len(self.dimensions)):
            total += self.calculate_dimension_score(i)
        
        return total
    
    def get_score_details(self) -> Dict:
        """获取详细的评分信息"""
        details = {
            "total_score": self.calculate_total_score(),
            "total_possible_score": self.total_score,
            "dimensions": []
        }
        
        for i, dim_name in enumerate(self.dimensions):
            dim_score = self.calculate_dimension_score(i)
            dim_weight = self.dimension_weights[i]
            
            indicators_detail = []
            for j in range(len(self.indicators[dim_name])):
                indicator_score = self.fuzzy_evaluator.evaluate_single_indicator(
                    self.scores[i][j],
                    self.indicator_weights[i][j]
                )
                # 指标得分在维度中的贡献
                indicator_contribution = indicator_score * self.total_score * dim_weight
                indicators_detail.append({
                    "indicator_id": f"{dim_name}-{self.indicators[dim_name][j]}",
                    "score": self.scores[i][j],
                    "membership": self.fuzzy_evaluator.membership_degrees[self.scores[i][j]],
                    "weight": self.indicator_weights[i][j],
                    "contribution": indicator_contribution
                })
            
            details["dimensions"].append({
                "dimension_name": dim_name,
                "weight": dim_weight,
                "score": dim_score,
                "indicators": indicators_detail
            })
        
        return details
    
    def add_dimension(self, dimension_name: str):
        """添加新维度"""
        if dimension_name in self.dimensions:
            raise ValueError(f"维度 '{dimension_name}' 已存在")
        
        self.dimensions.append(dimension_name)
        self.indicators[dimension_name] = [f"指标{j+1}" for j in range(5)]  # 默认添加5个指标
        self.dimension_weights.append(0.0)  # 临时权重，后续重新计算
        self.indicator_weights.append([0.2] * 5)  # 默认等权重分配
        self.scores.append([3] * 5)  # 默认评分为3
        
        # 重新标准化维度权重
        self._normalize_dimension_weights()
    
    def remove_dimension(self, dimension_name: str):
        """删除维度"""
        if dimension_name not in self.dimensions:
            raise ValueError(f"维度 '{dimension_name}' 不存在")
        
        if len(self.dimensions) <= 1:
            raise ValueError("至少需要保留一个维度")
        
        idx = self.dimensions.index(dimension_name)
        self.dimensions.pop(idx)
        self.indicators.pop(dimension_name)
        self.dimension_weights.pop(idx)
        self.indicator_weights.pop(idx)
        self.scores.pop(idx)
        
        # 重新标准化维度权重
        self._normalize_dimension_weights()
    
    def rename_dimension(self, old_name: str, new_name: str):
        """重命名维度"""
        if old_name not in self.dimensions:
            raise ValueError(f"维度 '{old_name}' 不存在")
        
        if new_name in self.dimensions:
            raise ValueError(f"维度 '{new_name}' 已存在")
        
        idx = self.dimensions.index(old_name)
        self.dimensions[idx] = new_name
        # 更新indicators字典
        self.indicators[new_name] = self.indicators.pop(old_name)
    
    def add_indicator(self, dimension_name: str, indicator_name: str):
        """为指定维度添加指标"""
        if dimension_name not in self.dimensions:
            raise ValueError(f"维度 '{dimension_name}' 不存在")
        
        if indicator_name in self.indicators[dimension_name]:
            raise ValueError(f"指标 '{indicator_name}' 在维度 '{dimension_name}' 中已存在")
        
        idx = self.dimensions.index(dimension_name)
        self.indicators[dimension_name].append(indicator_name)
        
        # 更新权重和评分
        self.indicator_weights[idx].append(0.0)  # 临时权重
        self.scores[idx].append(3)  # 默认评分为3
        
        # 重新标准化该维度的指标权重
        self._normalize_indicator_weights(idx)
    
    def remove_indicator(self, dimension_name: str, indicator_name: str):
        """删除指定维度下的指标"""
        if dimension_name not in self.dimensions:
            raise ValueError(f"维度 '{dimension_name}' 不存在")
        
        if indicator_name not in self.indicators[dimension_name]:
            raise ValueError(f"指标 '{indicator_name}' 在维度 '{dimension_name}' 中不存在")
        
        if len(self.indicators[dimension_name]) <= 1:
            raise ValueError(f"维度 '{dimension_name}' 至少需要保留一个指标")
        
        dim_idx = self.dimensions.index(dimension_name)
        ind_idx = self.indicators[dimension_name].index(indicator_name)
        
        self.indicators[dimension_name].pop(ind_idx)
        self.indicator_weights[dim_idx].pop(ind_idx)
        self.scores[dim_idx].pop(ind_idx)
        
        # 重新标准化该维度的指标权重
        self._normalize_indicator_weights(dim_idx)
    
    def rename_indicator(self, dimension_name: str, old_name: str, new_name: str):
        """重命名指定维度下的指标"""
        if dimension_name not in self.dimensions:
            raise ValueError(f"维度 '{dimension_name}' 不存在")
        
        if old_name not in self.indicators[dimension_name]:
            raise ValueError(f"指标 '{old_name}' 在维度 '{dimension_name}' 中不存在")
        
        if new_name in self.indicators[dimension_name]:
            raise ValueError(f"指标 '{new_name}' 在维度 '{dimension_name}' 中已存在")
        
        ind_idx = self.indicators[dimension_name].index(old_name)
        self.indicators[dimension_name][ind_idx] = new_name
    
    def _normalize_dimension_weights(self):
        """标准化维度权重，使总和为1"""
        total = sum(self.dimension_weights)
        if total > 0:
            self.dimension_weights = [w/total for w in self.dimension_weights]
    
    def _normalize_indicator_weights(self, dimension_idx: int):
        """标准化指定维度的指标权重，使总和为1"""
        total = sum(self.indicator_weights[dimension_idx])
        if total > 0:
            self.indicator_weights[dimension_idx] = [w/total for w in self.indicator_weights[dimension_idx]]
    
    def print_scorecard(self):
        """打印评分卡详情"""
        details = self.get_score_details()
        
        print(f"=== 评分卡结果 (总分: {details['total_score']:.2f}/{self.total_score}) ===")
        print()
        
        for dim in details["dimensions"]:
            print(f"【{dim['dimension_name']}】")
            print(f"  权重: {dim['weight']:.3f}, 得分: {dim['score']:.2f}")
            
            for indicator in dim["indicators"]:
                print(f"    {indicator['indicator_id']}: "
                      f"评分{indicator['score']} -> 隶属度{indicator['membership']:.1f}, "
                      f"权重{indicator['weight']:.3f}, 贡献{indicator['contribution']:.2f}")
            print()