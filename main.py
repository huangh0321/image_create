#!/usr/bin/env python3
"""
四图同步操作桌面工具 - 程序入口

This module serves as the entry point for the image synchronization tool.
It creates the QApplication instance, initializes the main window, and handles program exit.
"""

import sys
from PyQt6.QtWidgets import QApplication
from src.main_window import ImageSyncTool


def main():
    """
    Main function to launch the application.
    """
    # Create QApplication instance
    app = QApplication(sys.argv)
    
    # Create and show main window
    window = ImageSyncTool()
    window.show()
    
    # Execute application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
