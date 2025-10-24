"""
QR Code Converter Test Script
用于测试二维码与01矩阵的转换功能
"""

import os
import sys
import argparse
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.qrcode_converter import QRCodeConverter


def validate_path(path, should_exist=True):
    """
    验证路径是否有效
    
    参数:
        path: 要验证的路径
        should_exist: 路径是否应该存在
    
    返回:
        Path对象
    """
    path_obj = Path(path)
    
    if should_exist and not path_obj.exists():
        raise FileNotFoundError(f"路径不存在: {path}")
    
    if should_exist and not path_obj.is_file():
        raise ValueError(f"路径不是文件: {path}")
    
    return path_obj


def get_default_output_path(input_path, new_extension, suffix=''):
    """
    根据输入路径生成默认输出路径
    
    参数:
        input_path: 输入文件路径
        new_extension: 新的文件扩展名
        suffix: 文件名后缀
    
    返回:
        输出文件路径字符串
    """
    input_path = Path(input_path)
    output_name = f"{input_path.stem}{suffix}{new_extension}"
    output_path = input_path.parent / output_name
    return str(output_path)


def qr_to_matrix(qr_path, txt_path=None, threshold=127):
    """
    二维码转换为01矩阵
    
    参数:
        qr_path: 二维码图片路径
        txt_path: 输出txt路径（可选）
        threshold: 二值化阈值
    """
    try:
        # 验证输入路径
        print(f"正在验证输入路径: {qr_path}")
        qr_path_obj = validate_path(qr_path, should_exist=True)
        
        # 检查文件扩展名
        valid_extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.gif']
        if qr_path_obj.suffix.lower() not in valid_extensions:
            print(f"警告: 文件扩展名 {qr_path_obj.suffix} 可能不是有效的图片格式")
            print(f"支持的格式: {', '.join(valid_extensions)}")
        
        # 生成默认输出路径
        if txt_path is None:
            txt_path = get_default_output_path(qr_path, '.txt', '_matrix')
            print(f"未指定输出路径，使用默认路径: {txt_path}")
        else:
            # 验证输出目录是否存在
            txt_path_obj = Path(txt_path)
            if not txt_path_obj.parent.exists():
                print(f"创建输出目录: {txt_path_obj.parent}")
                txt_path_obj.parent.mkdir(parents=True, exist_ok=True)
        
        # 执行转换
        print("\n" + "=" * 60)
        print("开始转换: 二维码 -> 01矩阵")
        print("=" * 60)
        
        converter = QRCodeConverter()
        matrix = converter.qrcode_to_matrix(str(qr_path_obj), txt_path, threshold)
        
        print("\n" + "=" * 60)
        print("转换成功!")
        print("=" * 60)
        print(f"输入文件: {qr_path_obj.absolute()}")
        print(f"输出文件: {Path(txt_path).absolute()}")
        print(f"矩阵尺寸: {matrix.shape[0]} x {matrix.shape[1]}")
        print(f"矩阵元素总数: {matrix.size}")
        print(f"黑色模块数 (1): {(matrix == 1).sum()}")
        print(f"白色模块数 (0): {(matrix == 0).sum()}")
        
        # 显示矩阵预览
        preview_size = min(10, matrix.shape[0], matrix.shape[1])
        print(f"\n矩阵预览（前 {preview_size}x{preview_size}）:")
        print(matrix[:preview_size, :preview_size])
        
        return True
        
    except FileNotFoundError as e:
        print(f"\n错误: {e}", file=sys.stderr)
        return False
    except ValueError as e:
        print(f"\n错误: {e}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"\n未预期的错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return False


def matrix_to_qr(txt_path, qr_path=None, module_size=10, border=4):
    """
    01矩阵转换为二维码
    
    参数:
        txt_path: 输入txt路径
        qr_path: 输出二维码路径（可选）
        module_size: 模块大小
        border: 边框大小
    """
    try:
        # 验证输入路径
        print(f"正在验证输入路径: {txt_path}")
        txt_path_obj = validate_path(txt_path, should_exist=True)
        
        # 检查文件扩展名
        if txt_path_obj.suffix.lower() != '.txt':
            print(f"警告: 文件扩展名 {txt_path_obj.suffix} 不是 .txt")
        
        # 生成默认输出路径
        if qr_path is None:
            qr_path = get_default_output_path(txt_path, '.png', '_reconstructed')
            print(f"未指定输出路径，使用默认路径: {qr_path}")
        else:
            # 验证输出目录是否存在
            qr_path_obj = Path(qr_path)
            if not qr_path_obj.parent.exists():
                print(f"创建输出目录: {qr_path_obj.parent}")
                qr_path_obj.parent.mkdir(parents=True, exist_ok=True)
        
        # 执行转换
        print("\n" + "=" * 60)
        print("开始转换: 01矩阵 -> 二维码")
        print("=" * 60)
        
        converter = QRCodeConverter()
        img = converter.matrix_to_qrcode(str(txt_path_obj), qr_path, module_size, border)
        
        print("\n" + "=" * 60)
        print("转换成功!")
        print("=" * 60)
        print(f"输入文件: {txt_path_obj.absolute()}")
        print(f"输出文件: {Path(qr_path).absolute()}")
        print(f"模块大小: {module_size} 像素")
        print(f"边框大小: {border} 模块")
        
        # 测试二维码可读性
        print("\n" + "=" * 60)
        print("测试二维码可读性")
        print("=" * 60)
        try:
            decoded = converter.test_qrcode_readability(qr_path)
            if decoded:
                print("✓ 二维码可以正常扫描!")
            else:
                print("✗ 警告: 二维码无法被解码")
                print("  可能的原因:")
                print("  1. 原始矩阵数据不完整或已损坏")
                print("  2. 模块大小或边框设置不合适")
                print("  3. 原始二维码使用了特殊的编码格式")
        except Exception as e:
            print(f"无法测试二维码可读性: {e}")
        
        return True
        
    except FileNotFoundError as e:
        print(f"\n错误: {e}", file=sys.stderr)
        return False
    except ValueError as e:
        print(f"\n错误: {e}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"\n未预期的错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='二维码与01矩阵转换工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=
        """
        示例用法:
        # 二维码转矩阵（自动生成输出路径）
        python3 test_converter.py -qr2m input_qr.png
        
        # 二维码转矩阵（指定输出路径）
        python3 test_converter.py -qr2m input_qr.png output_matrix.txt
        
        # 矩阵转二维码（自动生成输出路径）
        python3 test_converter.py -m2qr input_matrix.txt
        
        # 矩阵转二维码（指定输出路径）
        python3 test_converter.py -m2qr input_matrix.txt output_qr.png
        
        # 自定义参数
        python3 test_converter.py -qr2m input_qr.png -t 150
        python3 test_converter.py -m2qr input_matrix.txt -s 15 -b 6
        """
    )
    
    # 创建互斥组（只能选择一个模式）
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument('-qr2m', '--qr-to-matrix', 
                           nargs='+',
                           metavar=('QR_PATH', 'TXT_PATH'),
                           help='二维码转矩阵模式: QR_PATH [TXT_PATH]')
    mode_group.add_argument('-m2qr', '--matrix-to-qr',
                           nargs='+',
                           metavar=('TXT_PATH', 'QR_PATH'),
                           help='矩阵转二维码模式: TXT_PATH [QR_PATH]')
    
    # 可选参数
    parser.add_argument('-t', '--threshold',
                       type=int,
                       default=127,
                       help='二值化阈值 (0-255)，默认: 127')
    parser.add_argument('-s', '--module-size',
                       type=int,
                       default=10,
                       help='二维码模块大小（像素），默认: 10')
    parser.add_argument('-b', '--border',
                       type=int,
                       default=4,
                       help='二维码边框大小（模块数），默认: 4')
    
    args = parser.parse_args()
    
    # 执行相应的转换
    success = False
    
    if args.qr_to_matrix:
        if len(args.qr_to_matrix) == 1:
            success = qr_to_matrix(args.qr_to_matrix[0], threshold=args.threshold)
        elif len(args.qr_to_matrix) == 2:
            success = qr_to_matrix(args.qr_to_matrix[0], args.qr_to_matrix[1], 
                                  threshold=args.threshold)
        else:
            print("错误: -qr2m 参数过多，最多接受2个参数", file=sys.stderr)
            parser.print_help()
            sys.exit(1)
    
    elif args.matrix_to_qr:
        if len(args.matrix_to_qr) == 1:
            success = matrix_to_qr(args.matrix_to_qr[0], 
                                  module_size=args.module_size, 
                                  border=args.border)
        elif len(args.matrix_to_qr) == 2:
            success = matrix_to_qr(args.matrix_to_qr[0], args.matrix_to_qr[1],
                                  module_size=args.module_size, 
                                  border=args.border)
        else:
            print("错误: -m2qr 参数过多，最多接受2个参数", file=sys.stderr)
            parser.print_help()
            sys.exit(1)
    
    # 返回退出码
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()