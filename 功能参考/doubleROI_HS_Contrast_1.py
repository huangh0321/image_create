
import os
os.environ["OMP_NUM_THREADS"] = '1'
import cv2
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from itertools import product
import matplotlib.colors as mcolors
from sklearn.cluster import KMeans


# 存图
def img_save(Img_save,file_path,file_name):
    save_path = os.path.join(file_path,file_name)
    cv2.imencode('.bmp',Img_save)[1].tofile(save_path)

def make_savedirs(base_dir,dir_name):
    path=os.path.join(base_dir,dir_name)
    if not os.path.exists(path):
        os.makedirs(path)
    return path

#采图函数
def img_read(file_path):
    # img = cv2.imdecode(np.fromfile(file_path, dtype=np.uint8), 0)
    img=cv2.imdecode(np.fromfile(file_path,dtype=np.uint8),cv2.IMREAD_COLOR)
    return img

def search_files(root_dir,name):
    # result = []
    # for root, dirs, files in os.walk(root_dir):
    #     for file in files:
    #         if  key in root and key_add in root :
    #             result.append(os.path.join(root, file))

    # 遍历根目录及其子目录中的文件
    for subdir, _, files in os.walk(root_dir):
        for file in files:
            # 检查文件名中是否包含"AAA"
            if 'ROI1-'+name in file:
                # 获取文件的绝对路径
                dirROI1 = os.path.abspath(os.path.join(subdir, file))
            if 'ROI2-'+name in file:
                # 获取文件的绝对路径
                dirROI2 = os.path.abspath(os.path.join(subdir, file))
    #         return found_files
    #
    # # 进行ROI1 与 ROI2 图像筛选
    # dirROI1 = [item for item in result if 'ROI1-'+name in item]
    # dirROI2 = [item for item in result if 'ROI2-'+name in item]

    return dirROI1,dirROI2

def bgrGet(roi):
    # 获取图像的宽度和高度
    height, width = roi.shape[:2]
    # 创建空的一维numpy数组来存储RGB值
    datatemp = np.zeros((height * width, 3), dtype=np.uint8)
    # 遍历图像的每个像素
    for i in range(height * width):
        # 获取当前像素的行和列坐标
        row = i // width
        col = i % width
        # 获取RGB值
        b, g, r = roi[row, col]
        # 存储RGB值到一维numpy数组中
        datatemp[i] = [b, g, r]
    return datatemp



def bgr2hsv(bgrdata):
    hs_list_temp = []
    v_list_temp = []
    #遍历计算
    for i in bgrdata:
        # 将RGB值转换为OpenCV中的BGR值
        bgr_temp = np.uint8([[[i[0],i[1], i[2]]]])
        # 将BGR值转换为HSV值
        hsv_temp = cv2.cvtColor(bgr_temp, cv2.COLOR_BGR2HSV)
        # 获取HSV值中的H、S、V分量
        h_temp = hsv_temp[0][0][0]
        s_temp = hsv_temp[0][0][1]
        v_temp = hsv_temp[0][0][2]
        hs_list_temp.append((h_temp, s_temp))
        v_list_temp.append(v_temp)
    return hs_list_temp,v_list_temp

def centroidFind(hsROITemp):
    #polar_H 弧度变换
    theta_temp = np.array([np.deg2rad(point[0] * 2) for point in hsROITemp])
    #polar_S
    r_temp = np.array([point[1] for point in hsROITemp])


    # 0816修改测试
    # 将极坐标转换为笛卡尔坐标
    x_temp = r_temp * np.cos(theta_temp)
    y_temp = r_temp * np.sin(theta_temp)
    # 笛卡尔坐标转换为矩阵
    data_temp = np.column_stack((x_temp, y_temp))
    # 使用K均值聚类算法找到离散点的中心
    kmeans = KMeans(n_clusters=1)
    kmeans.fit(data_temp)
    # 获取中心点的坐标
    centers = kmeans.cluster_centers_
    # 将中心点的笛卡尔坐标转换为极坐标
    centers_theta = np.arctan2(centers[:, 1], centers[:, 0])
    centers_r = np.sqrt(centers[:, 0] ** 2 + centers[:, 1] ** 2)


    print('A')
    return centers_theta,centers_r




    # backup
    #
    # # 将坐标合并为一个矩阵
    # data = np.column_stack((theta_temp, r_temp))
    #
    # # 使用K均值聚类算法找到离散点的中心
    # kmeans = KMeans(n_clusters=1)
    # kmeans.fit(data)
    #
    # # # 获取中心点的坐标
    # # center = kmeans.cluster_centers_
    #
    # # 获取中心点的坐标
    # centers = kmeans.cluster_centers_
    #
    # # 打印中心点的极坐标
    # centers_theta = centers[:, 0]
    # centers_r = centers[:, 1]
    #
    # print('A')
    # return centers_theta,centers_r


