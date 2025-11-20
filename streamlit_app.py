import streamlit as st
import numpy as np
from scorecard import Scorecard
from ahp_weight_calculator import AHPWeightCalculator
from weight_manager import WeightManager
import matplotlib.pyplot as plt
import matplotlib
from matplotlib import font_manager

# 设置matplotlib支持中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False  # 正常显示负号

def main():
    st.set_page_config(
        page_title="层次综合模糊法评分卡系统",
        page_icon="📊",
        layout="wide"
    )
    
    st.title("📊 层次综合模糊法评分卡系统")
    st.markdown("---")
    
    # 初始化权重管理器
    if 'weight_manager' not in st.session_state:
        st.session_state.weight_manager = WeightManager()
    
    # 初始化评分卡
    if 'scorecard' not in st.session_state:
        st.session_state.scorecard = Scorecard(total_score=100.0)
    
    scorecard = st.session_state.scorecard
    
    # 侧边栏配置
    st.sidebar.header("系统配置")
    total_score = st.sidebar.number_input("总分", value=100.0, min_value=1.0)
    
    if st.sidebar.button("重置评分卡"):
        st.session_state.scorecard = Scorecard(total_score=total_score)
        # 清除临时的AHP权重数据
        if 'ahp_temp_weights' in st.session_state:
            del st.session_state.ahp_temp_weights
        st.sidebar.success("评分卡已重置")
    
    # 主页面内容
    tab1, tab4, tab2, tab6,tab3,  tab5 = st.tabs(["📊 评分录入",  "📈 结果分析","⚖️ 权重设置", " 💾 权重管理", "📋 维度指标维护","ℹ️ 系统说明"])
     
    with tab1:
        st.header("评分录入")
        
        # 显示当前维度和指标
        dimensions = scorecard.dimensions
        
        # 创建评分输入表单
        scores = []
        cols = st.columns(len(dimensions))
        
        for dim_idx, dim_name in enumerate(dimensions):
            with cols[dim_idx]:
                st.subheader(dim_name)
                
                dim_scores = []
                for ind_idx in range(len(scorecard.indicators[dim_name])):
                    indicator_name = scorecard.indicators[dim_name][ind_idx]
                    current_score = scorecard.scores[dim_idx][ind_idx]
                    indicator_score = st.selectbox(
                        f"{indicator_name}",
                        options=[1, 2, 3, 4, 5],
                        index=current_score-1,
                        format_func=lambda x: f"评分{x} ({['最差(60%)', '较差(70%)', '中等(80%)', '较好(90%)', '最优(100%)'][x-1]})",
                        key=f"dim_{dim_idx}_ind_{ind_idx}"
                    )
                    dim_scores.append(indicator_score)
                
                scores.append(dim_scores)
        
        # 更新评分
        if st.button("更新评分"):
            scorecard.set_scores(scores)
            st.success("评分已更新")
    
    with tab2:
        st.header("权重设置")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("维度权重设置")
            # 添加权重配置选择
            weight_manager = st.session_state.weight_manager
            all_configs = weight_manager.get_all_weight_configs()
            
            if all_configs:
                # 构建选项列表，将当前权重选项放在前面
                options_list = ["📊 当前权重"]
                options_dict = {"📊 当前权重": None}
                for config in all_configs:
                    config_key = f"💾 {config['name']}"
                    options_list.append(config_key)
                    options_dict[config_key] = config['id']
                
                col_select, col_apply = st.columns([3, 1])  # 创建两列，选择框占3份，应用按钮占1份
                with col_select:
                    selected_config_name = st.selectbox("选择权重配置", options=options_list, key="select_weight_config")
                
                if selected_config_name and selected_config_name != "📊 当前权重":
                    selected_config_id = options_dict[selected_config_name]
                    selected_config = st.session_state.weight_manager.get_weight_config(selected_config_id)
                    if selected_config:
                        st.write(f"**配置描述:** {selected_config['description']}")
                        st.write(f"**更新时间:** {selected_config['updated_at']}")
                        
                        with col_apply:
                            if st.button("应用此权重配置", key="apply_saved_config"):
                                try:
                                    scorecard.update_weights_from_db(
                                        selected_config['dimension_weights'],
                                        selected_config['indicator_weights']
                                    )
                                    # 确保更新被保存到session_state
                                    st.session_state.scorecard = scorecard
                                    # 清除临时的AHP权重数据
                                    if 'ahp_temp_weights' in st.session_state:
                                        del st.session_state.ahp_temp_weights
                                    st.success("权重配置已应用")
                                    st.experimental_rerun()
                                except Exception as e:
                                    st.error(f"应用权重配置失败: {str(e)}")
            
            # 显示当前维度权重，并提示是否有临时AHP权重
            if 'ahp_temp_weights' in st.session_state:
                st.info("💡 检测到AHP计算结果，点击下方按钮可保存或应用")
                st.markdown("**AHP计算的维度权重:**")
                for i, (dim_name, weight) in enumerate(zip(scorecard.dimensions, st.session_state.ahp_temp_weights['dimension_weights'])):
                    st.write(f"{dim_name}: {weight:.3f}")
                
                st.markdown("**原始维度权重:**")
                for i, (dim_name, weight) in enumerate(zip(scorecard.dimensions, scorecard.dimension_weights)):
                    st.write(f"{dim_name}: {weight:.3f}")
            else:
                st.markdown("当前维度权重:")
                for i, (dim_name, weight) in enumerate(zip(scorecard.dimensions, scorecard.dimension_weights)):
                    st.write(f"{dim_name}: {weight:.3f}")
            
            # 使用缓存存储AHP比较矩阵数据
            if 'ahp_dimension_matrix' not in st.session_state:
                st.session_state.ahp_dimension_matrix = np.eye(len(scorecard.dimensions))
            
            if 'ahp_indicator_matrices' not in st.session_state:
                st.session_state.ahp_indicator_matrices = [
                    np.eye(len(scorecard.indicators[dim_name]))
                    for dim_name in scorecard.dimensions
                ]
            
            # 重新组织AHP设置部分的布局，使用左右两列
            ahp_expander = st.expander("AHP权重设置")
            with ahp_expander:
                ahp_col1, ahp_col2 = st.columns(2)
                
                with ahp_col1:
                    # 维度两两比较
                    with st.container():
                        st.subheader("维度两两比较矩阵")
                        
                        n_dims = len(scorecard.dimensions)
                        comparison_data = {}
                        
                        # 为每一对维度创建比较输入
                        comparison_options = {
                            1/9: "极端不重要", 1/8: "很不重要", 1/7: "相当不重要", 1/6: "明显不重要",
                            1/5: "明显重要", 1/4: "相当重要", 1/3: "重要", 1/2: "稍微重要",
                            1: "同等重要", 2: "稍微重要", 3: "重要", 4: "相当重要",
                            5: "明显重要", 6: "明显不重要", 7: "相当不重要", 8: "很不重要", 9: "极端重要"
                        }
                        
                        for i in range(n_dims):
                            for j in range(i+1, n_dims):
                                dim1, dim2 = scorecard.dimensions[i], scorecard.dimensions[j]
                                comparison_data[(i, j)] = st.selectbox(
                                    f"{dim1} vs {dim2}",
                                    options=list(comparison_options.keys()),
                                    format_func=lambda x: comparison_options[x],
                                    index=8,  # 1对应索引8
                                    key=f"dim_comp_{i}_{j}"
                                )
                        
                        # 创建维度判断矩阵
                        dim_matrix = np.eye(n_dims)
                        for i in range(n_dims):
                            for j in range(i+1, n_dims):
                                value = comparison_data[(i, j)]
                                dim_matrix[i][j] = value
                                dim_matrix[j][i] = 1 / value
                        
                        # 为每个维度创建指标比较矩阵的输入界面
                        indicator_matrices = []
                        for dim_idx, dim_name in enumerate(scorecard.dimensions):
                            with st.container():
                                st.subheader(f"维度: {dim_name} - 指标两两比较")
                                n_inds = len(scorecard.indicators[dim_name])
                                ind_comparison_data = {}
                                
                                for i in range(n_inds):
                                    for j in range(i+1, n_inds):
                                        ind1, ind2 = scorecard.indicators[dim_name][i], scorecard.indicators[dim_name][j]
                                        ind_comparison_data[(i, j)] = st.selectbox(
                                            f"{ind1} vs {ind2}",
                                            options=list(comparison_options.keys()),
                                            format_func=lambda x: comparison_options[x],
                                            index=8,  # 1对应索引8
                                            key=f"ind_comp_{dim_idx}_{i}_{j}"
                                        )
                                
                                # 创建指标判断矩阵
                                ind_matrix = np.eye(n_inds)
                                for i in range(n_inds):
                                    for j in range(i+1, n_inds):
                                        value = ind_comparison_data[(i, j)]
                                        ind_matrix[i][j] = value
                                        ind_matrix[j][i] = 1 / value
                                
                                indicator_matrices.append(ind_matrix)
                        
                        # 计算AHP权重但不立即应用
                        if st.button("计算AHP权重"):
                            try:
                                ahp_result = scorecard.calculate_ahp_weights(dim_matrix, indicator_matrices)
                                
                                # 检查一致性
                                consistency_ok = True
                                consistency_messages = []
                                
                                if ahp_result['dimension_cr'] > 0.1:
                                    consistency_ok = False
                                    consistency_messages.append(f"维度比较矩阵一致性比率CR={ahp_result['dimension_cr']:.3f} > 0.1，建议重新调整比较值")
                                
                                for i, (ind_ci, ind_cr) in enumerate(ahp_result['indicator_consistency_results']):
                                    if ind_cr > 0.1:
                                        consistency_ok = False
                                        consistency_messages.append(f"维度 '{scorecard.dimensions[i]}' 的指标比较矩阵一致性比率CR={ind_cr:.3f} > 0.1，建议重新调整比较值")
                                
                                if not consistency_ok:
                                    st.warning("一致性检验未通过，请参考以下建议重新设置：")
                                    for msg in consistency_messages:
                                        st.write(f"- {msg}")
                                else:
                                    st.success("一致性检验通过！")
                                    # 将计算结果存储到session state中，等待用户确认
                                    st.session_state.pending_ahp_result = ahp_result
                                    st.session_state.show_apply_button = True
                                    
                                    # 显示计算结果
                                    st.subheader("计算结果预览")
                                    st.write("**维度权重:**")
                                    for dim_name, weight in zip(scorecard.dimensions, ahp_result['dimension_weights']):
                                        st.write(f"- {dim_name}: {weight:.3f}")
                                    
                                    st.write("**维度一致性检验:**")
                                    st.write(f"- CI: {ahp_result['dimension_ci']:.3f}")
                                    st.write(f"- CR: {ahp_result['dimension_cr']:.3f}")
                                    
                                    # 临时更新权重以供预览（但不永久更改）
                                    st.session_state.ahp_temp_weights = {
                                        'dimension_weights': ahp_result['dimension_weights'],
                                        'indicator_weights': ahp_result['indicator_weights']
                                    }
                                    
                                    # 显示计算出的权重
                                    st.subheader("AHP计算结果")
                                    st.markdown("**维度权重:**")
                                    for dim_name, weight in zip(scorecard.dimensions, ahp_result['dimension_weights']):
                                        st.write(f"- {dim_name}: {weight:.3f}")
                                    
                                    # AHP权重应用按钮已移除，统一在权重配置选择下拉菜单中提供应用功能
                                    # 提示用户可以在左侧的权重配置选择下拉菜单中应用当前计算的AHP权重
                                    st.info("💡 AHP权重计算完成，您可以在左侧的权重配置选择下拉菜单中选择并应用此权重配置")
                            
                            except Exception as e:
                                st.error(f"AHP权重计算失败: {str(e)}")
                
                with ahp_col2:
                    st.subheader("AHP标度说明")
                    st.markdown("""
                    **1 - 同等重要**
                    
                    **2 - 稍微重要**
                    
                    **3 - 重要**
                    
                    **4 - 相当重要**
                    
                    **5 - 明显重要**
                    
                    **6 - 明显不重要**
                    
                    **7 - 相当不重要**
                    
                    **8 - 很不重要**
                    
                    **9 - 极端重要/不重要**
                    
                    **2,4,6,8 - 两个相邻判断的中间值**
                    """)
                    
                    # 将AHP配置名称和描述输入框及保存按钮移到右边，与AHP标度说明同列
                    with st.container():
                        st.subheader("保存当前AHP结果")
                        ahp_config_name = st.text_input("AHP权重配置名称", key="ahp_config_name", value="AHP计算结果")
                        ahp_config_description = st.text_input("AHP权重配置描述", key="ahp_config_description", value="通过AHP方法计算的权重")
                        
                        if st.button("💾 保存当前AHP结果", key="save_ahp_result"):
                            try:
                                weight_manager = st.session_state.weight_manager
                                ahp_result = st.session_state.get('pending_ahp_result')
                                if ahp_result:
                                    config_id = weight_manager.save_weight_config(
                                        name=ahp_config_name,
                                        description=ahp_config_description,
                                        dimension_weights=ahp_result['dimension_weights'],
                                        indicator_weights=ahp_result['indicator_weights']
                                    )
                                    st.success(f"AHP权重配置已保存，ID: {config_id}")
                                else:
                                    st.error("请先计算AHP权重")
                            except Exception as e:
                                st.error(f"保存AHP权重配置失败: {str(e)}")
        
        with col2:
            st.subheader("等权重设置")
            if st.button("恢复等权重分配"):
                # 重置为等权重
                equal_dim_weights = [1.0/len(scorecard.dimensions)] * len(scorecard.dimensions)
                scorecard.set_dimension_weights(equal_dim_weights)
                
                for i in range(len(scorecard.dimensions)):
                    equal_ind_weights = [1.0/len(scorecard.indicators[scorecard.dimensions[i]])] * len(scorecard.indicators[scorecard.dimensions[i]])
                    scorecard.set_indicator_weights(i, equal_ind_weights)
                
                st.success("已恢复等权重分配")
    
    with tab3:
        st.header("维度和指标维护")
        
        # 维度管理
        st.subheader("维度管理")
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**当前维度列表:**")
            for i, dim_name in enumerate(scorecard.dimensions):
                col_a, col_b, col_c = st.columns([3, 1, 1])
                with col_a:
                    new_name = st.text_input(f"维度{i+1}", value=dim_name, key=f"dim_name_{i}")
                with col_b:
                    if st.button(f"重命名", key=f"rename_dim_{i}"):
                        if new_name != dim_name and new_name not in scorecard.dimensions:
                            scorecard.rename_dimension(dim_name, new_name)
                            st.success(f"维度 '{dim_name}' 已重命名为 '{new_name}'")
                        elif new_name in scorecard.dimensions and new_name != dim_name:
                            st.error(f"维度名称 '{new_name}' 已存在")
                        else:
                            st.info("未做更改")
                with col_c:
                    delete_button = st.button(f"删除", key=f"del_dim_{i}")
                    if delete_button:
                        if len(scorecard.dimensions) > 1:
                            # 创建确认对话框
                            with st.container():
                                st.warning(f"确定要删除维度 '{dim_name}' 吗？此操作不可撤销。")
                                col_confirm1, col_confirm2 = st.columns(2)
                                with col_confirm1:
                                    if st.button("确认删除", key=f"confirm_del_dim_{i}"):
                                        scorecard.remove_dimension(dim_name)
                                        st.success(f"维度 '{dim_name}' 已删除")
                                        st.experimental_rerun()
                                with col_confirm2:
                                    if st.button("取消", key=f"cancel_del_dim_{i}"):
                                        st.experimental_rerun()
                        else:
                            st.error("至少需要保留一个维度")
        
        with col2:
            st.write("**添加新维度:**")
            new_dimension_name = st.text_input("新维度名称", key="new_dim_name")
            if st.button("添加维度", key="add_dimension"):
                if new_dimension_name and new_dimension_name not in scorecard.dimensions:
                    scorecard.add_dimension(new_dimension_name)
                    st.success(f"维度 '{new_dimension_name}' 已添加")
                    st.experimental_rerun()
                elif new_dimension_name in scorecard.dimensions:
                    st.error(f"维度 '{new_dimension_name}' 已存在")
        
        # 指标管理
        st.subheader("指标管理")
        selected_dimension = st.selectbox("选择维度", options=scorecard.dimensions)
        
        if selected_dimension:
            st.write(f"**维度 '{selected_dimension}' 的指标列表:**")
            dimension_idx = scorecard.dimensions.index(selected_dimension)
            indicators = scorecard.indicators[selected_dimension]
            
            for i, ind_name in enumerate(indicators):
                col_a, col_b, col_c = st.columns([3, 1, 1])
                with col_a:
                    new_ind_name = st.text_input(f"指标{i+1}", value=ind_name, key=f"ind_name_{dimension_idx}_{i}")
                with col_b:
                    if st.button(f"重命名", key=f"rename_ind_{dimension_idx}_{i}"):
                        if new_ind_name != ind_name and new_ind_name not in scorecard.indicators[selected_dimension]:
                            scorecard.rename_indicator(selected_dimension, ind_name, new_ind_name)
                            st.success(f"指标 '{ind_name}' 已重命名为 '{new_ind_name}'")
                        elif new_ind_name in scorecard.indicators[selected_dimension] and new_ind_name != ind_name:
                            st.error(f"指标名称 '{new_ind_name}' 已存在")
                        else:
                            st.info("未做更改")
                with col_c:
                    delete_button = st.button(f"删除", key=f"del_ind_{dimension_idx}_{i}")
                    if delete_button:
                        if len(scorecard.indicators[selected_dimension]) > 1:
                            # 创建确认对话框
                            with st.container():
                                st.warning(f"确定要删除指标 '{ind_name}' 吗？此操作不可撤销。")
                                col_confirm1, col_confirm2 = st.columns(2)
                                with col_confirm1:
                                    if st.button("确认删除", key=f"confirm_del_ind_{dimension_idx}_{i}"):
                                        scorecard.remove_indicator(selected_dimension, ind_name)
                                        st.success(f"指标 '{ind_name}' 已删除")
                                        st.experimental_rerun()
                                with col_confirm2:
                                    if st.button("取消", key=f"cancel_del_ind_{dimension_idx}_{i}"):
                                        st.experimental_rerun()
                        else:
                            st.error("至少需要保留一个指标")
            
            st.write(f"**为维度 '{selected_dimension}' 添加新指标:**")
            new_indicator_name = st.text_input("新指标名称", key=f"new_ind_{dimension_idx}")
            if st.button("添加指标", key=f"add_ind_{dimension_idx}"):
                if new_indicator_name and new_indicator_name not in scorecard.indicators[selected_dimension]:
                    scorecard.add_indicator(selected_dimension, new_indicator_name)
                    st.success(f"指标 '{new_indicator_name}' 已添加到维度 '{selected_dimension}'")
                    st.experimental_rerun()
                elif new_indicator_name in scorecard.indicators[selected_dimension]:
                    st.error(f"指标 '{new_indicator_name}' 已存在")
    
    with tab4:
        st.header("结果分析")
        
        # 评分评级映射维护
        with st.expander("评分评级映射设置"):
            st.subheader("评分评级映射设置")
            
            # 显示当前评级映射
            current_mapping = scorecard.rating_mapping
            st.write("**当前评分评级映射:**")
            for rating, (min_score, max_score) in current_mapping.items():
                st.write(f"- {rating}: {min_score} - {max_score}分")
            
            # 编辑评级映射
            st.write("**编辑评分评级映射:**")
            new_mapping = {}
            
            # 获取当前评级及其范围
            for rating, (min_score, max_score) in current_mapping.items():
                cols = st.columns(3)
                with cols[0]:
                    new_rating = st.text_input(f"评级名称", value=rating, key=f"rating_name_{rating}")
                with cols[1]:
                    new_min = st.number_input(f"最低分", value=float(min_score), key=f"min_{rating}")
                with cols[2]:
                    new_max = st.number_input(f"最高分", value=float(max_score), key=f"max_{rating}")
                
                new_mapping[new_rating] = (new_min, new_max)
            
            if st.button("更新评级映射"):
                scorecard.set_rating_mapping(new_mapping)
                st.success("评级映射已更新")
        
        # 显示当前使用的权重
        st.markdown("**当前维度权重:**")
        weight_info = " | ".join([f"{dim}: {weight:.3f}" for dim, weight in zip(scorecard.dimensions, scorecard.dimension_weights)])
        st.markdown(f"`{weight_info}`")
        
        # 计算总分
        total_score_result = scorecard.calculate_total_score()
        max_score = scorecard.total_score
        percentage = (total_score_result / max_score) * 100
        
        # 根据评分获取评级
        grade = scorecard.get_rating_by_score(percentage)
        
        # 显示总分
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("总得分", f"{total_score_result:.2f}", f"/ {max_score}")
        with col2:
            st.metric("得分率", f"{percentage:.2f}%")
        with col3:
            # 根据得分率确定颜色
            color = "green" if percentage >= 80 else "blue" if percentage >= 70 else "orange" if percentage >= 60 else "red"
            st.markdown(f"<h3 style='color:{color};'>{grade}</h3>", unsafe_allow_html=True)
        
        # 显示各维度得分
        st.subheader("各维度得分详情")
        details = scorecard.get_score_details()
        
        for dim in details["dimensions"]:
            exp = st.expander(f"{dim['dimension_name']} (权重: {dim['weight']:.3f}, 得分: {dim['score']:.2f})")
            with exp:
                # 显示该维度下各指标详情
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**指标详情:**")
                    for indicator in dim["indicators"]:
                        st.write(f"- {indicator['indicator_id']}: 评分{indicator['score']} (隶属度{indicator['membership']:.1f})")
                
                with col2:
                    st.write("**权重与贡献:**")
                    for indicator in dim["indicators"]:
                        st.write(f"- 权重: {indicator['weight']:.3f}, 贡献: {indicator['contribution']:.2f}")
        
        # 可视化
        import matplotlib.pyplot as plt
        
        # 维度得分柱状图
        dim_names = [dim['dimension_name'] for dim in details["dimensions"]]
        dim_scores = [dim['score'] for dim in details["dimensions"]]
        
        fig, ax = plt.subplots(figsize=(10, 4))
        bars = ax.bar(dim_names, dim_scores)
        ax.set_title("各维度得分对比")
        ax.set_ylabel("得分")
        ax.tick_params(axis='x', rotation=45)
        
        # 在柱子上显示数值
        for bar, score in zip(bars, dim_scores):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{score:.2f}',
                    ha='center', va='bottom')
        
        st.pyplot(fig)
    with tab5:
        st.header("系统说明")
        st.markdown("""
        ### 系统功能
        - **层次分析法(AHP)**: 用于确定各维度和指标的权重
        - **模糊综合评价**: 基于隶属度进行综合评价
        - **评分卡系统**: 集成AHP和模糊评价，提供综合评分
        
        ### 评分标准
        - 评分1: 最差 (隶属度 60%)
        - 评分2: 较差 (隶属度 70%)
        - 评分3: 中等 (隶属度 80%)
        - 评分4: 较好 (隶属度 90%)
        - 评分5: 最优 (隶属度 100%)
        
        ### 权重设置
        - 等权重: 所有维度和指标权重相等
        - AHP权重: 通过两两比较矩阵计算权重
        
        ### 计算公式
        总得分 = Σ(维度权重 × Σ(指标权重 × 指标隶属度))
        """)

    with tab6:
        st.header("权重管理")
        
        # 显示当前权重
        st.subheader("当前权重配置")
        
        # 显示将要保存的权重 - 优先显示临时的AHP权重
        if 'ahp_temp_weights' in st.session_state:
            st.info("💡 检测到AHP计算结果，将保存以下权重配置：")
            display_dim_weights = st.session_state.ahp_temp_weights['dimension_weights']
            display_ind_weights = st.session_state.ahp_temp_weights['indicator_weights']
        else:
            st.info("ℹ️ 将保存当前评分卡中的权重配置：")
            display_dim_weights = scorecard.dimension_weights
            display_ind_weights = scorecard.indicator_weights
        
        st.markdown("**维度权重:**")
        for i, (dim_name, weight) in enumerate(zip(scorecard.dimensions, display_dim_weights)):
            st.write(f"- {dim_name}: {weight:.3f}")
        
        with st.expander("查看指标权重详情"):
            for i, (dim_name, ind_weights) in enumerate(zip(scorecard.dimensions, display_ind_weights)):
                st.write(f"**{dim_name} 指标权重:**")
                for j, ind_weight in enumerate(ind_weights):
                    st.write(f"  - {scorecard.indicators[dim_name][j]}: {ind_weight:.3f}")
        
        # 保存当前权重到数据库
        st.subheader("保存当前权重")
        col1, col2 = st.columns(2)
        with col1:
            config_name = st.text_input("配置名称", key="config_name")
        with col2:
            config_description = st.text_input("配置描述", key="config_description", value="用户自定义权重配置")
        
        if st.button("保存当前权重到数据库"):
            if config_name:
                try:
                    weight_manager = st.session_state.weight_manager
                    # 检查是否存在临时的AHP权重结果
                    if 'ahp_temp_weights' in st.session_state:
                        # 使用临时的AHP权重
                        dimension_weights = st.session_state.ahp_temp_weights['dimension_weights']
                        indicator_weights = st.session_state.ahp_temp_weights['indicator_weights']
                    else:
                        # 使用当前scorecard的权重
                        dimension_weights = scorecard.dimension_weights
                        indicator_weights = scorecard.indicator_weights
                    
                    config_id = weight_manager.save_weight_config(
                        name=config_name,
                        description=config_description,
                        dimension_weights=dimension_weights,
                        indicator_weights=indicator_weights
                    )
                    st.success(f"权重配置已保存，ID: {config_id}")
                except Exception as e:
                    st.error(f"保存权重配置失败: {str(e)}")
            else:
                st.error("请输入配置名称")
        
        # 加载权重配置
        st.subheader("加载权重配置")
        all_configs = st.session_state.weight_manager.get_all_weight_configs()
        
        if all_configs:
            config_options = {f"{config['name']} (ID: {config['id']})": config['id'] for config in all_configs}
            selected_config_name = st.selectbox("选择权重配置", options=list(config_options.keys()))
            
            if selected_config_name:
                selected_config_id = config_options[selected_config_name]
                selected_config = st.session_state.weight_manager.get_weight_config(selected_config_id)
                
                if selected_config:
                    st.write(f"**配置名称:** {selected_config['name']}")
                    st.write(f"**配置描述:** {selected_config['description']}")
                    st.write(f"**创建时间:** {selected_config['created_at']}")
                    st.write(f"**更新时间:** {selected_config['updated_at']}")
                    
                    # 显示将要加载的权重详情
                    with st.expander("查看权重详情"):
                        st.markdown("**维度权重:**")
                        for i, (dim_name, weight) in enumerate(zip(scorecard.dimensions, selected_config['dimension_weights'])):
                            st.write(f"- {dim_name}: {weight:.3f}")
                        
                        st.markdown("**指标权重详情:**")
                        for i, (dim_name, ind_weights) in enumerate(zip(scorecard.dimensions, selected_config['indicator_weights'])):
                            st.write(f"**{dim_name} 指标权重:**")
                            for j, ind_weight in enumerate(ind_weights):
                                st.write(f"  - {scorecard.indicators[dim_name][j]}: {ind_weight:.3f}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("加载此权重配置", key="load_config"):
                            try:
                                scorecard.update_weights_from_db(
                                    selected_config['dimension_weights'],
                                    selected_config['indicator_weights']
                                )
                                # 确保更新被保存到session_state
                                st.session_state.scorecard = scorecard
                                # 清除临时的AHP权重数据
                                if 'ahp_temp_weights' in st.session_state:
                                    del st.session_state.ahp_temp_weights
                                st.success("权重配置已加载")
                                st.experimental_rerun()
                            except Exception as e:
                                st.error(f"加载权重配置失败: {str(e)}")
                    with col2:
                        if st.button("删除此权重配置", key="delete_config"):
                            try:
                                if st.session_state.weight_manager.delete_weight_config(selected_config_id):
                                    st.success("权重配置已删除")
                                    st.experimental_rerun()
                                else:
                                    st.error("删除权重配置失败")
                            except Exception as e:
                                st.error(f"删除权重配置失败: {str(e)}")
        
        else:
            st.info("暂无保存的权重配置")

if __name__ == "__main__":
    main()