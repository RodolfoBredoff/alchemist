#!/bin/bash
# Alchemist File Converter - Installation Script

set -e

echo "╔════════════════════════════════════════╗"
echo "║  Alchemist File Converter Installer   ║"
echo "╚════════════════════════════════════════╝"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    echo "Please install Python 3.8 or higher from https://www.python.org/"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo -e "${RED}Error: Python $PYTHON_VERSION is installed, but Python $REQUIRED_VERSION or higher is required${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python $PYTHON_VERSION detected${NC}"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}Error: pip3 is not installed${NC}"
    echo "Please install pip: https://pip.pypa.io/en/stable/installation/"
    exit 1
fi

echo -e "${GREEN}✓ pip3 detected${NC}"
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install -q --upgrade pip
pip3 install -q -r requirements.txt || pip3 install -e .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Python dependencies installed${NC}"
else
    echo -e "${RED}Error: Failed to install Python dependencies${NC}"
    exit 1
fi

echo ""

# Check for optional dependencies
echo "Checking optional dependencies..."

# Check FFmpeg
if command -v ffmpeg &> /dev/null; then
    echo -e "${GREEN}✓ FFmpeg detected${NC}"
else
    echo -e "${YELLOW}⚠ FFmpeg not found${NC}"
    echo "  FFmpeg is required for video/audio conversions"
    echo "  Install it:"
    echo "    macOS:   brew install ffmpeg"
    echo "    Ubuntu:  sudo apt install ffmpeg"
    echo "    Windows: Download from https://ffmpeg.org/"
fi

# Check Calibre
if command -v ebook-convert &> /dev/null; then
    echo -e "${GREEN}✓ Calibre (ebook-convert) detected${NC}"
else
    echo -e "${YELLOW}⚠ Calibre not found${NC}"
    echo "  Calibre is required for EPUB→PDF and for AZW3, MOBI, KPF, IBA conversions"
    echo "  Install it:"
    echo "    macOS:   brew install --cask calibre"
    echo "    Ubuntu:  sudo apt install calibre"
    echo "    Windows: Download from https://calibre-ebook.com/"
fi

# Check Pandoc
if command -v pandoc &> /dev/null; then
    echo -e "${GREEN}✓ Pandoc detected${NC}"
else
    echo -e "${YELLOW}⚠ Pandoc not found${NC}"
    echo "  Pandoc enhances document conversions"
    echo "  Install it:"
    echo "    macOS:   brew install pandoc"
    echo "    Ubuntu:  sudo apt install pandoc"
    echo "    Windows: Download from https://pandoc.org/"
fi

echo ""

# Install the package
echo "Installing Alchemist..."
pip3 install -e .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Alchemist installed successfully${NC}"
else
    echo -e "${RED}Error: Failed to install Alchemist${NC}"
    exit 1
fi

echo ""
echo "═══════════════════════════════════════"
echo -e "${GREEN}Installation complete!${NC}"
echo "═══════════════════════════════════════"
echo ""
echo "Run 'alchemist' to start the converter"
echo ""

# Test installation
if command -v alchemist &> /dev/null; then
    echo -e "${GREEN}✓ Alchemist command is available${NC}"
else
    echo -e "${YELLOW}⚠ Alchemist command not found in PATH${NC}"
    echo "  You may need to add the Python scripts directory to your PATH"
    echo "  Or run: python3 -m alchemist"
fi

echo ""
