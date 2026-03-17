import pandas as pd
import os
import glob
from collections import Counter

# 配置
RAW_DIR = 'data/raw'
REPORT_FILE = 'data/reports/profile_report1观察.md'

# 关键词映射 (Keyword Mapping)
KEYWORDS = {
    '日期': ['日期', 'date', '时间', 'time', 'day'],
    '门店': ['门店', 'store', '店铺', 'shop', '分店'],
    '产品': ['产品', 'product', '商品', 'item', 'SKU'],
    '曝光量': ['曝光', 'exposure', '展现', 'impression', '展示'],
    '销量': ['销量', 'sales', '数量', 'quantity', 'sold', '件数'],
    '销售额': ['销售额', 'gmv', 'amount', 'revenue', '金额', 'total']
}

def analyze_sheet(file_path, sheet_name, df_preview):
    """
    分析 Sheet 的表头位置和关键列
    """
    best_header_row = 0
    max_score = -1
    
    # 扫描前 20 行寻找表头
    # 策略：包含最多关键词的行 > 非空值最多的行
    for i, row in df_preview.head(20).iterrows():
        row_values = [str(v).lower() for v in row.dropna().values]
        score = 0
        
        # 计算关键词命中数
        for category, keywords in KEYWORDS.items():
            for kw in keywords:
                if any(kw in val for val in row_values):
                    score += 1
                    break # 该类别匹配到一个即可，避免重复计数
        
        # 优先匹配关键词数量
        if score > max_score:
            max_score = score
            best_header_row = i
        elif score == max_score and score > 0:
            # 如果关键词数量相同，选择非空列更多的行
            current_non_null = len(row.dropna())
            best_non_null = len(df_preview.iloc[best_header_row].dropna())
            if current_non_null > best_non_null:
                best_header_row = i

    # 如果没找到任何关键词，回退到非空值最多的行（通常是第0行或第1行）
    if max_score == 0:
        best_header_row = df_preview.notna().sum(axis=1).idxmax()

    # 重新读取数据，使用推断的 header
    try:
        # header 参数是 0-based index
        df = pd.read_excel(file_path, sheet_name=sheet_name, header=best_header_row, nrows=5)
        columns = df.columns.tolist()
    except Exception as e:
        return None, str(e)

    # 识别关键列
    identified_cols = {}
    for col in columns:
        col_str = str(col).lower()
        for category, keywords in KEYWORDS.items():
            for kw in keywords:
                if kw in col_str:
                    if category not in identified_cols:
                        identified_cols[category] = []
                    identified_cols[category].append(str(col))

    return {
        'header_row_index': best_header_row,
        'header_row_display': best_header_row + 1, # 人类阅读习惯从 1 开始
        'columns': columns,
        'identified': identified_cols
    }, None

def main():
    print("开始扫描数据...")
    
    report_lines = ["# 数据探查报告 (Profile Report 1)\n"]
    report_lines.append(f"生成时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    files = glob.glob(os.path.join(RAW_DIR, '*.xlsx'))
    if not files:
        print("未找到 Excel 文件")
        report_lines.append(f"❌ 未在 `{RAW_DIR}` 目录下找到 .xlsx 文件。")
    else:
        print(f"找到 {len(files)} 个文件")
    
    for file_path in files:
        file_name = os.path.basename(file_path)
        print(f"正在分析: {file_name}")
        report_lines.append(f"## 文件: `{file_name}`\n")
        
        try:
            xl = pd.ExcelFile(file_path)
            sheet_names = xl.sheet_names
            report_lines.append(f"- **包含 Sheet**: {', '.join(sheet_names)}\n")
            
            for sheet_name in sheet_names:
                report_lines.append(f"### Sheet: `{sheet_name}`\n")
                
                # 读取前几行用于分析
                try:
                    df_preview = pd.read_excel(file_path, sheet_name=sheet_name, header=None, nrows=20)
                    
                    analysis, error = analyze_sheet(file_path, sheet_name, df_preview)
                    
                    if error:
                        report_lines.append(f"- ❌ **分析失败**: {error}\n")
                        continue

                    if analysis:
                        report_lines.append(f"- **推测表头位置**: 第 {analysis['header_row_display']} 行")
                        
                        # 格式化列名列表
                        cols_str = ', '.join([f"`{c}`" for c in analysis['columns']])
                        report_lines.append(f"- **所有列 ({len(analysis['columns'])})**: {cols_str}")
                        
                        report_lines.append("- **关键列识别**:")
                        if analysis['identified']:
                            for cat, cols in analysis['identified'].items():
                                cols_formatted = ', '.join([f"`{c}`" for c in cols])
                                report_lines.append(f"  - **{cat}**: {cols_formatted}")
                        else:
                            report_lines.append("  - ⚠️ 未识别到任何关键列 (可能是表头别名未覆盖)")
                    else:
                        report_lines.append("- ⚠️ 无法有效分析该 Sheet\n")
                        
                except Exception as e:
                    report_lines.append(f"- ❌ **读取 Sheet 失败**: {str(e)}\n")
                
                report_lines.append("\n---\n")
                
        except Exception as e:
            report_lines.append(f"❌ **文件读取错误**: {str(e)}\n")
            
    # 保存报告
    os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
    with open(REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"✅ 报告已生成: {REPORT_FILE}")

if __name__ == "__main__":
    main()
