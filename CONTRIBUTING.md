# Contributing to Alchemist

Thank you for your interest in contributing to Alchemist! This document provides guidelines and instructions for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/yourusername/alchemist.git
   cd alchemist
   ```
3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install in development mode:
   ```bash
   pip install -e ".[dev]"
   ```

## Development Workflow

1. Create a new branch for your feature:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes

3. Test your changes:
   ```bash
   python -m alchemist
   ```

4. Format your code (if black is installed):
   ```bash
   black alchemist/
   ```

5. Commit your changes:
   ```bash
   git add .
   git commit -m "Description of your changes"
   ```

6. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

7. Open a Pull Request on GitHub

## Adding a New Converter

To add support for a new file format:

1. Create a new converter class in `alchemist/converters/`:

```python
from .base import BaseConverter, ConversionError

class YourConverter(BaseConverter):
    def __init__(self):
        super().__init__()
        self.name = "YourConverter"
        self.description = "Converts YourFormat files"
        self.supported_inputs = ['format1', 'format2']
        self.supported_outputs = ['format3', 'format4']
    
    def can_convert(self, from_format: str, to_format: str) -> bool:
        # Implement conversion capability check
        pass
    
    def convert(self, input_path, output_path, progress=None, task_id=None, **options):
        # Implement conversion logic
        pass
```

2. Register the converter in `alchemist/cli.py`:

```python
def initialize_converters():
    registry = get_registry()
    registry.register(YourConverter())
    return registry
```

3. Update the README with supported formats

## Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to classes and functions
- Keep functions focused and small
- Use meaningful variable names

## Testing

While we don't have automated tests yet, please manually test:

1. Your new converter with various file sizes
2. Error handling (missing files, corrupted files, etc.)
3. Progress bar functionality
4. Output file quality

## Documentation

When adding features, update:

- README.md with new format support
- Docstrings in your code
- Any relevant examples

## Pull Request Guidelines

- Provide a clear description of the changes
- Reference any related issues
- Include examples of how to use new features
- Update documentation as needed
- Keep PRs focused on a single feature or fix

## Areas We Need Help With

- Unit and integration tests
- Support for more file formats
- Performance optimizations
- Command-line argument mode
- Better error messages
- Localization/translations
- Documentation improvements

## Questions?

Feel free to open an issue for:
- Questions about the codebase
- Feature requests
- Bug reports
- General discussions

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help newcomers learn
- Focus on what's best for the project

Thank you for contributing! 🎉
