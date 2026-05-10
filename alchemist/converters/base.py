"""
Base converter class that all format converters inherit from.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional, Dict, Any
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskID


class ConversionError(Exception):
    """Raised when a conversion fails."""
    pass


class BaseConverter(ABC):
    """
    Abstract base class for all file converters.
    
    Each converter must define:
    - supported_inputs: List of input formats (lowercase extensions without dot)
    - supported_outputs: List of output formats (lowercase extensions without dot)
    - convert(): Implementation of the conversion logic
    """
    
    def __init__(self):
        self.supported_inputs: List[str] = []
        self.supported_outputs: List[str] = []
        self.name: str = self.__class__.__name__
        self.description: str = ""
        
    @abstractmethod
    def can_convert(self, from_format: str, to_format: str) -> bool:
        """
        Check if this converter can handle the conversion.
        
        Args:
            from_format: Source format (without dot, lowercase)
            to_format: Target format (without dot, lowercase)
            
        Returns:
            True if conversion is supported, False otherwise
        """
        pass
    
    @abstractmethod
    def convert(
        self, 
        input_path: Path, 
        output_path: Path, 
        progress: Optional[Progress] = None,
        task_id: Optional[TaskID] = None,
        **options: Any
    ) -> Path:
        """
        Convert a file from one format to another.
        
        Args:
            input_path: Path to input file
            output_path: Path to output file
            progress: Optional Rich progress bar
            task_id: Optional progress task ID
            **options: Additional conversion options
            
        Returns:
            Path to the converted file
            
        Raises:
            ConversionError: If conversion fails
        """
        pass
    
    def validate_input(self, input_path: Path, expected_format: str) -> bool:
        """
        Validate that the input file exists and has the expected format.
        
        Args:
            input_path: Path to input file
            expected_format: Expected format (without dot, lowercase)
            
        Returns:
            True if valid, False otherwise
        """
        if not input_path.exists():
            raise ConversionError(f"Input file not found: {input_path}")
        
        if not input_path.is_file():
            raise ConversionError(f"Input path is not a file: {input_path}")
        
        actual_format = input_path.suffix.lower().lstrip('.')
        if actual_format != expected_format.lower():
            raise ConversionError(
                f"Format mismatch: expected {expected_format}, got {actual_format}"
            )
        
        return True
    
    def prepare_output_path(self, output_path: Path) -> Path:
        """
        Prepare the output path, creating parent directories if needed.
        
        Args:
            output_path: Desired output path
            
        Returns:
            Validated output path
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        return output_path
    
    def get_supported_formats(self) -> Dict[str, List[str]]:
        """
        Get dictionary of supported format conversions.
        
        Returns:
            Dict mapping input formats to list of output formats
        """
        formats = {}
        for input_fmt in self.supported_inputs:
            formats[input_fmt] = [
                output_fmt for output_fmt in self.supported_outputs
                if self.can_convert(input_fmt, output_fmt)
            ]
        return formats
    
    def update_progress(
        self, 
        progress: Optional[Progress], 
        task_id: Optional[TaskID], 
        advance: float = 1.0,
        description: Optional[str] = None
    ):
        """
        Update progress bar if available.
        
        Args:
            progress: Rich progress instance
            task_id: Task ID
            advance: Amount to advance progress
            description: Optional description update
        """
        if progress and task_id is not None:
            if description:
                progress.update(task_id, description=description)
            progress.update(task_id, advance=advance)
    
    def __repr__(self) -> str:
        return f"{self.name}(inputs={self.supported_inputs}, outputs={self.supported_outputs})"
