# POC-20494-distinct-results
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS

example = """
[2025-11-25T14:18:06.726]Settings Testtype Count: 2
[2025-11-25T14:18:06.726]** Settings Testtype[Next Off 38] -- ID 4
[2025-11-25T14:18:06.726]***** Sample 1: -- 1
[2025-11-25T14:18:06.726]***** Sample 2: -- 0
[2025-11-25T14:18:06.726]***** Sample 3: -- 0
[2025-11-25T14:18:06.726]***** Sample 4: -- 0
[2025-11-25T14:18:06.726]***** Result Count: -- 2
[2025-11-25T14:18:06.726]***** Result Modifier (1): -- 2
[2025-11-25T14:18:06.726]***** Result Modifier (2): -- 2
[2025-11-25T14:18:06.726]** Settings Testtype[Next Off 50] -- ID 3
[2025-11-25T14:18:06.726]***** Sample 1: -- 1
[2025-11-25T14:18:06.726]***** Sample 2: -- 0

[2025-11-25T14:18:06.726]***** Sample 3: -- 0
[2025-11-25T14:18:06.726]***** Sample 4: -- 0
[2025-11-25T14:18:06.726]***** Result Count: -- 1
[2025-11-25T14:18:06.726]***** Result Modifier (1): -- 1
"""

class TestDistinctResults(BaseTestGeneral):

    def test_distinct_results(self):
        self.log_start("Distinct results for different test types")

        # Set TestType 3 to have 1 result
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings add TestType 3 1 1 1 1")
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings load")

        # Set TestType 4 to have 2 results
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings add TestType 4 1 1 2 2 2 2")
        self.wait_for_serial_output(OK_STATUS, wrapped_command="settings load")

        # Dump settings and parse
        dump_output = self.wait_for_serial_output(OK_STATUS, wrapped_command="settings dump")

        matches = re.findall(r'\*\*\*\*\* Result Count: -- (?P<count>\d+)|\*\* Settings Testtype.* -- ID (?P<type>\d+)', dump_output)
        # Convert pairs of matches to type:result_count dictionary
        results = {int(a[1]): int(b[0])  for a, b in zip(matches[::2], matches[1::2])}

        assert results[4] == 2, "TestType 4 with 2 results not found in settings dump"
        assert results[3] == 1, "TestType 3 with 1 result not found in settings dump"

        self.log_complete()