# 利用存储完成的ROI小图进行进一步计算
def cal(root,name):
    print('A')
    # 根据关键词找到图像
    pathROI1,pathROI2= search_files(root,os.path.splitext(name)[0])
    print('A')
    # 图像散点分析
    # 图片导入
    ROI1 = img_read(pathROI1)
    ROI2 = img_read(pathROI2)
    # 图片计算 numpy格式
    bgrROI1 = bgrGet(ROI1)
    bgrROI2 = bgrGet(ROI2)
    # HSV转换
    hsROI1, vROI1 = bgr2hsv(bgrROI1)
    hsROI2, vROI2 = bgr2hsv(bgrROI2)


    ##----HS色差计算（RGB不在此处计算）
    #-----HS散点质心寻找---
    centroid_ROI1_theta,centroid_ROI1_r = centroidFind(hsROI1)
    centroid_ROI2_theta, centroid_ROI2_r = centroidFind(hsROI2)
    #-----通过质心倒推ROI1与ROI2的质心HS值
    centroid_ROI1_H = np.rad2deg(centroid_ROI1_theta)/2
    centroid_ROI1_S = centroid_ROI1_r
    centroid_ROI2_H = np.rad2deg(centroid_ROI2_theta)/2
    centroid_ROI2_S = centroid_ROI2_r

    print('A')

    #HSV色差计算
    # 计算极坐标系下的ROI1与ROI2的HS欧式距离--余弦公式
    # 已确认就计算OK
    distance = np.sqrt(centroid_ROI1_r ** 2 + centroid_ROI2_r ** 2 -
            2 * centroid_ROI1_r * centroid_ROI2_r *
            np.cos(centroid_ROI1_theta - centroid_ROI2_theta))
    print('Distance-'+str(distance))

    # 开始绘图
    #贴图-ROI1&ROI2数据合并 （不合适后续再改）
    printROI_bgr = np.concatenate((bgrROI1, bgrROI2), axis=0)
    printROI_hs = hsROI1 + hsROI2
    printROI_v = vROI1 + vROI2
    # 提取各点的弧度坐标和长度
    theta = [np.deg2rad(point[0] * 2) for point in printROI_hs]
    r = [point[1] for point in printROI_hs]
    # 重新排列颜色通道的顺序 bgr to rgb
    colors =printROI_bgr
    colors_rgb = colors[:, ::-1]
    # 转换成合适的形式
    color_strings = [mcolors.rgb2hex(c / 255) for c in colors_rgb]
    # 绘制图表
    ax = plt.subplot(111, polar=True)



    for i in range(len(theta)):
        ax.scatter(theta[i], r[i], c=color_strings[i])
        #检查散点专用
        # ax.scatter(theta[i], r[i], c='black')

    # 绘制ROI1,ROI2的质心
    ax.scatter(centroid_ROI1_theta,centroid_ROI1_r,c='black',marker='p',linewidth=3,alpha = 0.5)
    ax.scatter(centroid_ROI2_theta, centroid_ROI2_r, c='black', marker='p', linewidth=3,alpha = 0.5)
    # 绘制连线
    plt.polar([centroid_ROI1_theta,centroid_ROI2_theta], [centroid_ROI1_r,centroid_ROI2_r]
              ,linestyle='dashed', color='black')
    # 设置极坐标的角度范围
    ax.set_theta_zero_location("E")
    ax.set_theta_direction(-1)  # 设置逆时针方向
    # 设置r轴的范围为0-255
    ax.set_rlim(0, 255)
    # 添加图例
    ax.legend()



    #结果存储
    #创建存储文件夹
    Final_path = os.path.dirname(pathROI1)
    #数据存储，包括2个ROI的HS二维质心坐标与差异数据，相关图表
    plt.savefig(os.path.join(Final_path, str(int(distance))+'-ROI-HS-show.png'))

    # 显示图表
    plt.show()

    DATA_ROIcontrast = pd.DataFrame(columns=['ROI1-质心H值', 'ROI1-质心S值','ROI2-质心H值', 'ROI2-质心S值',
                                      'ROI1-质心theta', 'ROI1-质心r', 'ROI2-质心theta', 'ROI2-质心r',
                                      '质心欧氏距离' ])
    DATA_ROIcontrast.loc[1, 'ROI1-质心H值'] = centroid_ROI1_H[0]
    DATA_ROIcontrast.loc[1,'ROI1-质心S值']=centroid_ROI1_S[0]
    DATA_ROIcontrast.loc[1, 'ROI2-质心H值'] = centroid_ROI2_H[0]
    DATA_ROIcontrast.loc[1,'ROI2-质心S值']=centroid_ROI2_S[0]
    DATA_ROIcontrast.loc[1, 'ROI1-质心theta']=centroid_ROI1_theta[0]
    DATA_ROIcontrast.loc[1, 'ROI2-质心theta'] = centroid_ROI2_theta[0]
    DATA_ROIcontrast.loc[1, 'ROI1-质心r'] = centroid_ROI1_r[0]
    DATA_ROIcontrast.loc[1, 'ROI2-质心r'] = centroid_ROI2_r[0]
    DATA_ROIcontrast.loc[1, '质心欧氏距离'] = distance[0]

    DATA_ROIcontrast.to_csv(os.path.join(Final_path, 'ROI区域对比度-HSV.csv'), index=True, header=True)
    print('A')

    return()