from __future__ import absolute_import
from framework.assay_general.constants import GENERAL_USER_PWD
from framework.config.ui_strings import UI_STRINGS
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import ANIM_MIN_WAIT, VALID_PRAC, \
    MANUFACTURER_PWD, AUDIT_LOG_PRRC, AUDIT_INVALIDATE_PRACS, AUDIT_FAIL_LOGIN, AUDIT_EXPIRED_PRAC, \
    AUDIT_VALID_PRAC



class TestPwdRstAudit(BaseTestPassword):
    """
        Terminology:
            PRAC:   Password Reset Authentication Code
                    (code that can be entered in to login screen to reset password)
            PRRC:   Password Reset Request Code
                    (code shown on screen that is given to support who will give back a PRAC)
    """

    def check_all_pracs_validity(self, valid):
        self.logging.info("Check that all codes in PRAC table have valid {}".format(valid))
        new_prac_table = self.read_reset_code_table()
        assert all([x["valid"] == valid for x in new_prac_table]), (
            "All PRACs should have valid {}".format(valid))

    def test_pwdrst_audit(self):
        STORAGE_LIMIT = 10
        SECONDS_TO_EXPIRE = 30

        self.log_start("Audit logging of password resets, and log in invalidation", "Release-CI")

        pracs = [self.generate_reset_code() for _ in range(STORAGE_LIMIT)]
        prac = "ABC123"
        self.add_prac(prac, expiry=SECONDS_TO_EXPIRE)
        pracs.append(prac)
        self.sleep(SECONDS_TO_EXPIRE + 1)

        self.logging.info("Try expired PRAC")
        log = self.do_login(prac, expected_msg=UI_STRINGS.OUT_OF_DATE_PRAC)
        assert log, "Expected PRAC to fail but it did not"
        self.touch_ui_object(self.po.login.ok_button_expiredcode)
        self.sleep(ANIM_MIN_WAIT)

        self.logging.info("Try PRAC pushed out of storage")
        self.read_reset_code_table()
        # Try first code, should fail as pushed out
        log = self.do_login(pracs[0],
                            expected_msg=UI_STRINGS.INCORRECT_PASSWORD)
        assert log, "Expected PRAC to fail but it did not"
        # Wait 10s + a bit for incorrect password msg to clear
        self.sleep(11)

        # Try other codes, should work:
        for prac in pracs[1:-1]:
            self.logging.info("Try valid PRAC")
            log = self.do_login(prac, expected_msg=VALID_PRAC)
            assert log, "PRAC not accepted as valid"

            self.logging.info("Cancel pwd reset")
            self.cancel_and_discard()
            self.check_all_pracs_validity(True)

        self.logging.info("Log in as non-admin: general")
        self.do_login(GENERAL_USER_PWD)
        self.touch_ui_object(self.po.home_screen.logout_button)
        self.check_all_pracs_validity(True)

        self.logging.info("Log in as non-admin: mfg")
        self.do_login(MANUFACTURER_PWD)
        self.touch_ui_object(self.po.errors.ok_button_102_error)
        self.check_all_pracs_validity(True)

        self.logging.info("Try non-password")
        log = self.do_login("notapwd", expected_msg=UI_STRINGS.INCORRECT_PASSWORD)
        assert log, "Expected bad pwd to fail but it did not"
        # Wait 10s + a bit for incorrect password msg to clear
        self.sleep(11)

        self.logging.info("Log in as admin, should invalidate all PRACs")
        self.do_login_admin()
        self.check_all_pracs_validity(False)

        # Check for log of reset requests as per V5P2-SSYSREQ-22512
        self.logging.info("Check audit log after reset")
        AUDITLOG_CHECKS = (
            (AUDIT_LOG_PRRC, "Did not find password reset request in audit log"),
            (AUDIT_INVALIDATE_PRACS, "Did not find PRAC invalidation in audit log"),
            (AUDIT_FAIL_LOGIN, "Did not find failed login in audit log"),
            (AUDIT_EXPIRED_PRAC, "Did not find expired PRAC message in audit log"),
            (AUDIT_VALID_PRAC, "Did not find valid PRAC message in audit log"),
        )
        self.auditlog_checklist(AUDITLOG_CHECKS)

        self.log_complete()
