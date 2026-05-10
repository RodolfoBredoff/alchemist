"""
Utility functions for file detection, validation, and helper operations.
"""

import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime


def detect_format(file_path: Path) -> str:
    """
    Detect file format using multiple methods.
    
    Args:
        file_path: Path to file
        
    Returns:
        Format string (lowercase, without dot)
        
    Raises:
        ValueError: If format cannot be detected
    """
    if not file_path.exists():
        raise ValueError(f"File not found: {file_path}")
    
    extension = file_path.suffix.lower().lstrip('.')
    
    if not extension:
        extension = detect_format_by_content(file_path)
    
    if extension:
        return extension
    
    raise ValueError(f"Could not detect format for: {file_path}")


def detect_format_by_content(file_path: Path) -> Optional[str]:
    """
    Detect format by reading file headers (magic numbers).
    
    Args:
        file_path: Path to file
        
    Returns:
        Format string or None if unknown
    """
    magic_numbers = {
        b'%PDF': 'pdf',
        b'PK\x03\x04': 'epub',
        b'\x50\x4B\x03\x04': 'docx',
        b'ID3': 'mp3',
        b'\xFF\xFB': 'mp3',
        b'\xFF\xF3': 'mp3',
        b'\xFF\xF2': 'mp3',
        b'{\rtf': 'rtf',
        b'\x00\x00\x00\x18ftypmp4': 'mp4',
        b'\x00\x00\x00\x20ftypmp42': 'mp4',
        b'RIFF': 'avi',
    }
    
    try:
        with open(file_path, 'rb') as f:
            header = f.read(256)
            
            for magic, format_type in magic_numbers.items():
                if header.startswith(magic):
                    return format_type
                if magic in header[:32]:
                    return format_type
    except Exception:
        pass
    
    return None


def validate_file(file_path: Path, expected_format: Optional[str] = None) -> bool:
    """
    Validate file exists and optionally check format.
    
    Args:
        file_path: Path to file
        expected_format: Expected format (without dot)
        
    Returns:
        True if valid
        
    Raises:
        ValueError: If validation fails
    """
    if not file_path.exists():
        raise ValueError(f"File not found: {file_path}")
    
    if not file_path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")
    
    if file_path.stat().st_size == 0:
        raise ValueError(f"File is empty: {file_path}")
    
    if expected_format:
        actual_format = detect_format(file_path)
        if actual_format != expected_format.lower():
            raise ValueError(
                f"Format mismatch: expected {expected_format}, got {actual_format}"
            )
    
    return True


def create_output_path(
    input_path: Path,
    output_format: str,
    output_dir: Optional[Path] = None,
    suffix: str = "_converted"
) -> Path:
    """
    Create output path for converted file.
    
    Args:
        input_path: Input file path
        output_format: Desired output format (without dot)
        output_dir: Output directory (default: conversions/ in current dir)
        suffix: Suffix to add to filename
        
    Returns:
        Output file path
    """
    if output_dir is None:
        output_dir = Path.cwd() / "conversions"
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    stem = input_path.stem
    output_filename = f"{stem}{suffix}.{output_format.lower()}"
    
    return output_dir / output_filename


def create_concatenation_output_path(
    output_format: str,
    output_dir: Optional[Path] = None,
    prefix: str = "concatenated"
) -> Path:
    """
    Create output path for concatenated file.
    
    Args:
        output_format: Output format (without dot)
        output_dir: Output directory (default: conversions/ in current dir)
        prefix: Prefix for filename
        
    Returns:
        Output file path
    """
    if output_dir is None:
        output_dir = Path.cwd() / "conversions"
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"{prefix}_{timestamp}.{output_format.lower()}"
    
    return output_dir / output_filename


def check_external_tool(tool_name: str) -> Tuple[bool, Optional[str]]:
    """
    Check if an external tool is installed.
    
    Args:
        tool_name: Name of the tool to check
        
    Returns:
        Tuple of (is_installed, version_or_none)
    """
    tool_commands = {
        'ffmpeg': ['ffmpeg', '-version'],
        'calibre': ['ebook-convert', '--version'],
        'pandoc': ['pandoc', '--version'],
    }
    
    if tool_name not in tool_commands:
        return False, None
    
    command = tool_commands[tool_name]
    
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            return True, version_line
    except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
        pass
    
    return False, None


def get_file_size_mb(file_path: Path) -> float:
    """
    Get file size in megabytes.
    
    Args:
        file_path: Path to file
        
    Returns:
        Size in MB
    """
    size_bytes = file_path.stat().st_size
    return size_bytes / (1024 * 1024)


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def is_supported_format(format_name: str, supported_formats: list) -> bool:
    """
    Check if a format is in the supported list.
    
    Args:
        format_name: Format to check (without dot)
        supported_formats: List of supported formats
        
    Returns:
        True if supported
    """
    return format_name.lower().lstrip('.') in [f.lower().lstrip('.') for f in supported_formats]


def normalize_format(format_name: str) -> str:
    """
    Normalize format name (lowercase, no dot).
    
    Args:
        format_name: Format name
        
    Returns:
        Normalized format name
    """
    return format_name.lower().lstrip('.')


def get_temp_file(suffix: str = "") -> Path:
    """
    Create a temporary file path.
    
    Args:
        suffix: File suffix/extension
        
    Returns:
        Path to temporary file
    """
    import tempfile
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return Path(path)


def cleanup_temp_file(file_path: Path):
    """
    Safely remove a temporary file.
    
    Args:
        file_path: Path to file to remove
    """
    try:
        if file_path.exists():
            file_path.unlink()
    except Exception:
        pass


def ensure_directory(dir_path: Path) -> Path:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        dir_path: Directory path
        
    Returns:
        The directory path
    """
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def copy_file(source: Path, destination: Path) -> Path:
    """
    Copy a file to a destination.
    
    Args:
        source: Source file path
        destination: Destination file path
        
    Returns:
        Destination path
    """
    shutil.copy2(source, destination)
    return destination
