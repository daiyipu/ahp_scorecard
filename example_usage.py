import numpy as np
from scorecard import Scorecard
from ahp_weight_calculator import AHPWeightCalculator


def main():
    print("层次综合模糊法评分卡系统演示")
    print("=" * 50)
    
    # 创建评分卡实例（初始总分100分）
    scorecard = Scorecard(total_score=10.0)
    
    # 显示初始状态（等权重分配）
    print("1. 初始状态（等权重分配）:")
    scorecard.print_scorecard()
    
    # 使用AHP方法重新计算权重的示例
    print("\n2. 使用AHP方法设置维度和指标权重:")
    
    ahp_calculator = AHPWeightCalculator()
    
    # 定义维度间的比较矩阵（示例：维度1比维度2稍微重要，维度1比维度3明显重要等）
    # 这里使用一个示例矩阵，实际应用中需要根据专家判断填写
    dimension_comparisons = [
        [3, 5, 2, 4],  # 维度1 vs [维度2, 维度3, 维度4, 维度5]
        [5, 3, 6],     # 维度2 vs [维度3, 维度4, 维度5]
        [2, 2, 4],     # 维度3 vs [维度4, 维度5]
        [3, 5],        # 维度4 vs [维度5]
        []             # 维度5（最后一个维度）
    ]
    
    # 将比较值转换为判断矩阵
    dim_matrix = ahp_calculator.get_scaled_matrix(dimension_comparisons)
    
    # 为每个维度创建指标比较矩阵（这里用随机示例）
    indicator_matrices = []
    for i in range(5):
        # 每个维度下5个指标的比较（示例矩阵）
        ind_comp = [
            [3, 5, 2, 4],  # 指标1 vs [指标2, 指标3, 指标4, 指标5]
            [5, 3, 6, 2],  # 指标2 vs [指标3, 指标4, 指标5]
            [2, 2, 4, 3],  # 指标3 vs [指标4, 指标5]
            [3, 5, 2],     # 指标4 vs [指标5]
            []             # 指标5（最后一个指标）
        ]
        ind_matrix = ahp_calculator.get_scaled_matrix(ind_comp)
        indicator_matrices.append(ind_matrix)
    
    # 使用AHP计算权重
    scorecard.update_weights_by_ahp(dim_matrix, indicator_matrices)
    
    # 设置一些示例评分（每个维度下5个指标的评分）
    sample_scores = [
        [5, 4, 3, 4, 5],  # 维度1的评分
        [4, 3, 4, 5, 3],  # 维度2的评分
        [3, 5, 4, 3, 4],  # 维度3的评分
        [4, 4, 5, 3, 4],  # 维度4的评分
        [5, 3, 4, 4, 3]   # 维度5的评分
    ]
    
    scorecard.set_scores(sample_scores)
    
    print("\n使用AHP权重后的评分结果:")
    scorecard.print_scorecard()
    
    # 演示单独设置某个指标评分
    print("\n3. 修改维度1-指标1的评分从5到2:")
    scorecard.set_single_score(0, 0, 2)  # 维度0，指标0，评分2
    scorecard.print_scorecard()
    
    # 显示详细信息
    print("\n4. 详细评分信息:")
    details = scorecard.get_score_details()
    print(f"总得分: {details['total_score']:.2f}")
    print(f"满分: {details['total_possible_score']}")
    print(f"得分率: {details['total_score']/details['total_possible_score']*100:.2f}%")


if __name__ == "__main__":
    main()