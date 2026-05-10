"""
Calibre integration for proprietary ebook formats (AZW3, MOBI, KPF, IBA).
This converter requires Calibre to be installed.
"""

import subprocess
from pathlib import Path
from typing import Optional
from rich.progress import Progress, TaskID

from .base import BaseConverter, ConversionError
from ..utils import check_external_tool


class CalibreConverter(BaseConverter):
    """
    Converter for proprietary ebook formats using Calibre's ebook-convert.
    Supports: AZW3, MOBI, KPF, IBA, and conversions to/from common formats.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "CalibreConverter"
        self.description = "Converts proprietary ebook formats using Calibre"
        
        self.has_calibre, self.calibre_version = check_external_tool('calibre')
        
        self.proprietary_formats = ['azw3', 'mobi', 'kpf', 'iba', 'azw']
        self.common_formats = ['epub', 'pdf', 'txt', 'html', 'docx']
        
        self.supported_inputs = self.proprietary_formats + self.common_formats
        self.supported_outputs = self.proprietary_formats + self.common_formats
    
    def can_convert(self, from_format: str, to_format: str) -> bool:
        """Check if conversion is supported."""
        from_fmt = from_format.lower()
        to_fmt = to_format.lower()
        
        if from_fmt == to_fmt:
            return False
        
        if not self.has_calibre:
            return False
        
        if from_fmt not in self.supported_inputs:
            return False
        if to_fmt not in self.supported_outputs:
            return False
        
        if from_fmt in self.proprietary_formats or to_fmt in self.proprietary_formats:
            return True
        
        return True
    
    def convert(
        self,
        input_path: Path,
        output_path: Path,
        progress: Optional[Progress] = None,
        task_id: Optional[TaskID] = None,
        **options
    ) -> Path:
        """Convert ebook using Calibre's ebook-convert tool."""
        if not self.has_calibre:
            raise ConversionError(
                "Calibre is not installed. Please install Calibre from https://calibre-ebook.com/"
            )
        
        from_format = input_path.suffix.lower().lstrip('.')
        to_format = output_path.suffix.lower().lstrip('.')
        
        self.validate_input(input_path, from_format)
        self.prepare_output_path(output_path)
        
        self.update_progress(
            progress, 
            task_id, 
            description=f"Converting {from_format.upper()} to {to_format.upper()} with Calibre..."
        )
        
        try:
            return self._convert_with_calibre(
                input_path, 
                output_path, 
                progress, 
                task_id, 
                **options
            )
        
        except Exception as e:
            if isinstance(e, ConversionError):
                raise
            raise ConversionError(f"Calibre conversion failed: {str(e)}")
    
    def _convert_with_calibre(
        self,
        input_path: Path,
        output_path: Path,
        progress: Optional[Progress],
        task_id: Optional[TaskID],
        **options
    ) -> Path:
        """
        Run Calibre's ebook-convert with options.
        
        Supported options:
        - title: Book title
        - author: Author name
        - language: Book language (e.g., 'en', 'pt')
        - remove_drm: Attempt to remove DRM (requires DeDRM plugin)
        - extra_args: List of additional Calibre arguments
        """
        cmd = ['ebook-convert', str(input_path), str(output_path)]
        
        if 'title' in options:
            cmd.extend(['--title', options['title']])
        
        if 'author' in options:
            cmd.extend(['--authors', options['author']])
        
        if 'language' in options:
            cmd.extend(['--language', options['language']])
        
        if options.get('remove_drm', False):
            cmd.append('--enable-heuristics')
        
        if 'extra_args' in options and isinstance(options['extra_args'], list):
            cmd.extend(options['extra_args'])
        
        self.update_progress(progress, task_id, advance=10)
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600
            )
            
            if result.returncode != 0:
                error_msg = self._parse_calibre_error(result.stderr)
                raise ConversionError(f"Calibre conversion failed: {error_msg}")
            
            self.update_progress(progress, task_id, advance=80)
            
            if not output_path.exists():
                raise ConversionError("Calibre conversion did not produce output file")
            
            self.update_progress(progress, task_id, advance=10)
            return output_path
        
        except subprocess.TimeoutExpired:
            raise ConversionError(
                "Calibre conversion timed out (10 minutes limit). "
                "The file may be too large or corrupted."
            )
        except FileNotFoundError:
            raise ConversionError(
                "ebook-convert command not found. "
                "Please ensure Calibre is properly installed and in your PATH."
            )
    
    def _parse_calibre_error(self, stderr: str) -> str:
        """Parse Calibre error messages to provide helpful feedback."""
        if not stderr:
            return "Unknown error"
        
        error_hints = {
            'DRM': "The file appears to have DRM protection. Remove DRM before conversion.",
            'corrupted': "The input file appears to be corrupted or invalid.",
            'format': "Calibre does not support this file format or the file is invalid.",
            'memory': "Not enough memory to process this file. Try a smaller file.",
            'permission': "Permission denied. Check file permissions.",
        }
        
        stderr_lower = stderr.lower()
        
        for keyword, hint in error_hints.items():
            if keyword in stderr_lower:
                return hint
        
        lines = stderr.strip().split('\n')
        relevant_lines = [line for line in lines if line and not line.startswith('[')]
        
        if relevant_lines:
            return relevant_lines[-1]
        
        return stderr[:200]
    
    def get_calibre_info(self) -> dict:
        """
        Get information about the Calibre installation.
        
        Returns:
            Dictionary with Calibre version and available formats
        """
        if not self.has_calibre:
            return {
                'installed': False,
                'version': None,
                'formats': []
            }
        
        return {
            'installed': True,
            'version': self.calibre_version,
            'input_formats': self.supported_inputs,
            'output_formats': self.supported_outputs,
        }
    
    @staticmethod
    def get_installation_instructions() -> str:
        """Get platform-specific installation instructions for Calibre."""
        return """
To install Calibre:

macOS:
  brew install --cask calibre

Ubuntu/Debian:
  sudo apt update
  sudo apt install calibre

Windows:
  Download from https://calibre-ebook.com/download

After installation, make sure 'ebook-convert' is in your PATH.
You can test by running: ebook-convert --version
"""
