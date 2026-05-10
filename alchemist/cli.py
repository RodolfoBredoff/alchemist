"""
Interactive CLI interface for Alchemist file converter.
"""

import sys
from pathlib import Path
from typing import List, Optional

import questionary
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeRemainingColumn
from rich.table import Table
from rich import print as rprint

from .converters.registry import get_registry
from .converters.document import DocumentConverter
from .converters.ebook import EbookConverter
from .converters.media import MediaConverter
from .converters.calibre import CalibreConverter
from .concatenator import get_concatenator
from .utils import (
    detect_format,
    validate_file,
    create_output_path,
    create_concatenation_output_path,
    format_file_size,
    check_external_tool,
)

console = Console()


def initialize_converters():
    """Initialize and register all converters."""
    registry = get_registry()
    
    registry.register(DocumentConverter())
    registry.register(EbookConverter())
    registry.register(MediaConverter())
    registry.register(CalibreConverter())
    
    return registry


def show_banner():
    """Display application banner."""
    banner = """
    ╔═══════════════════════════════════════════════╗
    ║           🧪 ALCHEMIST 🧪                     ║
    ║      Universal File Converter                 ║
    ╚═══════════════════════════════════════════════╝
    """
    console.print(banner, style="bold cyan")


def check_dependencies():
    """Check and display status of external dependencies."""
    deps = {
        'ffmpeg': 'FFmpeg',
        'calibre': 'Calibre',
        'pandoc': 'Pandoc',
    }
    
    missing = []
    for tool_key, tool_name in deps.items():
        has_tool, version = check_external_tool(tool_key)
        if not has_tool:
            missing.append(tool_name)
    
    if missing:
        console.print(
            f"\n[yellow]Optional tools not found:[/yellow] {', '.join(missing)}",
            style="yellow"
        )
        console.print("[dim]Some conversions may not be available.[/dim]\n")


def get_file_path() -> Optional[Path]:
    """Prompt user for file path and validate it."""
    while True:
        file_path_str = questionary.path(
            "Digite o caminho do arquivo que deseja converter:"
        ).ask()
        
        if file_path_str is None:
            return None
        
        file_path = Path(file_path_str).expanduser().resolve()
        
        if not file_path.exists():
            console.print(f"[red]Erro:[/red] Arquivo não encontrado: {file_path}")
            retry = questionary.confirm("Tentar novamente?", default=True).ask()
            if not retry:
                return None
            continue
        
        if not file_path.is_file():
            console.print(f"[red]Erro:[/red] O caminho não é um arquivo: {file_path}")
            retry = questionary.confirm("Tentar novamente?", default=True).ask()
            if not retry:
                return None
            continue
        
        try:
            validate_file(file_path)
            return file_path
        except ValueError as e:
            console.print(f"[red]Erro:[/red] {e}")
            retry = questionary.confirm("Tentar novamente?", default=True).ask()
            if not retry:
                return None


def show_file_info(file_path: Path):
    """Display information about the selected file."""
    file_size = format_file_size(file_path.stat().st_size)
    file_format = detect_format(file_path)
    
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_row("[cyan]Arquivo:[/cyan]", str(file_path.name))
    table.add_row("[cyan]Formato:[/cyan]", file_format.upper())
    table.add_row("[cyan]Tamanho:[/cyan]", file_size)
    
    console.print(table)


def select_output_format(input_format: str, registry) -> Optional[str]:
    """Prompt user to select output format."""
    available_formats = registry.get_supported_outputs(input_format)
    
    if not available_formats:
        console.print(f"[red]Nenhum formato de saída disponível para {input_format}[/red]")
        return None
    
    format_choices = [fmt.upper() for fmt in available_formats]
    
    selected = questionary.select(
        "Selecione o formato de saída:",
        choices=format_choices
    ).ask()
    
    if selected is None:
        return None
    
    return selected.lower()


def convert_file(registry):
    """Handle file conversion workflow."""
    console.print("\n[bold cyan]Conversão de Arquivo[/bold cyan]\n")
    
    file_path = get_file_path()
    if file_path is None:
        return
    
    console.print()
    show_file_info(file_path)
    console.print()
    
    try:
        input_format = detect_format(file_path)
    except ValueError as e:
        console.print(f"[red]Erro:[/red] {e}")
        return
    
    output_format = select_output_format(input_format, registry)
    if output_format is None:
        return
    
    output_path = create_output_path(file_path, output_format)
    
    console.print(f"\n[cyan]Convertendo para:[/cyan] {output_path}\n")
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeRemainingColumn(),
            console=console
        ) as progress:
            task = progress.add_task(
                f"Convertendo {input_format} para {output_format}...",
                total=100
            )
            
            converter = registry.get_converter(input_format, output_format)
            result_path = converter.convert(
                file_path,
                output_path,
                progress=progress,
                task_id=task
            )
            
            progress.update(task, completed=100)
        
        console.print()
        console.print(
            Panel(
                f"[green]✓ Conversão bem-sucedida![/green]\n\n"
                f"Arquivo de saída: [cyan]{result_path}[/cyan]",
                border_style="green"
            )
        )
    
    except Exception as e:
        console.print()
        console.print(
            Panel(
                f"[red]✗ Conversão falhou[/red]\n\n"
                f"Erro: {str(e)}",
                border_style="red"
            )
        )


