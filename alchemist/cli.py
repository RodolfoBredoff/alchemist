"""
Interactive CLI interface for Alchemist file converter.
"""

import sys
import os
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


def list_files_in_directory(directory: Path, show_hidden: bool = False) -> List[Path]:
    """List all files in a directory."""
    try:
        files = []
        for item in directory.iterdir():
            if item.is_file():
                if show_hidden or not item.name.startswith('.'):
                    files.append(item)
        return sorted(files, key=lambda x: x.name.lower())
    except PermissionError:
        return []


def list_directories_in_directory(directory: Path, show_hidden: bool = False) -> List[Path]:
    """List all subdirectories in a directory."""
    try:
        dirs = []
        for item in directory.iterdir():
            if item.is_dir():
                if show_hidden or not item.name.startswith('.'):
                    dirs.append(item)
        return sorted(dirs, key=lambda x: x.name.lower())
    except PermissionError:
        return []


def show_path_examples():
    """Display examples of correct path formats."""
    console.print("\n[cyan]Exemplos de formatos de caminho:[/cyan]")
    console.print("  [dim]• Caminho relativo:[/dim]      [green]documento.pdf[/green]")
    console.print("  [dim]• Subpasta:[/dim]             [green]downloads/arquivo.epub[/green]")
    console.print("  [dim]• Caminho absoluto (Mac):[/dim] [green]/Users/seu_usuario/Documents/livro.pdf[/green]")
    console.print("  [dim]• Home directory:[/dim]       [green]~/Documents/arquivo.txt[/green]")
    console.print()


def browse_for_file(start_directory: Optional[Path] = None) -> Optional[Path]:
    """Interactive file browser."""
    current_dir = start_directory or Path.cwd()
    
    while True:
        console.print(f"\n[cyan]📁 Pasta atual:[/cyan] [bold]{current_dir}[/bold]")
        
        files = list_files_in_directory(current_dir)
        dirs = list_directories_in_directory(current_dir)
        
        if not files and not dirs:
            console.print("[yellow]Esta pasta está vazia ou você não tem permissão para acessá-la.[/yellow]")
            if current_dir.parent != current_dir:
                go_back = questionary.confirm(
                    "Voltar para a pasta anterior?", 
                    default=True
                ).ask()
                if go_back:
                    current_dir = current_dir.parent
                    continue
            return None
        
        choices = []
        
        if current_dir.parent != current_dir:
            choices.append("📁 .. (Voltar)")
        
        for directory in dirs[:20]:
            choices.append(f"📁 {directory.name}/")
        
        if len(dirs) > 20:
            choices.append(f"[dim]... e mais {len(dirs) - 20} pastas[/dim]")
        
        for file in files[:30]:
            size = format_file_size(file.stat().st_size)
            choices.append(f"📄 {file.name} ({size})")
        
        if len(files) > 30:
            choices.append(f"[dim]... e mais {len(files) - 30} arquivos[/dim]")
        
        choices.extend([
            "---",
            "✏️  Digitar caminho manualmente",
            "❌ Cancelar"
        ])
        
        choice = questionary.select(
            "Selecione um arquivo ou navegue para outra pasta:",
            choices=choices
        ).ask()
        
        if choice is None or choice == "❌ Cancelar":
            return None
        
        if choice == "✏️  Digitar caminho manualmente":
            return get_manual_file_path(current_dir)
        
        if choice == "📁 .. (Voltar)":
            current_dir = current_dir.parent
            continue
        
        if choice.startswith("📁 "):
            dir_name = choice.replace("📁 ", "").rstrip("/")
            if dir_name == ".. (Voltar)":
                current_dir = current_dir.parent
            else:
                new_dir = current_dir / dir_name
                if new_dir.exists() and new_dir.is_dir():
                    current_dir = new_dir
            continue
        
        if choice.startswith("📄 "):
            file_name = choice.replace("📄 ", "").split(" (")[0]
            file_path = current_dir / file_name
            if file_path.exists() and file_path.is_file():
                try:
                    validate_file(file_path)
                    return file_path
                except ValueError as e:
                    console.print(f"[red]Erro:[/red] {e}")
                    retry = questionary.confirm("Escolher outro arquivo?", default=True).ask()
                    if not retry:
                        return None
                    continue


