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
        df = pd.read_excel(file_path)
        all_data.append(df)

combined = pd.concat(all_data, ignore_index=True)

# 解析日期
combined['日期_dt'] = pd.to_datetime(combined['日期'], errors='coerce')
combined['年份'] = combined['日期_dt'].dt.year
combined['月份'] = combined['日期_dt'].dt.month

# 检查2026年的数据范围
print("2026年数据月份分布:")
print(combined[combined['年份'] == 2026]['月份'].value_counts().sort_index())

# 筛选凤梨酥产品
pineapple_df = combined[combined['产品'].str.contains('凤梨酥', na=False)].copy()
print(f"\n凤梨酥相关产品行数: {len(pineapple_df)}")

# 筛选2022-2026年2月的数据
pineapple_df = pineapple_df[(pineapple_df['年份'] >= 2022) & (pineapple_df['年份'] <= 2026)]
# 对于2026年，只保留1-2月
pineapple_df = pineapple_df[~((pineapple_df['年份'] == 2026) & (pineapple_df['月份'] > 2))]

print(f"2022-2026年2月凤梨酥数据行数: {len(pineapple_df)}")

# 根据 SKILL.md 中的凤梨酥产品名称统一规则进行处理
def normalize_pineapple_product(name):
    if pd.isna(name):
        return name
    
    if '买三赠一' in name and '玫瑰' not in name:
        return '普洱凤梨酥（新款盒装）'
    elif '买四赠二' in name and '玫瑰' not in name:
        return '普洱凤梨酥（新款盒装）'
    elif name == '普洱凤梨酥（新款单粒装）':
        return '普洱凤梨酥（新款盒装）'
    elif name == '普洱凤梨酥':
        return '普洱凤梨酥（新款盒装）'
    elif name == '普洱凤梨酥（盒装）':
        return '普洱凤梨酥（新款盒装）'
    elif '买三赠一' in name and '玫瑰' in name:
        return '普洱玫瑰凤梨酥（盒装）'
    elif name == '普洱玫瑰凤梨酥(盒装)' or name == '普洱玫瑰凤梨酥(盒装)（半角括号）':
        return '普洱玫瑰凤梨酥（盒装）'
    elif name == '普洱玫瑰凤梨酥':
        return '普洱玫瑰凤梨酥（盒装）'
    elif name == '普洱玫瑰凤梨酥（盒装）':
        return '普洱玫瑰凤梨酥（盒装）'
    elif name == '茶点（凤梨酥）' or name == '茶点（凤梨酥一个口味一枚）':
        return '普洱凤梨酥（新款盒装）'
    elif '新款单粒装' in name:
        return '普洱凤梨酥（新款盒装）'
    elif '套装' in name or '组合' in name:
        return '普洱凤梨酥套装/组合'
    else:
        return name

# 应用产品名称统一规则
pineapple_df['统一产品名'] = pineapple_df['产品'].apply(normalize_pineapple_product)

# 处理买三赠一和买四赠二的数量乘数
def adjust_quantity(row):
    if '买三赠一' in row['产品'] and '玫瑰' not in row['产品']:
        return row['销量'] * 4
    elif '买四赠二' in row['产品'] and '玫瑰' not in row['产品']:
        return row['销量'] * 6
    elif '买三赠一' in row['产品'] and '玫瑰' in row['产品']:
        return row['销量'] * 4
    else:
        return row['销量']

pineapple_df['调整后销量'] = pineapple_df.apply(adjust_quantity, axis=1)

# 按年份和产品汇总
yearly_summary = pineapple_df.groupby(['年份', '统一产品名']).agg({
    '调整后销量': 'sum',
    '销售额': 'sum'
}).reset_index()

yearly_summary.columns = ['年份', '产品', '总销量', '总销售额']

print("\n" + "="*80)
print("【凤梨酥销售汇总（2022-2026年2月）】")
print("="*80)

# 按年份汇总
yearly_total = pineapple_df.groupby('年份').agg({
    '调整后销量': 'sum',
    '销售额': 'sum'
}).reset_index()

print("\n按年份汇总:")
print("-"*50)
print(f"{'年份':<10} {'总销量':>15} {'总销售额':>18}")
print("-"*50)
for _, row in yearly_total.iterrows():
    print(f"{int(row['年份']):<10} {int(row['调整后销量']):>15,} {row['销售额']:>18,.2f}")
print("-"*50)
total_sales = yearly_total['销售额'].sum()
print(f"{'合计':<10} {int(yearly_total['调整后销量'].sum()):>15,} {total_sales:>18,.2f}")

# 按产品汇总
print("\n" + "="*80)
print("【按产品名称汇总】")
print("="*80)
product_summary = pineapple_df.groupby('统一产品名').agg({
    '调整后销量': 'sum',
    '销售额': 'sum'
}).reset_index().sort_values('销售额', ascending=False)

print(f"\n{'产品名称':<35} {'总销量':>12} {'总销售额':>15}")
print("-"*65)
for _, row in product_summary.iterrows():
    print(f"{row['统一产品名']:<35} {int(row['调整后销量']):>12,} {row['销售额']:>15,.2f}")

# 详细年度产品表
print("\n" + "="*80)
print("【各年度凤梨酥产品销售明细】")
print("="*80)
for year in sorted(pineapple_df['年份'].dropna().unique()):
    year_data = yearly_summary[yearly_summary['年份'] == year].sort_values('总销售额', ascending=False)
    print(f"\n{int(year)}年:")
    print("-"*60)
    print(f"{'产品':<30} {'销量':>10} {'销售额':>15}")
    print("-"*60)
    for _, row in year_data.iterrows():
        print(f"{row['产品']:<30} {int(row['总销量']):>10,} {row['总销售额']:>15,.2f}")
    year_total_qty = year_data['总销量'].sum()
    year_sales = year_data['总销售额'].sum()
    print("-"*60)
    print(f"{'小计':<30} {int(year_total_qty):>10,} {year_sales:>15,.2f}")

# 总体统计
print("\n" + "="*80)
print("【总体统计】")
print("="*80)
print(f"总销量: {int(pineapple_df['调整后销量'].sum()):,} 件")
print(f"总销售额: {pineapple_df['销售额'].sum():,.2f} 元")
if pineapple_df['调整后销量'].sum() > 0:
    print(f"平均单价: {pineapple_df['销售额'].sum() / pineapple_df['调整后销量'].sum():.2f} 元/件")

# 保存详细数据到Excel
output_file = "data/reports/凤梨酥销售汇总2022-2026年2月.xlsx"
with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    pineapple_df.to_excel(writer, sheet_name='原始数据', index=False)
    yearly_total.to_excel(writer, sheet_name='年度汇总', index=False)
    product_summary.to_excel(writer, sheet_name='产品汇总', index=False)
    yearly_summary.to_excel(writer, sheet_name='年度产品明细', index=False)

print(f"\n详细数据已保存到: {output_file}")