def get_multiple_files() -> Optional[List[Path]]:
    """Prompt user for multiple file paths."""
    files = []
    
    console.print("\n[cyan]Digite os caminhos dos arquivos para concatenar (pressione Enter com caminho vazio quando terminar):[/cyan]\n")
    
    while True:
        file_path_str = questionary.path(
            f"Arquivo {len(files) + 1}:"
        ).ask()
        
        if file_path_str is None:
            return None if len(files) == 0 else files
        
        if not file_path_str.strip():
            if len(files) < 2:
                console.print("[yellow]Você precisa de pelo menos 2 arquivos para concatenar[/yellow]")
                continue
            break
        
        file_path = Path(file_path_str).expanduser().resolve()
        
        if not file_path.exists():
            console.print(f"[red]Erro:[/red] Arquivo não encontrado: {file_path}")
            continue
        
        if not file_path.is_file():
            console.print(f"[red]Erro:[/red] O caminho não é um arquivo: {file_path}")
            continue
        
        try:
            validate_file(file_path)
            files.append(file_path)
            console.print(f"[green]✓ Adicionado:[/green] {file_path.name}")
        except ValueError as e:
            console.print(f"[red]Erro:[/red] {e}")
    
    return files if len(files) >= 2 else None


def concatenate_files():
    """Handle file concatenation workflow."""
    console.print("\n[bold cyan]Concatenação de Arquivos[/bold cyan]\n")
    
    files = get_multiple_files()
    if files is None or len(files) < 2:
        console.print("[yellow]Concatenação cancelada ou arquivos insuficientes[/yellow]")
        return
    
    formats = set()
    for file_path in files:
        try:
            fmt = detect_format(file_path)
            formats.add(fmt)
        except ValueError as e:
            console.print(f"[red]Erro ao detectar formato para {file_path.name}:[/red] {e}")
            return
    
    if len(formats) > 1:
        console.print(
            f"[red]Erro:[/red] Todos os arquivos devem ser do mesmo formato. "
            f"Formatos encontrados: {', '.join(formats)}"
        )
        return
    
    file_format = formats.pop()
    concatenator = get_concatenator()
    
    if not concatenator.can_concatenate(file_format):
        console.print(
            f"[yellow]Concatenação não suportada para o formato {file_format.upper()}.[/yellow]"
        )
        return
    
    output_path = create_concatenation_output_path(file_format)
    
    console.print(f"\n[cyan]Concatenando {len(files)} arquivos...[/cyan]")
    console.print(f"[cyan]Saída:[/cyan] {output_path}\n")
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeRemainingColumn(),
            console=console
        ) as progress:
            task = progress.add_task(
                f"Concatenando arquivos {file_format.upper()}...",
                total=100
            )
            
            result_path = concatenator.concatenate(
                files,
                output_path,
                file_format,
                progress=progress,
                task_id=task
            )
            
            progress.update(task, completed=100)
        
        console.print()
        console.print(
            Panel(
                f"[green]✓ Concatenação bem-sucedida![/green]\n\n"
                f"Arquivo de saída: [cyan]{result_path}[/cyan]",
                border_style="green"
            )
        )
    
    except Exception as e:
        console.print()
        console.print(
            Panel(
                f"[red]✗ Concatenação falhou[/red]\n\n"
                f"Erro: {str(e)}",
                border_style="red"
            )
        )


def show_main_menu() -> Optional[str]:
    """Display main menu and get user choice."""
    choices = [
        "Converter um arquivo",
        "Concatenar arquivos",
        "Mostrar formatos suportados",
        "Sair"
    ]
    
    choice = questionary.select(
        "\nO que você gostaria de fazer?",
        choices=choices
    ).ask()
    
    return choice


def show_supported_formats(registry):
    """Display table of supported format conversions."""
    console.print("\n[bold cyan]Conversões de Formato Suportadas[/bold cyan]\n")
    
    formats = registry.get_all_supported_formats()
    
    if not formats:
        console.print("[yellow]Nenhum conversor registrado[/yellow]")
        return
    
    table = Table(title="Conversões Disponíveis", show_header=True, header_style="bold magenta")
    table.add_column("Formato de Entrada", style="cyan", justify="center")
    table.add_column("Formatos de Saída", style="green")
    
    for input_fmt in sorted(formats.keys()):
        output_fmts = ', '.join(sorted(formats[input_fmt]))
        table.add_row(input_fmt.upper(), output_fmts.upper())
    
    console.print(table)
    console.print()


def main():
    """Main entry point for the CLI application."""
    try:
        show_banner()
        
        registry = initialize_converters()
        
        check_dependencies()
        
        while True:
            choice = show_main_menu()
            
            if choice is None or choice == "Sair":
                console.print("\n[cyan]Obrigado por usar o Alchemist! Até logo! 👋[/cyan]\n")
                sys.exit(0)
            
            elif choice == "Converter um arquivo":
                convert_file(registry)
            
            elif choice == "Concatenar arquivos":
                concatenate_files()
            
            elif choice == "Mostrar formatos suportados":
                show_supported_formats(registry)
    
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Operação cancelada pelo usuário[/yellow]\n")
        sys.exit(0)
    
    except Exception as e:
        console.print(f"\n[red]Erro inesperado:[/red] {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
