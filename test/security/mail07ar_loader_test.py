"""Regression boundaries for the qualification-only action loader and resume path."""
import os
import pathlib
import unittest
from unittest import mock
from tooling.mail07ar_loader import load_extra_operations


class MailActionsLoaderTests(unittest.TestCase):
    def test_environment_cannot_select_an_executable_actions_file(self):
        with mock.patch.dict(os.environ, {"MAIL07AR_EXTRA": "/untrusted/actions.py"}):
            module = load_extra_operations({"state": {}})
        self.assertEqual(pathlib.Path(module.__file__).name, "mail07ar-operations-extra.py")
        self.assertTrue(callable(module.domains))

    def test_original_integrity_action_upgrades_once_then_checks(self):
        maintenance = mock.Mock(return_value={"ok": True})
        module = load_extra_operations({"maintenance": maintenance, "check": mock.Mock()})
        module._check_lock_folder_integrity = mock.Mock()
        module.lock_folder_integrity()
        maintenance.assert_called_once_with("upgrade", "runtime")
        module._check_lock_folder_integrity.assert_called_once_with()

    def test_resume_integrity_action_does_not_repeat_the_upgrade(self):
        maintenance = mock.Mock()
        module = load_extra_operations({"maintenance": maintenance, "check": mock.Mock()})
        module._check_lock_folder_integrity = mock.Mock()
        module.lock_folder_integrity_resume()
        maintenance.assert_not_called()
        module._check_lock_folder_integrity.assert_called_once_with()
