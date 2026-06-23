from __future__ import absolute_import
import re
from parameterized import parameterized
from framework.test.test import BaseTestCase

'''
(test_purpose, cmds_list, expected_loop_count)
'''

LOOP_EXAMPLE_PARAMS_LIST = [
    ("check that API documentation script from S-RD-DOUT-00224 works as expected",
                (
"""
HTR
# Start of loop
LOOP_BEGIN                  
PV
DELAY 1000
# Return to start of loop when the iteration count is less than 5
LOOP_CONT C LT 5
# This point will be reached once the iteration is 5
MAG
DELAY 1000
# Break the loop if the iteration count is greater than 10
LOOP_BREAK C GT 10
# This command will run if count is >5 but will be skipped when 11 due to the break     
FAN
# If break has not been satisfied then return to Start of loop (Line 3)                                   
LOOP_END
# This command will occur when the loop iteration is 11                    
HTR
"""
                ), 11),

    ]

LOOP_NUM_REGEX_PATTERN = re.compile(r".*loop (\d+)")

class TestApiLoopExample(BaseTestCase):


    @parameterized.expand(LOOP_EXAMPLE_PARAMS_LIST)
    def test_loop_example(self, test_purpose, cmd_list, expected_loop_count):

        self.logging.info(test_purpose + "started")

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list.strip().split('\n'), script_run_timeout = 400)

        matches = LOOP_NUM_REGEX_PATTERN.findall(output)

        final_loop_count = None

        if matches != []:
            final_loop_count = int(matches[len(matches) - 1])

        assert final_loop_count == expected_loop_count, "actual loop count is {}, expected is {}".format(
            final_loop_count, expected_loop_count)

        self.logging.info(test_purpose + "completed")

