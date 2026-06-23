from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import ANIM_MIN_WAIT, VALID_PRAC



class TestPwdRstStorage(BaseTestPassword):
    """
        V5P2-SSYSVRF-16387
        +Generate 10 codes  via UI/modal
        +Run PASSWORD_RESET_LIST to get the table data, confirm slightly different expiry timestamps ...
        +Generate new code with PASSWORD_RESET_AUTH and set timestamp to expire in a few minutes
        +Run PASSWORD_RESET_LIST to get the table data, confirm oldest previous entry is gone and new entry present
        +Wait until latest entry expires
        +Attempt to use code added on step #3
        +Get Error 068 for used/expired code, then clear dialog V5P2-SSYSREQ-22444
        +Run PASSWORD_RESET_LIST to get the table data, confirm that the latest entry with the expired ...
        +Attempt to use code added on step #3 again
        +Get Error 068 for used/expired code, then clear dialog V5P2-SSYSREQ-22444
        +Factory reset
        +check that there are no PRAC codes,.PASSWORD_RESET_LIST is empty (cover V5P2-SSYSREQ-20092)
    """

    @staticmethod
    def no_duplicates(checklist):
        checkset = set(checklist)
        return len(checkset) == len(checklist)

    def test_pwdrst_storage(self):
        STORAGE_LIMIT = 10

        self.log_start("Storage of password reset codes", "Release-CI")

        pracs = [self.generate_reset_code() for _ in range(STORAGE_LIMIT)]
        self.logging.info("PRACS: {}".format(pracs))
        assert all(pracs), 'Could not get some PRACs'
        assert self.no_duplicates(pracs), 'PRACs are not unique and they must be'

        prac_table = self.read_reset_code_table()
        prev_time = None
        for row in prac_table:
            assert row["valid"], "All keys must be valid"
            if prev_time:
                assert row["created"] < prev_time, "Times not in order"
            prev_time = row["created"]

        prac = "AAAAAA"
        self.add_prac(prac, expiry=60)
        pracs.append(prac)

        self.logging.info("Check number of items in table and 1st one has been removed")
        new_prac_table = self.read_reset_code_table()
        assert len(new_prac_table) == STORAGE_LIMIT, "More than {} items in PRAC table".format(STORAGE_LIMIT)
        lost_hash = prac_table[-1]["hash"]
        for row in new_prac_table:
            assert row["hash"] != lost_hash, "Found expected lost hash {} in new table".format(lost_hash)
        self.logging.info("Wait for new code to expire, then try it")
        self.sleep(60)

        self.logging.info("Try expired PRAC")
        log = self.do_login(prac, expected_msg=UI_STRINGS.OUT_OF_DATE_PRAC)
        assert log, "Expected PRAC to fail but it did not"
        self.touch_ui_object(self.po.login.ok_button_expiredcode)
        self.sleep(ANIM_MIN_WAIT)

        self.logging.info("Try PRAC pushed out of storage")
        # Try first code, should fail as pushed out
        log = self.do_login(pracs[0],
                            expected_msg=UI_STRINGS.INCORRECT_PASSWORD)
        assert log, "Expected PRAC to fail but it did not"
        # Wait 10s + a bit for incorrect password msg to clear
        self.sleep(11)

        # Try second code, should work
        self.logging.info("Try valid PRAC")
        log = self.do_login(pracs[1], expected_msg=VALID_PRAC)
        assert log, "PRAC not accepted as valid"

        self.logging.info("Cancel pwd reset")
        self.cancel_and_discard()

        # Try code again and change password
        self.logging.info("Try valid code again, should still be valid as we cancelled")
        log = self.do_login(pracs[1], expected_msg=VALID_PRAC)
        assert log, "PRAC not accepted as valid"
        self.sleep(ANIM_MIN_WAIT)

        self.logging.info("Set new password (invalidates all PRACs)")
        new_password = "jimbob1"
        self.enter_new_password_and_confirm(new_password)
        # Successful change of password should invalidate all PRACs

        self.logging.info("Check that all codes in PRAC table are marked invalid")
        new_prac_table = self.read_reset_code_table()
        assert not any([x["valid"] for x in new_prac_table]), "All codes must be invalid"
        assert len(new_prac_table) == STORAGE_LIMIT, "More than {} items in PRAC table".format(STORAGE_LIMIT)

        self.logging.info("Try an invalid code")
        log = self.do_login(pracs[5], expected_msg=UI_STRINGS.INVALID_PRAC)
        assert log, "Unused code expected to be flagged as invalid when entered"
        self.touch_ui_object(self.po.login.ok_button_expiredcode)

        self.logging.info('Attempt new password login')
        log = self.do_login(new_password)
        assert log, "Expected new password to succeed but did not"
        self.logging.info('New password login succeeded')

        self.logging.info('Factory reset, then check codes are wiped')
        self.factory_reset()
        new_prac_table = self.read_reset_code_table()
        assert len(new_prac_table) == 0, (
            "PRAC table should be empty after factory reset, but is {}".format(new_prac_table))

        self.log_complete()
