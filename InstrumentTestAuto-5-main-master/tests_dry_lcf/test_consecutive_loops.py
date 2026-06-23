from __future__ import absolute_import
from framework.immuno.base_test_immuno import BaseTestImmuno, ERROR_IMMUNO_PROCESSING

LOT_FILE = "dry_lcfs/successive_loops_file1.bin"


class TestConsecutiveLoops(BaseTestImmuno):

    @classmethod
    def setup_class(cls) :
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls) :
        pass  # Performed as part of "test teardown"

    def setup(self):
        '''Always run at the start of each test'''
        super(TestConsecutiveLoops, self).setup_class(nfc_tag="")
        super(TestConsecutiveLoops, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(TestConsecutiveLoops, self).teardown_class()

    def test_consecutive_loops(self):

        self.logging.info("TEST STARTED")

        assert self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                                    lot_file=LOT_FILE, assay="CRP", sample_type="PLASMA", script_timeout=150), "Result not generated"

        result=self.get_final_raw_signal_from_tr(block_number=0)
        self.logging.info(str(result))

        assert result==4637.0, "Loops did not iterate expected number of times"

        self.logging.info("First test result generated")

        # Repeat, to show consecutive runs work
        assert self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                                    lot_file=LOT_FILE, assay="CRP", sample_type="PLASMA", script_timeout=150, log_in=False, scan_lot_file=False), "Result not generated"

        result=self.get_final_raw_signal_from_tr(block_number=0)
        self.logging.info(str(result))

        assert result==4637.0, "Loops did not iterate expected number of times"

        self.logging.info("TEST COMPLETED")
