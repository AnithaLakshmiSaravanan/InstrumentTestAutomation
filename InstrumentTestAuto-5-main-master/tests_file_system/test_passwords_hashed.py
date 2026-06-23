from framework.assay_general.constants import GENERAL_USER_PWD, ADMIN_PWD, MANUFACTURER_PWD
from framework.test.base_constants import ASSERTION_ERROR
from framework.test.test import BaseTestCase

OPERATOR_DIR = r"\operator"
PASSWORD_FILENAME = r"password.pw"

class TestPasswordsHashed(BaseTestCase):

    def test_pwd_stored_as_hash(self):
        self.log_start("V5P2-SSYSVRF-6160 The passwords for the user accounts shall be stored as hashed passwords.")

        self.fetch_file_from_freya(PASSWORD_FILENAME, OPERATOR_DIR)
        stored_filename = OPERATOR_DIR + "\\" + PASSWORD_FILENAME

        with open(stored_filename, "rb") as pwd_file:
            content = pwd_file.read()
        #self.logging.info(content)
        assert GENERAL_USER_PWD.encode('utf-8') not in content,\
            ASSERTION_ERROR + "General user password not hashed"
        assert ADMIN_PWD.encode('utf-8') not in content,\
            ASSERTION_ERROR + "Admin user password not hashed"
        assert MANUFACTURER_PWD.encode('utf-8') not in content,\
            ASSERTION_ERROR + "Manufacturing user password not hashed"
        self.log_complete()