def get_manual_file_path(current_dir: Path) -> Optional[Path]:
    """Get file path from manual user input with validation."""
    console.print(f"\n[cyan]Pasta atual:[/cyan] {current_dir}")
    show_path_examples()
    
    while True:
        file_path_str = questionary.text(
            "Digite o caminho do arquivo:",
            default=""
        ).ask()
        
        if file_path_str is None or not file_path_str.strip():
            return None
        
        file_path_str = file_path_str.strip()
        
        try:
            if file_path_str.startswith('~'):
                file_path = Path(file_path_str).expanduser().resolve()
            elif file_path_str.startswith('/'):
                file_path = Path(file_path_str).resolve()
            else:
                file_path = (current_dir / file_path_str).resolve()
        except Exception as e:
            console.print(f"[red]Erro:[/red] Caminho inválido: {e}")
            show_path_examples()
            
            retry = questionary.confirm("Tentar novamente?", default=True).ask()
            if not retry:
                return None
            continue
        
        if not file_path.exists():
            console.print(f"[red]Erro:[/red] Arquivo não encontrado: [yellow]{file_path}[/yellow]")
            console.print("\n[dim]Verifique se:[/dim]")
            console.print("  [dim]• O nome do arquivo está correto[/dim]")
            console.print("  [dim]• O caminho está correto[/dim]")
            console.print("  [dim]• O arquivo realmente existe neste local[/dim]")
            show_path_examples()
            
            retry = questionary.confirm("Tentar novamente?", default=True).ask()
            if not retry:
                return None
            continue
        
        if not file_path.is_file():
            console.print(f"[red]Erro:[/red] O caminho é uma pasta, não um arquivo: [yellow]{file_path}[/yellow]")
            console.print("[dim]Dica: Certifique-se de incluir o nome do arquivo no final do caminho.[/dim]")
            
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


def get_file_path() -> Optional[Path]:
    """Prompt user for file path with interactive browsing."""
    current_dir = Path.cwd()
    
    console.print(f"\n[cyan]📁 Pasta atual:[/cyan] [bold]{current_dir}[/bold]")
    
    files = list_files_in_directory(current_dir)
    
    if files:
        console.print(f"\n[green]Encontrados {len(files)} arquivo(s) nesta pasta:[/green]")
        
        table = Table(show_header=True, header_style="bold cyan", box=None)
        table.add_column("Arquivo", style="green")
        table.add_column("Tamanho", justify="right", style="yellow")
        
        for file in files[:10]:
            size = format_file_size(file.stat().st_size)
            table.add_row(file.name, size)
        
        if len(files) > 10:
            table.add_row(f"[dim]... e mais {len(files) - 10} arquivos[/dim]", "")
        
        console.print(table)
    else:
        console.print("\n[yellow]Nenhum arquivo encontrado nesta pasta.[/yellow]")
    
    choice = questionary.select(
        "\nComo você quer selecionar o arquivo?",
        choices=[
            "🔍 Navegar pelas pastas",
            "✏️  Digitar caminho manualmente",
            "❌ Cancelar"
        ]
    ).ask()
    
    if choice is None or choice == "❌ Cancelar":
        return None
    
    if choice == "🔍 Navegar pelas pastas":
        return browse_for_file(current_dir)
    
    if choice == "✏️  Digitar caminho manualmente":
        return get_manual_file_path(current_dir)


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
    
    console.print("\n[cyan]Selecione os arquivos para concatenar:[/cyan]")
    console.print("[dim]Você precisará de pelo menos 2 arquivos do mesmo formato.[/dim]\n")
    
    while True:
        if files:
            console.print(f"\n[green]✓ Arquivos selecionados ({len(files)}):[/green]")
            for i, f in enumerate(files, 1):
                size = format_file_size(f.stat().st_size)
                console.print(f"  {i}. [cyan]{f.name}[/cyan] ({size})")
            console.print()
        
        choice = questionary.select(
            f"{'Adicionar' if files else 'Selecionar'} arquivo {len(files) + 1}:",
            choices=[
                "➕ Adicionar arquivo",
                "✅ Finalizar seleção (mínimo 2 arquivos)" if len(files) >= 2 else "[dim]✅ Finalizar (precisa de pelo menos 2)[/dim]",
                "❌ Cancelar"
            ]
        ).ask()
        
        if choice is None or choice == "❌ Cancelar":
            return None
        
        if "Finalizar" in choice:
            if len(files) < 2:
                console.print("[yellow]Você precisa selecionar pelo menos 2 arquivos para concatenar.[/yellow]")
                continue
            return files
        
        if choice == "➕ Adicionar arquivo":
            file_path = get_file_path()
            
            if file_path is None:
                if len(files) >= 2:
                    finish = questionary.confirm(
                        "Deseja finalizar com os arquivos já selecionados?",
                        default=True
                    ).ask()
                    if finish:
                        return files
                continue
            
            if file_path in files:
                console.print("[yellow]Este arquivo já foi adicionado![/yellow]")
                continue
            
            try:
                validate_file(file_path)
                files.append(file_path)
                console.print(f"[green]✓ Adicionado:[/green] {file_path.name}")
            except ValueError as e:
                console.print(f"[red]Erro:[/red] {e}")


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
