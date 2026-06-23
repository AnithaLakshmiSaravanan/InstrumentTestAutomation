from framework.immuno.base_test_immuno import BaseTestImmuno


class TestSptm(BaseTestImmuno):

    def test_sptm_standard(self):
        self.log_start("SPTM with default parameters")

        self.disable_led_check()
        self.wait_for_serial_output("XMSG_SPECTRO_SCAN_DATA_COMPLETED",
                                    wrapped_command="INS SPTM 1800 100 3 50 515 530 0 100 100 1",
                                    test_step=True,
                                    timeout=220)
        self.log_complete()

    def test_sptm_bad_args(self):
        self.log_start("Test SPTM bad args")
        # Covers
        # V5P2-SSYSREQ-15158 - 15178 apart from V5P2-SSYSREQ-15160 and 15172
        # V5P2-SSYSREQ-17721, V5P2-SSYSREQ-17722

        command_set = [
        "INS SPTM 10 100 3 50 449 515 0 100 100 1",
        "INS SPTM 10 100 3 50 651 515 0 100 100 1",
        "INS SPTM 10 100 3 50 515 449 0 100 100 1",
        "INS SPTM 10 99 3 50 449 515 0 100 100 1",
        "INS SPTM 10 30001 3 50 515 649 0 100 100 1",
        "INS SPTM 10 100 3 0 515 530 0 100 100 1",
        "INS SPTM 10 100 3 201 515 530 0 100 100 1",
        "INS SPTM 10 100 3 50 515 530 0 100001 100 1",
        "INS SPTM 10 100 3 50 515 530 0 100 100001 1",
        "INS SPTM 50 100 3 85 515 530 3 0 100 1",
        "INS SPTM 10 100 3 50 515 851 0 100 100 1",
        ]

        for cmd in command_set:
            self.wait_for_serial_output(
                "ERROR_BAD_ARGS",
                wrapped_command=cmd,
                test_step=True,
            )

        self.log_complete()
