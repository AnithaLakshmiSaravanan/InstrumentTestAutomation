from __future__ import absolute_import
from framework.password.base_test_password import BaseTestPassword
from framework.test.base_constants import VALID_PRAC


class TestPwdRstSubstitution(BaseTestPassword):

    def check_subs(self, prac, subs):
        for ch in prac:
            if ch in subs:
                newprac = prac.replace(ch, subs[ch])
                self.logging.info("PRAC {} modified to {}".format(prac, newprac))
                log = self.do_login(newprac, expected_msg=VALID_PRAC)
                assert log, "Expected modified PRAC code to be accepted"
                self.cancel_and_discard()
                self.wait_for_serial_output("SCRN_LOGIN1")
                del subs[ch]
                return

    def test_pwdrst_substitution(self):
        SUBSTITUTIONS = {
            "0": "O",
            "1": "I",
            "A": "a"
        }
        # PRAC codes don't work the same on Debug build
        self.log_start("Check for PRAC substitutions", "Release-CI")

        timeout = 0
        while SUBSTITUTIONS:
            self.logging.info("Substitutions remaining: {} count {}".format(SUBSTITUTIONS, timeout))
            prac = self.generate_reset_code()
            self.check_subs(prac, SUBSTITUTIONS)
            timeout += 1
            assert timeout < 100, "Too many iterations"

        self.log_complete()
