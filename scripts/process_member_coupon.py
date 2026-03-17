import pandas as pd
import os
import glob

def process_member_coupon():
    raw_dir = 'data/raw'
    cleaned_dir = 'data/cleaned'
    
    files = glob.glob(os.path.join(raw_dir, '*云大*.xlsx'))
    
    if not files:
        print('未找到包含"云大"的文件')
        return
    
    for file_path in files:
        print(f'处理文件: {file_path}')
        
        df = pd.read_excel(file_path, header=None)
        print(f'原始数据: {df.shape[0]} 行, {df.shape[1]} 列')
        
        df = df.iloc[1:]
        
        df = df.dropna(how='all')
        
        df_result = df[[1]].copy()
        df_result.columns = ['会员号/手机号']
        
        print(f'处理后数据: {df_result.shape[0]} 行, {df_result.shape[1]} 列')
        
        file_name = os.path.basename(file_path)
        output_name = 'cleaned_' + file_name
        output_path = os.path.join(cleaned_dir, output_name)
        df_result.to_excel(output_path, index=False)
        print(f'已保存到: {output_path}')

if __name__ == '__main__':
    process_member_coupon()
