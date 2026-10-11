from pathlib import Path
import argparse
import os
import pandas as pd
import numpy as np
from collections import Counter
import ast
def normalize_constitution_type(constitution_list):
    if pd.isna(constitution_list) or constitution_list == '':
        return None
    try:
        if isinstance(constitution_list, str):
            constitution_list = ast.literal_eval(constitution_list)
        if isinstance(constitution_list, list):
            return str(sorted(constitution_list))
        else:
            return str(constitution_list)
    except:
        return None
def categorize_age(age):
    if pd.isna(age):
        return None
    try:
        age = int(float(age))
        if 50 <= age <= 59:
            return '50-59'
        elif 60 <= age <= 69:
            return '60-69'
        elif 70 <= age <= 79:
            return '70-79'
        elif 80 <= age <= 89:
            return '80-89'
        elif 90 <= age <= 99:
            return '90-99'
        else:
            return '其他'
    except:
        return None
def analyze_constitution_by_age(file_path):
    df = pd.read_excel(file_path)
    print("原始数据形状:", df.shape)
    print("原始数据前5行:")
    print(df.head())
    print(f"\n=== 数据质量检查 ===")
    print(f"中医体质类型列空值数量: {df['中医体质类型'].isna().sum()}")
    print(f"age列空值数量: {df['age'].isna().sum()}")
    print(f"中医体质类型非空值数量: {df['中医体质类型'].notna().sum()}")
    print(f"age列非空值数量: {df['age'].notna().sum()}")
    constitution_samples = df['中医体质类型'].dropna().head(10)
    print(f"\n中医体质类型样本:")
    for i, sample in enumerate(constitution_samples):
        print(f"  {i + 1}: {sample} (类型: {type(sample)})")
    print(f"\n=== 数据清洗 ===")
    df_clean = df[df['中医体质类型'].notna() & df['age'].notna()].copy()
    print(f"去除关键列空值后数据形状: {df_clean.shape}")
    if df_clean.empty:
        print("警告: 清洗后没有有效数据！")
        return None, None
    df_clean['标准化体质类型'] = df_clean['中医体质类型'].apply(normalize_constitution_type)
    df_clean['年龄组'] = df_clean['age'].apply(categorize_age)
    print(f"标准化体质类型空值数量: {df_clean['标准化体质类型'].isna().sum()}")
    print(f"年龄组空值数量: {df_clean['年龄组'].isna().sum()}")
    df_final = df_clean[df_clean['标准化体质类型'].notna() & df_clean['年龄组'].notna()].copy()
    print(f"最终处理后数据形状: {df_final.shape}")
    if df_final.empty:
        print("警告: 最终处理后没有有效数据！")
        return None, None
    print(f"\n=== 处理后数据样本 ===")
    sample_data = df_final[['中医体质类型', '标准化体质类型', 'age', '年龄组']].head(10)
    print(sample_data)
    result = df_final.groupby(['年龄组', '标准化体质类型']).size().reset_index(name='数量')
    pivot_table = result.pivot(index='年龄组', columns='标准化体质类型', values='数量').fillna(0)
    print("\n=== 各年龄段中医体质类型分布统计 ===")
    print(pivot_table)
    print("\n=== 详细统计信息 ===")
    age_groups = ['50-59', '60-69', '70-79', '80-89', '90-99', '其他']
    for age_group in age_groups:
        if age_group in pivot_table.index:
            print(f"\n{age_group}岁年龄组:")
            age_data = pivot_table.loc[age_group]
            age_data = age_data[age_data > 0].sort_values(ascending=False)
            total = age_data.sum()
            print(f"  总人数: {int(total)}")
            for constitution, count in age_data.items():
                percentage = (count / total) * 100
                print(f"  {constitution}: {int(count)}人 ({percentage:.1f}%)")
    print("\n=== 总体中医体质类型统计 ===")
    total_constitution = df_final.groupby('标准化体质类型').size().sort_values(ascending=False)
    total_people = total_constitution.sum()
    for constitution, count in total_constitution.items():
        percentage = (count / total_people) * 100
        print(f"{constitution}: {int(count)}人 ({percentage:.1f}%)")
    return pivot_table, df_final
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    private_dir = Path(os.environ.get("MSRS_DATA_DIR", str(project_root / "data/private"))).expanduser()
    if not private_dir.is_absolute():
        private_dir = project_root / private_dir
    parser = argparse.ArgumentParser(description="按年龄段统计中医体质组合分布")
    parser.add_argument("--input", type=Path, default=private_dir / "数据文件_10141.xlsx")
    parser.add_argument("--output", type=Path, default=project_root / "results/中医体质分析结果.xlsx")
    args = parser.parse_args()
    file_path = args.input
    try:
        pivot_table, processed_data = analyze_constitution_by_age(file_path)
        if pivot_table is not None and processed_data is not None:
            output_file = args.output
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with pd.ExcelWriter(output_file) as writer:
                pivot_table.to_excel(writer, sheet_name='年龄段体质分布')
                processed_data.to_excel(writer, sheet_name='处理后数据', index=False)
            print(f"\n结果已保存到: {output_file}")
        else:
            print("由于数据问题，无法生成结果文件")
    except FileNotFoundError:
        print("文件未找到，请检查文件路径是否正确")
    except Exception as e:
        print(f"处理过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
