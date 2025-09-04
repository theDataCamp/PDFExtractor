"""
Main window for PDF Extractor application
"""
import sys
from pathlib import Path
from typing import List, Optional

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QSlider, QLabel, QLineEdit, QScrollArea,
    QGridLayout, QFileDialog, QMessageBox, QProgressBar,
    QToolBar, QStatusBar, QGroupBox, QSpinBox, QComboBox,
    QSplitter, QListWidget, QListWidgetItem, QMenu
)
from PySide6.QtCore import Qt, QTimer, Signal, Slot, QSize
from PySide6.QtGui import QAction, QIcon, QKeySequence, QFont

from components.thumbnail_widget import ThumbnailWidget
from utils.pdf_manager import PDFManager
import config


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.pdf_manager = PDFManager()
        self.thumbnail_widgets: List[ThumbnailWidget] = []
        self.selected_pages: set = set()
        
        self.setup_ui()
        self.setup_connections()
        self.apply_styles()
    
    def setup_ui(self):
        """Set up the main window UI"""
        self.setWindowTitle(f"{config.APP_NAME} v{config.APP_VERSION}")
        self.setGeometry(100, 100, config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        self.setMinimumSize(config.MIN_WINDOW_WIDTH, config.MIN_WINDOW_HEIGHT)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(5)  # Reduce spacing
        main_layout.setContentsMargins(5, 5, 5, 5)  # Reduce margins
        
        # Create toolbar
        self.create_toolbar()
        
        # Create control panel
        self.create_control_panel(main_layout)
        
        # Create splitter for main content
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(5)
        
        # Create sidebar
        self.create_sidebar(splitter)
        
        # Create thumbnail area
        self.create_thumbnail_area(splitter)
        
        # Set splitter sizes (20% sidebar, 80% main area) and stretch factors
        splitter.setSizes([250, 950])
        splitter.setStretchFactor(0, 0)  # Sidebar doesn't stretch
        splitter.setStretchFactor(1, 1)  # Main area stretches
        
        main_layout.addWidget(splitter, 1)  # Add stretch factor to make splitter expand
        
        # Create status bar
        self.create_status_bar()
    
    def create_toolbar(self):
        """Create application toolbar"""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)
        
        # Load PDF action
        load_action = QAction("📁 Load PDF", self)
        load_action.setShortcut(QKeySequence.StandardKey.Open)
        load_action.setStatusTip("Load a PDF file")
        load_action.triggered.connect(self.load_pdf)
        toolbar.addAction(load_action)
        
        toolbar.addSeparator()
        
        # Save action
        save_action = QAction("💾 Extract Pages", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.setStatusTip("Extract selected pages")
        save_action.triggered.connect(self.save_pdf)
        toolbar.addAction(save_action)
        
        toolbar.addSeparator()
        
        # Select all action
        select_all_action = QAction("☑ Select All", self)
        select_all_action.setShortcut(QKeySequence.StandardKey.SelectAll)
        select_all_action.setStatusTip("Select all pages")
        select_all_action.triggered.connect(self.select_all_pages)
        toolbar.addAction(select_all_action)
        
        # Deselect all action
        deselect_all_action = QAction("☐ Deselect All", self)
        deselect_all_action.setShortcut(QKeySequence("Ctrl+Shift+A"))
        deselect_all_action.setStatusTip("Deselect all pages")
        deselect_all_action.triggered.connect(self.deselect_all_pages)
        toolbar.addAction(deselect_all_action)
        
        toolbar.addSeparator()
        
        # Invert selection action
        invert_action = QAction("🔄 Invert Selection", self)
        invert_action.setShortcut(QKeySequence("Ctrl+I"))
        invert_action.setStatusTip("Invert page selection")
        invert_action.triggered.connect(self.invert_selection)
        toolbar.addAction(invert_action)
    
    def create_control_panel(self, parent_layout):
        """Create the control panel with settings"""
        control_panel = QGroupBox("Controls")
        control_panel.setMaximumHeight(80)  # Limit height of control panel
        control_layout = QHBoxLayout()
        control_layout.setContentsMargins(10, 5, 10, 5)  # Reduce vertical margins
        
        # Thumbnail size controls
        size_label = QLabel("Size:")
        size_label.setMinimumWidth(35)
        control_layout.addWidget(size_label)
        
        self.size_slider = QSlider(Qt.Orientation.Horizontal)
        self.size_slider.setMinimum(config.MIN_THUMBNAIL_SIZE)
        self.size_slider.setMaximum(config.MAX_THUMBNAIL_SIZE)
        self.size_slider.setValue(config.DEFAULT_THUMBNAIL_SIZE)
        self.size_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.size_slider.setTickInterval(50)
        self.size_slider.setMaximumWidth(150)  # Limit slider width
        control_layout.addWidget(self.size_slider)
        
        self.size_label = QLabel(f"{config.DEFAULT_THUMBNAIL_SIZE}px")
        self.size_label.setMinimumWidth(50)
        control_layout.addWidget(self.size_label)
        
        control_layout.addSpacing(15)
        
        # Columns control
        columns_label = QLabel("Columns:")
        control_layout.addWidget(columns_label)
        
        self.columns_spin = QSpinBox()
        self.columns_spin.setMinimum(1)
        self.columns_spin.setMaximum(10)
        self.columns_spin.setValue(config.THUMBNAIL_COLUMNS)
        self.columns_spin.setMaximumWidth(60)
        control_layout.addWidget(self.columns_spin)
        
        control_layout.addSpacing(15)
        
        # Output filename
        output_label = QLabel("Output:")
        control_layout.addWidget(output_label)
        
        self.output_edit = QLineEdit(config.DEFAULT_OUTPUT_NAME)
        self.output_edit.setMaximumWidth(200)
        control_layout.addWidget(self.output_edit)
        
        control_layout.addStretch()
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMaximumWidth(200)
        control_layout.addWidget(self.progress_bar)
        
        control_panel.setLayout(control_layout)
        parent_layout.addWidget(control_panel)
    
    def create_sidebar(self, parent):
        """Create sidebar with PDF info and page list"""
        sidebar = QWidget()
        sidebar.setMinimumWidth(200)
        sidebar.setMaximumWidth(350)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(5, 5, 5, 5)
        
        # PDF Info section
        info_group = QGroupBox("PDF Information")
        info_group.setMaximumHeight(150)
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        self.info_labels = {
            'title': QLabel("Title: -"),
            'author': QLabel("Author: -"),
            'pages': QLabel("Pages: -"),
            'selected': QLabel("Selected: 0")
        }
        
        for label in self.info_labels.values():
            label.setWordWrap(True)
            info_layout.addWidget(label)
        
        info_group.setLayout(info_layout)
        sidebar_layout.addWidget(info_group)
        
        # Page list
        pages_group = QGroupBox("Page Selection")
        pages_layout = QVBoxLayout()
        
        # Quick selection buttons
        quick_buttons_layout = QHBoxLayout()
        
        self.select_even_btn = QPushButton("Even Pages")
        self.select_even_btn.clicked.connect(self.select_even_pages)
        quick_buttons_layout.addWidget(self.select_even_btn)
        
        self.select_odd_btn = QPushButton("Odd Pages")
        self.select_odd_btn.clicked.connect(self.select_odd_pages)
        quick_buttons_layout.addWidget(self.select_odd_btn)
        
        pages_layout.addLayout(quick_buttons_layout)
        
        # Page range selection
        range_layout = QHBoxLayout()
        range_layout.addWidget(QLabel("Range:"))
        
        self.range_start = QSpinBox()
        self.range_start.setMinimum(1)
        range_layout.addWidget(self.range_start)
        
        range_layout.addWidget(QLabel("to"))
        
        self.range_end = QSpinBox()
        self.range_end.setMinimum(1)
        range_layout.addWidget(self.range_end)
        
        self.select_range_btn = QPushButton("Select")
        self.select_range_btn.clicked.connect(self.select_range)
        range_layout.addWidget(self.select_range_btn)
        
        pages_layout.addLayout(range_layout)
        
        # Selected pages list
        self.selected_list = QListWidget()
        self.selected_list.setMaximumHeight(150)  # Reduce height
        pages_layout.addWidget(QLabel("Selected Pages:"))
        pages_layout.addWidget(self.selected_list)
        
        pages_group.setLayout(pages_layout)
        sidebar_layout.addWidget(pages_group)
        
        sidebar_layout.addStretch()
        parent.addWidget(sidebar)
    
    def create_thumbnail_area(self, parent):
        """Create scrollable area for thumbnails"""
        # Create container widget with border for visual emphasis
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create scroll area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        
        # Style the scroll area to make it more prominent
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: 2px solid #CCCCCC;
                border-radius: 5px;
                background-color: white;
            }
        """)
        
        # Create widget for thumbnails
        self.thumbnails_widget = QWidget()
        self.thumbnails_layout = QGridLayout(self.thumbnails_widget)
        self.thumbnails_layout.setSpacing(config.THUMBNAIL_PADDING)
        self.thumbnails_layout.setContentsMargins(10, 10, 10, 10)
        
        self.scroll_area.setWidget(self.thumbnails_widget)
        container_layout.addWidget(self.scroll_area)
        parent.addWidget(container)
    
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def setup_connections(self):
        """Set up signal connections"""
        # PDF Manager signals
        self.pdf_manager.pdf_loaded.connect(self.on_pdf_loaded)
        self.pdf_manager.pdf_saved.connect(self.on_pdf_saved)
        self.pdf_manager.thumbnails_generated.connect(self.on_thumbnails_generated)
        self.pdf_manager.progress_updated.connect(self.update_progress)
        self.pdf_manager.status_updated.connect(self.update_status)
        self.pdf_manager.error_occurred.connect(self.show_error)
        
        # UI signals
        self.size_slider.valueChanged.connect(self.on_size_changed)
        self.columns_spin.valueChanged.connect(self.reorganize_thumbnails)
    
    def apply_styles(self):
        """Apply custom styles to the main window"""
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: #F5F5F5;
            }}
            QGroupBox {{
                font-weight: bold;
                border: 2px solid #E0E0E0;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }}
            QPushButton {{
                background-color: {config.PRIMARY_COLOR};
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #1976D2;
            }}
            QPushButton:pressed {{
                background-color: #0D47A1;
            }}
            QProgressBar {{
                border: 2px solid #E0E0E0;
                border-radius: 5px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: {config.PRIMARY_COLOR};
                border-radius: 3px;
            }}
        """)
    
    @Slot()
    def load_pdf(self):
        """Load a PDF file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select PDF File",
            "",
            "PDF Files (*.pdf)"
        )
        
        if file_path:
            self.clear_thumbnails()
            self.selected_pages.clear()
            self.update_selected_list()
            self.progress_bar.setVisible(True)
            self.pdf_manager.load_pdf(file_path)
    
    @Slot(object)
    def on_pdf_loaded(self, result):
        """Handle PDF loaded event"""
        # Update PDF info
        info = self.pdf_manager.get_pdf_info()
        self.info_labels['title'].setText(f"Title: {info.get('title', 'Unknown')}")
        self.info_labels['author'].setText(f"Author: {info.get('author', 'Unknown')}")
        self.info_labels['pages'].setText(f"Pages: {info.get('pages', 0)}")
        
        # Update page range controls
        page_count = self.pdf_manager.get_page_count()
        self.range_start.setMaximum(page_count)
        self.range_end.setMaximum(page_count)
        self.range_end.setValue(page_count)
        
        # Generate thumbnails
        self.pdf_manager.generate_thumbnails(self.size_slider.value())
    
    @Slot(list)
    def on_thumbnails_generated(self, thumbnails):
        """Handle thumbnails generated event"""
        self.progress_bar.setVisible(False)
        self.display_thumbnails(thumbnails)
    
    def display_thumbnails(self, thumbnails):
        """Display thumbnails in the grid"""
        self.clear_thumbnails()
        
        columns = self.columns_spin.value()
        
        for i, thumbnail in enumerate(thumbnails):
            widget = ThumbnailWidget(i, thumbnail)
            widget.selected.connect(self.on_page_selected)
            widget.double_clicked.connect(self.preview_page)
            
            row = i // columns
            col = i % columns
            self.thumbnails_layout.addWidget(widget, row, col)
            self.thumbnail_widgets.append(widget)
    
    def clear_thumbnails(self):
        """Clear all thumbnail widgets"""
        for widget in self.thumbnail_widgets:
            widget.deleteLater()
        self.thumbnail_widgets.clear()
    
    @Slot(int, bool)
    def on_page_selected(self, page_index: int, selected: bool):
        """Handle page selection change"""
        if selected:
            self.selected_pages.add(page_index)
        else:
            self.selected_pages.discard(page_index)
        
        self.update_selected_list()
        self.info_labels['selected'].setText(f"Selected: {len(self.selected_pages)}")
    
    def update_selected_list(self):
        """Update the selected pages list"""
        self.selected_list.clear()
        for page in sorted(self.selected_pages):
            self.selected_list.addItem(f"Page {page + 1}")
    
    @Slot(int)
    def preview_page(self, page_index: int):
        """Preview a page (placeholder for future implementation)"""
        QMessageBox.information(
            self,
            "Page Preview",
            f"Preview for page {page_index + 1} would be shown here.\n"
            "This feature will be implemented in a future version."
        )
    
    @Slot()
    def save_pdf(self):
        """Save selected pages to a new PDF"""
        if not self.selected_pages:
            QMessageBox.warning(self, "No Selection", "Please select at least one page to extract.")
            return
        
        output_path = self.output_edit.text()
        if not output_path.endswith('.pdf'):
            output_path += '.pdf'
        
        # Ask for save location
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Extracted PDF",
            output_path,
            "PDF Files (*.pdf)"
        )
        
        if file_path:
            self.progress_bar.setVisible(True)
            self.pdf_manager.save_pdf(sorted(list(self.selected_pages)), file_path)
    
    @Slot(str)
    def on_pdf_saved(self, file_path):
        """Handle PDF saved event"""
        self.progress_bar.setVisible(False)
        QMessageBox.information(
            self,
            "Success",
            f"PDF pages extracted successfully!\nSaved to: {file_path}"
        )
    
    @Slot(int)
    def on_size_changed(self, value):
        """Handle thumbnail size change"""
        self.size_label.setText(f"{value}px")
        
        # Debounce the thumbnail regeneration
        if hasattr(self, '_size_timer'):
            self._size_timer.stop()
        
        self._size_timer = QTimer()
        self._size_timer.timeout.connect(lambda: self.regenerate_thumbnails(value))
        self._size_timer.setSingleShot(True)
        self._size_timer.start(500)  # Wait 500ms after slider stops moving
    
    def regenerate_thumbnails(self, size):
        """Regenerate thumbnails with new size"""
        if self.pdf_manager.pages:
            self.progress_bar.setVisible(True)
            self.pdf_manager.generate_thumbnails(size)
    
    @Slot(int)
    def reorganize_thumbnails(self, columns):
        """Reorganize thumbnails in new column layout"""
        for i, widget in enumerate(self.thumbnail_widgets):
            self.thumbnails_layout.removeWidget(widget)
            row = i // columns
            col = i % columns
            self.thumbnails_layout.addWidget(widget, row, col)
    
    @Slot()
    def select_all_pages(self):
        """Select all pages"""
        for widget in self.thumbnail_widgets:
            widget.set_selected(True)
    
    @Slot()
    def deselect_all_pages(self):
        """Deselect all pages"""
        for widget in self.thumbnail_widgets:
            widget.set_selected(False)
    
    @Slot()
    def invert_selection(self):
        """Invert page selection"""
        for widget in self.thumbnail_widgets:
            widget.set_selected(not widget.is_selected)
    
    @Slot()
    def select_even_pages(self):
        """Select only even-numbered pages"""
        for widget in self.thumbnail_widgets:
            widget.set_selected((widget.page_index + 1) % 2 == 0)
    
    @Slot()
    def select_odd_pages(self):
        """Select only odd-numbered pages"""
        for widget in self.thumbnail_widgets:
            widget.set_selected((widget.page_index + 1) % 2 == 1)
    
    @Slot()
    def select_range(self):
        """Select pages in specified range"""
        start = self.range_start.value() - 1
        end = self.range_end.value()
        
        for widget in self.thumbnail_widgets:
            widget.set_selected(start <= widget.page_index < end)
    
    @Slot(int)
    def update_progress(self, value):
        """Update progress bar"""
        self.progress_bar.setValue(value)
    
    @Slot(str)
    def update_status(self, message):
        """Update status bar message"""
        self.status_bar.showMessage(message)
    
    @Slot(str)
    def show_error(self, message):
        """Show error message"""
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "Error", message)
    
    def closeEvent(self, event):
        """Handle window close event"""
        self.pdf_manager.cleanup()
        event.accept()
