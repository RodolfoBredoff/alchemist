"""
Registry for managing and discovering available converters.
"""

from typing import Dict, List, Optional, Type, Tuple
from pathlib import Path
from .base import BaseConverter, ConversionError


class ConverterRegistry:
    """
    Centralized registry for all file converters.
    
    Manages converter registration, discovery, and selection.
    """
    
    def __init__(self):
        self._converters: List[BaseConverter] = []
        self._format_map: Dict[Tuple[str, str], BaseConverter] = {}
        
    def register(self, converter: BaseConverter):
        """
        Register a converter instance.
        
        Args:
            converter: Converter instance to register
        """
        if converter not in self._converters:
            self._converters.append(converter)
            self._build_format_map()
    
    def register_class(self, converter_class: Type[BaseConverter]):
        """
        Register a converter class (will instantiate it).
        
        Args:
            converter_class: Converter class to register
        """
        converter = converter_class()
        self.register(converter)
    
    def _build_format_map(self):
        """Build internal mapping of format pairs to converters."""
        self._format_map.clear()
        for converter in self._converters:
            for input_fmt in converter.supported_inputs:
                for output_fmt in converter.supported_outputs:
                    if converter.can_convert(input_fmt, output_fmt):
                        key = (input_fmt.lower(), output_fmt.lower())
                        self._format_map[key] = converter
    
    def get_converter(self, from_format: str, to_format: str) -> Optional[BaseConverter]:
        """
        Get the appropriate converter for a format conversion.
        
        Args:
            from_format: Source format (without dot, lowercase)
            to_format: Target format (without dot, lowercase)
            
        Returns:
            Converter instance or None if not supported
        """
        key = (from_format.lower(), to_format.lower())
        return self._format_map.get(key)
    
    def can_convert(self, from_format: str, to_format: str) -> bool:
        """
        Check if a conversion is supported.
        
        Args:
            from_format: Source format (without dot, lowercase)
            to_format: Target format (without dot, lowercase)
            
        Returns:
            True if conversion is supported
        """
        return self.get_converter(from_format, to_format) is not None
    
    def get_supported_outputs(self, input_format: str) -> List[str]:
        """
        Get all supported output formats for a given input format.
        
        Args:
            input_format: Input format (without dot, lowercase)
            
        Returns:
            List of supported output formats
        """
        outputs = set()
        input_format = input_format.lower()
        
        for (in_fmt, out_fmt), converter in self._format_map.items():
            if in_fmt == input_format:
                outputs.add(out_fmt)
        
        return sorted(list(outputs))
    
    def get_supported_inputs(self) -> List[str]:
        """
        Get all supported input formats across all converters.
        
        Returns:
            List of supported input formats
        """
        inputs = set()
        for converter in self._converters:
            inputs.update(converter.supported_inputs)
        return sorted(list(inputs))
    
    def get_all_supported_formats(self) -> Dict[str, List[str]]:
        """
        Get complete mapping of all supported conversions.
        
        Returns:
            Dict mapping input formats to lists of output formats
        """
        format_dict: Dict[str, List[str]] = {}
        
        for input_fmt in self.get_supported_inputs():
            outputs = self.get_supported_outputs(input_fmt)
            if outputs:
                format_dict[input_fmt] = outputs
        
        return format_dict
    
    def list_converters(self) -> List[BaseConverter]:
        """
        Get list of all registered converters.
        
        Returns:
            List of converter instances
        """
        return self._converters.copy()
    
    def convert(
        self, 
        input_path: Path, 
        output_path: Path, 
        from_format: Optional[str] = None,
        to_format: Optional[str] = None,
        **options
    ) -> Path:
        """
        Perform a conversion using the appropriate converter.
        
        Args:
            input_path: Path to input file
            output_path: Path to output file
            from_format: Source format (auto-detected if None)
            to_format: Target format (auto-detected if None)
            **options: Additional conversion options
            
        Returns:
            Path to converted file
            
        Raises:
            ConversionError: If conversion is not supported or fails
        """
        if from_format is None:
            from_format = input_path.suffix.lower().lstrip('.')
        else:
            from_format = from_format.lower().lstrip('.')
            
        if to_format is None:
            to_format = output_path.suffix.lower().lstrip('.')
        else:
            to_format = to_format.lower().lstrip('.')
        
        converter = self.get_converter(from_format, to_format)
        
        if converter is None:
            available = self.get_supported_outputs(from_format)
            if available:
                raise ConversionError(
                    f"Conversion from {from_format} to {to_format} not supported. "
                    f"Available outputs for {from_format}: {', '.join(available)}"
                )
            else:
                raise ConversionError(
                    f"Format {from_format} is not supported for conversion."
                )
        
        return converter.convert(input_path, output_path, **options)


_global_registry = ConverterRegistry()


def get_registry() -> ConverterRegistry:
    """Get the global converter registry."""
    return _global_registry
