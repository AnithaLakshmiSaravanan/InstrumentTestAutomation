from __future__ import absolute_import
import datetime
import re

from framework.test.base_constants import TEST_START, TEST_COMPLETE, OK_STATUS
from framework.test.test import BaseTestCase

SETTING_DICT_1 = {
    "InstrumentName": "Algernon",
    "OrgName": "Autobots",
    "WorkGroupName": "TeamAwesome"
}

SETTING_DICT_2 = {
    "WorkGroupName": "Pants"
}


class TestSettingsPersist(BaseTestCase):

    def setup(self):
        self.settings_apply_dict(SETTING_DICT_1)

    def settings_apply_dict(self, settings):
        """
        Apply a dictionary of settings
        @param settings: dict setting name -> setting value
        @return: None
        """
        self.settings_add_and_load(["{} {}".format(a, b) for a, b in settings.items()])

    def get_settings_files(self):
        """
        Get settings files on instrument
        @return: dict filename -> datestamp
        """
        REGEXP_SETTINGS = r"(\S+\s+\d+ \d\d:\d\d:\d\d \d\d\d\d)\s+\(.*\)\s+(active|\d+.his)"
        FILEDIRDATEFORMAT = "%b %d %H:%M:%S %Y"
        response = str(self.file_dir("settings"))
        filedata = re.findall(REGEXP_SETTINGS, response)
        filedata = {x[1]: datetime.datetime.strptime(x[0], FILEDIRDATEFORMAT) for x in filedata}
        return filedata

    def check_settings_file(self, file, checks):
        """
        Get settings from file and check that all the values in checks are present
        @param file: str: filename
        @param checks: list of str: strings to check for in file
        @return: None
        """
        response = self.wait_for_serial_output(OK_STATUS, wrapped_command="FILE PRINT settings/" + file)
        for check in checks:
            assert check in response, "Did not find {} in settings file {}".format(check, file)

    def test_settings_persist(self):
        title = "Connect settings persist over hard power cycle"
        self.logging.info(TEST_START + title)

        self.settings_apply_dict(SETTING_DICT_2)
        before_settings = self.get_settings()

        self.restart_uut()

        restarted_settings = self.get_settings()

        self.check_settings(restarted_settings, before_settings, "powercycled")

        self.logging.info("Check settings files contain expected settings")
        files = self.get_settings_files()
        self.check_settings_file("active", list(SETTING_DICT_2.values()))

        # Last entry [-1] will be "active" so previous entry is [-2]
        previous_settings_file = sorted(files.keys())[-2]
        self.check_settings_file(previous_settings_file, list(SETTING_DICT_1.values()))

        self.logging.info(TEST_COMPLETE + title)
