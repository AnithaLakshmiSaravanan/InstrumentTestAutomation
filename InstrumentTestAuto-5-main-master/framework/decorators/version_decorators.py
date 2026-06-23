from __future__ import absolute_import
from __future__ import print_function
from unittest import SkipTest
from framework.util.type_wrappers import AttriDict

from functools import wraps

def requires_fw(major, minor):
    '''
        This decorator will verify that 
        - the passed class or instance has uut_meta defined
        - the passed class or instance has uut_meta.version defined
        - the embedded version is exactly 'major'.'minor'
    '''
    def wrap_f(func):
        @wraps(func)
        def wrapped(self, *args, **kwargs):

            # uut_meta.version == uut_meta["version"] == uut_meta.get("version")
            if self.uut_meta.get("version") is None:
                self.logging.warning("Version Undefined - Not Done")
                return None

            version = self.uut_meta.version
            u_major, u_minor = version.major, version.minor
            
            if u_major is None or u_minor is None:
                self.logging.warning("Incomplete Version information {}.{} - Not Done".format(u_major,u_minor))
                return None

            self.logging.info("Found version {}.{}".format(u_major,u_minor))

            if (u_major == major) and (u_minor == minor):
                return func(self, *args, **kwargs)
            else:
                msg = "{} Requires specifically {}.{} (current is {}.{}) - Skipping".format(func.__name__, major, minor, u_major,u_minor)
                self.logging.warning(msg)
                raise SkipTest(msg)

        return wrapped
    
    return wrap_f


if __name__ == '__main__':
    import logging

    class VersionExample:

        def __init__(self, major, minor):
            self.uut_meta = AttriDict({
                "version" : {
                    "major": major,
                    "minor": minor,
                }
            })

            self.logging = logging
            
        @requires_fw(1, 23)
        def test_1_23(self):
            return True

        @requires_fw(1, 25)
        def test_1_25(self):
            return True

    
    def does_skip(my_callable):
        try:
            my_callable()
            return False
        except SkipTest:
            return True

    assert VersionExample(1,23).test_1_23()
    assert VersionExample(1,25).test_1_25()
    
    assert does_skip(VersionExample(1,23).test_1_25)
    assert does_skip(VersionExample(1,25).test_1_23)

    print("All passed.")
