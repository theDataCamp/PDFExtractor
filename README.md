# PDF Extractor Pro

A modern, modular PDF page extraction tool built with PySide6 (free Qt alternative). Features a clean, professional interface with advanced page selection capabilities.

## Features

- 🎨 **Modern UI**: Built with PySide6 for a native, professional experience
- 📄 **Smart Page Selection**: Select pages individually, by range, odd/even, or use quick selection tools
- 🖼️ **Live Thumbnails**: Adjustable thumbnail size with real-time preview
- ⚡ **Async Processing**: Non-blocking operations with progress feedback
- 🏗️ **Modular Architecture**: Clean, maintainable code structure with separated components
- 🔧 **Customizable**: Easy to extend and modify

## Project Structure

```
PDFExtractor/
├── main.py                 # Application entry point
├── config.py              # Configuration settings
├── components/            # UI components
│   ├── __init__.py
│   ├── main_window.py     # Main application window
│   └── thumbnail_widget.py # Custom thumbnail widget
├── utils/                 # Utility modules
│   ├── __init__.py
│   └── pdf_manager.py     # PDF processing logic
└── requirements.txt       # Dependencies
```

## Installation

### Prerequisites

1. **Python 3.9+** (tested with 3.13)
2. **Poppler** - Required for PDF to image conversion

### Installing Poppler on Windows

1. Download Poppler for Windows from: https://github.com/oschwartz10612/poppler-windows
2. Extract the zip file to `C:\poppler` (or your preferred location)
3. Add Poppler to your PATH:
   - Right-click "This PC" → Properties → Advanced system settings
   - Click "Environment Variables"
   - Under "System Variables", find and edit "PATH"
   - Add the path to Poppler's bin directory (e.g., `C:\poppler\Library\bin`)
   - Click OK to save
4. Test installation: Open PowerShell and run `pdftotext --version`

### Installing the Application

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```

2. **Loading a PDF**:
   - Click "Load PDF" button or use Ctrl+O
   - Select your PDF file

3. **Selecting Pages**:
   - Click individual thumbnails to select/deselect
   - Use "Select All" (Ctrl+A) or "Deselect All" (Ctrl+Shift+A)
   - Select odd/even pages with quick buttons
   - Select a range using the range selector
   - Invert selection with Ctrl+I

4. **Adjusting View**:
   - Use the thumbnail size slider to adjust preview size
   - Change column count to fit your screen

5. **Extracting Pages**:
   - Enter output filename (or use default)
   - Click "Extract Pages" or press Ctrl+S
   - Choose save location

## Key Improvements Over Original

- **PySide6 Instead of Tkinter**: More modern, professional UI with better performance
- **Modular Architecture**: Code is organized into logical modules for better maintainability
- **No OpenCV/NumPy**: Removed heavy dependencies, using pure PIL for image processing
- **Async Operations**: All heavy operations run in background threads
- **Enhanced UI**: Toolbar, status bar, sidebar with PDF info, and better organization
- **Smart Selection Tools**: Multiple ways to select pages efficiently
- **Better Error Handling**: Proper error messages and logging

## Dependencies

- **PySide6**: Official Qt bindings for Python (LGPL licensed, free for commercial use)
- **pypdf**: PDF manipulation
- **pdf2image**: Convert PDF pages to images
- **Pillow**: Image processing

## License

This project uses PySide6 which is licensed under LGPL, making it free for both personal and commercial use without registration requirements.

## Troubleshooting

- **"poppler not found" error**: Make sure Poppler is installed and in your PATH
- **Application won't start**: Check `pdf_extractor.log` for error details
- **Python 3.13 compatibility**: If you encounter issues, try Python 3.11 or 3.12
