# -*- coding: utf-8 -*-
from __future__ import absolute_import

import re

from framework.assay_general.Serial_Output import SerialOutput
from framework.test.test import BaseTestCase

DDIMER_ASSAY = '1 3 D-Dimer 4 1 4'
DDIMER_UNITS = ['3 1 1 1 1 0 2 0 µg/LFEU', '3 2 0 1 1.5 -11 2 1 mg/LFEU', '3 3 0 1 3.5 -21 2 2 ng/mLFEU', '3 4 0 1 4.5 -31 2 3 µg/mLFEU']

HBA1C_ASSAY = '1 5 HbA1c 2 1 2'
HBA1C_UNITS = ['5 1 1 1 1 0 3 0 mmol/mol','5 2 1 1 1.5 -41 3 1 %']

NTPROBNP_ASSAY = '1 30 NTpro-BNP 2 1 2'
NTPROBNP_UNITS = ['30 1 1 1 1 0 4 0 pg/mL','30 2 0 1 2.5 -51 4 1 ng/L']

class UnitOfMeasureTable(SerialOutput):
    '''
    This class contains methods to interact with the UOM table

    '''
    def __init__(self):
        super(UnitOfMeasureTable, self).__init__("")
        self.uom_table_data = []
    

    @classmethod
    def uom_table_add_assay(cls, cmd_args, is_test_step=False):
        '''
        Add an assay entry to the UoM table
        :param cmd_args : parameters for the assay being added. Single string consiting of
        "assayID versionID numberUnits minSelectable maxSelectable"
        :return none
        '''
        #uom add_assay 3 1 4 1 4 
        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM ADD_ASSAY " + cmd_args)
        return True
    

    @classmethod
    def uom_table_add_unit(cls, cmd_args, is_test_step=False):
        '''
        Add an unit entry to an assay in the UoM table
        :param cmd_args : parameters for the unit being added. Single string consiting of
        "assayID isDisplayable "
        :return none
        '''
        #uom add_unit 3 1 1 1 1 0 2 0 µg/LFEU
        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM ADD_UNIT " + cmd_args)
        return True
    

    @classmethod
    def uom_table_load(cls, is_test_step=False):
        '''
        Load UoM table into RAM
        :return none
        '''
        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM LOAD")
        return True


    @classmethod
    def uom_table_save(cls, is_test_step=False):
        '''
        Save UoM table into filesystem
        :return none
        '''
        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM SAVE")
        return True


    @classmethod 
    def uom_table_list_all(cls, is_test_step=False):
        '''
        List the current contents of the UoM table
        :return uom_contents: contents of the UoM table
        '''
        uom_list = BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM LIST")
        
        uom_list = uom_list.replace('>>> ','')
        uom_list = re.sub('.*UOM LIST', 'UOM LIST', uom_list, flags=re.DOTALL)
        uom_list = uom_list.split("STATUS")[0]

        return uom_list

    
    @classmethod
    def uom_table_list_assay(cls, assay_index, is_test_step=False):
        '''
        List the current contents of the UoM table for a specific assay
        :return uom_contents: contents of the UoM table for the specified assay
        '''
        uom_list = BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM LIST " + assay_index)
        return uom_list.replace('>>> ','')
    

    @classmethod
    def uom_table_corrupt_on(cls, is_test_step=False):
        '''
        Turn on UoM table corruption simulation. This causes the CRC checks
        to always fail. Table data is not affected. Note: This remains on until 
        turned off.
        '''
        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM CORRUPT 1")
        return True
    

    @classmethod
    def uom_table_corrupt_off(cls, is_test_step=False):
        '''
        Turn off UoM table corruption simulation.
        '''
        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM CORRUPT 0")
        return True
    

    @classmethod
    def uom_table_clear(cls, is_test_step=False):
        '''
        Clear the UoM table contents
        '''
        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM CLEAR")
        return True
    

    @classmethod
    def uom_table_add_assay_with_units(cls, assay, is_test_step=False):
        '''
        Add an assay entry to the UoM table
        :param cmd_args : parameters for the assay being added. Single string consiting of
        "assayID versionID numberUnits minSelectable maxSelectable"
        :return none
        '''
        assay_to_add = ''
        unit_list = []
        
        if assay.lower() == 'd-dimer':
            assay_to_add = DDIMER_ASSAY
            unit_list = DDIMER_UNITS
        elif assay.lower() == 'hba1c':
            assay_to_add = HBA1C_ASSAY
            unit_list = HBA1C_UNITS
        elif assay.lower() == 'ntpro-bnp':
            assay_to_add = NTPROBNP_ASSAY
            unit_list = NTPROBNP_UNITS   

    
        #uom add_assay 3 1 4 1 4 
        BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM ADD_ASSAY " + assay_to_add)
        

        for unit in unit_list:
            BaseTestCase.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            test_step=is_test_step,
                                            wrapped_command="UOM ADD_UNIT " + unit)

        return True
