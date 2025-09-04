"""
PDF Manager module for handling PDF operations
"""
import os
import logging
from typing import List, Optional, Tuple
from pathlib import Path
import tempfile

from pdf2image import convert_from_path
from PIL import Image
from pypdf import PdfReader, PdfWriter
from PySide6.QtCore import QObject, Signal, QThread

logger = logging.getLogger(__name__)


class PDFProcessor(QThread):
    """Thread worker for processing PDF operations"""
    progress = Signal(int)
    finished = Signal(object)
    error = Signal(str)
    status = Signal(str)
    
    def __init__(self, operation: str, **kwargs):
        super().__init__()
        self.operation = operation
        self.kwargs = kwargs
        self._is_cancelled = False
    
    def cancel(self):
        """Cancel the current operation"""
        self._is_cancelled = True
    
    def run(self):
        """Execute the PDF operation"""
        try:
            if self.operation == "load":
                result = self._load_pdf()
            elif self.operation == "save":
                result = self._save_pdf()
            elif self.operation == "generate_thumbnails":
                result = self._generate_thumbnails()
            else:
                raise ValueError(f"Unknown operation: {self.operation}")
            
            if not self._is_cancelled:
                self.finished.emit(result)
        except Exception as e:
            logger.error(f"Error in PDF operation {self.operation}: {str(e)}")
            self.error.emit(str(e))
    
    def _load_pdf(self):
        """Load PDF and convert pages to images"""
        file_path = self.kwargs['file_path']
        dpi = self.kwargs.get('dpi', 150)
        
        self.status.emit("Loading PDF file...")
        
        # Get page count first
        with open(file_path, 'rb') as f:
            temp_reader = PdfReader(f)
            num_pages = len(temp_reader.pages)
        
        self.status.emit(f"Converting {num_pages} pages to images...")
        
        # Convert pages to images with progress updates
        pages = []
        for i, page in enumerate(convert_from_path(file_path, dpi=dpi)):
            if self._is_cancelled:
                return None
            pages.append(page)
            progress = int((i + 1) / num_pages * 100)
            self.progress.emit(progress)
        
        return {'pages': pages, 'file_path': file_path, 'num_pages': num_pages}
    
    def _save_pdf(self):
        """Save selected pages to a new PDF"""
        selected_pages = self.kwargs['selected_pages']
        input_path = self.kwargs['input_path']
        output_path = self.kwargs['output_path']
        
        self.status.emit("Extracting selected pages...")
        
        with open(input_path, 'rb') as f:
            pdf_reader = PdfReader(f)
            pdf_writer = PdfWriter()
            
            total_pages = len(selected_pages)
            for i, page_idx in enumerate(selected_pages):
                if self._is_cancelled:
                    return None
                pdf_writer.add_page(pdf_reader.pages[page_idx])
                progress = int((i + 1) / total_pages * 100)
                self.progress.emit(progress)
            
            self.status.emit("Writing output file...")
            with open(output_path, 'wb') as output_file:
                pdf_writer.write(output_file)
        
        return {'output_path': output_path, 'num_pages': total_pages}
    
    def _generate_thumbnails(self):
        """Generate thumbnails for pages"""
        pages = self.kwargs['pages']
        size = self.kwargs['size']
        
        self.status.emit("Generating thumbnails...")
        
        thumbnails = []
        total_pages = len(pages)
        
        for i, page in enumerate(pages):
            if self._is_cancelled:
                return None
            
            # Calculate aspect ratio preserving resize
            w, h = page.size
            aspect = w / h
            
            if aspect > 1:
                new_w = size
                new_h = int(size / aspect)
            else:
                new_h = size
                new_w = int(size * aspect)
            
            # Resize using PIL with high quality
            thumbnail = page.resize((new_w, new_h), Image.Resampling.LANCZOS)
            thumbnails.append(thumbnail)
            
            progress = int((i + 1) / total_pages * 100)
            self.progress.emit(progress)
        
        return thumbnails


