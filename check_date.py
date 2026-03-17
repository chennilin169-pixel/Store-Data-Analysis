import pandas as pd
from pathlib import Path

# 定义数据路径
cleaned_dir = Path("data/cleaned")

# 读取所有清洗后的销售文件
files = [
    "cleaned_2022年年度大益茶庭全门店销售总结.xlsx",
    "cleaned_2023年年度大益茶庭全门店销售总结.xlsx",
    "cleaned_2024年年度大益茶庭全门店销售总结.xlsx",
    "cleaned_2025年年度大益茶庭全门店销售总结.xlsx",
    "cleaned_门店1-2月销售原始数据.xlsx"
]

all_data = []
for f in files:
    file_path = cleaned_dir / f
    if file_path.exists():
        try:
            df = pd.read_excel(file_path)
            print(f"读取 {f}: {len(df)} 行")
            all_data.append(df)
        except Exception as e:
            print(f"读取 {f} 失败: {e}")

combined = pd.concat(all_data, ignore_index=True)
print(f"\n合并后总行数: {len(combined)}")

# 检查日期格式
print("\n日期列示例:")
print(combined['日期'].head(20))

# 尝试解析日期
combined['日期_dt'] = pd.to_datetime(combined['日期'], errors='coerce')
print("\n解析后日期示例:")
print(combined['日期_dt'].head(20))
print("\n年份分布:")
print(combined['日期_dt'].dt.year.value_counts().sort_index())
