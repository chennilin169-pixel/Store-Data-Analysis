import pandas as pd
import yaml
import os
import glob
import datetime

# 配置路径
CONFIG_DIR = 'config'
RAW_DIR = 'data/raw'
CLEANED_DIR = 'data/cleaned'
REPORTS_DIR = 'data/reports'

def load_config():
    with open(os.path.join(CONFIG_DIR, 'schema_master.yaml'), 'r') as f:
        schema = yaml.safe_load(f)
    with open(os.path.join(CONFIG_DIR, 'column_alias.yaml'), 'r') as f:
        alias = yaml.safe_load(f)
    with open(os.path.join(CONFIG_DIR, 'rules.yaml'), 'r') as f:
        rules = yaml.safe_load(f)
    return schema, alias, rules

def get_standard_column(col_name, alias_map):
    """
    根据别名映射找到标准列名
    """
    col_name_str = str(col_name).strip()
    for std_col, aliases in alias_map.items():
        if col_name_str == std_col: 
            return std_col
        if aliases and col_name_str in aliases:
            return std_col
    return None

def clean_sales():
    print("开始清洗销售数据...")
    schema, alias_map, rules = load_config()
    
    target_columns_map = {list(item.keys())[0]: list(item.values())[0] for item in schema['columns']}
    target_columns_keys = list(target_columns_map.keys())
    
    os.makedirs(CLEANED_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)

    files = glob.glob(os.path.join(RAW_DIR, '*.xlsx'))
    if not files:
        print("未找到原始文件")
        return

    for file_path in files:
        file_name = os.path.basename(file_path)
        base_name = os.path.splitext(file_name)[0]
        print(f"处理文件: {file_name}")
        
        # 日志记录器
        log_data = {
            'total_rows_raw': 0,
            'empty_rows_dropped': 0,
            'summary_rows_dropped': 0,
            'rows_after_filter': 0,
            'invalid_numeric_rows': 0,
            'negative_value_rows': 0,
            'final_rows': 0,
            'columns_missing': []
        }
        error_records = []

        try:
            # 自动检测表头位置 - 查找包含"日期"或"门店"关键字的行
            df_raw = pd.read_excel(file_path, header=None, nrows=20)
            header_row = 0
            for i, row in df_raw.iterrows():
                row_str = ' '.join([str(v) for v in row.values if pd.notna(v)])
                if '日期' in row_str and ('门店' in row_str or '店铺' in row_str):
                    header_row = i
                    break
            
            df = pd.read_excel(file_path, header=header_row)
            log_data['total_rows_raw'] = len(df)
            
            # 1. 列名标准化
            new_columns = {}
            for col in df.columns:
                std_col_key = get_standard_column(col, alias_map)
                if std_col_key:
                    # 如果已有映射（例如 date 映射了两次），保留第一个或根据逻辑处理
                    # 这里简单的覆盖，但因为我们去掉了 '归属日期' 的映射，应该只会匹配到 '日期'
                    if std_col_key not in new_columns.values():
                         new_columns[col] = std_col_key
            
            df_renamed = df.rename(columns=new_columns)
            
            # 检查缺失列
            available_cols = [c for c in target_columns_keys if c in df_renamed.columns]
            missing_cols = [c for c in target_columns_keys if c not in df_renamed.columns]
            log_data['columns_missing'] = missing_cols
            
            df_final = df_renamed[available_cols].copy()
            
            # 2. 去除空行
            original_len = len(df_final)
            df_final = df_final.dropna(how='all')
            log_data['empty_rows_dropped'] = original_len - len(df_final)
            
            # 3. 去除总计/合计行
            # 策略升级：检查每一列（尤其是第一列/date列）是否包含“总计”、“合计”
            summary_mask = pd.Series(False, index=df_final.index)
            
            # 优先检查 date, store_name, product_name 等文本列
            check_cols = [c for c in ['date', 'store_name', 'product_name'] if c in df_final.columns]
            # 如果这些列都没有，就检查所有 object 列
            if not check_cols:
                 check_cols = [c for c in df_final.columns if df_final[c].dtype == 'object']

            for col in check_cols:
                # 包含 "合计", "总计" 且字符串长度较短（避免误伤长文本）
                # 注意：有些总计行可能在 date 列写着 "总计"
                col_mask = df_final[col].astype(str).str.contains('合计|总计', na=False)
                summary_mask |= col_mask
            
            summary_rows_count = summary_mask.sum()
            log_data['summary_rows_dropped'] = summary_rows_count
            df_final = df_final[~summary_mask]
            
            log_data['rows_after_filter'] = len(df_final)

            # 4. 数据类型转换与校验
            numeric_cols = ['sales_volume', 'sales_amount', 'exposure', 'clicks', 'cost', 'unit_price', 'discount_amount']
            for col in numeric_cols:
                if col in df_final.columns:
                    # 尝试转为数字，无法转换的变为 NaN
                    # 记录转换失败的行
                    non_numeric_mask = pd.to_numeric(df_final[col], errors='coerce').isna() & df_final[col].notna()
                    if non_numeric_mask.any():
                        invalid_rows = df_final[non_numeric_mask].copy()
                        for idx, row in invalid_rows.iterrows():
                            error_records.append({
                                'row_index': idx + 7, # 加上表头偏移
                                'column': col,
                                'value': row[col],
                                'error_type': 'Invalid Numeric Format'
                            })
                        log_data['invalid_numeric_rows'] += non_numeric_mask.sum()
                    
                    # 强制转换
                    df_final[col] = pd.to_numeric(df_final[col], errors='coerce').fillna(0)

            # 5. 异常值检查
            # 检查负数 (针对通常不应为负的列)
            non_negative_cols = ['sales_volume', 'sales_amount', 'exposure', 'clicks', 'cost'] 
            # 注意：sales_amount 可能是退款导致负数？通常GMV不为负，但净额可能。用户提示 "曝光量 < 0（通常不应出现）"
            # 这里先检查曝光量和销量
            check_negative = ['exposure', 'sales_volume'] 
            for col in check_negative:
                if col in df_final.columns:
                    negative_mask = df_final[col] < 0
                    if negative_mask.any():
                         invalid_rows = df_final[negative_mask].copy()
                         for idx, row in invalid_rows.iterrows():
                            error_records.append({
                                'row_index': idx + 7,
                                'column': col,
                                'value': row[col],
                                'error_type': 'Negative Value'
                            })
                         log_data['negative_value_rows'] += negative_mask.sum()

            log_data['final_rows'] = len(df_final)

            # 6. 列名转为中文
            final_rename_map = {k: v for k, v in target_columns_map.items() if k in df_final.columns}
            df_final = df_final.rename(columns=final_rename_map)
            
            # 7. 保存结果
            output_file = os.path.join(CLEANED_DIR, f"cleaned_{file_name}")
            # 大文件先存csv再转xlsx，避免超时
            temp_csv = output_file.replace('.xlsx', '.csv')
            df_final.to_csv(temp_csv, index=False, encoding='utf-8-sig')
            df_temp = pd.read_csv(temp_csv)
            df_temp.to_excel(output_file, index=False, engine='openpyxl')
            os.remove(temp_csv)
            
            # 8. 生成报告
            generate_report(base_name, log_data, error_records)
            
            print(f"✅ 已保存清洗后的文件: {output_file}")
            
        except Exception as e:
            print(f"❌ 处理文件 {file_name} 失败: {str(e)}")
            import traceback
            traceback.print_exc()

