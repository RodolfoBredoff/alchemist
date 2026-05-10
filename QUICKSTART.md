# 🚀 Alchemist - Quick Start Guide

Get started with Alchemist in 3 simple steps!

## Step 1: Install Alchemist

Choose your preferred installation method:

### Option A: Using pip (Recommended)

```bash
cd /Users/rodolfomorais/Documents/projetos/alchemist
pip install -e .
```

### Option B: Using the installation script

```bash
cd /Users/rodolfomorais/Documents/projetos/alchemist
./install.sh
```

The installer will:
- Check Python version (3.8+ required)
- Install all Python dependencies
- Check for optional tools (FFmpeg, Calibre)
- Make the `alchemist` command available

## Step 2: Install Optional Tools (Recommended)

For full functionality, install these optional tools:

### FFmpeg (for video/audio conversion)

```bash
brew install ffmpeg
```

### Calibre (for proprietary ebook formats)

```bash
brew install --cask calibre
```

### Pandoc (optional, enhances document conversion)

```bash
brew install pandoc
```

## Step 3: Run Alchemist

```bash
alchemist
```

You'll see the beautiful interactive interface:

```
    ╔═══════════════════════════════════════════════╗
    ║           🧪 ALCHEMIST 🧪                     ║
    ║      Universal File Converter                 ║
    ╚═══════════════════════════════════════════════╝

? What would you like to do?
  > Convert a file
    Concatenate files
    Show supported formats
    Exit
```

## Example Workflows

### Convert an EPUB to PDF

1. Run `alchemist`
2. Select "Convert a file"
3. Enter path to your EPUB file
4. Select "PDF" as output format
5. Wait for conversion (with progress bar!)
6. Find your PDF in the `conversions/` folder

### Extract Audio from Video

1. Run `alchemist`
2. Select "Convert a file"
3. Enter path to your video file (MP4, AVI, etc.)
4. Select "MP3" (or WAV, AAC) as output format
5. Your audio file will be saved in `conversions/`

### Merge Multiple PDFs

1. Run `alchemist`
2. Select "Concatenate files"
3. Enter paths to your PDF files (one by one)
4. Press Enter with empty path when done
5. Your merged PDF will be in `conversions/`

### Convert Word Document to Text

1. Run `alchemist`
2. Select "Convert a file"
3. Enter path to your DOCX file
4. Select "TXT" as output format
5. Done!

## Troubleshooting

### Command not found: alchemist

Try running as a module:
```bash
python -m alchemist
```

Or make sure the Python scripts directory is in your PATH.

### "FFmpeg not found" error

Install FFmpeg:
```bash
brew install ffmpeg
```

### "Calibre not found" error

Install Calibre:
```bash
brew install --cask calibre
```

### Permission errors

Make sure you have:
- Read access to input files
- Write access to current directory (for `conversions/` folder)

## Tips

- All converted files are saved in a `conversions/` folder in your current directory
- Files are named: `original_name_converted.extension`
- Concatenated files include a timestamp
- The app shows file size and format before conversion
- Progress bars show conversion status
- All conversions preserve quality as much as possible

## Need Help?

- Read the full README.md for detailed documentation
- Check CONTRIBUTING.md if you want to add features
- Open an issue on GitHub for bugs or questions

## What's Next?

Try converting:
- Ebooks between formats
- Extracting text from PDFs
- Converting videos to audio
- Merging documents
- Any file format we support!

Enjoy using Alchemist! 🧪✨
