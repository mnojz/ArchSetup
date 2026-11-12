"""Fresh-install and rerun coverage without changing packages or the live desktop."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import main
from tasks import kde_connect_fix as fix


def result(stdout="", returncode=0):
    return subprocess.CompletedProcess([], returncode, stdout=stdout, stderr="")


class KDEConnectFixTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="archsetup-kdeconnect-")
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name) / "home"
        self.home.mkdir()
        for target, value in (
            ("os.geteuid", 1000),
            ("pm.is_installed", True),
        ):
            p = patch(f"tasks.kde_connect_fix.{target}", return_value=value)
            p.start()
            self.addCleanup(p.stop)

    def test_dependencies_are_in_manifest(self):
        manifest = json.loads((fix.PROJECT_ROOT / "packages.json").read_text())
        packages = {p for c in manifest["categories"] for p in c["packages"]}
        self.assertFalse(set(fix.PACKAGES) - packages)

    def test_config_deployment_matches_fix_and_is_repeatable(self):
        portal = self.home / ".config/xdg-desktop-portal/hyprland-portals.conf"
        portal.parent.mkdir(parents=True)
        portal.write_text("old config\n")
        fix._deploy_configuration(self.home)
        links = sorted(self.home.rglob("*.conf"))
        self.assertEqual(len(links), 2)
        self.assertTrue(all(p.is_symlink() for p in links))
        self.assertIn("org.freedesktop.impl.portal.RemoteDesktop=hypr-kdeconnect", portal.read_text())
        override = self.home / ".config/systemd/user/hypr-kdeconnect-portal.service.d/identity-check.conf"
        for setting in ("ProtectHome=false", "ProtectSystem=false", "PrivateTmp=false"):
            self.assertIn(setting, override.read_text())
        with patch.object(Path, "unlink", side_effect=AssertionError("correct links must stay")):
            fix._deploy_configuration(self.home)

    def test_configuration_does_not_write_through_foreign_parent_links(self):
        foreign = Path(self.temp.name) / "foreign"
        foreign.mkdir()
        old = foreign / "hyprland-portals.conf"
        old.write_text("keep this foreign file\n")
        config = self.home / ".config"
        config.mkdir()
        (config / "xdg-desktop-portal").symlink_to(foreign)
        fix._deploy_configuration(self.home)
        self.assertEqual(old.read_text(), "keep this foreign file\n")
        self.assertFalse((config / "xdg-desktop-portal").is_symlink())

    def test_configuration_accepts_existing_folded_stow_directory(self):
        source = fix.PROJECT_ROOT / "dotfiles/kdeconnect/.config"
        (self.home / ".config").symlink_to(source, target_is_directory=True)
        with patch.object(Path, "symlink_to", side_effect=AssertionError("correct parent link must stay")):
            fix._deploy_configuration(self.home)

    def test_failed_bridge_tests_prevent_install_and_revision_stamp(self):
        with patch.dict(fix.os.environ, {"XDG_CACHE_HOME": str(self.home / ".cache")}), \
             patch.object(fix, "_command", side_effect=lambda command, **kw: command[0] != "ctest") as command:
            self.assertFalse(fix._install_bridge(self.home))
        commands = [call.args[0] for call in command.call_args_list]
        self.assertTrue(any(c[:3] == ["git", "checkout", "--detach"] and c[-1] == fix.BRIDGE_REVISION for c in commands))
        self.assertFalse(any(c[:2] == ["cmake", "--install"] for c in commands))
        self.assertFalse((self.home / ".local/share/archsetup/kde-connect-fix.revision").exists())

    def test_successful_build_installs_for_target_user_and_records_revision(self):
        prefix = self.home / ".local"
        stamp = prefix / "share/archsetup/kde-connect-fix.revision"

        def command(argv, **kwargs):
            self.assertFalse(stamp.exists(), "revision must not be recorded before installation")
            if argv[:2] == ["cmake", "--install"]:
                for name in fix.ARTIFACTS:
                    path = prefix / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.touch()
            return True

        with patch.dict(fix.os.environ, {"XDG_CACHE_HOME": str(self.home / ".cache")}), \
             patch.object(fix, "_command", side_effect=command) as run:
            self.assertTrue(fix._install_bridge(self.home))
        self.assertEqual(stamp.read_text().strip(), fix.BRIDGE_REVISION)
        commands = [call.args[0] for call in run.call_args_list]
        configure = next(c for c in commands if c[0:2] == ["cmake", "-S"])
        self.assertIn(f"-DCMAKE_INSTALL_PREFIX={prefix}", configure)
        self.assertTrue(all(c[0] != "sudo" for c in commands))

    def test_run_reapplies_config_without_requesting_sudo_when_packages_exist(self):
        with patch.object(fix.Path, "home", return_value=self.home), \
             patch.object(fix, "_install_bridge", return_value=True), \
             patch.object(fix, "_activate", return_value=True), \
             patch.object(fix.auth, "request_sudo_auth") as auth:
            self.assertTrue(fix.run())
        auth.assert_not_called()
        self.assertTrue((self.home / ".config/xdg-desktop-portal/hyprland-portals.conf").is_symlink())

    def test_intact_revision_skips_build_but_missing_artifact_triggers_repair(self):
        prefix = self.home / ".local"
        for artifact in fix.ARTIFACTS:
            p = prefix / artifact
            p.parent.mkdir(parents=True, exist_ok=True)
            p.touch()
        stamp = prefix / "share/archsetup/kde-connect-fix.revision"
        stamp.parent.mkdir(parents=True)
        stamp.write_text(fix.BRIDGE_REVISION + "\n")
        with patch.object(fix, "_command", return_value=False) as command:
            self.assertTrue(fix._install_bridge(self.home))
            command.assert_not_called()
            (prefix / fix.ARTIFACTS[0]).unlink()
            self.assertFalse(fix._install_bridge(self.home))
            command.assert_called_once()

    def test_failed_build_does_not_deploy_or_restart_services(self):
        with patch.object(fix, "_install_bridge", return_value=False), \
             patch.object(fix, "_deploy_configuration") as deploy, \
             patch.object(fix, "_activate") as activate:
            self.assertFalse(fix.run())
        deploy.assert_not_called()
        activate.assert_not_called()

    def test_missing_package_failure_stops_before_build(self):
        with patch.object(fix.pm, "is_installed", return_value=False), \
             patch.object(fix.auth, "request_sudo_auth", return_value=True), \
             patch.object(fix, "install_package_batch", return_value=False), \
             patch.object(fix, "_install_bridge") as build:
            self.assertFalse(fix.run())
        build.assert_not_called()

    def test_no_user_bus_or_no_desktop_defers_activation(self):
        for bus in (result(returncode=1), result("XDG_CURRENT_DESKTOP=Hyprland\n")):
            with self.subTest(bus=bus), \
                 patch.object(fix.subprocess, "run", return_value=bus), \
                 patch.object(fix, "_command", return_value=True) as command, \
                 patch.object(fix, "_restart_kdeconnect") as restart:
                self.assertTrue(fix._activate())
                restart.assert_not_called()
                self.assertFalse(any("restart" in c.args[0] for c in command.call_args_list))

    def test_live_activation_orders_restarts_and_checks_device_support(self):
        environment = result("WAYLAND_DISPLAY=wayland-1\nHYPRLAND_INSTANCE_SIGNATURE=test\n")
        for devices, expected in ((result("u 3\n"), True), (result("u 0\n"), False)):
            commands = []
            with self.subTest(devices=devices), \
                 patch.object(fix.subprocess, "run", side_effect=[environment, devices]), \
                 patch.object(fix, "_command", side_effect=lambda cmd: commands.append(cmd) or True), \
                 patch.object(fix, "_restart_kdeconnect", side_effect=lambda: commands.append(["restart-kdeconnect"]) or True):
                self.assertEqual(fix._activate(), expected)
            self.assertLess(commands.index(["systemctl", "--user", "restart", "xdg-desktop-portal"]), commands.index(["restart-kdeconnect"]))
            self.assertIn(["systemctl", "--user", "restart", "hypr-kdeconnect-portal"], commands)

    def test_running_daemon_restarts_its_actual_user_unit(self):
        with patch.object(fix.subprocess, "run", return_value=result("UserUnit=app-kdeconnect.service\n")), \
             patch.object(fix, "_command", return_value=True) as command:
            self.assertTrue(fix._restart_kdeconnect())
        command.assert_called_once_with(["systemctl", "--user", "restart", "app-kdeconnect.service"])

    def test_fresh_session_activates_daemon_through_dbus(self):
        with patch.object(fix.subprocess, "run", return_value=result(returncode=1)), \
             patch.object(fix, "_command", return_value=True) as command:
            self.assertTrue(fix._restart_kdeconnect())
        self.assertEqual(command.call_count, 1)
        self.assertIn("StartServiceByName", command.call_args.args[0])


class KDEConnectPipelineTests(unittest.TestCase):
    def test_bridge_failure_stops_full_install_before_system_configuration(self):
        with patch("socket.create_connection"), \
             patch.object(main.auth, "request_sudo_auth", return_value=True), \
             patch.object(main.pacman_tuning, "run", return_value=True), \
             patch.object(main.aur_bootstrap, "run", return_value=True), \
             patch.object(main.mirror_ranking, "run", return_value=True), \
             patch.object(main.package_installer, "run", return_value=True), \
             patch.object(main.desktop_integration, "run", return_value=True), \
             patch.object(main.ambxst_shell, "run", return_value=True), \
             patch.object(main.dotfiles_deploy, "run", return_value=True), \
             patch.object(main.kde_connect_fix, "run", return_value=False), \
             patch.object(main.system_configuration, "run") as system, \
             patch.object(main.tui, "prompt_yes_no") as reboot, \
             patch.object(main.tui, "show_summary_panel"):
            self.assertFalse(main.do_full(Path("packages.json"), []))
        system.assert_not_called()
        reboot.assert_not_called()


if __name__ == "__main__":
    unittest.main()
