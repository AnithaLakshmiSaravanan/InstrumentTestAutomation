from __future__ import absolute_import
import re

from parameterized import parameterized

from framework.test.test import BaseTestCase

'''
(test_purpose, cmds_list, expected_loop_count)
'''

THRESH_BREAK_PARAMS_LIST = [
    ("look break at count equal to",
                ("LOOP_BEGIN",
                 "DELAY 50",
                 "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
                 "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
                 "THRESH_BREAK 3 1 GT 5000",
                 "LOOP_BREAK C EQ 1",
                 "LOOP_END"), 1),

    ("look break at count less than or equal to",
                ("LOOP_BEGIN",
                "DELAY 50",
                "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
                "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
                "THRESH_BREAK 3 1 GT 5000",
                "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
                "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
                "THRESH_BREAK 3 1 LT 5000",
                "LOOP_BREAK C LE 3",
                "LOOP_END"), None),

    ]

LOOP_NUM_REGEX_PATTERN = re.compile(r".*loop (\d+)")

class TestApiThreshBreak(BaseTestCase):


    def setup(self):
        '''Always run at the start of each test'''
        super(TestApiThreshBreak, self).setup()


    @parameterized.expand(THRESH_BREAK_PARAMS_LIST)
    def test_thresh_break(self, test_purpose, cmd_list, expected_loop_count):

        self.logging.info(test_purpose + "started")

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list)

        matches = LOOP_NUM_REGEX_PATTERN.findall(output)

        final_loop_count = None

        if matches != []:
            final_loop_count = int(matches[len(matches) - 1])

        assert final_loop_count == expected_loop_count, "actual loop count is {}, expected is {}".format(
            final_loop_count, expected_loop_count)

        self.logging.info(test_purpose + "completed")
