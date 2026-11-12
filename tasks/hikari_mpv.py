"""Configure native mpv with Hikari, UOSC, and Anime4K without prompts."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from core.logger import logger
from core.pacman import pm
from core.tui import log_error, log_running, log_success

INSTALLER_URL = "https://github.com/SCEPTICG/hikari-mpv/releases/latest/download/hikari.sh"


def default_config_dir() -> Path:
    """Follow native mpv's config discovery, including its legacy directory."""
    if mpv_home := os.environ.get("MPV_HOME"):
        return Path(mpv_home).expanduser()
    config_home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    config_dir = config_home / "mpv"
    legacy = Path.home() / ".mpv"
    return legacy if not config_dir.exists() and legacy.is_dir() else config_dir


def is_configured(config_dir: Path = None) -> bool:
    """Check the install record and files, including nonfatal Anime4K failures."""
    config_dir = config_dir if config_dir is not None else default_config_dir()
    try:
        fields = {}
        shaders = []
        for line in (config_dir / "hikari-installed.txt").read_text(encoding="utf-8").splitlines():
            key, separator, value = line.partition("=")
            if not separator:
                continue
            fields[key] = value
            if key == "file" and value.startswith("shaders/Anime4K_") and value.endswith(".glsl"):
                path = Path(value)
                if ".." in path.parts:
                    return False
                shaders.append(path)
        required = [
            Path("mpv.conf"), Path("hikari-upscale.conf"),
            Path("scripts/uosc/main.lua"), Path("scripts/thumbfast.lua"),
        ]
        return (
            fields.get("interface") == "uosc"
            and fields.get("anime4k") == "hikari"
            and bool(shaders)
            and all((config_dir / path).is_file() for path in required + shaders)
        )
    except (OSError, UnicodeError):
        return False


def run() -> bool:
    """Download the release installer, then install into the default user config."""
    try:
        for dependency in ("mpv", "curl", "unzip"):
            if not shutil.which(dependency):
                if not pm.install_package(dependency) or not shutil.which(dependency):
                    log_error(f"Hikari requires {dependency}; setup stopped")
                    return False

        config_dir = default_config_dir()
        log_running("Installing Hikari for mpv: UOSC interface and Anime4K...")
        with tempfile.TemporaryDirectory(prefix="archsetup-hikari-") as temporary_dir:
            installer = Path(temporary_dir) / "hikari.sh"
            code, _ = logger.run_cmd([
                "curl", "--fail", "--silent", "--show-error", "--location",
                "--retry", "2", "--connect-timeout", "20", "--max-time", "120",
                "--output", str(installer), INSTALLER_URL,
            ], check=False)
            if code != 0 or not installer.is_file() or installer.stat().st_size == 0:
                log_error("Hikari installer download failed; setup stopped")
                return False

            code, _ = logger.run_cmd([
                "bash", str(installer), "--install", "--yes",
                "--target", str(config_dir), "--interface", "uosc",
                "--anime4k", "yes", "--verbose",
            ], check=False)
            if code != 0:
                log_error(f"Hikari installer failed; check {logger.log_path_str}")
                return False

        if not is_configured(config_dir):
            log_error(f"Hikari, UOSC, or Anime4K is incomplete; check {logger.log_path_str}")
            return False
        log_success("mpv configured with Hikari, UOSC, and Anime4K")
        return True
    except (OSError, subprocess.SubprocessError) as exc:
        logger.log("HIKARI_FAIL", str(exc))
        log_error(f"Hikari setup failed; check {logger.log_path_str}")
        return False
