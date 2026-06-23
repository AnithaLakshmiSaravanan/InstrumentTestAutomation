"""
Check lot script is ASCII and separated by ;
"""
from framework.assay_general.base_test_general import BaseTestGeneral

LOT_FILE = "framework/nfc/tag_files/tag_binaries/dry_lcfs/lot_script.lct"
LOT_SCRIPT = """
HTR;HTR;HTR;
GUI_SET HTR 120;
DELAY 2000;
SPST 0 15 0.01 0.011;
FILL 240;
DCLOSE 20;
TPROGRESS 360;
CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 0 1 0 0 0 3000;
CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 2 0 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 3 0 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 1 1 0 0 0 3000;
CHANNEL_SUBTRACTION 0 0 0 0 1 2 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 1 3 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 2 0 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 2 1 0 0 0 3000;
CHANNEL_SUBTRACTION 0 0 0 0 2 2 0 0 0 1;
CHANNEL_SUBTRACTION 0 0 0 0 2 3 0 0 0 1;
"""

class TestLotScript(BaseTestGeneral):

    def test_lot_script(self):
        self.log_start("Lot Script ASCII and Semicolon Separated Test")

        script_lines = [x.strip() for x in LOT_SCRIPT.split(';')]

        self.override_strip_barcode(6001092)

        assert self.overwrite_and_program_new_lot_file(lct_file_path=LOT_FILE)
        self.do_login_user()
        self._select_patient_test_from_home_screen()
        self._add_patient_details()
        self._open_door_and_insert_strip(scan_lot_file=True)
        self._select_sample_type(assay="generic1", sample_type="only")

        # Check for each line in turn to make sure delimiter ';' is as expected
        for line in script_lines:
            if line:
                if "DCLOSE" in line:
                    # Due to the way that the close door function works,
                    # we skip checking this line as it has already been waited for
                    pass

                else:
                    self.wait_for_serial_output(f"ms : {line}", test_step=True)
                if "FILL" in line:
                    self._add_sample()
                    self._close_the_door()

        # Now we have checked for equivalence, check that our script is ascii only
        assert LOT_SCRIPT.isascii(), "Script was not all ascii"


        self.log_complete()
