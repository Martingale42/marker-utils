"""Command-line interface for marker-utils."""

from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from marker_utils.cut import cut_command
from marker_utils.rename import rename_command

console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="marker_util")
def main():
    """PDF utility tool for renaming and splitting PDF files."""
    pass


@main.command()
@click.option(
    "--input_dir",
    "-i",
    required=True,
    type=click.Path(exists=True),
    help="Input PDF file or directory containing PDFs",
)
@click.option(
    "--output_dir",
    "-o",
    default=".",
    type=click.Path(),
    help="Output directory (default: current directory)",
)
@click.option("--verbose", "-v", is_flag=True, help="Show detailed progress")
def rename(input_dir, output_dir, verbose):
    """
    Rename PDF files to safe filenames.

    Replaces spaces, dashes, and special characters with underscores.

    Examples:
        marker_util rename --input_dir file.pdf --output_dir ./
        marker_util rename --input_dir /path/to/pdfs/ --output_dir ./renamed/
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)

    try:
        renamed_files = rename_command(input_path, output_path, verbose)

        if renamed_files:
            console.print(f"[green]✓[/green] Renamed {len(renamed_files)} file(s)")
            if verbose:
                for old_name, new_name in renamed_files:
                    console.print(f"  {old_name} → {new_name}")
        else:
            console.print("[yellow]No PDF files found to rename[/yellow]")

    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        raise click.Exit(1)


@main.command()
@click.option(
    "--input_dir",
    "-i",
    required=True,
    type=click.Path(exists=True),
    help="Input PDF file or directory containing PDFs",
)
@click.option(
    "--output_dir",
    "-o",
    required=True,
    type=click.Path(),
    help="Output directory for split PDFs",
)
@click.option(
    "--level",
    "-l",
    default=1,
    type=click.IntRange(1, 5),
    help="Bookmark level to split at (1=chapters, 2=sections, etc.)",
)
@click.option(
    "--strategy",
    "-s",
    default="auto",
    type=click.Choice(["auto", "bookmark", "pattern"]),
    help="Splitting strategy (auto, bookmark, or pattern)",
)
@click.option(
    "--min_pages",
    "-m",
    default=1,
    type=click.IntRange(1, 100),
    help="Minimum pages per split",
)
@click.option("--verbose", "-v", is_flag=True, help="Show detailed progress")
def cut(input_dir, output_dir, level, strategy, min_pages, verbose):
    """
    Split PDF files by chapters or sections.

    Automatically detects chapter/section boundaries using bookmarks or text patterns.

    Examples:
        marker_util cut --input_dir book.pdf --output_dir ./chapters/
        marker_util cut --input_dir /pdf/folder/ --output_dir ./split/
        marker_util cut --input_dir book.pdf --output_dir ./sections/ --level 2
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task("Processing PDFs...", total=None)

            results = cut_command(
                input_path,
                output_path,
                level=level,
                strategy=strategy,
                min_pages=min_pages,
                verbose=verbose,
                progress=progress,
                task_id=task,
            )

        if results:
            console.print(f"[green]✓[/green] Processed {len(results)} PDF(s)")
            for pdf_name, num_splits in results:
                console.print(f"  {pdf_name}: {num_splits} parts created")
        else:
            console.print("[yellow]No PDF files found to process[/yellow]")

    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        raise click.Exit(1)


if __name__ == "__main__":
    main()
