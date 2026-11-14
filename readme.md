# 🚀 ArchSetup: Arch Linux + Hyprland Post-Install Suite

[![Arch Linux](https://img.shields.io/badge/Arch_Linux-1793D1?style=for-the-badge&logo=arch-linux&logoColor=white)](https://archlinux.org)
[![Hyprland](https://img.shields.io/badge/Hyprland-00A896?style=for-the-badge&logo=wayland&logoColor=white)](https://hyprland.org)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Rich TUI](https://img.shields.io/badge/TUI-Rich_Framework-magenta?style=for-the-badge&logo=gnubash&logoColor=white)](https://github.com/Textualize/rich)
[![Wayland](https://img.shields.io/badge/Display-Wayland-FFA500?style=for-the-badge&logo=wayland&logoColor=white)](https://wayland.freedesktop.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

> Reproducible, fast, and visually stunning automation suite that turns a minimal Arch Linux installation into a fully configured, daily-driver Hyprland workstation with a single command.

---

## 🎨 Interactive TUI Showcase

ArchSetup features a fully interactive keyboard-driven TUI engine built with native ANSI escape sequence handling. Simply run the launcher and navigate with `↑/↓` or `j/k`.

### Main Action Menu

```text
  ╭─╮┬─╮╭─╮┬ ┬   ╭─╮┌─┐┌┬┐┬ ┬┌─┐   User:   manoj
  ├─┤├┬╯│  ├─┤   ╰─╮├┤  │ │ │├─┘   Host:   archlinux
  ┴ ┴┴└─╰─╯┴ ┴   ╰─╯└─┘ ┴ └─┘┴     Kernel: 7.2.11-arch1-1

                        Arch Linux Setup Main Menu                        
╭──────────────────────────────────────┬────────────────────┬────────────╮
│ Action                               │ Category           │ Privilege  │
├──────────────────────────────────────┼────────────────────┼────────────┤
│ ▸ 󰑣  Full Installation Suite         │ All-in-One         │    Sudo    │
│   󰏖  Audit & Sync Packages           │ Package Mgmt       │    User    │
│   󰒅  Category Checklist              │ Selective          │    User    │
│   󰓅  System Diagnostic Doctor        │ Diagnostics        │    User    │
│   󰛄  Pacman Turbo Boost              │ Optimization       │    Sudo    │
│   󰖟  Mirrorlist Optimization         │ Networking         │    Sudo    │
│   󰏔  Deploy User Dotfiles            │ Personalization    │    User    │
│   󰘚  Desktop & MIME Integration      │ Desktop Fix        │    User    │
│   󰄜  KDE Connect Fix                 │ Desktop Fix        │    User    │
│   󰒓  System Tuning & Bootloader      │ Hardware & Boot    │    Sudo    │
│   󰌾  Secure Boot Management          │ Security           │    Sudo    │
│   󰃢  Maintenance Cache Cleanup       │ Maintenance        │    Sudo    │
│   󰈙  View Installation Logs          │ Logging            │    User    │
│   󰈆  Exit Setup                      │ Quit               │    User    │
╰──────────────────────────────────────┴────────────────────┴────────────╯
╭────────────── Option Details • 󰑣 Full Installation Suite ──────────────╮
│  Runs the complete automated post-installation pipeline from start to  │
│  finish.                                                               │
│                                                                        │
│  Executes all 9 sequential phases: pacman turbo boost, yay bootstrap,  │
│  mirrorlist ranking, package manifests, Dolphin MIME integration,      │
│  Ambxst shell, dotfiles, KDE Connect fixes, and system configuration.   │
│                                                                        │
│  Privilege: Sudo Elevation Required   •   Category: All-in-One         │
╰────────────────────────────────────────────────────────────────────────╯
  Navigation: ↑/↓ or j/k • Enter Select • q Exit
```

### Multi-Select Category Checklist

Use `Space` to toggle individual categories, `a` to toggle all, and `Enter` to install missing packages:

```text
                  Select Software Categories to Install                   
╭──────┬──────────────────────────────────┬──────────────┬───────────────╮
│ Sel  │ Category                         │     Packages │    Status     │
├──────┼──────────────────────────────────┼──────────────┼───────────────┤
│  󰄲   │ ▸   Shell & CLI Productivity    │      17 pkgs │   Included    │
│  󰄲   │   󰖲  Hyprland & Desktop System   │       8 pkgs │   Included    │
│  󰄲   │     Multimedia & Creative       │       8 pkgs │   Included    │
│  󰄱   │   󰊴  Gaming & Compatibility      │       2 pkgs │   Excluded    │
╰──────┴──────────────────────────────────┴──────────────┴───────────────╯
╭────────── Category Details • 󰏖 Shell & CLI Productivity ───────────────╮
│  Modern shells, prompt, fetch, editors, search tools                   │
│                                                                        │
│  Packages (17): fish, starship, fastfetch, eza, zoxide, fzf...         │
│                                                                        │
│  Status: Selected for installation   •   Toggle with Space             │
╰────────────────────────────────────────────────────────────────────────╯
  Navigation: ↑/↓ or j/k • Space Toggle • a Toggle All • Enter Confirm • q Cancel
```

---

## ⚡ Key Highlights

- **Interactive Arrow-Key Navigation**: Native raw-terminal input handling (`↑/↓`, `j/k`, `Space`, `Enter`) with zero extra runtime requirements.
- **System Diagnostic Doctor**: Built-in subsystem health checker validating Hyprland, PipeWire/WirePlumber, CPU microcode, VA-API acceleration, sudo, and AUR helpers.
- **Hardware & GPU Auto-Detection**: Dynamically inspects CPU vendor (Intel vs AMD microcode) and GPU controllers (NVIDIA `nvidia_drm.modeset=1`, Intel VA-API, AMD Mesa).
- **Pacman Turbo Boost**: Accelerates downloads up to 5x with `ParallelDownloads = 5`, `Color`, and `ILoveCandy` progress styling.
- **Local Manifest Overrides (`packages.local.json`)**: Add personal software packages or custom categories without dirtying git tracking.
- **Hybrid Package Router**: Checks official sync databases first, with seamless fallback to AUR (`yay`/`paru`).
- **KDE Connect on Hyprland**: Reproduces the remote-input portal fix and transparent presentation pointer, including the service override needed for caller verification.
- **In-Memory Cache Scanning**: Inspects installed packages in under 0.05 seconds via `pacman -Qq`.
- **Installation Safety**:
  - Backs up and preserves the complete installed `mkinitcpio.conf`, including custom storage hooks, modules, and files.
  - Non-blocking flags (`--answerclean None --answerdiff None`) prevent background AUR build hangs.
  - Active display server protection prevents compositor shutdowns while running under Wayland/X11.
  - A process-bound sudo keepalive refreshes credentials during long compilation steps and stops on exit.
  - Package installation requires a successful full system upgrade; mirror ranking does not refresh databases independently.
  - Failed installation phases stop dependent steps and suppress the final reboot prompt.

---

## 🚀 Quick Start

### Option A: One-Line Remote Launch (Recommended)

Run the remote bootstrapper directly on a fresh Arch Linux installation:

```bash
curl -sL mnojz.github.io/ArchSetup/install.sh | bash
```

### Option B: Manual Git Clone

```bash
git clone https://github.com/mnojz/ArchSetup.git
cd ArchSetup
./setup.sh
```

---

## Video Player: mpv + Hikari

The Multimedia & Creative category installs mpv and then configures Hikari with UOSC and Anime4K. The setup runs automatically during full installations and package/category installs that include mpv, including when mpv is already installed. Package audits also detect an incomplete Hikari setup.

ArchSetup downloads the [upstream installer](https://github.com/SCEPTICG/hikari-mpv) into a temporary directory and runs it as the regular user with `--install --yes --interface uosc --anime4k yes --verbose`. The target follows native mpv's default config path (`~/.config/mpv`, respecting `MPV_HOME`, `XDG_CONFIG_HOME`, and the legacy `~/.mpv` fallback). Missing curl/unzip dependencies use the shared package installer. Hikari manages its own configuration backups and updates; ArchSetup checks its install record and shader files before reporting success.

On Hyprland, mpv uses native Wayland/OpenGL by default to reduce renderer initialization overhead on hybrid graphics. These options live in a separate ArchSetup block outside Hikari's managed configuration; existing palettes, subtitles, and Anime4K selections are preserved.

Video file associations use `mpv.desktop`, and mpv opens as a centered floating window. Running these package installation actions again also runs Hikari's installer to update/configure the selected setup.

---

## 🛡️ Fresh-Install Hardening

ArchSetup was audited and tested specifically to prevent common post-install failures:

> [!IMPORTANT]
> **Disk Encryption (LUKS) Preservation**  
> If your Arch install uses full disk encryption (`encrypt` / `sd-encrypt`) or LVM, replacing `mkinitcpio.conf` blindly causes an unbootable system. ArchSetup backs up `/etc/mkinitcpio.conf` and rebuilds initramfs using that existing configuration without replacing it with the bundled template. A missing configuration, failed backup, or failed rebuild stops system configuration. Fix any rebuild error and successfully run `sudo mkinitcpio -P` before rebooting.

> [!NOTE]
> **Non-Interactive AUR Builds**  
> By default, `yay` prompts for CleanBuild and Diff reviews, which causes background shell scripts to hang indefinitely. ArchSetup invokes `yay` with `--answerclean None --answerdiff None --noconfirm` to guarantee uninterrupted automated execution.

> [!WARNING]
> **Display Server Protection**  
> Restarting SDDM from inside an active graphical session terminates your Wayland compositor and abruptly kills your terminal window. ArchSetup detects active `$WAYLAND_DISPLAY` or `$DISPLAY` environments and defers display manager restarts to the final system reboot.

---

## 🔒 Secure Boot Lifecycle Management

ArchSetup includes a modular Secure Boot management subsystem powered by `sbctl`, providing complete lifecycle control from firmware inspection to automatic update re-signing:

```text
                    ◆ Secure Boot Management ◆
╭──────────────────────────────────────┬────────────────────┬────────────╮
│ Action                               │ Category           │ Privilege  │
├──────────────────────────────────────┼────────────────────┼────────────┤
│ ▸ 󰍹  System Overview                │ Inspection         │    User    │
│   󰌌  Initial Secure Boot Setup      │ Setup              │    Sudo    │
│   󰌆  Key Management                 │ Keys               │    Sudo    │
│   󰒓  Bootloader Management          │ Boot               │    Sudo    │
│   󰏗  Kernel & EFI Signing           │ Signing            │    Sudo    │
│   󰓦  Update Automation              │ Hooks              │    Sudo    │
│   󰓅  Health Check                   │ Diagnostics        │    User    │
│   󰣐  Recovery Center                │ Recovery           │    User    │
│   󰈙  Logs & Diagnostic Reports      │ Logging            │    User    │
│   󰌍  Back to Main Menu              │ Navigation         │    User    │
╰──────────────────────────────────────┴────────────────────┴────────────╯
```

### 1. Initial Setup Workflow
1. **Firmware Preparation**: Boot into your UEFI/BIOS settings (F2/Del) and clear Secure Boot keys or select **Enter Setup Mode**.
2. **Launch Setup**: Open ArchSetup, navigate to `Secure Boot Management`, and select `Initial Secure Boot Setup`.
3. **Key Generation**: Custom PK (Platform Key), KEK (Key Exchange Key), and db (Signature Database) key-pairs are generated and stored with restricted permissions (`0600`/`0700`).
4. **Binary Signing**: The active bootloader and all installed kernels/UKIs are automatically discovered, registered, signed, and cryptographically verified.
5. **Update Integration**: A pacman post-transaction hook (`/etc/pacman.d/hooks/99-sbctl-resign.hook`) is installed to automatically re-sign boot files whenever `linux`, `systemd`, or `sbctl` packages update.
6. **Firmware Enrollment**: Custom keys are enrolled into firmware NVRAM via `sbctl enroll-keys` (with Microsoft certificate support for Windows dual-boot).
7. **Firmware Activation**: Reboot into BIOS settings, toggle Secure Boot to **[Enabled]**, save settings, and boot into Arch Linux.

### 2. Windows Dual-Boot & BitLocker Compatibility
ArchSetup automatically detects Windows installations (`EFI/Microsoft/Boot/bootmgfw.efi`):
- **Microsoft Certificate Enrollment**: Microsoft Production PCA and UEFI CA certificates are enrolled alongside custom keys (`sbctl enroll-keys --microsoft`) to preserve Windows bootability and third-party Option ROMs.
- **Never Touches Windows Binaries**: Windows EFI executables are strictly protected and never modified or re-signed.

> [!CAUTION]
> **BitLocker Recovery Key Warning**  
> Enrolling custom Secure Boot keys modifies TPM PCR 7 measurements. If your Windows partition utilizes BitLocker drive encryption, Windows may request your BitLocker recovery key upon boot.  
> **Always retrieve and safely print or record your 48-digit BitLocker recovery key from [account.microsoft.com/devices/recoverykey](https://account.microsoft.com/devices/recoverykey) before enrolling firmware keys!** Alternatively, suspend BitLocker protection from Windows before setup.

### 3. Kernel and UKI Handling
- **Traditional Kernels (`vmlinuz`)**: The kernel executable is signed and registered. ArchSetup alerts the user that traditional separate `initramfs` and kernel command-line arguments are not authenticated by the kernel signature alone.
- **Unified Kernel Images (UKIs)**: Full PE/COFF structures containing kernel, initramfs, and cmdline are authenticated end-to-end.
- **Multi-Kernel Support**: Automatically detects and signs `linux`, `linux-lts`, `linux-zen`, and `linux-hardened`.

### 4. Supported Bootloader Adapters
| Bootloader | Status | Integration Details |
|---|---|---|
| **systemd-boot** | Supported | Full binary signing (`systemd-bootx64.efi`), fallback `BOOTX64.EFI`, and `.efi.signed` update hook integration |
| **GRUB** | Supported | Standalone binary signing (`grubx64.efi`) with signature enforcement advisory notices |
| **rEFInd** | Supported | Main manager binary (`refind_x64.efi`) and filesystem driver signing (`drivers_x64/*.efi`) |
| **Limine** | Supported | Limine EFI binary signing and configuration tracking |

### 5. Running Automated Tests
The Secure Boot test suite includes comprehensive mocked firmware interfaces:

```bash
python3 -m unittest tests/test_secureboot.py
```

---

## 🛠️ Customization Guide

### KDE Connect on Hyprland

The full installation runs **KDE Connect Fix** after deploying dotfiles. The same
task is available separately from the main menu for repairing an existing setup.
Dependencies are included in `packages.json`; the task also installs missing
dependencies when run on its own, using the shared package manager and its full
system-upgrade requirement.

`tasks/kde_connect_fix.py` builds
[`hypr-kdeconnect-fix`](https://github.com/gfhdhytghd/hypr-kdeconnect-fix) at the
tested revision `db98aff2a94f5c121fce3d54a399b607e8053ec6`, runs its test suite,
and installs it under the current user's `~/.local`. Builds use system libei
1.6+ and are cached under `$XDG_CACHE_HOME/archsetup/kde-connect-fix` (default
`~/.cache`). A revision stamp avoids rebuilding an intact installation on reruns.
Change `BRIDGE_REVISION` deliberately when testing a newer upstream version.

The `dotfiles/kdeconnect` package routes only `RemoteDesktop` to the bridge and
keeps the usual `hyprland;gtk` portal defaults. Its systemd user-service override
disables `ProtectHome`, `ProtectSystem`, and `PrivateTmp`: their mount namespace
prevents the bridge from reading `/proc/<pid>/exe` to authenticate KDE Connect's
empty application ID. Caller verification and the other upstream service
restrictions remain enabled. The bridge does not provide a permission dialog.
As with the other bundled dotfiles, repository configuration replaces conflicts.

The presentation rules live in
`dotfiles/hyprland/.config/hypr/modules/kdeconnect.lua`, loaded by the bundled
`hyprland.lua`. They preserve the pointer's existing transparency, float it over
the monitor, suppress real fullscreen and focus requests, and disable blur,
decoration, and wobble. Deploy the bundled Hyprland dotfiles to use those rules;
custom Hyprland configurations must load the module themselves.

In a running Hyprland session, the task reloads user services, restarts the portal
and KDE Connect to discard stale input sessions, reloads Hyprland configuration,
and checks for mouse and keyboard portal support. Without a running user bus or
Hyprland session, activation is deferred until desktop login. Phone pairing and
an end-to-end input check are still performed from KDE Connect on the phone.

Regression checks (use temporary homes and mocked installation commands):

```bash
python3 -m unittest discover -s tests
```

### Nautilus Startup

The **Desktop & MIME Integration** task generates a user desktop-entry override
from the installed Nautilus entry, sets `GSK_RENDERER=gl` for its launch commands,
and disables D-Bus activation so those commands take effect. The Hyprland
`Super+E` binding applies the same setting through the bundled dotfiles. This
avoids the observed delay from waking a suspended NVIDIA GPU during GTK renderer
initialization without changing the renderer for other applications. Run the
desktop integration task again after a Nautilus upgrade to refresh the override.

### Local Custom Manifest (`packages.local.json`)

To add your own personal packages or categories without modifying git-tracked `packages.json`, simply create a `packages.local.json` file in the project root:

```json
{
  "categories": [
    {
      "id": "personal_tools",
      "name": "My Personal Tools",
      "icon": "🛠️",
      "description": "Custom utilities and developer tools",
      "packages": [
        "tmux",
        "btop",
        "lazygit"
      ]
    }
  ]
}
```

ArchSetup automatically detects and merges `packages.local.json` at runtime during all inspection, audit, and installation steps.

---

## 📜 License

Distributed under the **MIT License**. See the repository root for details.

- Designed with ❤️ for **Arch Linux** and **Hyprland**.
- Dotfiles: Bundled in `dotfiles/` and deployed via GNU Stow. Repository configs replace conflicting local files and links without creating backups. Deployment stops and reports the failing package if linking fails.
- SDDM Theme: [`uiriansan/SilentSDDM`](https://github.com/uiriansan/SilentSDDM)
- TUI powered by [Textualize/rich](https://github.com/Textualize/rich).
