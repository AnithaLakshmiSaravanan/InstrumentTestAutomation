"""
Created 12 May 2023

@author: DKN

"""
from __future__ import absolute_import
import re

from framework.config.ui_strings import UI_STRINGS
from framework.test.test import BaseTestCase
from framework.assay_general.UOM_Table import UnitOfMeasureTable

class TestPowerOnUOMIntegrityCheck(BaseTestCase):
    
    startup_log = None

    @classmethod
    def setup_class(cls, **kwargs):
        cls.startup_log = super(TestPowerOnUOMIntegrityCheck, cls).setup_class(**kwargs)
        cls.startup_log = cls.startup_log.replace('\r', '')

    def test_power_on_integrity(self):
        """
        V5P2-SYSVRF-15969
        """
        self.log_start('verify startup UoM table integrity')

        start_log = self.startup_log.replace('\n', '')

        setup_done_pattern = r".*UoM\sSetup\sDone"
        
        assert re.match(setup_done_pattern, start_log), 'FAIL: Expected setup done string not found in startup log'

        self.log_complete()


    def test_power_on_fail_crc(self):
        """
        Check that an error is reported if the CRC fails during UOM load at startup
        """

        self.log_start('verify startup UoM table integrity failure')

        #corrupt table on sd card
        self.wait_for_serial_output("UoM SD Table Corrupted",
                                        timeout=5,
                                        test_step=True,
                                        wrapped_command="UOM CORRUPT_SD")



        #power cycle
        self.logging.info('Powering off UUT')
        self.power_off_uut()
        self.sleep(30)
        self.logging.info('Powering on UUT')
        corrupted_startup_log_raw = self.power_on_uut()

        start_log_string = corrupted_startup_log_raw.replace('\r', '').replace('\n', '')
        start_log_list = corrupted_startup_log_raw.replace('\r', '').split('\n')


        setup_done_pattern = r".*UoM\sSetup\sDone"

        assert not re.match(setup_done_pattern, start_log_string), 'FAIL: Expected setup done string was found in startup log'
        assert UI_STRINGS.SELFTEST_ERROR_GUI in start_log_string, 'FAIL: Expected testing disabled string not found in startup log'
    
        uom_crc_strings = {"Calculated CRC":".*, Calculated CRC32: (.+)", "Current CRC":".*Current CRC32 (.+),"}
    
        uom_crc_values = {"Calculated CRC":None, "Current CRC":None}

        post_pattern = r"UoM Table CRC check"
        for index, string in enumerate(start_log_list):
                if post_pattern in string:
                    self.logging.debug('Found {} at line {}'.format(post_pattern,index))
                    for crc_string in uom_crc_strings:
                        p = r"{}".format(uom_crc_strings[crc_string])
                        m = re.match(p, string)
                        if m:
                            matched = m.group(1)
                            self.logging.debug('Found CRC: {}: {}'.format(crc_string, matched))
                            uom_crc_values[crc_string] = matched
                    break  
        
        assert uom_crc_values["Calculated CRC"] is not None, 'FAIL: Calculated CRC is None'
        assert uom_crc_values["Current CRC"] is not None, 'FAIL: Current CRC is None'

        assert uom_crc_values["Calculated CRC"] != uom_crc_values["Current CRC"], 'FAIL: CRC values are the same'

        #clear CRC corruption
        UnitOfMeasureTable.uom_table_clear(is_test_step=True)
        UnitOfMeasureTable.uom_table_load(is_test_step=True)

        self.log_complete()
