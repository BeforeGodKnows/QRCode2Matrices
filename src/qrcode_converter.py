"""
QR Code <-> Binary Matrix Converter
将二维码转换为01矩阵，以及将01矩阵转换回二维码
"""

import cv2
import numpy as np
from pyzbar import pyzbar
import qrcode
from PIL import Image


class QRCodeConverter:
    """二维码与01矩阵转换器"""
    
    def __init__(self):
        pass
    
    def qrcode_to_matrix(self, image_path, output_txt='qr_matrix.txt', threshold=127):
        """
        将二维码图片转换为01矩阵
        
        参数:
            image_path: 二维码图片路径
            output_txt: 输出的txt文件路径
            threshold: 二值化阈值，默认127
        
        返回:
            numpy数组形式的01矩阵
        """
        # 读取图片
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError(f"无法读取图片: {image_path}")
        
        # 二值化处理
        _, binary = cv2.threshold(img, threshold, 255, cv2.THRESH_BINARY)
        
        # 查找二维码的有效区域（最外层的黑色边框）
        # 使用形态学操作找到二维码的边界
        contours, _ = cv2.findContours(255 - binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            raise ValueError("未找到二维码的有效区域，请检查图片是否包含二维码")
        
        # 找到最大的轮廓（应该是二维码主体）
        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)
        
        # 裁剪出有效区域
        qr_region = binary[y:y+h, x:x+w]
        
        # 转换为01矩阵（黑色->1，白色->0）
        matrix = np.where(qr_region < 128, 1, 0)
        
        # 保存到txt文件
        np.savetxt(output_txt, matrix, fmt='%d', delimiter='')
        
        return matrix
    
    def matrix_to_qrcode(self, matrix_txt, output_image='reconstructed_qr.png', 
                         module_size=10, border=4):
        """
        将01矩阵转换为二维码图片
        
        参数:
            matrix_txt: 包含01矩阵的txt文件路径
            output_image: 输出的二维码图片路径
            module_size: 每个模块（格子）的像素大小
            border: 二维码周围的白边宽度（以模块为单位）
        
        返回:
            生成的二维码图片（PIL Image对象）
        """
        # 读取01矩阵
        try:
            with open(matrix_txt, 'r') as f:
                lines = f.readlines()
                matrix = []
                for line in lines:
                    row = [int(char) for char in line.strip() if char in '01']
                    if row:  # 只添加非空行
                        matrix.append(row)
                matrix = np.array(matrix)
        except Exception as e:
            raise ValueError(f"读取矩阵文件失败: {e}")
        
        if matrix.size == 0:
            raise ValueError("矩阵为空或格式不正确")
        
        # 计算输出图片尺寸
        height, width = matrix.shape
        img_width = (width + 2 * border) * module_size
        img_height = (height + 2 * border) * module_size
        
        # 创建白色背景图片
        img = np.ones((img_height, img_width), dtype=np.uint8) * 255
        
        # 绘制二维码模块
        for i in range(height):
            for j in range(width):
                if matrix[i, j] == 1:  # 黑色模块
                    y_start = (i + border) * module_size
                    y_end = y_start + module_size
                    x_start = (j + border) * module_size
                    x_end = x_start + module_size
                    img[y_start:y_end, x_start:x_end] = 0
        
        # 保存图片
        cv2.imwrite(output_image, img)
        
        return Image.fromarray(img)
    
    def test_qrcode_readability(self, image_path):
        """
        测试生成的二维码是否可读
        
        参数:
            image_path: 二维码图片路径
        
        返回:
            解码结果列表
        """
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"无法读取图片: {image_path}")
        
        decoded_objects = pyzbar.decode(img)
        
        if decoded_objects:
            for obj in decoded_objects:
                print(f"  类型: {obj.type}")
                print(f"  数据: {obj.data.decode('utf-8', errors='ignore')}")
        
        return decoded_objects


def create_sample_qrcode(data="Hello, QR Code!", filename="sample_qr.png"):
    """
    创建一个示例二维码用于测试
    
    参数:
        data: 二维码中包含的数据
        filename: 输出文件名
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(filename)
    print(f"示例二维码已创建: {filename}")
    print(f"包含数据: {data}")
    return filename


if __name__ == "__main__":
    # 创建转换器实例
    converter = QRCodeConverter()
    
    # 示例1: 创建一个测试二维码
    print("=" * 50)
    print("步骤1: 创建示例二维码")
    print("=" * 50)
    sample_qr = create_sample_qrcode("https://github.com", "test_qr.png")
    
    # 示例2: 将二维码转换为01矩阵
    print("\n" + "=" * 50)
    print("步骤2: 二维码 -> 01矩阵")
    print("=" * 50)
    try:
        matrix = converter.qrcode_to_matrix("test_qr.png", "qr_matrix.txt")
        print(f"矩阵尺寸: {matrix.shape}")
        print(f"\n矩阵预览（前10x10）:\n{matrix[:10, :10]}")
    except Exception as e:
        print(f"错误: {e}")
    
    # 示例3: 将01矩阵转换回二维码
    print("\n" + "=" * 50)
    print("步骤3: 01矩阵 -> 二维码")
    print("=" * 50)
    try:
        converter.matrix_to_qrcode("qr_matrix.txt", "reconstructed_qr.png", 
                                   module_size=10, border=4)
    except Exception as e:
        print(f"错误: {e}")
    
    # 示例4: 测试重建的二维码是否可读
    print("\n" + "=" * 50)
    print("步骤4: 测试重建的二维码")
    print("=" * 50)
    try:
        decoded = converter.test_qrcode_readability("reconstructed_qr.png")
        if decoded:
            print("✓ 二维码可以正常扫描!")
        else:
            print("✗ 警告: 无法解码二维码")
    except Exception as e:
        print(f"错误: {e}")