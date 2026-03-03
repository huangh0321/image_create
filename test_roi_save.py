#!/usr/bin/env python3
"""
测试ROI保存功能
"""

import os
import cv2
import numpy as np

# 创建测试图像
img = np.zeros((100, 100, 3), dtype=np.uint8)
img[:50, :50] = [0, 0, 255]  # 红色区域
img[50:, 50:] = [0, 255, 0]  # 绿色区域

# 模拟A和B标记
# 这里使用固定的坐标，实际使用时会从视图中获取
a_marks = [(25, 25), (75, 75)]  # 两个A标记
b_marks = [(25, 75), (75, 25)]  # 两个B标记

# 创建结果目录
result_dir = os.path.join(os.path.dirname(__file__), "test_result")
if not os.path.exists(result_dir):
    os.makedirs(result_dir)

img_name = "test_image"
save_dir = os.path.join(result_dir, img_name)
if not os.path.exists(save_dir):
    os.makedirs(save_dir)

# 保存原始图像
cv2.imwrite(os.path.join(save_dir, "original.bmp"), img)
print(f"保存原始图像到: {os.path.join(save_dir, 'original.bmp')}")

# 处理A标记的ROI
roi_size = 5
print(f"Processing A marks: {len(a_marks)} marks")
for i, (x, y) in enumerate(a_marks):
    x = int(x)
    y = int(y)
    half_size = roi_size // 2
    # 确保ROI在图像边界内
    x1 = max(0, x - half_size)
    y1 = max(0, y - half_size)
    x2 = min(100, x + half_size + 1)
    y2 = min(100, y + half_size + 1)
    roi1 = img[y1:y2, x1:x2]
    # 保存ROI
    roi1_path = os.path.join(save_dir, f"roi1_{i+1}.bmp")
    print(f"Saving ROI1 {i+1} to: {roi1_path}")
    success = cv2.imwrite(roi1_path, roi1)
    print(f"ROI1 {i+1} save success: {success}")
    
    # 保存灰度版本
    gray_roi1 = cv2.cvtColor(roi1, cv2.COLOR_BGR2GRAY)
    gray_roi1_path = os.path.join(save_dir, f"roi1_{i+1}_gray.bmp")
    print(f"Saving ROI1 {i+1} gray to: {gray_roi1_path}")
    success_gray = cv2.imwrite(gray_roi1_path, gray_roi1)
    print(f"ROI1 {i+1} gray save success: {success_gray}")

# 处理B标记的ROI
print(f"Processing B marks: {len(b_marks)} marks")
for i, (x, y) in enumerate(b_marks):
    x = int(x)
    y = int(y)
    half_size = roi_size // 2
    # 确保ROI在图像边界内
    x1 = max(0, x - half_size)
    y1 = max(0, y - half_size)
    x2 = min(100, x + half_size + 1)
    y2 = min(100, y + half_size + 1)
    roi2 = img[y1:y2, x1:x2]
    # 保存ROI
    roi2_path = os.path.join(save_dir, f"roi2_{i+1}.bmp")
    print(f"Saving ROI2 {i+1} to: {roi2_path}")
    success = cv2.imwrite(roi2_path, roi2)
    print(f"ROI2 {i+1} save success: {success}")
    
    # 保存灰度版本
    gray_roi2 = cv2.cvtColor(roi2, cv2.COLOR_BGR2GRAY)
    gray_roi2_path = os.path.join(save_dir, f"roi2_{i+1}_gray.bmp")
    print(f"Saving ROI2 {i+1} gray to: {gray_roi2_path}")
    success_gray = cv2.imwrite(gray_roi2_path, gray_roi2)
    print(f"ROI2 {i+1} gray save success: {success_gray}")

print("测试完成！请检查test_result目录")
