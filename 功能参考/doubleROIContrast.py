import os
import numpy as np
import cv2
# import pandas as pd
import csv

# 存图
def img_save(Img_save,file_path,file_name):
    save_path = os.path.join(file_path,file_name)
    cv2.imencode('.bmp',Img_save)[1].tofile(save_path)

def make_savedirs(base_dir,dir_name):
    path=os.path.join(base_dir,dir_name)
    if not os.path.exists(path):
        os.makedirs(path)
    return path

def cal(img,save_dir,Imgname,top_left_pt,bottom_right_pt,roi_w1,roi_w2,roi_h1,roi_h2):

    img_temp = img.copy()

    # 创建全屏窗口
    cv2.namedWindow("image", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("image", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    # 显示图片
    cv2.imshow("image", img)

    # 鼠标点击事件的回调函数
    def mouse_callback(event, x, y, flags, param):
        nonlocal roi1, roi2, get_roi1, get_roi2

        if event == cv2.EVENT_LBUTTONDOWN:
            if not get_roi1:
                # 获取ROI1
                roi1 = img[y - roi_h1:y + roi_h2, x - roi_w1:x + roi_w2]
                get_roi1 = True
                # 处理ROI1
                # ...
        if event == cv2.EVENT_RBUTTONDOWN:
            if get_roi1 and not get_roi2:
                # 获取ROI2
                roi2 = img[y - roi_h1:y + roi_h2, x - roi_w1:x + roi_w2]
                get_roi2 = True
                # 处理ROI2
                # ...

    # 初始化roi1和roi2
    roi1 = None
    roi2 = None
    get_roi1 = False
    get_roi2 = False

    # 设置鼠标点击事件的回调函数
    cv2.setMouseCallback("image", mouse_callback)

    # 循环处理鼠标事件，直到按下键盘上的Q和E键并且获取到ROI1和ROI2
    while True:
        cv2.imshow("image", img)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == ord('Q'):
            if not get_roi1 or not get_roi2:
                continue
            else:
                break
        if key == ord('e') or key == ord('E'):
            if not get_roi1 or get_roi2:
                continue
            else:
                break

    # 销毁窗口
    cv2.destroyAllWindows()


    #V3.1
    # roi1_find = roi1.copy()
    # roi2_find = roi2.copy()
    # 在小图中寻找ROI的匹配位置
    result1 = cv2.matchTemplate(img_temp, roi1, cv2.TM_CCOEFF_NORMED)
    _, _, min_loc1, max_loc1 = cv2.minMaxLoc(result1)
    result2 = cv2.matchTemplate(img_temp, roi2, cv2.TM_CCOEFF_NORMED)
    _, _, min_loc2, max_loc2 = cv2.minMaxLoc(result2)
    # 获取ROI的宽度和高度
    roi_height1, roi_width1 = roi1.shape[:2]
    roi_height2, roi_width2 = roi2.shape[:2]
    # 计算ROI的左上角和右下角坐标
    top_left_pt1 = max_loc1
    bottom_right_pt1 = (max_loc1[0] + roi_width1 - 1, max_loc1[1] + roi_height1 - 1)
    top_left_pt2 = max_loc2
    bottom_right_pt2 = (max_loc2[0] + roi_width2 - 1, max_loc2[1] + roi_height2 - 1)
    # 绘制矩形框
    cv2.rectangle(img_temp, top_left_pt1, bottom_right_pt1, (255, 255, 255), 1)
    cv2.rectangle(img_temp, top_left_pt2, bottom_right_pt2, (255, 0, 255), 1)
    # 显示匹配结果
    cv2.imshow("ROI Match Result", img_temp)
    cv2.waitKey(0)
    cv2.destroyAllWindows()





    gray_image_ROI1 = cv2.cvtColor(roi1, cv2.COLOR_BGR2GRAY)
    gray_image_ROI1_Ave = np.mean(gray_image_ROI1)
    gray_image_ROI2 = cv2.cvtColor(roi2, cv2.COLOR_BGR2GRAY)
    gray_image_ROI2_Ave = np.mean(gray_image_ROI2)
    # 计算均值差
    mean_diff = abs(gray_image_ROI1_Ave - gray_image_ROI2_Ave)

    #计算单通道图像，源roi1，roi2彩图
    b_image_ROI1_ave = np.mean(roi1[:, :, 0])
    g_image_ROI1_ave = np.mean(roi1[:, :, 1])
    r_image_ROI1_ave = np.mean(roi1[:, :, 2])
    b_image_ROI2_ave = np.mean(roi2[:, :, 0])
    g_image_ROI2_ave = np.mean(roi2[:, :, 1])
    r_image_ROI2_ave = np.mean(roi2[:, :, 2])
    # 均值差
    b_diff = abs(b_image_ROI2_ave- b_image_ROI1_ave)
    g_diff = abs(g_image_ROI2_ave - g_image_ROI1_ave)
    r_diff = abs(r_image_ROI2_ave - r_image_ROI1_ave)




    # DATA = pd.DataFrame(
    #     columns=['ROI区域', '灰度均值'])
    # DATA.loc[len(DATA)] = ['ROI1', gray_image_ROI1_Ave]
    # DATA.loc[len(DATA)] = ['ROI2', gray_image_ROI2_Ave]
    # DATA.loc[len(DATA)] = ['对比度', mean_diff]

    x1 = top_left_pt[0]
    y1 = top_left_pt[1]
    x2 = bottom_right_pt[0]
    y2 = bottom_right_pt[1]

    save_dir_end = os.path.join(save_dir, '双ROI区域灰度均值与差异')
    process_path = make_savedirs(save_dir_end, 'inspectContrast-XY1-' + str(x1) + '_' + str(y1) + 'XY2-' + str(
        x2) + '_' + str(y2))

    ImgSaveName = str(os.path.splitext(Imgname)[0]) + '.bmp'
    img_save(img, process_path, 'Img-color' + ImgSaveName)
    img_save(img_temp, process_path, 'Img-color-mark' + ImgSaveName)
    img_save(roi1, process_path, 'ROI1-' + ImgSaveName)
    img_save(roi2, process_path, 'ROI2-' + ImgSaveName)
    img_save(gray_image_ROI1, process_path, 'ROI1-Gray-' + ImgSaveName)
    img_save(gray_image_ROI2, process_path, 'ROI2-Gray-' + ImgSaveName)

    # img_save(img, process_path, 'Img-color' + str(Imgname))
    # img_save(img_temp, process_path, 'Img-color-mark' + str(Imgname))
    # img_save(roi1, process_path, 'ROI1-' + str(Imgname))
    # img_save(roi2, process_path, 'ROI2-' + str(Imgname))
    # img_save(gray_image_ROI1, process_path, 'ROI1-Gray-' + str(Imgname))
    # img_save(gray_image_ROI2, process_path, 'ROI2-Gray-' + str(Imgname))

    # # DATA数据存储
    # DATA.to_csv(os.path.join(process_path, 'ROI区域对比度-data.csv'), index=True, header=True)

    # 数据整理
    # 建立最终数据文件夹并存储ROI数据
    Final_path = make_savedirs(save_dir, '最终数据文件夹')
    # 检查文件是否存在
    file_exists = os.path.isfile(os.path.join(Final_path, '双ROI区域灰度均值与差异数据整理.csv'))
    # 打开文件，如果不存在则新建
    with open(os.path.join(Final_path, '双ROI区域灰度均值与差异数据整理.csv'), 'a', newline='') as csvfile:
        writer = csv.writer(csvfile)
        # 如果文件不存在，则写入表头
        if not file_exists:
            writer.writerow(['图像位置', 'ROI1-B均值', 'ROI1-G均值' , 'ROI1-R均值' , 'ROI1-H均值',
                             'ROI2-B均值', 'ROI2-G均值', 'ROI2-R均值', 'ROI2-H均值',
                             'B-差值','G-差值','R-差值','H-差值'])

        # 写入数据
        writer.writerow(['XY2-'+str(x1)+'_'+str(y1)+'XY2-'+str(x2)+'_'+str(y2),b_image_ROI1_ave,g_image_ROI1_ave,r_image_ROI1_ave,gray_image_ROI1_Ave,
                         b_image_ROI2_ave,g_image_ROI2_ave,r_image_ROI2_ave,gray_image_ROI2_Ave,b_diff,g_diff,r_diff,mean_diff
                         ])

    return(process_path)

    print('A')
