"""
Task: Desktop Integration & MIME Repair
Configures Nautilus startup, Dolphin menus, and XDG MIME caches.
"""

import os
import subprocess
import shutil
from pathlib import Path
from core.tui import log_info, log_success, log_warning, log_running, prompt_yes_no
from core.logger import logger


def _configure_nautilus_launcher() -> None:
    """Keep GTK renderer initialization from waking a suspended NVIDIA GPU."""
    source = Path("/usr/share/applications/org.gnome.Nautilus.desktop")
    if not source.is_file():
        log_info("Nautilus is not installed; skipping its launcher configuration")
        return

    # Use the installed entry to retain its translations, actions, and MIME types.
    lines = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if line == "Exec=nautilus" or line.startswith("Exec=nautilus "):
            line = "Exec=env GSK_RENDERER=gl " + line.removeprefix("Exec=")
        elif line == "DBusActivatable=true":
            # D-Bus activation would bypass the renderer setting in Exec.
            line = "DBusActivatable=false"
        lines.append(line)

    data_dir = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    applications = data_dir / "applications"
    applications.mkdir(parents=True, exist_ok=True)
    target = applications / source.name
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if shutil.which("update-desktop-database"):
        logger.run_cmd(["update-desktop-database", str(applications)])
    log_success("Nautilus launcher configured to use OpenGL")


def run(auto_confirm: bool = False) -> bool:
    try:
        return _configure(auto_confirm)
    except (OSError, subprocess.SubprocessError) as exc:
        log_warning(f"Desktop integration failed: {exc}")
        return False


def _configure(auto_confirm: bool = False) -> bool:
    if not prompt_yes_no("Configure file-manager launchers, associations, and menus?", default=True, auto_confirm=auto_confirm):
        log_info("Skipping desktop integration")
        return True

    _configure_nautilus_launcher()

    arch_menu = Path("/etc/xdg/menus/arch-applications.menu")
    target_menu = Path("/etc/xdg/menus/applications.menu")

    if arch_menu.exists():
        log_running("Linking arch-applications.menu → applications.menu...")
        logger.run_cmd(["sudo", "ln", "-sf", str(arch_menu), str(target_menu)])
    else:
        log_warning("arch-applications.menu not found; skipping menu link")

    # Clear old Sycoca cache
    for cache_f in Path.home().glob(".cache/ksycoca6_*"):
        try:
            cache_f.unlink()
        except Exception:
            pass

    if shutil.which("kbuildsycoca6"):
        log_running("Rebuilding KSycoca6 cache...")
        logger.run_cmd(["kbuildsycoca6", "--noincremental"])

    if shutil.which("update-mime-database"):
        log_running("Updating system MIME database...")
        logger.run_cmd(["sudo", "update-mime-database", "/usr/share/mime"])

    log_success("File-manager launchers, Dolphin associations, and MIME database updated")
    return True

