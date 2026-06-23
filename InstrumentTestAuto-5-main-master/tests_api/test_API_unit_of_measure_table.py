# -*- coding: utf-8 -*-
'''
Created on 17 March 2023

@author: DKN

Check API implementation for Unit of Measure Table

'''

from __future__ import absolute_import

from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.assay_general.base_test_general import MINIMAL_PAUSE, BaseTestGeneral
from framework.assay_general.constants import LOGIN_SCREEN
from framework.immuno.immuno_constants import OK_STATUS
from framework.test.nottest import nottest

UOM_ADD_ASSAY = 'UOM ADD_ASSAY '
UOM_ADD_UNIT = 'UOM ADD_UNIT '
UOM_LOAD = 'UOM LOAD'
UOM_SAVE = 'UOM SAVE'
UOM_CLEAR = 'UOM CLEAR'
UOM_LIST = ' UOM LIST'

UOM_ASSAY_DICT = {'d-dimer':'1 3 D-Dimer 4 1 4', 'hba1c':'1 5 HbA1c 2 1 2','ntpro-bnp':'1 30 NTpro-BNP 2 1 2'}
UOM_UNITS_DICT = {'d-dimer':{1:'3 1 1 1 1 0 2 0 µg/LFEU', 2:'3 2 0 1 1.5 -11 2 1 mg/LFEU', 3:'3 3 0 1 3.5 -21 2 2 ng/mLFEU', 4:'3 4 0 1 4.5 -31 2 3 µg/mLFEU'}, 'hba1c':{1:'5 1 1 1 1 0 3 0 mmol/mol', 2:'5 2 1 1 1.5 -41 3 1 %'},
                  'ntpro-bnp':{1:'30 1 1 1 1 0 4 0 pg/mL', 2:'30 2 0 1 2.5 -51 4 1 ng/L'}}


