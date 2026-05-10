"""
Document converter for text-based formats: TXT, DOCX, RTF.
"""

from pathlib import Path
from typing import Optional
from rich.progress import Progress, TaskID

from .base import BaseConverter, ConversionError
from ..utils import get_temp_file, cleanup_temp_file, check_external_tool

try:
    from docx import Document
    from docx.shared import Pt, Inches
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    from striprtf.striprtf import rtf_to_text
    HAS_STRIPRTF = True
except ImportError:
    HAS_STRIPRTF = False

try:
    import pypandoc
    HAS_PANDOC = True
except ImportError:
    HAS_PANDOC = False


class DocumentConverter(BaseConverter):
    """
    Converter for document formats: TXT, DOCX, RTF.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "DocumentConverter"
        self.description = "Converts between text document formats"
        
        self.supported_inputs = ['txt', 'docx', 'rtf']
        self.supported_outputs = ['txt', 'docx', 'rtf']
    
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
        
        if from_fmt == 'docx' and not HAS_DOCX:
            return False
        if to_fmt == 'docx' and not HAS_DOCX:
            return False
        if from_fmt == 'rtf' and not HAS_STRIPRTF:
            return False
        
        return True
    
    def convert(
        self,
        input_path: Path,
        output_path: Path,
        progress: Optional[Progress] = None,
        task_id: Optional[TaskID] = None,
        **options
    ) -> Path:
        """Convert document from one format to another."""
        from_format = input_path.suffix.lower().lstrip('.')
        to_format = output_path.suffix.lower().lstrip('.')
        
        self.validate_input(input_path, from_format)
        self.prepare_output_path(output_path)
        
        self.update_progress(progress, task_id, description=f"Converting {from_format} to {to_format}...")
        
        try:
            if from_format == 'txt':
                return self._convert_from_txt(input_path, output_path, to_format, progress, task_id)
            elif from_format == 'docx':
                return self._convert_from_docx(input_path, output_path, to_format, progress, task_id)
            elif from_format == 'rtf':
                return self._convert_from_rtf(input_path, output_path, to_format, progress, task_id)
            else:
                raise ConversionError(f"Unsupported source format: {from_format}")
        except Exception as e:
            raise ConversionError(f"Conversion failed: {str(e)}")
    
    def _convert_from_txt(
        self,
        input_path: Path,
        output_path: Path,
        to_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert from TXT to other formats."""
        with open(input_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        
        self.update_progress(progress, task_id, advance=30)
        
        if to_format == 'docx':
            return self._txt_to_docx(text, output_path, progress, task_id)
        elif to_format == 'rtf':
            return self._txt_to_rtf(text, output_path, progress, task_id)
        else:
            raise ConversionError(f"Unsupported output format: {to_format}")
    
    def _convert_from_docx(
        self,
        input_path: Path,
        output_path: Path,
        to_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert from DOCX to other formats."""
        if not HAS_DOCX:
            raise ConversionError("python-docx library is required for DOCX conversion")
        
        doc = Document(input_path)
        text = '\n\n'.join([para.text for para in doc.paragraphs if para.text.strip()])
        
        self.update_progress(progress, task_id, advance=30)
        
        if to_format == 'txt':
            return self._save_as_txt(text, output_path, progress, task_id)
        elif to_format == 'rtf':
            return self._txt_to_rtf(text, output_path, progress, task_id)
        else:
            raise ConversionError(f"Unsupported output format: {to_format}")
    
    def _convert_from_rtf(
        self,
        input_path: Path,
        output_path: Path,
        to_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert from RTF to other formats."""
        if not HAS_STRIPRTF:
            raise ConversionError("striprtf library is required for RTF reading")
        
        with open(input_path, 'r', encoding='utf-8', errors='ignore') as f:
            rtf_content = f.read()
        
        text = rtf_to_text(rtf_content)
        
        self.update_progress(progress, task_id, advance=30)
        
        if to_format == 'txt':
            return self._save_as_txt(text, output_path, progress, task_id)
        elif to_format == 'docx':
            return self._txt_to_docx(text, output_path, progress, task_id)
        else:
            raise ConversionError(f"Unsupported output format: {to_format}")
    
    def _txt_to_docx(
        self,
        text: str,
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert text to DOCX."""
        if not HAS_DOCX:
            raise ConversionError("python-docx library is required for DOCX creation")
        
        doc = Document()
        
        paragraphs = text.split('\n\n')
        for para_text in paragraphs:
            if para_text.strip():
                para = doc.add_paragraph(para_text.strip())
        
        doc.save(output_path)
        
        self.update_progress(progress, task_id, advance=70)
        return output_path
    
    def _txt_to_rtf(
        self,
        text: str,
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Convert text to RTF."""
        rtf_header = r"{\rtf1\ansi\deff0"
        rtf_footer = r"}"
        
        text_escaped = text.replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')
        text_escaped = text_escaped.replace('\n', '\\par\n')
        
        rtf_content = f"{rtf_header}\n{text_escaped}\n{rtf_footer}"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(rtf_content)
        
        self.update_progress(progress, task_id, advance=70)
        return output_path
    
    def _save_as_txt(
        self,
        text: str,
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ) -> Path:
        """Save text to TXT file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        self.update_progress(progress, task_id, advance=70)
        return output_path
