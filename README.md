# 层次综合模糊法评分卡系统

基于层次分析法(AHP)和模糊综合评价的智能评分系统。

## 功能特性

- 📊 **层次分析法权重计算** - 通过两两比较矩阵确定权重
- 🔢 **模糊综合评价** - 基于隶属度的综合评价方法  
- 💾 **权重配置管理** - 多套权重配置的保存和加载
- 📈 **可视化分析** - 得分详情和图表展示
- ⚙️ **动态配置** - 支持维度和指标的动态增删改
- 🌐 **Web界面** - 基于Streamlit的友好交互界面

## 安装部署

### 环境要求
- Python 3.8+
- 依赖包见 requirements.txt

### 快速安装方式

#### 方式一：使用安装脚本（推荐）
**Windows系统：**
```bash
install.bat
```

**Linux/macOS系统：**
```bash
chmod +x install.sh
./install.sh
```

#### 方式二：手动安装
```bash
pip install -r requirements.txt
```

#### 方式三：作为Python包安装
```bash
pip install .
```

### 启动系统

**使用启动脚本（推荐）：**
```bash
python run_app.py
```

**直接启动：**
```bash
streamlit run streamlit_app.py
```

系统将在浏览器中打开 http://localhost:8501

## 系统架构

```
scorecard.py (核心评分卡)
├── ahp_weight_calculator.py (AHP权重计算)
├── fuzzy_evaluator.py (模糊评价)
└── weight_manager.py (权重管理)
```

## 使用说明

### 1. 评分录入
- 在各维度下为指标评分(1-5分)
- 评分对应隶属度：1分(60%)、2分(70%)、3分(80%)、4分(90%)、5分(100%)

### 2. 权重设置
- **等权重分配**：所有维度和指标权重相等
- **AHP权重**：通过两两比较矩阵计算科学权重
- **自定义权重**：手动调整各维度指标权重

### 3. 结果分析
- 查看总分和各维度得分
- 分析各指标贡献度
- 可视化得分对比图表

### 4. 配置管理
- 保存当前权重配置
- 加载历史权重配置
- 管理多套权重方案

## 技术特点

- **模块化设计**：各功能模块独立，便于维护扩展
- **算法完整**：包含AHP权重计算和模糊评价完整流程
- **数据持久化**：SQLite数据库存储权重配置
- **跨平台**：支持Windows、Linux、Mac系统
- **用户友好**：直观的Web界面和操作流程

## 文件说明

- `streamlit_app.py` - 主应用界面
- `scorecard.py` - 核心评分卡类
- `ahp_weight_calculator.py` - AHP权重计算器
- `fuzzy_evaluator.py` - 模糊评价器
- `weight_manager.py` - 权重管理器
- `requirements.txt` - Python依赖包
- `run_app.py` - 应用程序启动脚本
- `setup.py` - Python包安装配置
- `install.sh` - Linux/macOS安装脚本
- `install.bat` - Windows安装脚本

## 开发说明

### 运行示例代码
```bash
python example_usage.py
```

### 项目结构
```
ahp_scorecard/
├── 核心代码文件
├── 配置文件
├── 安装脚本
└── 文档文件
```

## 许可证

本项目采用MIT许可证。

## 技术支持

如有问题请提交Issue或联系开发团队。