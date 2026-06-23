from __future__ import absolute_import

from framework.assay_general.base_test_general import BaseTestGeneral, DIGIPOT_VAL, NO_OF_CHANNELS, NO_OF_POINTS
from framework.test.base_constants import TEST_COMPLETE, TEST_START

NEW_DIGIPOT_VALUES = [
    {0: 5.0, 1: 5.0, 2: 5.0, 3: 5.0, 4: 5.0, DIGIPOT_VAL: 255},
    {0: 5.0, 1: 5.0, 2: 5.0, 3: 5.0, 4: 5.0, DIGIPOT_VAL: 255},
    {0: 5.0, 1: 5.0, 2: 5.0, 3: 5.0, 4: 5.0, DIGIPOT_VAL: 1},
    {0: 5.0, 1: 5.0, 2: 5.0, 3: 5.0, 4: 5.0, DIGIPOT_VAL: 1},
]

# s009 original settings for reference
ORIGINAL_S009 = [{0: 4.68, 1: 4.18, 2: 3.68, 3: 3.16, 4: 2.1, DIGIPOT_VAL: 200},
                 {0: 4.62, 1: 4.16, 2: 3.7, 3: 3.18, 4: 2.14, DIGIPOT_VAL: 200},
                 {0: 4.62, 1: 4.14, 2: 3.68, 3: 3.16, 4: 2.12, DIGIPOT_VAL: 200},
                 {0: 4.62, 1: 4.08, 2: 3.64, 3: 3.12, 4: 2.1, DIGIPOT_VAL: 200}]


class TestPiezoDigipots(BaseTestGeneral):

    def setup(self):
        self.stored_values = self.get_digipot_values()
        self.logging.info("Saving original piezo settings: {}".format(self.stored_values))

    def teardown(self):
        self.logging.info("Restoring original piezo settings")
        self.set_digipot_values(self.stored_values)
        restored_values = self.get_digipot_values()
        self.logging.info("Restored original piezo settings: {}".format(restored_values))


    def test_piezo_digipots(self):
        title = "Check setting and reading piezo digipots"
        self.logging.info(TEST_START + title)

        # Set new values on digipots (all voltages 5.0)
        self.set_digipot_values(NEW_DIGIPOT_VALUES)

        # Check they are non-volatile by restarting
        self.restart_uut()

        new_values = self.get_digipot_values()
        self.logging.info("New values: {}".format(new_values))

        assert new_values[0][DIGIPOT_VAL] == 255 and new_values[1][DIGIPOT_VAL] == 255, "First Digipot DigiVals are not correct"
        assert new_values[2][DIGIPOT_VAL] == 1 and new_values[3][DIGIPOT_VAL] == 1, "Second Digipot DigiVals are not correct"
        for channel in range(NO_OF_CHANNELS):
            for point in range(NO_OF_POINTS):
                assert new_values[channel][point] == 5.0, "Voltage not correct for {} {}".format(channel, point)

        # Set just the Digivals, and expect all voltages to be 0
        self.set_digival(0, 1, 1)
        self.set_digival(1, 255, 255)

        new_values = self.get_digipot_values()
        assert new_values[0][DIGIPOT_VAL] == 1 and new_values[1][DIGIPOT_VAL] == 1, "First Digipot DigiVals are not correct"
        assert new_values[2][DIGIPOT_VAL] == 255 and new_values[3][
            DIGIPOT_VAL] == 255, "Second Digipot DigiVals are not correct"
        for channel in range(NO_OF_CHANNELS):
            for point in range(NO_OF_POINTS):
                assert new_values[channel][point] == 0.0, "Voltage not correct for {} {}".format(channel, point)

        # Original values are restored in the teardown

        self.logging.info(TEST_COMPLETE + title)
