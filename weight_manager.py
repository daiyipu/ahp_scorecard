import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional


class WeightManager:
    """
    权重管理器，用于存储和管理多套权重配置
    """
    
    def __init__(self, db_path: str = "weights.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建权重配置表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weight_configs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                dimension_weights TEXT NOT NULL,  -- JSON格式
                indicator_weights TEXT NOT NULL,  -- JSON格式
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_weight_config(self, name: str, description: str, 
                          dimension_weights: List[float], 
                          indicator_weights: List[List[float]]) -> int:
        """保存权重配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO weight_configs (name, description, dimension_weights, indicator_weights)
            VALUES (?, ?, ?, ?)
        ''', (
            name, 
            description, 
            json.dumps(dimension_weights), 
            json.dumps(indicator_weights)
        ))
        
        config_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return config_id
    
    def update_weight_config(self, config_id: int, name: str, description: str,
                           dimension_weights: List[float], 
                           indicator_weights: List[List[float]]) -> bool:
        """更新权重配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE weight_configs 
            SET name=?, description=?, dimension_weights=?, indicator_weights=?, updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        ''', (
            name, 
            description, 
            json.dumps(dimension_weights), 
            json.dumps(indicator_weights), 
            config_id
        ))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success
    
    def get_weight_config(self, config_id: int) -> Optional[Dict]:
        """获取权重配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, description, dimension_weights, indicator_weights, created_at, updated_at
            FROM weight_configs 
            WHERE id=?
        ''', (config_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'dimension_weights': json.loads(row[3]),
                'indicator_weights': json.loads(row[4]),
                'created_at': row[5],
                'updated_at': row[6]
            }
        return None
    
    def get_all_weight_configs(self) -> List[Dict]:
        """获取所有权重配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, description, dimension_weights, indicator_weights, created_at, updated_at
            FROM weight_configs
            ORDER BY updated_at DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        configs = []
        for row in rows:
            configs.append({
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'dimension_weights': json.loads(row[3]),
                'indicator_weights': json.loads(row[4]),
                'created_at': row[5],
                'updated_at': row[6]
            })
        
        return configs
    
    def delete_weight_config(self, config_id: int) -> bool:
        """删除权重配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM weight_configs WHERE id=?', (config_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success


# 示例使用
if __name__ == "__main__":
    wm = WeightManager()
    
    # 示例：保存一个权重配置
    dim_weights = [0.4, 0.3, 0.2, 0.05, 0.05]
    ind_weights = [
        [0.25, 0.25, 0.25, 0.25, 0.0],  # 第一个维度的指标权重
        [0.2, 0.2, 0.2, 0.2, 0.2],     # 第二个维度的指标权重
        [0.3, 0.3, 0.2, 0.1, 0.1],     # 第三个维度的指标权重
        [0.4, 0.3, 0.1, 0.1, 0.1],     # 第四个维度的指标权重
        [0.5, 0.2, 0.1, 0.1, 0.1]      # 第五个维度的指标权重
    ]
    
    config_id = wm.save_weight_config(
        name="默认权重配置",
        description="系统默认的权重配置",
        dimension_weights=dim_weights,
        indicator_weights=ind_weights
    )
    
    print(f"保存权重配置，ID: {config_id}")
    
    # 获取所有权重配置
    configs = wm.get_all_weight_configs()
    for config in configs:
        print(f"ID: {config['id']}, 名称: {config['name']}, 描述: {config['description']}")