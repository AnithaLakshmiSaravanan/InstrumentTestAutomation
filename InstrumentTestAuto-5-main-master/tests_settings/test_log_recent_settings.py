"""
Tests to check that only 10 settings changes are retained in a log.

Tests that up to 10 history files are created. Once the limit of 10 is reached,
new settings files displace old ones.
"""
from framework.test.base_constants import ASSERTION_ERROR, OK_STATUS
from framework.test.base_constants import TEST_STEP
from framework.test.test import BaseTestCase


class DirListing:
    """
    A collection of directory and file names in a directory
    """

    def __init__(self, directories: list = None, filenames: list = None):
        self.directories = directories or []
        self.filenames = filenames or []

    def __str__(self):
        return str(self.directories) + str(self.filenames)


class TestLogRecentSettings(BaseTestCase):
    """
    Test recent settings changes are captured in a 10 deep log.
    """

    def check_settings_file(self, file, checks):
        """
        Get settings from file and check that all the values in checks are present.

        @param file: str: filename
        @param checks: list of str: strings to check for in file
        @return: None
        """
        response = self.wait_for_serial_output(OK_STATUS, wrapped_command="FILE PRINT settings/" + file)
        for check in checks:
            assert check in response, "Did not find {} in settings file {}".format(check, file)

    @staticmethod
    def parse_dir_output(console_output):
        """
        Get directories returned from a "file dir" command.

        @param console_output: str: console output
        @return: list of str: directories returned from "file dir" command

        Console output will contain "LOG:" entries that should be ignored
        Entries are of form:
            Mon Apr 20 13:19:48 2026        <DIR>	.
            Mon Apr 20 13:19:48 2026        <DIR>	. .
            Mon Apr 20 13:19:48 2026   (   93 B)	active
            Mon Apr 20 13:19:48 2026   (   93 B)	00000001.his
            Mon Apr 20 13:19:48 2026   (   93 B)	00000002.his

            Mon Apr 20 13:19:48 2026   (   93 B)	00000003.his
            Mon Apr 20 13:19:48 2026   (   93 B)	00000004.his

        The output may contain blank lines that should be ignored.
        The output may contain log file timestamps that should be ignored.
        To avoid capturing unwanted output the presence of either:
            "<DIR>" for a directory or,
            "( <xx> B)" for the count of bytes in a file are explicitly checked.
        """
        dir_listing = DirListing()
        for line in console_output.splitlines():
            if line.startswith("LOG"):
                continue
            words = line.split()
            if len(words) > 6:
                if words[-2] == "<DIR>":
                    dir_listing.directories.append(words[-1])
                elif words[-4] == "(" and words[-2] == "B)":
                    dir_listing.filenames.append(words[-1])
        return dir_listing

    @classmethod
    def settings_add(cls):
        """
        Run "settings add" without arguments.

        @return: str log
        """
        return cls.wait_for_serial_output(
            wait_for_value=OK_STATUS,
            wrapped_command=f"SETTINGS ADD"
        )

    def test_log_recent_settings(self):
        """
        Maintain a log of 10 most recent settings files.

        Test that initially files and directories are added as requested.
        Once a limit of 10 settings files has been reached, new files
        will displace old ones.

        Note: when checking the JSON only check the left hand part of the
        response, because sometimes the response can be split across lines,
        and sometimes it may contain an embedded log timestamp.
        """
        title = "Maintain a log of 10 most recent settings"
        self.log_start(title)

        self.logging.info(TEST_STEP + 'Make sure there is no "Settings" directory')
        dir_output = self.file_dir()
        dir_listing = self.parse_dir_output(dir_output)

        assert "settings" not in dir_listing.directories, f"Settings present in {dir_output}"

        self.logging.info(TEST_STEP + 'Add a "settings" directory with a file')
        settings_log_output = self.settings_add()

        expected_outputs = [
            "LOG: Adding default settings(default_values)",
            "LOG: Settings: Successfully added pending",
            "RSP:{TYPE:SETTINGS, STATUS:OK_STATUS"
        ]
        for expected_output in expected_outputs:
            assert expected_output in settings_log_output

        self.logging.info(TEST_STEP + 'Check "settings" folder added to directory list')
        dir_output = self.file_dir()
        dir_listing = self.parse_dir_output(dir_output)

        assert "settings" in dir_listing.directories, f"{ASSERTION_ERROR}Settings not present in {dir_output}"

        self.logging.info(TEST_STEP + 'Check that "active" file has been created in "settings" folder')
        dir_output = self.file_dir("settings")
        dir_listing = self.parse_dir_output(dir_output)
        assert len(dir_listing.directories) == 2, (
            f"{ASSERTION_ERROR}Directories other than current and parent present in {dir_output}"
        )
        assert len(dir_listing.filenames) == 1, f"{ASSERTION_ERROR}Extra filenames present in {dir_output}"
        assert "active" in dir_listing.filenames, f'{ASSERTION_ERROR}"active" file not present in {dir_output}'

        self.logging.info(TEST_STEP + 'Add another pending "settings" file')
        settings_log_output = self.settings_add()
        expected_outputs = [
            "LOG: Adding default settings(default_values)",
            "LOG: Settings: Successfully added pending",
            "RSP:{TYPE:SETTINGS, STATUS:OK_STATUS"
        ]
        for expected_output in expected_outputs:
            assert expected_output in settings_log_output, (
                f"{ASSERTION_ERROR}{expected_output} missing from {settings_log_output}"
            )

        self.logging.info(TEST_STEP + 'Check one "settings" file has been created')
        dir_output = self.file_dir("settings")
        dir_listing = self.parse_dir_output(dir_output)
        assert len(dir_listing.directories) == 2, (
            f"{ASSERTION_ERROR}Directories other than current and parent present in {dir_output}"
        )
        assert len(dir_listing.filenames) == 2, (
            f"{ASSERTION_ERROR}Directories other than current and parent present in {dir_output}"
        )
        assert "active" in dir_listing.filenames, f'{ASSERTION_ERROR}"active" file not present in {dir_output}'

        self.logging.info(TEST_STEP + 'Add 9 more settings')
        for _addition in range(9):
            self.settings_add()

        self.logging.info(TEST_STEP + 'Check 10 ".his" files have been created')
        self.logging.info('Check that only directories are current and parent.')
        dir_output = self.file_dir("settings")
        dir_listing = self.parse_dir_output(dir_output)
        assert len(dir_listing.directories) == 2, (
            f"{ASSERTION_ERROR}Directories other than current and parent present in {dir_output}"
        )
        assert len(dir_listing.filenames) == 11, f"{ASSERTION_ERROR}Extra filenames present in {dir_output}"
        assert "active" in dir_listing.filenames, f'{ASSERTION_ERROR}"active" file not present in {dir_output}'
        for setting in range(1, 11):
            expected_file = f"{setting:08X}.his"
            assert expected_file in dir_listing.filenames, f"File {expected_file} not present in {dir_output}"

        self.logging.info(TEST_STEP + 'enter "settings add" one more time')
        self.settings_add()

        self.logging.info(
            TEST_STEP + 'Use "file dir settings" to check first setting has been replaced by new setting.'
        )
        dir_output = self.file_dir("settings")
        dir_listing = self.parse_dir_output(dir_output)

        assert len(dir_listing.filenames) == 11, f"Extra filenames present in {dir_output}"
        assert "active" in dir_listing.filenames, f'{ASSERTION_ERROR}"active" file not present in {dir_output}'
        assert f"{1:08X}.his" not in dir_listing.filenames, (
            f'{ASSERTION_ERROR}"{1:08X}.his" file found in {dir_output}'
        )
        for setting in range(2, 12):
            expected_file = f"{setting:08X}.his"
            assert expected_file in dir_listing.filenames, (
                f"{ASSERTION_ERROR}File {expected_file} not present in {dir_output}"
            )

        self.log_complete()
