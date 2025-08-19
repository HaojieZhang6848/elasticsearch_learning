#!/usr/bin/env python3
"""
酒店数据采样脚本
从 hotels.csv 中随机采样指定数量的行，并输出到 sample_hotels.csv
"""

import os
import pandas as pd
import zipfile
import argparse
import sys
from typing import Optional


def extract_hotels_csv() -> bool:
    """
    解压 hotels.csv.zip 文件
    
    Returns:
        bool: 成功返回 True，失败返回 False
    """
    zip_file = 'hotels.csv.zip'
    if not os.path.exists(zip_file):
        print(f"错误: {zip_file} 文件不存在！")
        return False
    
    try:
        with zipfile.ZipFile(zip_file, 'r') as zip_ref:
            zip_ref.extract('hotels.csv', '.')
        print(f"成功解压 {zip_file}")
        return True
    except Exception as e:
        print(f"解压 {zip_file} 失败: {e}")
        return False


def detect_file_encoding(file_path: str) -> str:
    """
    检测文件编码
    
    Args:
        file_path: 文件路径
    
    Returns:
        str: 检测到的编码格式
    """
    try:
        import chardet
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)  # 读取前10KB用于检测
            result = chardet.detect(raw_data)
            encoding = result['encoding']
            confidence = result['confidence']
            print(f"检测到编码: {encoding} (置信度: {confidence:.2f})")
            return encoding
    except ImportError:
        print("chardet 包未安装，将尝试常见编码...")
        return None


def load_hotels_data() -> Optional[pd.DataFrame]:
    """
    加载酒店数据
    
    Returns:
        pd.DataFrame: 酒店数据，如果加载失败返回 None
    """
    csv_file = 'hotels.csv'
    
    # 检查 hotels.csv 是否存在
    if not os.path.exists(csv_file):
        print(f"{csv_file} 不存在，尝试解压 hotels.csv.zip...")
        if not extract_hotels_csv():
            return None
    
    # 尝试读取 CSV 文件，使用多种编码
    encodings_to_try = ['utf-8', 'gbk', 'gb2312', 'gb18030', 'latin1', 'iso-8859-1', 'cp1252']
    
    # 首先尝试自动检测编码
    detected_encoding = detect_file_encoding(csv_file)
    if detected_encoding and detected_encoding not in encodings_to_try:
        encodings_to_try.insert(0, detected_encoding)
    elif detected_encoding:
        # 将检测到的编码移到列表前面
        encodings_to_try.remove(detected_encoding)
        encodings_to_try.insert(0, detected_encoding)
    
    for encoding in encodings_to_try:
        try:
            print(f"尝试使用编码 {encoding} 读取文件...")
            df = pd.read_csv(csv_file, encoding=encoding)
            print(f"✅ 成功使用编码 {encoding} 读取 {csv_file}，共有 {len(df)} 行数据")
            return df
        except UnicodeDecodeError as e:
            print(f"❌ 编码 {encoding} 失败: {e}")
            continue
        except Exception as e:
            print(f"❌ 使用编码 {encoding} 读取文件时发生其他错误: {e}")
            continue
    
    print(f"❌ 所有编码都失败了，无法读取 {csv_file}")
    return None


def sample_hotels(df: pd.DataFrame, n: int, random_state: int = 42) -> pd.DataFrame:
    """
    从酒店数据中随机采样
    
    Args:
        df: 原始数据
        n: 采样数量
        random_state: 随机种子，确保结果可重现
    
    Returns:
        pd.DataFrame: 采样后的数据
    """
    if n > len(df):
        print(f"警告: 采样数量 ({n}) 大于总数据量 ({len(df)})，将返回全部数据")
        return df
    
    sampled_df = df.sample(n=n, random_state=random_state)
    print(f"成功从 {len(df)} 行数据中采样 {len(sampled_df)} 行")
    return sampled_df


def save_sample_data(df: pd.DataFrame, output_file: str = 'sample_hotels.csv') -> bool:
    """
    保存采样数据到文件
    
    Args:
        df: 采样后的数据
        output_file: 输出文件名
    
    Returns:
        bool: 成功返回 True，失败返回 False
    """
    try:
        df.to_csv(output_file, index=False)
        print(f"采样数据已保存到 {output_file}")
        return True
    except Exception as e:
        print(f"保存文件失败: {e}")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='从酒店数据中随机采样')
    parser.add_argument('-n', '--num_samples', type=int, default=100,
                       help='采样数量 (默认: 100)')
    parser.add_argument('-o', '--output', type=str, default='sample_hotels.csv',
                       help='输出文件名 (默认: sample_hotels.csv)')
    parser.add_argument('--random_state', type=int, default=42,
                       help='随机种子 (默认: 42)')
    
    args = parser.parse_args()
    
    # 检查采样数量是否有效
    if args.num_samples <= 0:
        print("错误: 采样数量必须大于 0")
        sys.exit(1)
    
    # 加载数据
    df = load_hotels_data()
    if df is None:
        print("无法加载酒店数据，程序退出")
        sys.exit(1)
    
    # 显示数据基本信息
    print(f"\n数据信息:")
    print(f"- 总行数: {len(df)}")
    print(f"- 总列数: {len(df.columns)}")
    print(f"- 列名: {list(df.columns)}")
    
    # 进行采样
    sampled_df = sample_hotels(df, args.num_samples, args.random_state)
    
    # 保存采样结果
    if save_sample_data(sampled_df, args.output):
        print(f"\n✅ 操作完成！采样了 {len(sampled_df)} 行数据到 {args.output}")
    else:
        print("\n❌ 保存文件失败")
        sys.exit(1)


if __name__ == "__main__":
    main()