"""
File concatenation system for merging multiple files of the same format.
"""

from pathlib import Path
from typing import List, Optional
from rich.progress import Progress, TaskID

from .converters.base import ConversionError
from .utils import (
    detect_format,
    validate_file,
    create_concatenation_output_path,
    check_external_tool,
    get_temp_file,
    cleanup_temp_file,
)

try:
    from PyPDF2 import PdfMerger, PdfReader
    HAS_PYPDF2 = True
except ImportError:
    HAS_PYPDF2 = False

try:
    import ebooklib
    from ebooklib import epub
    HAS_EBOOKLIB = True
except ImportError:
    HAS_EBOOKLIB = False

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

import subprocess


class FileConcatenator:
    """
    Handles concatenation of multiple files of the same format.
    """
    
    def __init__(self):
        self.has_ffmpeg, _ = check_external_tool('ffmpeg')
    
    def can_concatenate(self, file_format: str) -> bool:
        """
        Check if concatenation is supported for the given format.
        
        Args:
            file_format: File format (without dot, lowercase)
            
        Returns:
            True if concatenation is supported
        """
        supported = {
            'pdf': HAS_PYPDF2,
            'txt': True,
            'epub': HAS_EBOOKLIB,
            'docx': HAS_DOCX,
            'mp3': self.has_ffmpeg,
            'mp4': self.has_ffmpeg,
            'avi': self.has_ffmpeg,
            'mov': self.has_ffmpeg,
            'mkv': self.has_ffmpeg,
            'webm': self.has_ffmpeg,
        }
        
        return supported.get(file_format.lower(), False)
    
    def concatenate(
        self,
        input_files: List[Path],
        output_path: Path,
        file_format: str,
        progress: Optional[Progress] = None,
        task_id: Optional[TaskID] = None
    ) -> Path:
        """
        Concatenate multiple files into one.
        
        Args:
            input_files: List of input file paths (all same format)
            output_path: Output file path
            file_format: File format (without dot, lowercase)
            progress: Optional Rich progress instance
            task_id: Optional progress task ID
            
        Returns:
            Path to concatenated file
            
        Raises:
            ConversionError: If concatenation fails
        """
        if len(input_files) < 2:
            raise ConversionError("Need at least 2 files to concatenate")
        
        for file_path in input_files:
            validate_file(file_path, file_format)
        
        if not self.can_concatenate(file_format):
            raise ConversionError(f"Concatenation not supported for {file_format} format")
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        format_lower = file_format.lower()
        
        try:
            if format_lower == 'pdf':
                return self._concatenate_pdf(input_files, output_path, progress, task_id)
            elif format_lower == 'txt':
                return self._concatenate_txt(input_files, output_path, progress, task_id)
            elif format_lower == 'epub':
                return self._concatenate_epub(input_files, output_path, progress, task_id)
            elif format_lower == 'docx':
                return self._concatenate_docx(input_files, output_path, progress, task_id)
            elif format_lower in ['mp3', 'mp4', 'avi', 'mov', 'mkv', 'webm']:
                return self._concatenate_media(input_files, output_path, format_lower, progress, task_id)
            else:
                raise ConversionError(f"Unsupported format for concatenation: {file_format}")
        
        except Exception as e:
            raise ConversionError(f"Concatenation failed: {str(e)}")
    
    def _concatenate_pdf(
        self,
        input_files: List[Path],
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Concatenate PDF files."""
        if not HAS_PYPDF2:
            raise ConversionError("PyPDF2 is required for PDF concatenation")
        
        merger = PdfMerger()
        
        progress_per_file = 90 / len(input_files)
        
        for file_path in input_files:
            merger.append(str(file_path))
            if progress and task_id is not None:
                progress.update(task_id, advance=progress_per_file)
        
        merger.write(str(output_path))
        merger.close()
        
        if progress and task_id is not None:
            progress.update(task_id, advance=10)
        
        return output_path
    
    def _concatenate_txt(
        self,
        input_files: List[Path],
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Concatenate text files."""
        text_parts = []
        
        progress_per_file = 90 / len(input_files)
        
        for file_path in input_files:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                text_parts.append(content)
            
            if progress and task_id is not None:
                progress.update(task_id, advance=progress_per_file)
        
        separator = '\n\n' + '='*50 + '\n\n'
        full_text = separator.join(text_parts)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_text)
        
        if progress and task_id is not None:
            progress.update(task_id, advance=10)
        
        return output_path
    
    def _concatenate_epub(
        self,
        input_files: List[Path],
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Concatenate EPUB files."""
        if not HAS_EBOOKLIB:
            raise ConversionError("ebooklib is required for EPUB concatenation")
        
        merged_book = epub.EpubBook()
        merged_book.set_identifier('merged_epub')
        merged_book.set_title('Merged EPUB')
        merged_book.set_language('en')
        
        all_chapters = []
        chapter_counter = 1
        
        progress_per_file = 80 / len(input_files)
        
        for file_idx, file_path in enumerate(input_files):
            book = epub.read_epub(str(file_path))
            
            for item in book.get_items():
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    new_chapter = epub.EpubHtml(
                        title=f'Chapter {chapter_counter}',
                        file_name=f'chap_{chapter_counter}.xhtml',
                        lang='en'
                    )
                    new_chapter.content = item.get_content()
                    merged_book.add_item(new_chapter)
                    all_chapters.append(new_chapter)
                    chapter_counter += 1
            
            if progress and task_id is not None:
                progress.update(task_id, advance=progress_per_file)
        
        merged_book.toc = all_chapters
        merged_book.spine = ['nav'] + all_chapters
        
        merged_book.add_item(epub.EpubNcx())
        merged_book.add_item(epub.EpubNav())
        
        epub.write_epub(str(output_path), merged_book)
        
        if progress and task_id is not None:
            progress.update(task_id, advance=20)
        
        return output_path
    
    def _concatenate_docx(
        self,
        input_files: List[Path],
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Concatenate DOCX files."""
        if not HAS_DOCX:
            raise ConversionError("python-docx is required for DOCX concatenation")
        
        merged_doc = Document()
        
        progress_per_file = 90 / len(input_files)
        
        for file_idx, file_path in enumerate(input_files):
            doc = Document(file_path)
            
            if file_idx > 0:
                merged_doc.add_page_break()
            
            for element in doc.element.body:
                merged_doc.element.body.append(element)
            
            if progress and task_id is not None:
                progress.update(task_id, advance=progress_per_file)
        
        merged_doc.save(output_path)
        
        if progress and task_id is not None:
            progress.update(task_id, advance=10)
        
        return output_path
    
    def _concatenate_media(
        self,
        input_files: List[Path],
        output_path: Path,
        file_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Concatenate media files (audio/video) using FFmpeg."""
        if not self.has_ffmpeg:
            raise ConversionError("FFmpeg is required for media concatenation")
        
        concat_list_file = get_temp_file('.txt')
        
        try:
            with open(concat_list_file, 'w', encoding='utf-8') as f:
                for file_path in input_files:
                    f.write(f"file '{file_path.absolute()}'\n")
            
            if progress and task_id is not None:
                progress.update(task_id, advance=10)
            
            cmd = [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', str(concat_list_file),
                '-c', 'copy',
                str(output_path),
                '-y'
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600
            )
            
            if result.returncode != 0:
                raise ConversionError(f"FFmpeg concatenation failed: {result.stderr}")
            
            if progress and task_id is not None:
                progress.update(task_id, advance=90)
            
            return output_path
        
        finally:
            cleanup_temp_file(concat_list_file)


def get_concatenator() -> FileConcatenator:
    """Get a FileConcatenator instance."""
    return FileConcatenator()
