import os
import numpy as np
import cv2
import thresholdSegment
import histogramPeakContrast
import singleROIGrayCount
import multiROIGrayCount
import doubleROIContrast
import copy
import lineRoiGray
import random
import roiSimilarityContrastCheck
import doubleROI_HS_Contrast_1
import doubleROI_HS_Contrast_2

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
def draw_rectangle1(event, x, y, flags, param):
    global drawing, top_left_pt, bottom_right_pt, roi_temp

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        top_left_pt = (x, y)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        bottom_right_pt = (x, y)
        cv2.rectangle(img, top_left_pt, bottom_right_pt, (0, 255, 0), 2)
        roi_temp = img[top_left_pt[1]:bottom_right_pt[1], top_left_pt[0]:bottom_right_pt[0]]
def draw_rectangle2(event, x, y, flags, param):
    global drawing, top_left_pt, bottom_right_pt, roi_temp

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        top_left_pt = (x, y)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        bottom_right_pt = (x, y)
        cv2.rectangle(roi_temp, top_left_pt, bottom_right_pt, (0, 255, 0), 2)
        roi_temp = roi_temp[top_left_pt[1]:bottom_right_pt[1], top_left_pt[0]:bottom_right_pt[0]]

path = r'E:\2023-Maker-RAY\8图像脚本\script\8-杂七杂八的功能\景深-景深尺线对条MTF测试-\gray-singlechannel\260120\Image__2026-01-14__16-40-26'
name = 'Image__2026-01-14__16-40-26.bmp'


###---阈值分割比对开关（默认共享一个阈值）
thresholdSegOption = 0
threshold = 150
#单通道阈值独立设置开关-用于阈值分割--V2.4已完成  B G R Gray
singleChannelOption = 0
singechannelthreshold = [138, 143, 158, 150]

###---字符直方图峰值比对开关---用于较为清晰的字符自动识别
histogramPeakContrastOption = 0
#增加图像增益开关（暂时仅适用直方图峰值对比）(设几就几倍，设0就关掉）
RoiGain = 0

###---单ROI区域灰度与一致性统计---用于露铜均匀性评估或其他
singleROIGrayCountOption = 0
###---ROI区域间灰度一致性统计----用于露铜均匀性评估或其他
#用于检验裁取的各ROI之间的一致性（与前一行联用）--注：依据图像格式需要改函数内的文件名关键词
multiROIGrayCountOption = 0
###---双ROI区域灰度均值与差异--------常用于露铜少锡对比、焊点孔洞等对比
doubleROIContrastOption = 1
roi_w1 = 10
roi_w2 = 10
roi_h1 = 10
roi_h2 = 10
###---双ROI区域HS欧氏距离计算---------V2.6.0新增HSV色彩空间差异计算与相关显示
#函数1-与“双ROI区域灰度均值与差异”同时进行（单独启用不生效）
doubleROI_HS_Contrast_1_Option = 0
#函数2-单独启用-基于“双ROI区域灰度均值与差异”补充测试
#key2为额外关键词（防止单关键词有重复）
doubleROI_HS_Contrast_2_Option = 0
key2 = '12312412'

# 新增画线灰度实时获取代码 V2.5.2完成
lineRoiGrayCalOption = 0

# 新增引脚/CHIP焊盘相似度排查--读取对应文件夹判断
# 第一步：重复裁取引脚ROI，并存储-------也可以作为批量的ROI裁取工具
roiGetOption = 0
# 第二步：识别ROI文件夹，批量比对相似度，输出图表
roiSimilarityContrastOption = 0

save_dir = make_savedirs(path,'Cal-'+name[:-4])
# 露铜-要求2-整板露铜区域间一致性-代码前置
if multiROIGrayCountOption == 1:
    multiROIGrayCount.cal(root = save_dir, key='singleROIGrayCount')
    quit()

# # 相似度排查 第二步：识别ROI文件夹，批量比对相似度，输出图表 - 代码前置
if roiSimilarityContrastOption == 1:
    roiSimilarityContrastCheck.cal(root = save_dir, key='roiGet')
    quit()

#V2.6.0新增HSV色彩空间差异计算与相关显示
#跟随图像灰度对比开关，依据小图计算
#导入小图计算 - 代码前置
if doubleROI_HS_Contrast_2_Option == 1:
    doubleROI_HS_Contrast_2.cal(root = save_dir, key='inspectContrast', key_add = key2, name = name)
    # inspectContrast_HSV_2.cal(root=save_dir, key='copperUniformityCheck', key_add=key2, name=name)
    # inspectContrast_HSV_2.cal(root=save_dir, key='V1', key_add=key2, name=name)
    quit()