class TestApiUnitsOfMeasurementTable(BaseTestGeneral):


    def _put_uom_table_to_known_state(self):
        self.logging.debug('Putting the UoM table into a known state')

        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=UOM_CLEAR)

        #Add some stuff to the table
        cmd = UOM_ADD_ASSAY + "1 3 D-Dimer 4 1 4"
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=cmd)
        
        unit_cmd = UOM_ADD_UNIT + "3 1 1 1 1 0 2 0 µg/LFEU"
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=unit_cmd)
        
        unit_cmd = UOM_ADD_UNIT + "3 2 0 1 1.5 -11 2 1 mg/LFEU"
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=unit_cmd)
        
        unit_cmd = UOM_ADD_UNIT + "3 3 0 1 3.5 -21 2 2 ng/mLFE"
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=unit_cmd)
        
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=UOM_SAVE)


    def test_add_assay_to_table(self):
        '''
        check that an assay can be added to the UoM Table
        '''

        self.logging.info('TEST START: {}'.format('Test adding assay to UOM Table'))


        cmd = UOM_ADD_ASSAY + "1 3 D-Dimer 4 1 4"
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=cmd)
        
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=UOM_SAVE)
        
        uom_table = UnitOfMeasureTable.uom_table_list_all()
        self.logging.info('uom_table: {}'.format(uom_table))
        assert '"assayIdNum": 3,' in uom_table, 'Expected assayId was not in UoM table'
        self.logging.info('TEST END: {}'.format('Test adding assay to UOM Table'))


    def test_add_unit_to_table(self):
        '''
        check that a unit can be added to an assay in the UoM Table
        '''

        self.logging.info('TEST START: {}'.format('Test adding a unit to UOM Table'))


        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=False,
                                    wrapped_command=UOM_CLEAR)
        

        cmd = UOM_ADD_ASSAY + '1 3 D-Dimer 4 1 4'
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=cmd)
        
        unit_cmd = UOM_ADD_UNIT + "3 1 1 1 1 0 2 0 µg/LFEU"
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=unit_cmd)
        
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=UOM_SAVE)
        
        uom_table = UnitOfMeasureTable.uom_table_list_all()
        self.logging.info('uom_table: {}'.format(uom_table))
        assert '"assayIdNum": 3,' in uom_table, 'Expected assayId was not in UoM table'
        assert 'µg/LFEU' in uom_table, 'Expected unit was not in UoM table'

        self.logging.info('TEST END: {}'.format('Test adding a unit to UOM Table'))


    def test_clear_table(self):
        '''
        check the UoM Table cable be cleared
        '''
        self.logging.info('TEST START: {}'.format('Test clearing UOM Table'))

        self._put_uom_table_to_known_state()
        
        #Get image of table
        uom_table_before = UnitOfMeasureTable.uom_table_list_all()
        self.logging.info('uom_table before : {}'.format(uom_table_before))

        #clear the table

        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=UOM_CLEAR)
        
        uom_table_after = UnitOfMeasureTable.uom_table_list_all()
        self.logging.info('uom_table_after: {}'.format(uom_table_after))

        assert uom_table_after != uom_table_before, 'Table has not changed'

        self.logging.info('TEST END: {}'.format('Test clearing UOM Table'))


    def test_table_persists(self):
        '''
        Check the UoM Table persists over reboots
        V5P2-SYSVRF-15900
        Given a change is made to the UoM table
        When the instrument is power cycled
        Then the change remains after the power cycle is complete
        '''
        self.logging.info('TEST START: {}'.format('Test persisting UOM Table'))
        self._put_uom_table_to_known_state()
        
        uom_table = UnitOfMeasureTable.uom_table_list_all()
        uom_table_before = uom_table.replace('>>> ','')

        self.logging.info('uom_table before power cycle: {}'.format(uom_table_before))

        self.logging.info('Powering off UUT')
        self.power_off_uut()
        self.sleep(30)
        self.logging.info('Powering on UUT')
        self.power_on_uut()
        
        uom_table_after_raw = UnitOfMeasureTable.uom_table_list_all()
        uom_table_after_pc = uom_table_after_raw.replace('>>> ','')
        self.logging.info('uom_table after power cycle: {}'.format(uom_table_after_pc))

        assert uom_table_after_pc == uom_table_before, 'Table has changed over power cycle'

        self.logging.info('Changing setting')
        self.do_login_admin()
        self.sleep(MINIMAL_PAUSE)
        self.go_to_assay_list_page(assay_number=1)
        self.sleep(MINIMAL_PAUSE)
        self.toggle_unit_display_state(unit_number=2)
        self.sleep(MINIMAL_PAUSE)

        uom_table_after_change_raw = UnitOfMeasureTable.uom_table_list_all()
        uom_table_after_change = uom_table_after_change_raw.replace('>>> ','')
        self.logging.info('uom_table after change: {}'.format(uom_table_after_change))

        assert uom_table_after_change != uom_table_after_pc, 'Table has not changed'

        self.logging.info('Powering off UUT')
        self.power_off_uut()
        self.sleep(30)
        self.logging.info('Powering on UUT')
        self.power_on_uut()

        uom_table_after_change_pc_raw = UnitOfMeasureTable.uom_table_list_all()
        uom_table_after_change_pc = uom_table_after_change_pc_raw.replace('>>> ','')
        self.logging.info('uom_table after power cycle: {}'.format(uom_table_after_change_pc))

        assert uom_table_after_change_pc == uom_table_after_change, 'Table has changed over the power cycle after the change'

        self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN)
        self.logging.info('TEST END: {}'.format('Test persisting UOM Table'))


    def test_add_multiple_assays_units_to_table(self):
        '''
        check that multiple assays, with units, can be added to the UoM Table
        '''

        self.logging.info('TEST START: {}'.format('Test adding multiple assays to UOM Table'))
        UnitOfMeasureTable.uom_table_clear()

        for x in UOM_ASSAY_DICT:
            self.logging.info('Adding assay {}'.format(x))
            cmd = UOM_ADD_ASSAY + UOM_ASSAY_DICT[x]
            self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=cmd)
            
            assay_dict = UOM_UNITS_DICT[x]
            for unit in assay_dict:
                self.logging.info('Adding unit {}'.format(unit))
                unit_cmd = UOM_ADD_UNIT + assay_dict[unit]
                self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=unit_cmd)
        
        self.wait_for_serial_output(wait_for_value=OK_STATUS,
                                    timeout=5,
                                    test_step=True,
                                    wrapped_command=UOM_SAVE)
        
        self.sleep(MINIMAL_PAUSE)

        uom_table = UnitOfMeasureTable.uom_table_list_all()

        self.logging.info('uom_table: {}'.format(uom_table))

        assert '"assayIdNum": 3,' in uom_table, 'Expected assayId was not in UoM table: d-dimer'
        assert '"assayIdNum": 5,' in uom_table, 'Expected assayId was not in UoM table: hba1c'
        assert '"assayIdNum": 30,' in uom_table, 'Expected assayId was not in UoM table: ntpro-bnp'

        self.logging.info('TEST END: {}'.format('Test adding multiple assays to UOM Table'))


    def test_table_list_updates(self):
        '''
        check the UoM Table list changes when updated through GUI
        '''
        self.logging.info('TEST START: {}'.format('Test UOM Table list updates'))
        self._put_uom_table_to_known_state()
        
        uom_table = UnitOfMeasureTable.uom_table_list_all()
        uom_table_before = uom_table.replace('>>> ','')

        self.logging.info('uom_table before : {}'.format(uom_table_before))

        self.logging.info('Changing setting')
        self.do_login_admin()
        self.sleep(MINIMAL_PAUSE)
        self.go_to_assay_list_page(assay_number=1)
        self.sleep(MINIMAL_PAUSE)
        self.toggle_unit_display_state(unit_number=2)
        self.sleep(MINIMAL_PAUSE)

        uom_table_after_raw = UnitOfMeasureTable.uom_table_list_all()
        uom_table_after = uom_table_after_raw.replace('>>> ','')
        self.logging.info('uom_table_after: {}'.format(uom_table_after))

        assert uom_table_after != uom_table_before, 'Table has not changed'

        self.touch_ui_object(self.po.home_screen.logout_button, wait_for=LOGIN_SCREEN)
        self.logging.info('TEST END: {}'.format('Test UOM Table list updates'))


    def test_table_factory_reset(self):
        '''
        Test checks if factory reset clears UoM table
        Given that a UoM table exists
        When the instrument is factory reset
        Then the UoM table is empty
        '''
        self.logging.info('TEST START: {}'.format('Test factory reset clears UOM Table'))
        self._put_uom_table_to_known_state()
        
        uom_table = UnitOfMeasureTable.uom_table_list_all()
        uom_table_before = uom_table.replace('>>> ','')

        self.logging.info('uom_table before reset: {}'.format(uom_table_before))

        self.logging.info('Factory Resetting')
        self.factory_reset()
        
        uom_table_after_raw = UnitOfMeasureTable.uom_table_list_all()
        uom_table_after_pc = uom_table_after_raw.replace('>>> ','')
        self.logging.info('uom_table after factory reset: {}'.format(uom_table_after_pc))

        assert uom_table_after_pc != uom_table_before, 'Table has changed over power cycle'

        self.logging.info('TEST END: {}'.format('Test factory reset clears UOM Table'))
        
    @nottest
    def test_CRC_check(self):
        '''
        Test checks that the CRC check fails if the UOM table is corrupt
        Given that a UoM table exists and is corrupt
        When the table is loaded
        Then the CRC check fails
        '''
