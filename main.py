"""
PDF Extractor Pro - Modern PDF page extraction tool
Built with PySide6 for a native, professional experience
"""
import sys
import logging
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from components.main_window import MainWindow


def setup_logging():
    """Configure application logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('pdf_extractor.log'),
            logging.StreamHandler()
        ]
    )


def main():
    """Main application entry point"""
    # Set up logging
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("Starting PDF Extractor Pro")
    
    # Create Qt application
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("PDF Extractor Pro")
    app.setOrganizationName("PDFTools")
    app.setOrganizationDomain("pdftools.local")
    
    # High DPI scaling is automatic in PySide6/Qt6
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run application
    logger.info("Application started successfully")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