img = img_read(os.path.join(path,name))
img_archive = copy.deepcopy(img)

roi_temp = None
# 创建窗口并显示图片
cv2.namedWindow('image',cv2.WINDOW_NORMAL)
cv2.imshow('image', img)


# 设置鼠标事件回调函数
cv2.setMouseCallback('image', draw_rectangle1)

while True:
    # if key == ord('q') or key == ord('Q'):
    if cv2.waitKey(1) & 0xFF == ord('q')or cv2.waitKey(1) & 0xFF == ord('Q'):
        if roi_temp is not None:
            cv2.namedWindow('ROI_Temp', cv2.WINDOW_NORMAL)
            cv2.setWindowProperty('ROI_Temp', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
            cv2.imshow('ROI_Temp', roi_temp)
            cv2.setMouseCallback('ROI_Temp', draw_rectangle2)
            while True:
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q'):
                    break
                elif key == ord('e')or key == ord('E'):
                    break
            cv2.destroyWindow('ROI_Temp')
    elif cv2.waitKey(1) & 0xFF == ord('e')or cv2.waitKey(1) & 0xFF == ord('E'):
        roi_end = roi_temp
        break

cv2.destroyAllWindows()

# print('A')


# ROI去边框
roi = roi_end[2:-2, 2:-2]
# roi = img[top_left_pt[1]+2:bottom_right_pt[1]-2, top_left_pt[0]+2:bottom_right_pt[0]-2]

# print('B')


# 在大图中寻找小图的匹配位置
result = cv2.matchTemplate(img_archive, roi, cv2.TM_CCOEFF_NORMED)
_, _, min_loc, max_loc = cv2.minMaxLoc(result)

# 获取小图的宽度和高度
roi_height, roi_width = roi.shape[:2]

# 计算小图的左上角和右下角坐标
top_left_pt = max_loc
bottom_right_pt = (max_loc[0] + roi_width - 1 , max_loc[1] + roi_height - 1)


# 绘制矩形框
cv2.rectangle(img_archive, top_left_pt, bottom_right_pt, (255, 255, 255), 5)
# 显示匹配结果
cv2.imshow("Match Result", img_archive)
cv2.waitKey(0)
cv2.destroyAllWindows()

# # 显示ROI
# cv2.imshow('ROI', roi)
# cv2.waitKey(0)
# # 释放窗口
# cv2.destroyAllWindows()

#通道拆分

channels = cv2.split(roi)
channel_B = channels[0]
channel_G = channels[1]
channel_R = channels[2]
channel_Gray = cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY)

merged_image = cv2.merge((channels[0], channels[1], channels[2], channel_Gray))

nameList = ['B','G','R','Gray']

#通道循环计算
for i in range(merged_image.shape[2]):

    if thresholdSegOption == 1 and singleChannelOption == 0:
        thresholdSegment.cal(merged_image[:, :, i], save_dir, name, nameList[i], top_left_pt, bottom_right_pt, threshold)

    if thresholdSegOption == 1 and singleChannelOption == 1:
        thresholdSegment.cal(merged_image[:, :, i], save_dir, name, nameList[i], top_left_pt, bottom_right_pt, singechannelthreshold[i])

    if histogramPeakContrastOption == 1:
        histogramPeakContrast.cal(merged_image[:, :, i], save_dir, name, nameList[i], top_left_pt, bottom_right_pt, RoiGain)

if singleROIGrayCountOption == 1:
    singleROIGrayCount.cal(roi, save_dir, name, top_left_pt, bottom_right_pt, )



if doubleROIContrastOption == 1:
    roi_process_path = doubleROIContrast.cal(roi, save_dir, name, top_left_pt, bottom_right_pt,roi_w1,roi_w2,roi_h1,roi_h2)
    # V2.6.0新增功能判定
    if doubleROI_HS_Contrast_1_Option == 1:
        doubleROI_HS_Contrast_1.cal(root=roi_process_path, name=name)

if lineRoiGrayCalOption == 1:
    lineRoiGray.cal(roi, save_dir, name, top_left_pt, bottom_right_pt)



if roiGetOption == 1:

    #建立裁图文件夹
    roi_save_dir = make_savedirs(save_dir,'roiGet')

    x1 = top_left_pt[0]
    y1 = top_left_pt[1]
    x2 = bottom_right_pt[0]
    y2 = bottom_right_pt[1]

    random.seed()
    roi_save_name ='ROI-XY1-' + str(x1) + '_' + str(y1) + 'XY2-' + str(x2) + '_' + str(y2)
    img_save(roi,roi_save_dir,roi_save_name+'.bmp')









