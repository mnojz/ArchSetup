"""Install the verified KDE Connect RemoteDesktop bridge and Hyprland fixes."""

import os
import subprocess
import time
from pathlib import Path

from core import auth
from core.logger import logger
from core.pacman import pm
from core.tui import log_error, log_info, log_running, log_success
from tasks.package_installer import install_package_batch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BRIDGE_URL = "https://github.com/gfhdhytghd/hypr-kdeconnect-fix.git"
# Tested with KDE Connect 26.08 and Hyprland 0.57; update deliberately.
BRIDGE_REVISION = "db98aff2a94f5c121fce3d54a399b607e8053ec6"
PACKAGES = (
    "kdeconnect", "xdg-desktop-portal", "xdg-desktop-portal-hyprland",
    "xdg-desktop-portal-gtk", "git", "cmake", "ninja", "gcc", "pkgconf",
    "qt6-base", "wayland", "libxkbcommon", "libei",
)
ARTIFACTS = (
    "bin/hypr-kdeconnect-portal",
    "share/xdg-desktop-portal/portals/hypr-kdeconnect.portal",
    "share/dbus-1/services/org.freedesktop.impl.portal.desktop.hypr_kdeconnect.service",
    "share/systemd/user/hypr-kdeconnect-portal.service",
)


def _command(command: list[str], **kwargs) -> bool:
    code, _ = logger.run_cmd(command, check=False, **kwargs)
    if code:
        log_error(f"KDE Connect setup failed: {' '.join(command)}. See {logger.log_path_str}")
    return code == 0


def _install_bridge(home: Path) -> bool:
    prefix = home / ".local"
    stamp = prefix / "share/archsetup/kde-connect-fix.revision"
    if (stamp.is_file() and stamp.read_text().strip() == BRIDGE_REVISION
            and all((prefix / name).is_file() for name in ARTIFACTS)):
        log_info("Verified KDE Connect bridge revision is already installed")
        return True

    # Arch supplies libei/libeis together. Require the tested system libraries;
    # do not silently fetch or install replacements for them.
    if not _command(["pkg-config", "--atleast-version=1.6", "libeis-1.0", "libei-1.0"]):
        log_error("KDE Connect bridge requires libei 1.6 or newer. Update the system and retry.")
        return False
    cache = Path(os.environ.get("XDG_CACHE_HOME", str(home / ".cache")))
    source = cache / "archsetup/kde-connect-fix" / BRIDGE_REVISION
    source.parent.mkdir(parents=True, exist_ok=True)
    if not source.exists():
        if not _command(["git", "clone", "--no-checkout", BRIDGE_URL, str(source)]):
            return False
    if not _command(["git", "checkout", "--detach", BRIDGE_REVISION], cwd=source):
        return False

    log_running("Building and testing the KDE Connect remote-input bridge...")
    build = source / "build"
    commands = [
        ["cmake", "-S", str(source), "-B", str(build), "-G", "Ninja",
         "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_INSTALL_PREFIX={prefix}",
         "-DBUILD_TESTING=ON", "-DHKCF_USE_BUNDLED_LIBEI=OFF"],
        ["cmake", "--build", str(build), "--parallel", str(min(os.cpu_count() or 1, 4))],
        ["ctest", "--test-dir", str(build), "--output-on-failure"],
        ["cmake", "--install", str(build)],
    ]
    for command in commands:
        if not _command(command):
            return False
    if not all((prefix / name).is_file() for name in ARTIFACTS):
        log_error("KDE Connect bridge installation is missing required files")
        return False
    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.write_text(BRIDGE_REVISION + "\n")
    return True


def _deploy_configuration(home: Path) -> None:
    # Match the repository-first policy used by Deploy User Dotfiles, including
    # clearing foreign parent symlinks before writing inside them.
    from tasks.dotfiles_deploy import _prepare_conflicts

    source = PROJECT_ROOT / "dotfiles/kdeconnect"
    replaced = []
    for child in sorted(source.iterdir()):
        _prepare_conflicts(child, home / child.name, replaced)
    for config in sorted(source.rglob("*")):
        if not config.is_file():
            continue
        target = home / config.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.resolve() == config.resolve():
            continue
        if not target.is_symlink():
            target.symlink_to(config)


