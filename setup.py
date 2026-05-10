#!/usr/bin/env python3
"""
Setup script for Alchemist file converter.
"""

from setuptools import setup, find_packages
from pathlib import Path

this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8") if (this_directory / "README.md").exists() else ""

setup(
    name="alchemist-converter",
    version="0.1.0",
    author="Rodolfo Morais",
    description="Universal file converter CLI tool supporting ebooks, documents, and media files",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/alchemist",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "ebooklib>=0.18",
        "PyPDF2>=3.0.0",
        "Pillow>=10.0.0",
        "python-docx>=1.1.0",
        "pypandoc>=1.12",
        "striprtf>=0.0.26",
        "ffmpeg-python>=0.2.0",
        "questionary>=2.0.0",
        "rich>=13.0.0",
        "python-magic>=0.4.27",
        "beautifulsoup4>=4.12.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "alchemist=alchemist.cli:main",
        ],
    },
)
