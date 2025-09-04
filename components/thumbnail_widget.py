"""
Custom thumbnail widget for displaying PDF pages
"""
from typing import Optional
from PIL import Image
from PIL.ImageQt import ImageQt

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QCheckBox, 
    QFrame, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QRect, Property
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont, QPen


class ThumbnailWidget(QFrame):
    """Custom widget for displaying a PDF page thumbnail with selection capability"""
    
    # Signals
    selected = Signal(int, bool)  # page_index, is_selected
    double_clicked = Signal(int)  # page_index
    
    def __init__(self, page_index: int, thumbnail: Image.Image, parent=None):
        super().__init__(parent)
        self.page_index = page_index
        self.thumbnail = thumbnail
        self.is_selected = False
        self._hover = False
        
        self.setup_ui()
        self.apply_styles()
        self.setup_animations()
    
    def setup_ui(self):
        """Set up the widget UI"""
        self.setFrameStyle(QFrame.Shape.Box)
        self.setFixedSize(self.thumbnail.width + 20, self.thumbnail.height + 60)
        
        # Main layout
        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Thumbnail label
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setScaledContents(False)
        
        # Convert PIL Image to QPixmap
        qimage = ImageQt(self.thumbnail)
        pixmap = QPixmap.fromImage(qimage)
        
        # Add page number overlay
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw page number badge
        badge_size = 30
        painter.setBrush(QColor(33, 150, 243, 200))  # Semi-transparent blue
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.drawEllipse(5, 5, badge_size, badge_size)
        
        # Draw page number text
        painter.setPen(Qt.GlobalColor.white)
        font = QFont("Arial", 12, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(5, 5, badge_size, badge_size, 
                        Qt.AlignmentFlag.AlignCenter, 
                        str(self.page_index + 1))
        painter.end()
        
        self.image_label.setPixmap(pixmap)
        
        # Selection checkbox
        self.checkbox = QCheckBox(f"Page {self.page_index + 1}")
        self.checkbox.setChecked(False)
        self.checkbox.stateChanged.connect(self.on_selection_changed)
        
        # Add widgets to layout
        layout.addWidget(self.image_label)
        layout.addWidget(self.checkbox, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Add drop shadow effect
        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(10)
        self.shadow.setXOffset(2)
        self.shadow.setYOffset(2)
        self.shadow.setColor(QColor(0, 0, 0, 50))
        self.setGraphicsEffect(self.shadow)
    
    def apply_styles(self):
        """Apply custom styles to the widget"""
        self.setStyleSheet("""
            ThumbnailWidget {
                background-color: white;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
            }
            ThumbnailWidget:hover {
                border: 2px solid #2196F3;
                background-color: #F5F5F5;
            }
            QCheckBox {
                font-size: 12px;
                color: #333;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
            QCheckBox::indicator:unchecked {
                border: 2px solid #999;
                background-color: white;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked {
                border: 2px solid #2196F3;
                background-color: #2196F3;
                border-radius: 3px;
            }
            QCheckBox::indicator:checked:after {
                content: "✓";
                color: white;
            }
        """)
    
    def setup_animations(self):
        """Set up hover animations"""
        self._opacity = 1.0
        self.animation = QPropertyAnimation(self, b"opacity")
        self.animation.setDuration(200)
    
    def get_opacity(self) -> float:
        return self._opacity
    
    def set_opacity(self, value: float):
        self._opacity = value
        self.update()
    
    opacity = Property(float, get_opacity, set_opacity)
    
    def enterEvent(self, event):
        """Handle mouse enter event"""
        super().enterEvent(event)
        self._hover = True
        self.shadow.setBlurRadius(15)
        self.shadow.setColor(QColor(33, 150, 243, 100))
        self.update()
    
    def leaveEvent(self, event):
        """Handle mouse leave event"""
        super().leaveEvent(event)
        self._hover = False
        self.shadow.setBlurRadius(10)
        self.shadow.setColor(QColor(0, 0, 0, 50))
        self.update()
    
    def mouseDoubleClickEvent(self, event):
        """Handle double-click event"""
        super().mouseDoubleClickEvent(event)
        if event.button() == Qt.MouseButton.LeftButton:
            self.double_clicked.emit(self.page_index)
    
    def on_selection_changed(self, state):
        """Handle checkbox state change"""
        self.is_selected = (state == Qt.CheckState.Checked.value)
        self.selected.emit(self.page_index, self.is_selected)
        
        # Update visual feedback
        if self.is_selected:
            self.setStyleSheet(self.styleSheet() + """
                ThumbnailWidget {
                    border: 3px solid #4CAF50;
                    background-color: #E8F5E9;
                }
            """)
        else:
            self.apply_styles()
    
    def set_selected(self, selected: bool):
        """Programmatically set selection state"""
        self.checkbox.setChecked(selected)
    
    def get_page_index(self) -> int:
        """Get the page index"""
        return self.page_index
    
    def update_thumbnail(self, thumbnail: Image.Image):
        """Update the thumbnail image"""
        self.thumbnail = thumbnail
        qimage = ImageQt(thumbnail)
        pixmap = QPixmap.fromImage(qimage)
        
        # Re-add page number overlay
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        badge_size = 30
        painter.setBrush(QColor(33, 150, 243, 200))
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.drawEllipse(5, 5, badge_size, badge_size)
        
        painter.setPen(Qt.GlobalColor.white)
        font = QFont("Arial", 12, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(5, 5, badge_size, badge_size, 
                        Qt.AlignmentFlag.AlignCenter, 
                        str(self.page_index + 1))
        painter.end()
        
        self.image_label.setPixmap(pixmap)
        self.setFixedSize(thumbnail.width + 20, thumbnail.height + 60)