def _restart_kdeconnect() -> bool:
    status = subprocess.run(
        ["busctl", "--user", "status", "org.kde.kdeconnect"],
        capture_output=True, text=True, check=False,
    )
    unit = next((line.split("=", 1)[1] for line in status.stdout.splitlines()
                 if line.startswith("UserUnit=")), None)
    if unit:
        return _command(["systemctl", "--user", "restart", unit])
    # Handle a daemon launched manually rather than by a systemd user unit.
    if status.returncode == 0:
        if not _command(["kquitapp6", "kdeconnectd"]):
            return False
        for _ in range(50):
            owner = subprocess.run(
                ["busctl", "--user", "call", "org.freedesktop.DBus",
                 "/org/freedesktop/DBus", "org.freedesktop.DBus", "NameHasOwner",
                 "s", "org.kde.kdeconnect"], capture_output=True, text=True, check=False,
            )
            if owner.returncode == 0 and owner.stdout.strip() == "b false":
                break
            time.sleep(0.1)
        else:
            log_error("KDE Connect did not exit; log out and back in to reset its input session")
            return False
    return _command([
        "busctl", "--user", "call", "org.freedesktop.DBus", "/org/freedesktop/DBus",
        "org.freedesktop.DBus", "StartServiceByName", "su", "org.kde.kdeconnect", "0",
    ])


def _activate() -> bool:
    bus = subprocess.run(
        ["systemctl", "--user", "show-environment"],
        capture_output=True, text=True, check=False,
    )
    if bus.returncode != 0:
        log_info("No user session bus available; KDE Connect fixes will apply at desktop login")
        return True
    if not _command(["systemctl", "--user", "daemon-reload"]):
        return False
    environment = dict(line.split("=", 1) for line in bus.stdout.splitlines() if "=" in line)
    if not (environment.get("WAYLAND_DISPLAY") and environment.get("HYPRLAND_INSTANCE_SIGNATURE")):
        log_info("No running Hyprland session; KDE Connect fixes will apply at desktop login")
        return True
    # Restart the frontend before KDE Connect: it retains stale session handles.
    for command in (
        ["systemctl", "--user", "restart", "xdg-desktop-portal"],
        ["systemctl", "--user", "restart", "hypr-kdeconnect-portal"],
    ):
        if not _command(command):
            return False
    if not _restart_kdeconnect():
        return False
    if not _command(["hyprctl", "reload", "config-only"]):
        return False
    devices = subprocess.run(
        ["busctl", "--user", "get-property", "org.freedesktop.portal.Desktop",
         "/org/freedesktop/portal/desktop", "org.freedesktop.portal.RemoteDesktop",
         "AvailableDeviceTypes"], capture_output=True, text=True, check=False,
    )
    if devices.returncode != 0 or devices.stdout.strip() != "u 3":
        log_error("RemoteDesktop portal does not advertise both mouse and keyboard support")
        return False
    return True


def run() -> bool:
    """Install as the logged-in user; request sudo only for missing packages."""
    if os.geteuid() == 0:
        log_error("Run KDE Connect Fix as your regular desktop user, not root")
        return False
    try:
        missing = [package for package in PACKAGES if not pm.is_installed(package)]
        if missing:
            if not auth.request_sudo_auth("KDE Connect dependencies"):
                return False
            if not install_package_batch("KDE Connect dependencies", missing):
                return False
        home = Path.home()
        if not _install_bridge(home):
            return False
        _deploy_configuration(home)
        if not _activate():
            return False
    except (OSError, subprocess.SubprocessError) as exc:
        log_error(f"KDE Connect setup failed: {exc}")
        return False
    log_success("KDE Connect remote input configured; bundled Hyprland dotfiles include the pointer fix")
    return True
