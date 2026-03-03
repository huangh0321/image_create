#!/usr/bin/env python3
"""
四图同步操作桌面工具 - 主窗口类

This module contains the main window class for the image synchronization tool.
It manages the overall layout, controls, and handles menu bar, tool bar, and status bar.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QFileDialog, QStatusBar, QMenuBar, QMenu
)
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt, QPointF
from .sync_graphics_view import SyncGraphicsView
from .utils import load_image


class ImageSyncTool(QMainWindow):
    """
    Main window class for the image synchronization tool.
    """
    
    def __init__(self):
        """
        Initialize the main window.
        """
        super().__init__()
        
        # Set window properties
        self.setWindowTitle("批量导入demo")
        self.resize(1200, 800)
        
        # Create central widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # Create main layout
        self.main_layout = QVBoxLayout(self.central_widget)
        
        # Create control panel
        self.control_panel = QHBoxLayout()
        self.main_layout.addLayout(self.control_panel)
        
        # Add load images button
        self.load_button = QPushButton("加载图片")
        self.load_button.clicked.connect(self.load_images)
        self.control_panel.addWidget(self.load_button)
        
        # Add start positioning button
        self.start_positioning_button = QPushButton("开始定位")
        self.start_positioning_button.clicked.connect(self.start_positioning)
        self.start_positioning_button.setEnabled(False)
        self.control_panel.addWidget(self.start_positioning_button)
        
        # Add positioning complete button
        self.positioning_complete_button = QPushButton("定位完成")
        self.positioning_complete_button.clicked.connect(self.positioning_complete)
        self.positioning_complete_button.setEnabled(False)
        self.control_panel.addWidget(self.positioning_complete_button)
        
        # Add start processing button
        self.start_processing_button = QPushButton("开始处理")
        self.start_processing_button.clicked.connect(self.start_processing)
        self.start_processing_button.setEnabled(False)
        self.control_panel.addWidget(self.start_processing_button)
        
        # Add status label
        self.status_label = QLabel("就绪")
        self.control_panel.addWidget(self.status_label)
        self.control_panel.addStretch()
        
        # Initialize state variables
        self.is_positioning = False
        self.is_processing = False
        self.positioning_marks = [None] * 4  # Store positioning marks for each view
        
        # Create image views layout
        self.views_layout = QHBoxLayout()
        self.main_layout.addLayout(self.views_layout)
        
        # Create sync graphics views
        self.views = []
        for i in range(4):
            view = SyncGraphicsView(self)
            self.views.append(view)
            self.views_layout.addWidget(view)
            
            # Connect sync signals
            view.zoom_changed.connect(self.sync_zoom)
            view.pan_changed.connect(self.sync_pan)
            view.mark_added.connect(self.sync_mark)
            # 确保信号槽连接正确
            view.a_mark_added.connect(self.sync_a_mark)
            view.b_mark_added.connect(self.sync_b_mark)
            print(f"已连接视图 {i} 的信号槽")
        
        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Initialize image data
        self.images = [None] * 4
        self.image_paths = [None] * 4  # To store original file paths
        self.image_info = None  # To store image dimensions and bit depth
    
    def create_menu_bar(self):
        """
        Create menu bar with file and edit options.
        """
        menu_bar = QMenuBar(self)
        self.setMenuBar(menu_bar)
        
        # File menu
        file_menu = QMenu("文件", self)
        menu_bar.addMenu(file_menu)
        
        open_action = QAction("打开图片", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.load_images)
        file_menu.addAction(open_action)
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = QMenu("编辑", self)
        menu_bar.addMenu(edit_menu)
        
        clear_marks_action = QAction("清除标记", self)
        clear_marks_action.triggered.connect(self.clear_all_marks)
        edit_menu.addAction(clear_marks_action)
    
    def load_images(self):
        """
        Load images from file dialog.
        """
        # Open file dialog
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFiles)
        file_dialog.setNameFilter("Image files (*.png *.jpg *.jpeg *.bmp)")
        
        if file_dialog.exec():
            file_paths = file_dialog.selectedFiles()
            
            # Limit to 4 images
            if len(file_paths) > 4:
                self.status_label.setText("最多只能加载4张图片")
                return
            
            # Load images and check consistency
            try:
                # Clear previous images
                for view in self.views:
                    view.clear_image()
                
                # Load first image to get reference info
                if file_paths:
                    first_image, info = load_image(file_paths[0])
                    self.image_info = info
                    self.images[0] = first_image
                    self.image_paths[0] = file_paths[0]
                    self.views[0].set_image(first_image)
                    
                    # Load remaining images and check consistency
                    for i, path in enumerate(file_paths[1:], 1):
                        image, info = load_image(path)
                        # Only check bit depth and channels, not pixel size
                        if info['bit_depth'] != self.image_info['bit_depth'] or info['channels'] != self.image_info['channels']:
                            self.status_label.setText("导入失败：所有图片必须具有相同的位深和通道数")
                            # Clear all images
                            for view in self.views:
                                view.clear_image()
                            self.images = [None] * 4
                            self.image_paths = [None] * 4
                            self.image_info = None
                            return
                        self.images[i] = image
                        self.image_paths[i] = path
                        self.views[i].set_image(image)
                    
                    self.status_label.setText(f"成功加载 {len(file_paths)} 张图片")
                    # Enable start positioning button if more than 1 image is loaded
                    if len(file_paths) > 1:
                        self.start_positioning_button.setEnabled(True)
                    else:
                        self.start_positioning_button.setEnabled(False)
                else:
                    self.status_label.setText("未选择图片")
                    self.start_positioning_button.setEnabled(False)
            except Exception as e:
                self.status_label.setText(f"加载失败：{str(e)}")
                self.start_positioning_button.setEnabled(False)
    
    def sync_zoom(self, zoom_factor, sender_view):
        """
        Sync zoom across all views.
        
        Args:
            zoom_factor: Zoom factor to apply
            sender_view: The view that initiated the zoom
        """
        for view in self.views:
            if view != sender_view:
                view.set_zoom(zoom_factor)
    
    def sync_pan(self, center_point, sender_view):
        """
        Sync pan across all views.
        
        Args:
            center_point: New center point in scene coordinates
            sender_view: The view that initiated the pan
        """
        for view in self.views:
            if view != sender_view:
                view.set_center(center_point)
    
    def sync_mark(self, mark_pos, mark_color, sender_view):
        """
        Sync mark across all views.
        
        Args:
            mark_pos: Mark position in scene coordinates
            mark_color: Mark color
            sender_view: The view that initiated the mark
        """
        for view in self.views:
            if view != sender_view:
                view.add_mark(mark_pos, mark_color)
    
    def sync_a_mark(self, mark_pos, sender_view):
        """
        Sync A mark across all views with calibration.
        
        Args:
            mark_pos: Mark position in scene coordinates
            sender_view: The view that initiated the mark
        """
        try:
            print(f"接收到A标记同步信号: {mark_pos}")
            sender_index = self.views.index(sender_view)
            print(f"发送者索引: {sender_index}")
            for i, view in enumerate(self.views):
                if view != sender_view:
                    print(f"同步到视图 {i}")
                    # Apply calibration if positioning is complete
                    calibrated_pos = self.calibrate_position(mark_pos, sender_index, i)
                    print(f"校准后位置: {calibrated_pos}")
                    # Set is_sync=True to avoid infinite recursion
                    view.add_a_mark(calibrated_pos, is_sync=True)
        except Exception as e:
            print(f"同步A标记失败: {str(e)}")
    
    def sync_b_mark(self, mark_pos, sender_view):
        """
        Sync B mark across all views with calibration.
        
        Args:
            mark_pos: Mark position in scene coordinates
            sender_view: The view that initiated the mark
        """
        try:
            print(f"接收到B标记同步信号: {mark_pos}")
            sender_index = self.views.index(sender_view)
            print(f"发送者索引: {sender_index}")
            for i, view in enumerate(self.views):
                if view != sender_view:
                    print(f"同步到视图 {i}")
                    # Apply calibration if positioning is complete
                    calibrated_pos = self.calibrate_position(mark_pos, sender_index, i)
                    print(f"校准后位置: {calibrated_pos}")
                    # Set is_sync=True to avoid infinite recursion
                    view.add_b_mark(calibrated_pos, is_sync=True)
        except Exception as e:
            print(f"同步B标记失败: {str(e)}")
    
    def calibrate_position(self, pos, from_view_index, to_view_index):
        """
        Calibrate position based on positioning marks.
        
        Args:
            pos: Position in the source view
            from_view_index: Index of the source view
            to_view_index: Index of the target view
            
        Returns:
            QPointF: Calibrated position in the target view
        """
        # Get positioning marks for both views
        from_pos = self.positioning_marks[from_view_index]
        to_pos = self.positioning_marks[to_view_index]
        
        if from_pos and to_pos:
            # Calculate offset between positioning marks
            offset_x = to_pos.x() - from_pos.x()
            offset_y = to_pos.y() - from_pos.y()
            
            # Apply offset to the position
            return QPointF(pos.x() + offset_x, pos.y() + offset_y)
        else:
            # If no positioning marks, return original position
            return pos
    
    def clear_all_marks(self):
        """
        Clear all marks from all views.
        """
        for view in self.views:
            view.clear_marks()
        self.status_label.setText("已清除所有标记")
    
    def start_positioning(self):
        """
        Start the positioning process.
        """
        self.is_positioning = True
        self.status_label.setText("进入定位模式：按T键在各图片上添加定位标记（基于鼠标当前位置）")
        # Disable other buttons during positioning
        self.load_button.setEnabled(False)
        self.start_positioning_button.setEnabled(False)
        self.positioning_complete_button.setEnabled(True)
        self.start_processing_button.setEnabled(False)
        
        # Clear existing positioning marks and reset for new positioning
        for view in self.views:
            # Clear all marks including positioning mark
            view.clear_marks()
        
        # Reset positioning marks list
        self.positioning_marks = [None] * 4
    
    def positioning_complete(self):
        """
        Complete the positioning process.
        """
        self.is_positioning = False
        
        # Perform image calibration based on positioning marks
        # TODO: Implement actual calibration logic
        # For now, we'll just hide the positioning marks
        for view in self.views:
            if view.positioning_mark:
                view.positioning_mark.setVisible(False)
        
        self.status_label.setText("定位完成：现在可以添加A/B标记")
        # Enable processing button
        self.positioning_complete_button.setEnabled(False)
        self.start_processing_button.setEnabled(True)
    
    def start_processing(self):
        """
        Start the processing process.
        """
        self.is_processing = True
        self.status_label.setText("开始处理...")
        
        try:
            # Import required modules
            import os
            import sys
            import cv2
            import numpy as np
            
            # Create result directory in the same directory as the executable
            # Get the directory of the executable file
            exe_dir = os.path.dirname(os.path.abspath(sys.executable))
            result_dir = os.path.join(exe_dir, "result")
            if not os.path.exists(result_dir):
                os.makedirs(result_dir)
            
            # Process each image
            for i, view in enumerate(self.views):
                if view.image_item:
                    # Get image from view
                    pixmap = view.image_item.pixmap()
                    
                    # Convert QPixmap to OpenCV image
                    from PyQt6.QtGui import QImage
                    qimage = pixmap.toImage()
                    width = qimage.width()
                    height = qimage.height()
                    
                    # Convert QImage to numpy array
                    buffer = qimage.bits().asarray(width * height * 4)
                    img = np.frombuffer(buffer, dtype=np.uint8).reshape((height, width, 4))
                    
                    # Manually reorder channels
                    # QImage is BGRA (Blue, Green, Red, Alpha)
                    # Convert to RGB format (Red, Green, Blue)
                    img = img[:, :, [2, 1, 0]]  # Swap B and R channels to get RGB
                    
                    # Get A and B marks
                    a_marks = []
                    b_marks = []
                    
                    print(f"View {i} a_marks count: {len(view.a_marks)}")
                    print(f"View {i} b_marks count: {len(view.b_marks)}")
                    
                    # Extract A marks (square marks)
                    for mark in view.a_marks:
                        # Get mark position
                        rect = mark.rect()
                        center_x = rect.x() + rect.width() / 2
                        center_y = rect.y() + rect.height() / 2
                        a_marks.append((center_x, center_y))
                    
                    # Extract B marks (circle marks)
                    for mark in view.b_marks:
                        # Get mark position
                        rect = mark.rect()
                        center_x = rect.x() + rect.width() / 2
                        center_y = rect.y() + rect.height() / 2
                        b_marks.append((center_x, center_y))
                    
                    print(f"Extracted A marks: {len(a_marks)}")
                    print(f"Extracted B marks: {len(b_marks)}")
                    
                    if a_marks and b_marks:
                        # Get image name from original file path
                        img_name = f"image_{i}"
                        # Try to get the actual image name if available
                        if i < len(self.image_paths) and self.image_paths[i]:
                            # Extract filename without extension
                            import os
                            img_name = os.path.splitext(os.path.basename(self.image_paths[i]))[0]
                        
                        # Create save directory with image name
                        save_dir = os.path.join(result_dir, img_name)
                        if not os.path.exists(save_dir):
                            os.makedirs(save_dir)
                        
                        # Create ROI1 from A marks (5x5 pixels)
                        roi_size = 5
                        roi1_list = []
                        print(f"Processing A marks: {len(a_marks)} marks")
                        for j, (x, y) in enumerate(a_marks):
                            x = int(x)
                            y = int(y)
                            half_size = roi_size // 2
                            # Ensure ROI is within image bounds
                            x1 = max(0, x - half_size)
                            y1 = max(0, y - half_size)
                            x2 = min(width, x + half_size + 1)
                            y2 = min(height, y + half_size + 1)
                            roi1 = img[y1:y2, x1:x2]
                            roi1_list.append(roi1)
                            # Save each ROI1
                            roi1_path = os.path.join(save_dir, f"roi1_{j+1}.bmp")
                            print(f"Saving ROI1 {j+1} to: {roi1_path}")
                            # Use cv2.imencode to save with Chinese path support
                            try:
                                # Convert BGR to RGB before saving
                                roi1_rgb = cv2.cvtColor(roi1, cv2.COLOR_BGR2RGB)
                                cv2.imencode('.bmp', roi1_rgb)[1].tofile(roi1_path)
                                print(f"ROI1 {j+1} save success")
                            except Exception as e:
                                print(f"ROI1 {j+1} save failed: {e}")
                            
                            gray_roi1 = cv2.cvtColor(roi1, cv2.COLOR_BGR2GRAY)
                            gray_roi1_path = os.path.join(save_dir, f"roi1_{j+1}_gray.bmp")
                            print(f"Saving ROI1 {j+1} gray to: {gray_roi1_path}")
                            try:
                                cv2.imencode('.bmp', gray_roi1)[1].tofile(gray_roi1_path)
                                print(f"ROI1 {j+1} gray save success")
                            except Exception as e:
                                print(f"ROI1 {j+1} gray save failed: {e}")
                        
                        # Create ROI2 from B marks (5x5 pixels)
                        roi2_list = []
                        print(f"Processing B marks: {len(b_marks)} marks")
                        for j, (x, y) in enumerate(b_marks):
                            x = int(x)
                            y = int(y)
                            half_size = roi_size // 2
                            # Ensure ROI is within image bounds
                            x1 = max(0, x - half_size)
                            y1 = max(0, y - half_size)
                            x2 = min(width, x + half_size + 1)
                            y2 = min(height, y + half_size + 1)
                            roi2 = img[y1:y2, x1:x2]
                            roi2_list.append(roi2)
                            # Save each ROI2
                            roi2_path = os.path.join(save_dir, f"roi2_{j+1}.bmp")
                            print(f"Saving ROI2 {j+1} to: {roi2_path}")
                            try:
                                # Convert BGR to RGB before saving
                                roi2_rgb = cv2.cvtColor(roi2, cv2.COLOR_BGR2RGB)
                                cv2.imencode('.bmp', roi2_rgb)[1].tofile(roi2_path)
                                print(f"ROI2 {j+1} save success")
                            except Exception as e:
                                print(f"ROI2 {j+1} save failed: {e}")
                            
                            gray_roi2 = cv2.cvtColor(roi2, cv2.COLOR_BGR2GRAY)
                            gray_roi2_path = os.path.join(save_dir, f"roi2_{j+1}_gray.bmp")
                            print(f"Saving ROI2 {j+1} gray to: {gray_roi2_path}")
                            try:
                                cv2.imencode('.bmp', gray_roi2)[1].tofile(gray_roi2_path)
                                print(f"ROI2 {j+1} gray save success")
                            except Exception as e:
                                print(f"ROI2 {j+1} gray save failed: {e}")
                        
                        # Merge ROIs - stitch all sub-ROIs into a single ROI
                        if roi1_list and roi2_list:
                            # Stitch all ROI1s into a single image
                            def stitch_rois(rois):
                                """Stitch multiple ROIs into a single image in a row"""
                                if not rois:
                                    return None
                                
                                # Get ROI height from first ROI
                                roi_height = rois[0].shape[0]
                                
                                # Calculate total width by summing actual widths of all ROIs
                                total_width = 0
                                roi_widths = []
                                for roi in rois:
                                    roi_widths.append(roi.shape[1])
                                    total_width += roi.shape[1]
                                
                                # Determine number of channels
                                if len(rois[0].shape) == 3:
                                    # Color image
                                    canvas = np.zeros((roi_height, total_width, 3), dtype=rois[0].dtype)
                                else:
                                    # Grayscale image
                                    canvas = np.zeros((roi_height, total_width), dtype=rois[0].dtype)
                                
                                # Place ROIs on canvas in a single row
                                current_x = 0
                                for i, roi in enumerate(rois):
                                    roi_width = roi.shape[1]
                                    x_start = current_x
                                    x_end = x_start + roi_width
                                    canvas[:, x_start:x_end] = roi
                                    current_x = x_end
                                
                                return canvas
                            
                            # Stitch ROI1s and ROI2s
                            roi1 = stitch_rois(roi1_list)
                            roi2 = stitch_rois(roi2_list)
                            
                            # Save stitched ROIs
                            roi1_stitched_path = os.path.join(save_dir, "roi1_stitched.bmp")
                            try:
                                roi1_rgb = cv2.cvtColor(roi1, cv2.COLOR_BGR2RGB)
                                cv2.imencode('.bmp', roi1_rgb)[1].tofile(roi1_stitched_path)
                                print(f"Stitched ROI1 saved to: {roi1_stitched_path}")
                            except Exception as e:
                                print(f"Failed to save stitched ROI1: {e}")
                            
                            roi2_stitched_path = os.path.join(save_dir, "roi2_stitched.bmp")
                            try:
                                roi2_rgb = cv2.cvtColor(roi2, cv2.COLOR_BGR2RGB)
                                cv2.imencode('.bmp', roi2_rgb)[1].tofile(roi2_stitched_path)
                                print(f"Stitched ROI2 saved to: {roi2_stitched_path}")
                            except Exception as e:
                                print(f"Failed to save stitched ROI2: {e}")
                            
                            # Calculate ROI statistics
                            gray_roi1 = cv2.cvtColor(roi1, cv2.COLOR_BGR2GRAY)
                            gray_roi2 = cv2.cvtColor(roi2, cv2.COLOR_BGR2GRAY)
                            
                            # Calculate means
                            mean_roi1 = np.mean(gray_roi1)
                            mean_roi2 = np.mean(gray_roi2)
                            mean_diff = abs(mean_roi1 - mean_roi2)
                            
                            # Calculate RGB means
                            # Check the actual channel order by printing a small sample
                            if j == 0:  # Only print for the first ROI
                                print(f"First few pixels of ROI1: {roi1[:2, :2]}")
                            
                            # Force correct channel order: BGR to RGB
                            # Extract channels and reorder
                            b_roi1 = np.mean(roi1[:, :, 0])
                            g_roi1 = np.mean(roi1[:, :, 1])
                            r_roi1 = np.mean(roi1[:, :, 2])
                            b_roi2 = np.mean(roi2[:, :, 0])
                            g_roi2 = np.mean(roi2[:, :, 1])
                            r_roi2 = np.mean(roi2[:, :, 2])
                            
                            # Swap R and B to get correct RGB order
                            r_roi1, b_roi1 = b_roi1, r_roi1
                            r_roi2, b_roi2 = b_roi2, r_roi2
                            
                            # Print the corrected values for verification
                            print(f"ROI1 - R: {r_roi1}, G: {g_roi1}, B: {b_roi1}")
                            print(f"ROI2 - R: {r_roi2}, G: {g_roi2}, B: {b_roi2}")
                            
                            # Calculate RGB differences
                            b_diff = abs(b_roi2 - b_roi1)
                            g_diff = abs(g_roi2 - g_roi1)
                            r_diff = abs(r_roi2 - r_roi1)
                            
                            # Save original image
                            original_path = os.path.join(save_dir, "original.bmp")
                            print(f"Saving original image to: {original_path}")
                            try:
                                # Convert BGR to RGB before saving to BMP
                                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                                cv2.imencode('.bmp', img_rgb)[1].tofile(original_path)
                                print("Original image save success")
                            except Exception as e:
                                print(f"Original image save failed: {e}")
                            
                            # Calculate HSV statistics
                            # Convert ROIs to HSV
                            # ROI is in RGB format, so use COLOR_RGB2HSV
                            hsv_roi1 = cv2.cvtColor(roi1, cv2.COLOR_RGB2HSV)
                            hsv_roi2 = cv2.cvtColor(roi2, cv2.COLOR_RGB2HSV)
                            
                            # Calculate HSV means
                            h_roi1 = np.mean(hsv_roi1[:, :, 0])
                            s_roi1 = np.mean(hsv_roi1[:, :, 1])
                            v_roi1 = np.mean(hsv_roi1[:, :, 2])
                            h_roi2 = np.mean(hsv_roi2[:, :, 0])
                            s_roi2 = np.mean(hsv_roi2[:, :, 1])
                            v_roi2 = np.mean(hsv_roi2[:, :, 2])
                            
                            # Print HSV values for verification
                            print(f"ROI1 - H: {h_roi1}, S: {s_roi1}, V: {v_roi1}")
                            print(f"ROI2 - H: {h_roi2}, S: {s_roi2}, V: {v_roi2}")
                            
                            # Calculate HSV differences
                            h_diff = abs(h_roi2 - h_roi1)
                            s_diff = abs(s_roi2 - s_roi1)
                            v_diff = abs(v_roi2 - v_roi1)
                            
                            # K-means clustering for HS centroid analysis (matching reference code)
                            try:
                                from sklearn.cluster import KMeans
                                import csv
                                
                                # Get BGR values from ROIs (same as reference code)
                                roi1_bgr_flat = roi1.reshape(-1, 3)
                                roi2_bgr_flat = roi2.reshape(-1, 3)
                                
                                # Convert RGB to HSV for each pixel (ROI is in RGB format)
                                def bgr2hsv(rgb_data):
                                    hs_list = []
                                    for i in rgb_data:
                                        # Convert RGB to HSV
                                        rgb_temp = np.uint8([[[i[0], i[1], i[2]]]])
                                        hsv_temp = cv2.cvtColor(rgb_temp, cv2.COLOR_RGB2HSV)
                                        h_temp = hsv_temp[0][0][0]
                                        s_temp = hsv_temp[0][0][1]
                                        hs_list.append((h_temp, s_temp))
                                    return hs_list
                                
                                # Get HS values (same as reference code)
                                hs_roi1 = bgr2hsv(roi1_bgr_flat)
                                hs_roi2 = bgr2hsv(roi2_bgr_flat)
                                
                                # Convert H to radians for circular distance (same as reference code)
                                theta_roi1 = np.array([np.deg2rad(point[0] * 2) for point in hs_roi1])
                                r_roi1 = np.array([point[1] for point in hs_roi1])
                                theta_roi2 = np.array([np.deg2rad(point[0] * 2) for point in hs_roi2])
                                r_roi2 = np.array([point[1] for point in hs_roi2])
                                
                                # Convert to Cartesian coordinates (same as reference code)
                                x_roi1 = r_roi1 * np.cos(theta_roi1)
                                y_roi1 = r_roi1 * np.sin(theta_roi1)
                                x_roi2 = r_roi2 * np.cos(theta_roi2)
                                y_roi2 = r_roi2 * np.sin(theta_roi2)
                                
                                # Create data matrices (same as reference code)
                                data_roi1 = np.column_stack((x_roi1, y_roi1))
                                data_roi2 = np.column_stack((x_roi2, y_roi2))
                                
                                # K-means clustering to find centroid (same as reference code)
                                kmeans1 = KMeans(n_clusters=1, random_state=42)
                                kmeans1.fit(data_roi1)
                                centroid1 = kmeans1.cluster_centers_[0]
                                
                                kmeans2 = KMeans(n_clusters=1, random_state=42)
                                kmeans2.fit(data_roi2)
                                centroid2 = kmeans2.cluster_centers_[0]
                                
                                # Convert centroid back to polar coordinates (same as reference code)
                                centroid1_theta = np.arctan2(centroid1[1], centroid1[0])
                                centroid1_r = np.sqrt(centroid1[0]**2 + centroid1[1]**2)
                                centroid2_theta = np.arctan2(centroid2[1], centroid2[0])
                                centroid2_r = np.sqrt(centroid2[0]**2 + centroid2[1]**2)
                                
                                # Convert back to HSV (same as reference code)
                                centroid1_h = np.rad2deg(centroid1_theta) / 2
                                centroid1_s = centroid1_r
                                centroid2_h = np.rad2deg(centroid2_theta) / 2
                                centroid2_s = centroid2_r
                                
                                # 确保H值在0-180范围内
                                centroid1_h = (centroid1_h + 180) % 180
                                centroid2_h = (centroid2_h + 180) % 180
                                
                                # Calculate Euclidean distance between centroids
                                distance = np.sqrt(centroid1_r**2 + centroid2_r**2 - 2 * centroid1_r * centroid2_r * np.cos(centroid1_theta - centroid2_theta))
                                
                                # Save HSV centroid results
                                hsv_centroid_path = os.path.join(save_dir, "hsv_centroid_results.csv")
                                with open(hsv_centroid_path, 'w', newline='') as csvfile:
                                    writer = csv.writer(csvfile)
                                    writer.writerow(['ROI1 Centroid H', 'ROI1 Centroid S', 'ROI2 Centroid H', 'ROI2 Centroid S', 'Euclidean Distance'])
                                    writer.writerow([centroid1_h, centroid1_s, centroid2_h, centroid2_s, distance])
                                
                                # Create and save polar scatter plot
                                try:
                                    import matplotlib.pyplot as plt
                                    import matplotlib
                                    import matplotlib.colors as mcolors
                                    matplotlib.use('Agg')  # Non-interactive backend
                                    
                                    # Create figure
                                    fig = plt.figure(figsize=(10, 8))
                                    ax = fig.add_subplot(111, projection='polar')
                                    
                                    # Get BGR values from ROI1 (same as reference code)
                                    roi1_bgr_flat = roi1.reshape(-1, 3)
                                    # Get BGR values from ROI2
                                    roi2_bgr_flat = roi2.reshape(-1, 3)
                                    
                                    # Combine BGR values (same as reference code)
                                    printROI_bgr = np.concatenate((roi1_bgr_flat, roi2_bgr_flat), axis=0)
                                    
                                    # ROI is already in RGB format, no need to convert
                                    colors_rgb = printROI_bgr
                                    # Create color strings
                                    color_strings = [mcolors.rgb2hex(c / 255) for c in colors_rgb]
                                    
                                    # Get HSV values for scatter plot (same as reference code and K-means)
                                    # Use the same bgr2hsv function as K-means to ensure consistency
                                    def bgr2hsv(rgb_data):
                                        hs_list = []
                                        for i in rgb_data:
                                            # Convert RGB to HSV
                                            rgb_temp = np.uint8([[[i[0], i[1], i[2]]]])
                                            hsv_temp = cv2.cvtColor(rgb_temp, cv2.COLOR_RGB2HSV)
                                            h_temp = hsv_temp[0][0][0]
                                            s_temp = hsv_temp[0][0][1]
                                            hs_list.append((h_temp, s_temp))
                                        return hs_list
                                    
                                    # Get HS values using the same method as K-means
                                    hs_roi1 = bgr2hsv(roi1_bgr_flat)
                                    hs_roi2 = bgr2hsv(roi2_bgr_flat)
                                    
                                    # Combine HS values (same as reference code)
                                    printROI_hs = hs_roi1 + hs_roi2
                                    
                                    # Convert H to radians for circular distance (same as reference code)
                                    theta = [np.deg2rad(point[0] * 2) for point in printROI_hs]
                                    r = [point[1] for point in printROI_hs]
                                    
                                    # Plot points with their actual colors (same as reference code)
                                    for i in range(len(theta)):
                                        ax.scatter(theta[i], r[i], c=color_strings[i])
                                    
                                    # Plot centroids (same as reference code)
                                    ax.scatter([centroid1_theta], [centroid1_r], c='black', marker='p', linewidth=3, alpha=0.5, label='ROI1 Centroid')
                                    ax.scatter([centroid2_theta], [centroid2_r], c='black', marker='p', linewidth=3, alpha=0.5, label='ROI2 Centroid')
                                    
                                    # Draw line between centroids (same as reference code)
                                    plt.polar([centroid1_theta, centroid2_theta], [centroid1_r, centroid2_r], linestyle='dashed', color='black')
                                    
                                    # Add distance annotation
                                    mid_theta = (centroid1_theta + centroid2_theta) / 2
                                    mid_r = (centroid1_r + centroid2_r) / 2
                                    ax.annotate(f'Distance: {distance:.2f}', xy=(mid_theta, mid_r), 
                                                xytext=(mid_theta + 0.1, mid_r + 0.1),
                                                arrowprops=dict(facecolor='black', shrink=0.05))
                                    
                                    # Set labels and title (same as reference code)
                                    ax.set_title('HS Color Space Scatter Plot', fontsize=14)
                                    ax.set_ylabel('Saturation', fontsize=12)
                                    ax.set_theta_zero_location("E")  # Set east as zero
                                    ax.set_theta_direction(-1)  # Counterclockwise direction
                                    ax.set_rlim(0, 255)  # Set saturation range to 0-255
                                    ax.legend()
                                    
                                    # Save plot
                                    plot_path = os.path.join(save_dir, "hs_scatter_plot.png")
                                    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
                                    plt.close()
                                except ImportError:
                                    print("matplotlib not installed, skipping scatter plot")
                                except Exception as e:
                                    print(f"Scatter plot creation failed: {str(e)}")
                            except ImportError:
                                # If sklearn is not installed, skip K-means analysis
                                print("scikit-learn not installed, skipping K-means analysis")
                            except Exception as e:
                                print(f"K-means analysis failed: {str(e)}")
                            
                            # Save results to CSV
                            import csv
                            csv_path = os.path.join(result_dir, "results.csv")
                            file_exists = os.path.isfile(csv_path)
                            
                            with open(csv_path, 'a', newline='') as csvfile:
                                writer = csv.writer(csvfile)
                                if not file_exists:
                                    writer.writerow(['Image', 'ROI1 Mean', 'ROI2 Mean', 'Mean Diff', 
                                                  'ROI1 B', 'ROI1 G', 'ROI1 R', 
                                                  'ROI2 B', 'ROI2 G', 'ROI2 R', 
                                                  'B Diff', 'G Diff', 'R Diff',
                                                  'ROI1 H', 'ROI1 S', 'ROI1 V',
                                                  'ROI2 H', 'ROI2 S', 'ROI2 V',
                                                  'H Diff', 'S Diff', 'V Diff'])
                                writer.writerow([img_name, mean_roi1, mean_roi2, mean_diff, 
                                              b_roi1, g_roi1, r_roi1, 
                                              b_roi2, g_roi2, r_roi2, 
                                              b_diff, g_diff, r_diff,
                                              h_roi1, s_roi1, v_roi1,
                                              h_roi2, s_roi2, v_roi2,
                                              h_diff, s_diff, v_diff])
            
            self.status_label.setText("处理完成！结果已保存到result文件夹")
        except Exception as e:
            self.status_label.setText(f"处理失败: {str(e)}")
            print(f"处理失败: {str(e)}")
        finally:
            self.is_processing = False
    
    def keyPressEvent(self, event):
        """
        Handle key press events.
        
        Args:
            event: QKeyEvent object
        """
        super().keyPressEvent(event)
        
        if self.is_positioning:
            # Handle T key for positioning
            if event.key() == Qt.Key.Key_T:
                # Find the active view (the one that has focus)
                for i, view in enumerate(self.views):
                    if view.hasFocus():
                        # Add positioning mark to this view
                        # Get mouse position in scene coordinates
                        mouse_pos = view.get_mouse_position()
                        view.add_positioning_mark(mouse_pos)
                        self.positioning_marks[i] = mouse_pos
                        self.status_label.setText(f"已在第{i+1}张图片上添加定位标记")
                        break
        else:
            # Handle Q and E keys for A and B marks
            if event.key() == Qt.Key.Key_Q:
                # Find the active view
                for i, view in enumerate(self.views):
                    if view.hasFocus():
                        print(f"在视图 {i} 上按Q键")
                        mouse_pos = view.get_mouse_position()
                        print(f"鼠标位置: {mouse_pos}")
                        view.add_a_mark(mouse_pos)
                        break
            elif event.key() == Qt.Key.Key_E:
                # Find the active view
                for i, view in enumerate(self.views):
                    if view.hasFocus():
                        print(f"在视图 {i} 上按E键")
                        mouse_pos = view.get_mouse_position()
                        print(f"鼠标位置: {mouse_pos}")
                        view.add_b_mark(mouse_pos)
                        break
