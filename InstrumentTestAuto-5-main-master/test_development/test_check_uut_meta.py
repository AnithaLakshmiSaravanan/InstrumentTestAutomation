from __future__ import absolute_import
from framework.test.test import BaseTestCase

class TestMetaPresence(BaseTestCase):


    def test_meta_presence(self):
        self.logging.info(str(BaseTestCase.uut_meta))

        # Check for identical access on multiple notations
        assert self.uut_meta.version.major == self.uut_meta.version["major"], "Object access unsuccessful for uut_meta"

        assert self.uut_meta is BaseTestCase.uut_meta, "uut_meta accessed on object and on class are different"
