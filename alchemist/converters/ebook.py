"""
Ebook converter for EPUB, PDF, and other ebook formats.
"""

import subprocess
from pathlib import Path
from typing import Optional
from rich.progress import Progress, TaskID

from .base import BaseConverter, ConversionError
from ..utils import check_external_tool, get_temp_file, cleanup_temp_file

try:
    import ebooklib
    from ebooklib import epub
    from bs4 import BeautifulSoup
    HAS_EBOOKLIB = True
except ImportError:
    HAS_EBOOKLIB = False

try:
    from PyPDF2 import PdfReader, PdfWriter
    HAS_PYPDF2 = True
except ImportError:
    HAS_PYPDF2 = False

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


class EbookConverter(BaseConverter):
    """
    Converter for ebook formats: EPUB, PDF, and text.
    Supports Calibre integration for advanced conversions.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "EbookConverter"
        self.description = "Converts between ebook formats"
        
        self.supported_inputs = ['epub', 'pdf', 'txt']
        self.supported_outputs = ['epub', 'pdf', 'txt']
        
        self.has_calibre, _ = check_external_tool('calibre')
    
    def can_convert(self, from_format: str, to_format: str) -> bool:
        """Check if conversion is supported."""
        from_fmt = from_format.lower()
        to_fmt = to_format.lower()
        
        if from_fmt == to_fmt:
            return False
        
        if from_fmt not in self.supported_inputs:
            return False
        if to_fmt not in self.supported_outputs:
            return False
        
        if from_fmt == 'epub' and to_fmt == 'pdf':
            return self.has_calibre or HAS_EBOOKLIB
        if from_fmt == 'epub' and not HAS_EBOOKLIB:
            return self.has_calibre
        if to_fmt == 'epub' and not HAS_EBOOKLIB:
            return self.has_calibre
        if from_fmt == 'pdf' and not HAS_PYPDF2:
            return self.has_calibre
        
        return True
    
    def convert(
        self,
        input_path: Path,
        output_path: Path,
        progress: Optional[Progress] = None,
        task_id: Optional[TaskID] = None,
        **options
    ) -> Path:
        """Convert ebook from one format to another."""
        from_format = input_path.suffix.lower().lstrip('.')
        to_format = output_path.suffix.lower().lstrip('.')
        
        self.validate_input(input_path, from_format)
        self.prepare_output_path(output_path)
        
        self.update_progress(progress, task_id, description=f"Converting {from_format} to {to_format}...")
        
        try:
            if self.has_calibre and from_format in ['epub', 'pdf'] and to_format in ['epub', 'pdf']:
                return self._convert_with_calibre(input_path, output_path, progress, task_id)
            
            if from_format == 'epub':
                return self._convert_from_epub(input_path, output_path, to_format, progress, task_id)
            elif from_format == 'pdf':
                return self._convert_from_pdf(input_path, output_path, to_format, progress, task_id)
            elif from_format == 'txt':
                return self._convert_from_txt(input_path, output_path, to_format, progress, task_id)
            else:
                raise ConversionError(f"Unsupported source format: {from_format}")
        
        except Exception as e:
            raise ConversionError(f"Conversion failed: {str(e)}")
    
    def _convert_with_calibre(
        self,
        input_path: Path,
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert using Calibre's ebook-convert tool."""
        if not self.has_calibre:
            raise ConversionError("Calibre is not installed")
        
        self.update_progress(progress, task_id, description="Converting with Calibre...")
        
        try:
            result = subprocess.run(
                ['ebook-convert', str(input_path), str(output_path)],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                raise ConversionError(f"Calibre conversion failed: {result.stderr}")
            
            self.update_progress(progress, task_id, advance=90)
            return output_path
        
        except subprocess.TimeoutExpired:
            raise ConversionError("Calibre conversion timed out")
        except Exception as e:
            raise ConversionError(f"Calibre conversion error: {str(e)}")
    
    def _convert_from_epub(
        self,
        input_path: Path,
        output_path: Path,
        to_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert from EPUB to other formats."""
        if not HAS_EBOOKLIB:
            raise ConversionError("ebooklib is required for EPUB conversion")
        
        book = epub.read_epub(str(input_path))
        
        self.update_progress(progress, task_id, advance=30)
        
        if to_format == 'txt':
            return self._epub_to_txt(book, output_path, progress, task_id)
        elif to_format == 'pdf':
            if self.has_calibre:
                return self._convert_with_calibre(input_path, output_path, progress, task_id)
            else:
                raise ConversionError("PDF output requires Calibre. Install Calibre for this conversion.")
        else:
            raise ConversionError(f"Unsupported output format: {to_format}")
    
    def _convert_from_pdf(
        self,
        input_path: Path,
        output_path: Path,
        to_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert from PDF to other formats."""
        if not HAS_PYPDF2:
            raise ConversionError("PyPDF2 is required for PDF conversion")
        
        reader = PdfReader(str(input_path))
        
        self.update_progress(progress, task_id, advance=20)
        
        if to_format == 'txt':
            return self._pdf_to_txt(reader, output_path, progress, task_id)
        elif to_format == 'epub':
            if self.has_calibre:
                return self._convert_with_calibre(input_path, output_path, progress, task_id)
            else:
                raise ConversionError("EPUB output from PDF requires Calibre")
        else:
            raise ConversionError(f"Unsupported output format: {to_format}")
    
    def _convert_from_txt(
        self,
        input_path: Path,
        output_path: Path,
        to_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert from TXT to ebook formats."""
        with open(input_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        
        self.update_progress(progress, task_id, advance=30)
        
        if to_format == 'epub':
            return self._txt_to_epub(text, output_path, input_path.stem, progress, task_id)
        elif to_format == 'pdf':
            if self.has_calibre:
                temp_epub = get_temp_file('.epub')
                try:
                    self._txt_to_epub(text, temp_epub, input_path.stem, progress, task_id)
                    return self._convert_with_calibre(temp_epub, output_path, progress, task_id)
                finally:
                    cleanup_temp_file(temp_epub)
            else:
                raise ConversionError("PDF output from TXT requires Calibre")
        else:
            raise ConversionError(f"Unsupported output format: {to_format}")
    
    def _epub_to_txt(
        self,
        book: epub.EpubBook,
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Extract text from EPUB."""
        text_parts = []
        
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                content = item.get_content().decode('utf-8', errors='ignore')
                
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(content, 'html.parser')
                    text = soup.get_text(separator='\n', strip=True)
                    text_parts.append(text)
                except ImportError:
                    import re
                    text = re.sub('<[^<]+?>', '', content)
                    text_parts.append(text)
        
        full_text = '\n\n'.join(text_parts)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_text)
        
        self.update_progress(progress, task_id, advance=70)
        return output_path
    
    def _pdf_to_txt(
        self,
        reader: PdfReader,
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Extract text from PDF."""
        text_parts = []
        
        total_pages = len(reader.pages)
        progress_per_page = 70 / total_pages if total_pages > 0 else 70
        
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                text_parts.append(text)
            
            if i % 10 == 0:
                self.update_progress(progress, task_id, advance=progress_per_page * 10)
        
        full_text = '\n\n'.join(text_parts)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_text)
        
        self.update_progress(progress, task_id, advance=10)
        return output_path
    
    def _txt_to_epub(
        self,
        text: str,
        output_path: Path,
        title: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Create EPUB from text."""
        if not HAS_EBOOKLIB:
            raise ConversionError("ebooklib is required for EPUB creation")
        
        book = epub.EpubBook()
        book.set_identifier(f'id{title}')
        book.set_title(title)
        book.set_language('en')
        
        paragraphs = text.split('\n\n')
        chapters = []
        
        for i, para in enumerate(paragraphs):
            if para.strip():
                if i % 50 == 0:
                    chapter = epub.EpubHtml(
                        title=f'Chapter {len(chapters) + 1}',
                        file_name=f'chap_{len(chapters) + 1}.xhtml',
                        lang='en'
                    )
                    content = f'<h2>Chapter {len(chapters) + 1}</h2>'
                    chapters.append((chapter, [content]))
                
                if chapters:
                    chapters[-1][1].append(f'<p>{para}</p>')
        
        for chapter, content_list in chapters:
            chapter.content = ''.join(content_list)
            book.add_item(chapter)
        
        book.toc = [ch for ch, _ in chapters]
        book.spine = ['nav'] + [ch for ch, _ in chapters]
        
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        
        epub.write_epub(str(output_path), book)
        
        self.update_progress(progress, task_id, advance=70)
        return output_path
