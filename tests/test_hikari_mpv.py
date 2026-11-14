"""Exercise Hikari setup without downloading or executing the real installer."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import main
from tasks import hikari_mpv, package_installer


class HikariInstallerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="archsetup-hikari-tests-")
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.config = self.home / ".config/mpv"
        patches = [
            patch.dict(os.environ, {}, clear=True),
            patch.object(hikari_mpv.Path, "home", return_value=self.home),
            patch.object(hikari_mpv.shutil, "which", side_effect=lambda name: f"/usr/bin/{name}"),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    def write_install(self, anime4k="hikari"):
        required = (
            "mpv.conf", "hikari-upscale.conf", "scripts/uosc/main.lua",
            "scripts/thumbfast.lua", "shaders/Anime4K_Test.glsl",
        )
        for relative in required:
            target = self.config / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("test fixture\n")
        (self.config / "hikari-installed.txt").write_text(
            f"interface=uosc\nanime4k={anime4k}\nfile=shaders/Anime4K_Test.glsl\n"
        )

    def test_default_config_path_respects_native_mpv_discovery(self):
        self.assertEqual(hikari_mpv.default_config_dir(), self.config)
        (self.home / ".mpv").mkdir()
        self.assertEqual(hikari_mpv.default_config_dir(), self.home / ".mpv")
        self.config.mkdir(parents=True)
        self.assertEqual(hikari_mpv.default_config_dir(), self.config)
        with patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.home / "custom config")}):
            self.assertEqual(hikari_mpv.default_config_dir(), self.home / ".mpv")
            (self.home / "custom config/mpv").mkdir(parents=True)
            self.assertEqual(hikari_mpv.default_config_dir(), self.home / "custom config/mpv")
        with patch.dict(os.environ, {"MPV_HOME": str(self.home / "player config")}):
            self.assertEqual(hikari_mpv.default_config_dir(), self.home / "player config")

    def test_unattended_uosc_anime4k_install_and_temporary_file_cleanup(self):
        commands = []

        def run(command, **kwargs):
            commands.append(command)
            if command[0] == "curl":
                Path(command[command.index("--output") + 1]).write_text("# installer fixture\n")
            elif command[0] == "bash":
                self.assertTrue(Path(command[1]).is_file())
                self.write_install()
            return 0, ""

        with patch.object(hikari_mpv.logger, "run_cmd", side_effect=run):
            self.assertTrue(hikari_mpv.run())
        self.assertEqual([command[0] for command in commands], ["curl", "bash"])
        self.assertEqual(commands[1][2:], [
            "--install", "--yes", "--target", str(self.config),
            "--interface", "uosc", "--anime4k", "yes", "--verbose",
        ])
        self.assertFalse(Path(commands[1][1]).exists())

    def test_failed_download_never_executes_bash(self):
        with patch.object(hikari_mpv.logger, "run_cmd", return_value=(22, "")) as run:
            self.assertFalse(hikari_mpv.run())
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0][0], "curl")

    def test_empty_download_never_executes_bash(self):
        with patch.object(hikari_mpv.logger, "run_cmd", return_value=(0, "")) as run:
            self.assertFalse(hikari_mpv.run())
        self.assertEqual(run.call_count, 1)

    def test_failed_dependency_install_stops_before_download(self):
        with patch.object(hikari_mpv.shutil, "which", return_value=None), \
             patch.object(hikari_mpv.pm, "install_package", return_value=False) as install, \
             patch.object(hikari_mpv.logger, "run_cmd") as run:
            self.assertFalse(hikari_mpv.run())
        install.assert_called_once_with("mpv")
        run.assert_not_called()

    def test_missing_tools_use_shared_package_installer(self):
        available = {"mpv"}

        def install(name):
            available.add(name)
            return True

        with patch.object(hikari_mpv.shutil, "which", side_effect=lambda name: name if name in available else None), \
             patch.object(hikari_mpv.pm, "install_package", side_effect=install) as installer, \
             patch.object(hikari_mpv.logger, "run_cmd", return_value=(22, "")):
            self.assertFalse(hikari_mpv.run())
        self.assertEqual([call.args[0] for call in installer.call_args_list], ["curl", "unzip"])

    def test_nonfatal_anime4k_failure_is_reported_as_incomplete(self):
        def run(command, **kwargs):
            if command[0] == "curl":
                Path(command[command.index("--output") + 1]).write_text("# installer fixture\n")
            else:
                self.write_install(anime4k="failed")
            return 0, ""

        with patch.object(hikari_mpv.logger, "run_cmd", side_effect=run):
            self.assertFalse(hikari_mpv.run())

    def test_missing_shaders_invalidate_an_existing_record(self):
        self.write_install()
        self.assertTrue(hikari_mpv.is_configured())
        (self.config / "shaders/Anime4K_Test.glsl").unlink()
        self.assertFalse(hikari_mpv.is_configured())

    def test_unreadable_record_is_treated_as_incomplete(self):
        self.config.mkdir(parents=True)
        (self.config / "hikari-installed.txt").write_bytes(b"\xff\xfe")
        self.assertFalse(hikari_mpv.is_configured())

    def test_renderer_config_preserves_hikari_choices_and_named_profiles(self):
        self.config.mkdir(parents=True)
        managed = '# >>> hikari (managed block, do not edit) >>>\nosc=no\ninclude="~~/hikari-upscale.conf"\n# <<< hikari <<<\n'
        profile = "[custom-renderer]\ngpu-api=vulkan\n"
        (self.config / "mpv.conf").write_text(managed + "\n" + profile)
        hikari_mpv.configure_renderer(self.config)
        result = (self.config / "mpv.conf").read_text()
        self.assertIn(managed, result)
        self.assertTrue(result.endswith(profile))
        self.assertLess(result.index("gpu-api=opengl"), result.index("[custom-renderer]"))

    def test_renderer_config_is_idempotent(self):
        self.config.mkdir(parents=True)
        (self.config / "mpv.conf").write_text("save-position-on-quit=yes\n")
        hikari_mpv.configure_renderer(self.config)
        first = (self.config / "mpv.conf").read_text()
        hikari_mpv.configure_renderer(self.config)
        self.assertEqual((self.config / "mpv.conf").read_text(), first)
        self.assertEqual(first.count("gpu-api=opengl"), 1)

    def test_installer_failure_propagates(self):
        def run(command, **kwargs):
            if command[0] == "curl":
                Path(command[command.index("--output") + 1]).write_text("# installer fixture\n")
                return 0, ""
            return 1, ""

        with patch.object(hikari_mpv.logger, "run_cmd", side_effect=run):
            self.assertFalse(hikari_mpv.run())


class HikariPackageIntegrationTests(unittest.TestCase):
    def setUp(self):
        for patcher in [
            patch.object(package_installer.pm, "prepare_transaction", return_value=True),
            patch.object(package_installer.pm, "install_package", return_value=True),
        ]:
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_batch_configures_mpv_even_when_package_already_exists(self):
        with patch.object(package_installer.hikari_mpv, "run", return_value=True) as setup:
            self.assertTrue(package_installer.install_package_batch("Multimedia", ["mpv"]))
        setup.assert_called_once_with()

    def test_manifest_configures_mpv_once_and_propagates_setup_failure(self):
        categories = [{"id": "video", "packages": ["mpv", "mpv"]}]
        with patch.object(package_installer.hikari_mpv, "run", return_value=False) as setup:
            self.assertFalse(package_installer.run(categories_list=categories))
        setup.assert_called_once_with()

    def test_disabled_or_unselected_mpv_never_runs_hikari(self):
        categories = [
            {"id": "video", "packages": ["mpv"]},
            {"id": "tools", "packages": ["curl"]},
        ]
        with patch.object(package_installer.hikari_mpv, "run") as setup:
            self.assertTrue(package_installer.run(categories_list=categories, target_category="tools"))
            categories[0]["enabled"] = False
            self.assertTrue(package_installer.run(categories_list=categories))
        setup.assert_not_called()

    def test_package_failure_blocks_hikari_configuration(self):
        with patch.object(package_installer.pm, "install_package", return_value=False), \
             patch.object(package_installer.hikari_mpv, "run") as setup:
            self.assertFalse(package_installer.install_package_batch("Video", ["mpv"]))
        setup.assert_not_called()

    def test_audit_can_configure_hikari_without_missing_packages(self):
        categories = [{"name": "Video", "packages": ["mpv"]}]
        with patch.object(main.pm, "is_installed", return_value=True), \
             patch.object(package_installer.hikari_mpv, "is_configured", return_value=False), \
             patch.object(main.tui, "prompt_yes_no", return_value=True), \
             patch.object(main.auth, "request_sudo_auth", return_value=True), \
             patch.object(main.aur_bootstrap, "run") as aur, \
             patch.object(package_installer, "install_package_batch", return_value=True) as install:
            main.do_packages(categories)
        aur.assert_not_called()
        install.assert_called_once_with("Configured Packages", ["mpv"])

    def test_checklist_keeps_mpv_in_scope_when_only_other_packages_are_missing(self):
        categories = [{"name": "Video", "packages": ["mpv", "cava"]}]
        with patch.object(main.menu, "interactive_checklist_menu", return_value=categories), \
             patch.object(main.pm, "is_installed", side_effect=lambda name: name == "mpv"), \
             patch.object(package_installer.hikari_mpv, "is_configured", return_value=False), \
             patch.object(main.tui, "prompt_yes_no", return_value=True), \
             patch.object(main.auth, "request_sudo_auth", return_value=True), \
             patch.object(main.aur_bootstrap, "run", return_value=True), \
             patch.object(package_installer, "install_package_batch", return_value=True) as install:
            main.do_checklist(categories, "user", "host", "kernel")
        install.assert_called_once_with("Selected Categories", ["mpv", "cava"])


if __name__ == "__main__":
    unittest.main()
