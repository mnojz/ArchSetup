"""
Task: Categorized Package Installation
Installs software defined in packages.json with real-time progress indicators.
"""

import json
from pathlib import Path
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
from core.tui import console, log_info, log_success, log_running, log_error
from core.pacman import pm
from core.logger import logger
from tasks import hikari_mpv


def needs_package_setup(packages: list) -> bool:
    """Include mpv customization when packages exist but Hikari is missing."""
    return "mpv" in packages and not hikari_mpv.is_configured()


def _configure_selected_packages(packages: list) -> bool:
    return hikari_mpv.run() if "mpv" in packages else True

def install_package_batch(category_name: str, packages: list) -> bool:
    """Installs a specific list of packages with a live progress bar."""
    if not packages:
        return True

    if not pm.prepare_transaction():
        log_error("System upgrade failed; package installation stopped.")
        return False

    succeeded = True
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold cyan]{task.fields[category]}"),
        BarColumn(bar_width=25),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TextColumn("[dim]({task.completed}/{task.total})[/]"),
        TextColumn("[yellow]{task.description}"),
        console=console,
        transient=True
    ) as progress:
        t_id = progress.add_task(packages[0], total=len(packages), category=category_name[:24])
        for pkg in packages:
            progress.update(t_id, description=pkg)
            if not pm.install_package(pkg):
                succeeded = False
            progress.update(t_id, advance=1)
    if succeeded:
        succeeded = _configure_selected_packages(packages)
    return succeeded

def run(manifest_path: Path = None, auto_confirm: bool = False, target_category: str = None, categories_list: list = None) -> bool:
    if categories_list is not None:
        categories = categories_list
    elif manifest_path and manifest_path.exists():
        with open(manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        categories = data.get("categories", [])
    else:
        log_info("packages.json not found; skipping package installation")
        return False
    
    if not pm.prepare_transaction():
        log_error("System upgrade failed; package installation stopped.")
        return False

    succeeded = True
    selected_packages = []
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold cyan]{task.fields[category]}"),
        BarColumn(bar_width=25),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TextColumn("[dim]({task.completed}/{task.total})[/]"),
        TextColumn("[yellow]{task.description}"),
        console=console,
        transient=True
    ) as progress:
        for cat in categories:
            if not cat.get("enabled", True):
                continue

            if target_category and cat.get("id") != target_category and target_category.lower() not in cat.get("name", "").lower():
                continue

            cat_name = cat.get("name", "Packages")
            pkgs = cat.get("packages", [])
            if not pkgs:
                continue
            selected_packages.extend(pkgs)

            t_id = progress.add_task(pkgs[0], total=len(pkgs), category=cat_name[:24])
            for pkg in pkgs:
                progress.update(t_id, description=pkg)
                if not pm.install_package(pkg):
                    succeeded = False
                progress.update(t_id, advance=1)
                
    if succeeded:
        succeeded = _configure_selected_packages(selected_packages)
    if succeeded:
        log_success("All selected package categories installed and configured successfully")
    else:
        log_error("Package installation or configuration failed. Check the summary and log.")
    return succeeded

