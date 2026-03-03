#!/usr/bin/env python3
"""
四图同步操作桌面工具 - 同步图形视图

This module contains the SyncGraphicsView class for the image synchronization tool.
It implements image display, zooming, panning, and marking functionality,
as well as handling synchronization logic and coordinate transformations.
"""

import math
from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsRectItem, QMenu
from PyQt6.QtCore import Qt, QPointF, pyqtSignal
from PyQt6.QtGui import QPixmap, QPen, QColor


class SyncGraphicsView(QGraphicsView):
    """
    Synchronized graphics view for displaying and interacting with images.
    """
    
    # Signals for synchronization
    zoom_changed = pyqtSignal(float, object)
    pan_changed = pyqtSignal(QPointF, object)
    mark_added = pyqtSignal(QPointF, QColor, object)
    a_mark_added = pyqtSignal(QPointF, object)
    b_mark_added = pyqtSignal(QPointF, object)
    
    def __init__(self, parent=None):
        """
        Initialize the synchronized graphics view.
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        
        # Create scene
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        
        # Set view properties
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        
        # Initialize variables
        self.image_item = None
        self.zoom_factor = 1.0
        self.marks = []
        self.mark_colors = [QColor(255, 0, 0), QColor(0, 0, 255), QColor(0, 255, 0), QColor(255, 255, 0)]
        self.mark_index = 0
        
        # New mark types
        self.positioning_mark = None  # Single positioning mark (star, red)
        self.a_marks = []  # A marks (square, max 4)
        self.b_marks = []  # B marks (circle, max 4)
        
        # Enable mouse tracking
        self.setMouseTracking(True)
        
        # Flags to prevent recursive signals
        self.is_syncing = False
    
    def set_image(self, pixmap):
        """
        Set the image to display.
        
        Args:
            pixmap: QPixmap object containing the image
        """
        # Clear scene
        self.scene.clear()
        self.marks = []
        self.mark_index = 0
        self.positioning_mark = None
        self.a_marks = []
        self.b_marks = []
        
        # Add image to scene
        self.image_item = self.scene.addPixmap(pixmap)
        self.scene.setSceneRect(self.image_item.boundingRect())
        
        # Reset zoom
        self.zoom_factor = 1.0
        self.resetTransform()
        
        # Fit image to view
        self.fitInView(self.image_item, Qt.AspectRatioMode.KeepAspectRatio)
    
    def clear_image(self):
        """
        Clear the image and marks.
        """
        self.scene.clear()
        self.image_item = None
        self.marks = []
        self.mark_index = 0
        self.positioning_mark = None
        self.a_marks = []
        self.b_marks = []
        self.zoom_factor = 1.0
    
    def wheelEvent(self, event):
        """
        Handle mouse wheel events for zooming (only with CTRL key).
        
        Args:
            event: QWheelEvent object
        """
        if self.is_syncing:
            return
        
        try:
            # Only zoom when CTRL key is pressed
            if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
                # Calculate zoom factor
                zoom_in_factor = 1.1
                zoom_out_factor = 1 / zoom_in_factor
                
                # Determine zoom direction
                if event.angleDelta().y() > 0:
                    zoom_factor = zoom_in_factor
                else:
                    zoom_factor = zoom_out_factor
                
                # Apply zoom
                self.scale(zoom_factor, zoom_factor)
                self.zoom_factor *= zoom_factor
                
                # Emit zoom changed signal
                self.zoom_changed.emit(self.zoom_factor, self)
        except Exception as e:
            print(f"缩放操作失败: {str(e)}")
    
    def mousePressEvent(self, event):
        """
        Handle mouse press events.
        
        Args:
            event: QMouseEvent object
        """
        if self.is_syncing:
            return
        
        try:
            if event.button() == Qt.MouseButton.MiddleButton and self.image_item:
                # Add mark at mouse position
                scene_pos = self.mapToScene(event.pos())
                self.add_mark(scene_pos)
            else:
                super().mousePressEvent(event)
        except Exception as e:
            print(f"鼠标按下事件处理失败: {str(e)}")
    
    def mouseMoveEvent(self, event):
        """
        Handle mouse move events for continuous panning.
        
        Args:
            event: QMouseEvent object
        """
        if self.is_syncing:
            return
        
        try:
            super().mouseMoveEvent(event)
            
            # Emit pan changed signal during dragging
            if self.image_item and self.dragMode() == QGraphicsView.DragMode.ScrollHandDrag:
                center = self.mapToScene(self.viewport().rect().center())
                self.pan_changed.emit(center, self)
        except Exception as e:
            print(f"鼠标移动事件处理失败: {str(e)}")
    
    def mouseReleaseEvent(self, event):
        """
        Handle mouse release events.
        
        Args:
            event: QMouseEvent object
        """
        if self.is_syncing:
            return
        
        try:
            super().mouseReleaseEvent(event)
            
            # Emit pan changed signal
            if self.image_item:
                center = self.mapToScene(self.viewport().rect().center())
                self.pan_changed.emit(center, self)
        except Exception as e:
            print(f"鼠标释放事件处理失败: {str(e)}")
    
    def add_mark(self, pos, color=None):
        """
        Add a mark at the specified position.
        
        Args:
            pos: Position in scene coordinates
            color: Optional color for the mark. If provided, it means this is a synchronized mark.
        """
        if not self.image_item or self.is_syncing:
            return
        
        try:
            # Determine mark color
            is_sync = color is not None
            if not is_sync:
                color = self.mark_colors[self.mark_index % len(self.mark_colors)]
                self.mark_index += 1
            
            # Create mark (square with 10x10 pixels)
            mark_size = 10
            mark = QGraphicsRectItem(
                pos.x() - mark_size/2, 
                pos.y() - mark_size/2, 
                mark_size, 
                mark_size
            )
            pen = QPen(color, 2)
            mark.setPen(pen)
            
            # Add mark to scene and list
            self.scene.addItem(mark)
            self.marks.append(mark)
            
            # Limit to 4 marks (remove oldest if more)
            if len(self.marks) > 4:
                oldest_mark = self.marks.pop(0)
                self.scene.removeItem(oldest_mark)
            
            # Emit mark added signal only if this is not a synchronized mark
            if not is_sync:
                self.mark_added.emit(pos, color, self)
        except Exception as e:
            print(f"添加标记失败: {str(e)}")
    
    def clear_marks(self):
        """
        Clear all marks.
        """
        if self.is_syncing:
            return
        
        try:
            # Clear regular marks
            for mark in self.marks:
                self.scene.removeItem(mark)
            self.marks = []
            self.mark_index = 0
            
            # Clear positioning mark
            if self.positioning_mark:
                self.scene.removeItem(self.positioning_mark)
                self.positioning_mark = None
            
            # Clear A marks
            for mark in self.a_marks:
                self.scene.removeItem(mark)
            self.a_marks = []
            
            # Clear B marks
            for mark in self.b_marks:
                self.scene.removeItem(mark)
            self.b_marks = []
        except Exception as e:
            print(f"清除标记失败: {str(e)}")
    
    def add_positioning_mark(self, pos):
        """
        Add a positioning mark (star, red, only one).
        
        Args:
            pos: Position in scene coordinates
        """
        if not self.image_item:
            return
        
        try:
            # Remove existing positioning mark if any
            if self.positioning_mark:
                self.scene.removeItem(self.positioning_mark)
            
            # Create star mark
            from PyQt6.QtWidgets import QGraphicsPolygonItem
            from PyQt6.QtGui import QPolygonF
            
            star_size = 15
            points = []
            for i in range(5):
                angle = 2 * 3.14159 * i / 5
                x = pos.x() + star_size * 0.9 * math.cos(angle)
                y = pos.y() + star_size * 0.9 * math.sin(angle)
                points.append(QPointF(x, y))
                
                angle += 3.14159 / 5
                x = pos.x() + star_size * 0.4 * math.cos(angle)
                y = pos.y() + star_size * 0.4 * math.sin(angle)
                points.append(QPointF(x, y))
            
            star = QGraphicsPolygonItem(QPolygonF(points))
            pen = QPen(QColor(255, 0, 0), 2)
            star.setPen(pen)
            star.setBrush(QColor(255, 0, 0, 100))
            
            # Add to scene
            self.scene.addItem(star)
            self.positioning_mark = star
        except Exception as e:
            print(f"添加定位标记失败: {str(e)}")
    
    def add_a_mark(self, pos, is_sync=False):
        """
        Add an A mark (square, max 4).
        
        Args:
            pos: Position in scene coordinates
            is_sync: Whether this is a synchronized mark (default: False)
        """
        if not self.image_item:
            return
        
        try:
            # Create square mark
            mark_size = 10
            mark = QGraphicsRectItem(
                pos.x() - mark_size/2, 
                pos.y() - mark_size/2, 
                mark_size, 
                mark_size
            )
            pen = QPen(QColor(0, 0, 255), 2)
            mark.setPen(pen)
            
            # Add to scene and list
            self.scene.addItem(mark)
            self.a_marks.append(mark)
            
            # Limit to 4 marks
            if len(self.a_marks) > 4:
                oldest_mark = self.a_marks.pop(0)
                self.scene.removeItem(oldest_mark)
            
            # Emit A mark added signal only if this is not a synchronized mark
            if not is_sync:
                print(f"发射A标记信号: {pos}")
                self.a_mark_added.emit(pos, self)
        except Exception as e:
            print(f"添加A标记失败: {str(e)}")
    
    def add_b_mark(self, pos, is_sync=False):
        """
        Add a B mark (circle, max 4).
        
        Args:
            pos: Position in scene coordinates
            is_sync: Whether this is a synchronized mark (default: False)
        """
        if not self.image_item:
            return
        
        try:
            # Create circle mark
            mark_size = 10
            from PyQt6.QtWidgets import QGraphicsEllipseItem
            mark = QGraphicsEllipseItem(
                pos.x() - mark_size/2, 
                pos.y() - mark_size/2, 
                mark_size, 
                mark_size
            )
            pen = QPen(QColor(0, 255, 0), 2)
            mark.setPen(pen)
            
            # Add to scene and list
            self.scene.addItem(mark)
            self.b_marks.append(mark)
            
            # Limit to 4 marks
            if len(self.b_marks) > 4:
                oldest_mark = self.b_marks.pop(0)
                self.scene.removeItem(oldest_mark)
            
            # Emit B mark added signal only if this is not a synchronized mark
            if not is_sync:
                print(f"发射B标记信号: {pos}")
                self.b_mark_added.emit(pos, self)
        except Exception as e:
            print(f"添加B标记失败: {str(e)}")
    
    def set_zoom(self, zoom_factor):
        """
        Set the zoom factor.
        
        Args:
            zoom_factor: Zoom factor to apply
        """
        if not self.image_item or self.is_syncing:
            return
        
        try:
            self.is_syncing = True
            # Reset and apply new zoom
            self.resetTransform()
            self.scale(zoom_factor, zoom_factor)
            self.zoom_factor = zoom_factor
        finally:
            self.is_syncing = False
    
    def set_center(self, center_point):
        """
        Set the center of the view.
        
        Args:
            center_point: New center point in scene coordinates
        """
        if not self.image_item or self.is_syncing:
            return
        
        try:
            self.is_syncing = True
            # Calculate viewport center in scene coordinates
            viewport_center = self.mapToScene(self.viewport().rect().center())
            
            # Calculate offset
            offset = center_point - viewport_center
            
            # Apply offset
            self.translate(offset.x(), offset.y())
        finally:
            self.is_syncing = False
    
    def contextMenuEvent(self, event):
        """
        Handle context menu events.
        
        Args:
            event: QContextMenuEvent object
        """
        if self.image_item:
            menu = QMenu(self)
            clear_marks_action = menu.addAction("清除标记")
            action = menu.exec(event.globalPos())
            
            if action == clear_marks_action:
                self.clear_marks()
        
        super().contextMenuEvent(event)
    
    def get_mouse_position(self):
        """
        Get the current mouse position in scene coordinates.
        
        Returns:
            QPointF: Mouse position in scene coordinates
        """
        # Get mouse position relative to the view
        mouse_pos = self.mapFromGlobal(self.cursor().pos())
        # Convert to scene coordinates
        scene_pos = self.mapToScene(mouse_pos)
        return scene_pos