def generate_report(base_name, log_data, error_records):
    report_file = os.path.join(REPORTS_DIR, f"qa_report_{base_name}.md")
    error_csv_file = os.path.join(REPORTS_DIR, f"qa_errors_{base_name}.csv")
    
    # 写入 Markdown 报告
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(f"# 数据清洗质量报告: {base_name}\n\n")
        f.write(f"生成时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("## 1. 数据概览\n")
        f.write(f"- **原始行数**: {log_data['total_rows_raw']}\n")
        f.write(f"- **清洗后行数**: {log_data['final_rows']}\n")
        f.write(f"- **删除空行**: {log_data['empty_rows_dropped']}\n")
        f.write(f"- **删除汇总行**: {log_data['summary_rows_dropped']}\n\n")
        
        f.write("## 2. 数据质量检查\n")
        f.write(f"- **数值格式错误行数**: {log_data['invalid_numeric_rows']}\n")
        f.write(f"- **负值异常行数**: {log_data['negative_value_rows']}\n")
        
        if log_data['columns_missing']:
            f.write(f"- **❌ 缺失关键列**: {', '.join(log_data['columns_missing'])}\n")
        else:
            f.write("- **关键列完整性**: ✅ 全部匹配\n")
            
        f.write("\n## 3. 详细错误记录\n")
        if error_records:
            f.write(f"共发现 {len(error_records)} 个具体数据问题，详情请见 `{os.path.basename(error_csv_file)}`\n")
        else:
            f.write("🎉 未发现具体数据行级错误。\n")

    # 写入错误 CSV
    if error_records:
        pd.DataFrame(error_records).to_csv(error_csv_file, index=False)
        
    print(f"📊 报告已生成: {report_file}")

if __name__ == "__main__":
    clean_sales()