class PDFManager(QObject):
    """Main PDF Manager class for handling PDF operations"""
    
    # Signals
    pdf_loaded = Signal(object)
    pdf_saved = Signal(str)
    thumbnails_generated = Signal(list)
    progress_updated = Signal(int)
    status_updated = Signal(str)
    error_occurred = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.current_pdf_path: Optional[Path] = None
        self.pdf_file = None  # Keep file handle open
        self.pdf_reader: Optional[PdfReader] = None
        self.pages: List[Image.Image] = []
        self.thumbnails: List[Image.Image] = []
        self.current_worker: Optional[PDFProcessor] = None
        self.pdf_metadata = {}  # Store metadata separately
    
    def load_pdf(self, file_path: str, dpi: int = 150):
        """Load a PDF file asynchronously"""
        if self.current_worker and self.current_worker.isRunning():
            self.current_worker.cancel()
            self.current_worker.wait()
        
        self.current_worker = PDFProcessor("load", file_path=file_path, dpi=dpi)
        self.current_worker.progress.connect(self.progress_updated.emit)
        self.current_worker.status.connect(self.status_updated.emit)
        self.current_worker.error.connect(self.error_occurred.emit)
        self.current_worker.finished.connect(self._on_pdf_loaded)
        self.current_worker.start()
    
    def _on_pdf_loaded(self, result):
        """Handle PDF loading completion"""
        if result:
            self.pages = result['pages']
            self.current_pdf_path = Path(result['file_path'])
            
            # Close previous file if open
            if self.pdf_file:
                self.pdf_file.close()
            
            # Open and keep the PDF file for metadata access
            self.pdf_file = open(result['file_path'], 'rb')
            self.pdf_reader = PdfReader(self.pdf_file)
            
            # Extract and store metadata
            try:
                metadata = self.pdf_reader.metadata if self.pdf_reader.metadata else {}
                self.pdf_metadata = {
                    'title': metadata.get('/Title', 'Unknown'),
                    'author': metadata.get('/Author', 'Unknown'),
                    'subject': metadata.get('/Subject', 'Unknown'),
                    'pages': result.get('num_pages', len(self.pages)),
                    'file_path': str(self.current_pdf_path)
                }
            except Exception as e:
                logger.warning(f"Could not extract metadata: {e}")
                self.pdf_metadata = {
                    'title': 'Unknown',
                    'author': 'Unknown',
                    'subject': 'Unknown',
                    'pages': result.get('num_pages', len(self.pages)),
                    'file_path': str(self.current_pdf_path)
                }
            
            self.pdf_loaded.emit(result)
    
    def save_pdf(self, selected_pages: List[int], output_path: str):
        """Save selected pages to a new PDF file"""
        if not self.current_pdf_path:
            self.error_occurred.emit("No PDF loaded")
            return
        
        if self.current_worker and self.current_worker.isRunning():
            self.current_worker.cancel()
            self.current_worker.wait()
        
        self.current_worker = PDFProcessor(
            "save",
            selected_pages=selected_pages,
            input_path=str(self.current_pdf_path),
            output_path=output_path
        )
        self.current_worker.progress.connect(self.progress_updated.emit)
        self.current_worker.status.connect(self.status_updated.emit)
        self.current_worker.error.connect(self.error_occurred.emit)
        self.current_worker.finished.connect(self._on_pdf_saved)
        self.current_worker.start()
    
    def _on_pdf_saved(self, result):
        """Handle PDF saving completion"""
        if result:
            self.pdf_saved.emit(result['output_path'])
    
    def generate_thumbnails(self, size: int = 200):
        """Generate thumbnails for loaded pages"""
        if not self.pages:
            self.error_occurred.emit("No pages loaded")
            return
        
        if self.current_worker and self.current_worker.isRunning():
            self.current_worker.cancel()
            self.current_worker.wait()
        
        self.current_worker = PDFProcessor(
            "generate_thumbnails",
            pages=self.pages,
            size=size
        )
        self.current_worker.progress.connect(self.progress_updated.emit)
        self.current_worker.status.connect(self.status_updated.emit)
        self.current_worker.error.connect(self.error_occurred.emit)
        self.current_worker.finished.connect(self._on_thumbnails_generated)
        self.current_worker.start()
    
    def _on_thumbnails_generated(self, thumbnails):
        """Handle thumbnail generation completion"""
        if thumbnails:
            self.thumbnails = thumbnails
            self.thumbnails_generated.emit(thumbnails)
    
    def get_page_count(self) -> int:
        """Get the number of pages in the current PDF"""
        return len(self.pages)
    
    def get_pdf_info(self) -> dict:
        """Get information about the current PDF"""
        return self.pdf_metadata.copy() if self.pdf_metadata else {}
    
    def cleanup(self):
        """Clean up resources"""
        if self.current_worker and self.current_worker.isRunning():
            self.current_worker.cancel()
            self.current_worker.quit()
            self.current_worker.wait(100)  # Wait max 100ms
        
        # Close PDF file if open
        if self.pdf_file:
            try:
                self.pdf_file.close()
            except:
                pass
            self.pdf_file = None
        
        self.pages.clear()
        self.thumbnails.clear()
        self.pdf_reader = None
        self.current_pdf_path = None
        self.pdf_metadata = {}
