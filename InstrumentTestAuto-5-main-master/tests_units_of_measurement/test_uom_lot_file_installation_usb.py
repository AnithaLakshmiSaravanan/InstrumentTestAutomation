'''
Created 23 June 2023

@author: DKN

Note: Must be ran on a CI rig that has a USB Mux connected
currently maxim-dev-e2-s044 is the only rig configured as such
'''
from __future__ import absolute_import
import os

from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.mux.mux import UsbMux
from framework.mux.storage import mounted_usb_drive


DDIMER_1000843_FILE = 'ddimer_binaries/DDimer_1000843.bin'
DDIMER_1000843_FILE0 = 'ddimer_binaries/DDimer_1000843_file0.bin'
DDIMER_1000843 = '1000843.LCF'

# Location for mount point directory on the Raspberry Pi
MOUNTPOINT = '/mnt/usbdrive'

# Test lot file on the Raspberry Pi
LOT_NUMBER = 1000143
LOT_DISTRIBUTION_FILE = '{}.LCT'.format(LOT_NUMBER)
LOT_CALIBRATION_FILE = '{}.LCF'.format(LOT_NUMBER)
LOT_SCRIPT_FILE = '{}.LSC'.format(LOT_NUMBER)
# Location of test lot file directory on the Raspberry Pi
PI_HOME_DIR = os.environ.get("HOME", "/home/pi")
PI_LOT_FILE = os.path.join(PI_HOME_DIR, 'LCT', LOT_DISTRIBUTION_FILE)
# Required copy destination of the lot file directory on the USB drive
USB_DRIVE_LOT_DIR = 'LCT'
USB_DRIVE_LOT_FILE = os.path.join(USB_DRIVE_LOT_DIR, LOT_DISTRIBUTION_FILE)

class TestUomLotFileInstallationUSB(BaseTestDDimer):

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        self.mux = UsbMux()
        """Prepare the USB drive on the Raspberry Pi for connection to the instrument."""
        # Connect the USB drive to the Raspberry Pi
        self.mux.pi()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNTPOINT, exists_ok=True) as usb:
            self.logging.debug('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNTPOINT))
            # Upload the lot file directory
            usb.copy(PI_LOT_FILE, USB_DRIVE_LOT_FILE)
            self.logging.debug(
                'Copied "{}" from the Raspberry Pi to "{}" on the USB drive'.format(PI_LOT_FILE, USB_DRIVE_LOT_FILE)
            )
            self.logging.info('Copied the lot file directory onto the USB drive')

        self.mux.disconnect()
        self.logging.debug('Disconnected USB drive from the Raspberry Pi')
        self.logging.info('Prepared USB drive for tests')
    

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test


    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileInstallationUSB, self).teardown_class()

        """Clean-up and unmount the USB drive on the Raspberry Pi"""
        self.mux.pi()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the Raspberry Pi')

        with mounted_usb_drive(MOUNTPOINT, exists_ok=True) as usb:
            self.logging.debug('Mounted USB drive on the Raspberry Pi at "{}"'.format(MOUNTPOINT))
            # Upload the lot file directory
            usb.delete(USB_DRIVE_LOT_DIR)
            self.logging.debug('Deleted "{}" directory on USB drive'.format(USB_DRIVE_LOT_DIR))
            self.logging.info('Deleted the lot file directory on the USB drive')

        # Disconnect and reconnect USB drive to ensure any automated mounts are triggered
        self.mux.disconnect()
        self.mux.pi()
        self.logging.debug('Reconnected USB drive back to the Raspberry Pi for auto-mounts')


    def test_incompatible_old_new_load_usb(self):
        '''
        V5P2-SYSVRF-15951
        Given a lot file on a USB stick with a significantly different than current instrument settings
        When the user attempts to install the lot file on USB
        Then the instrument saves the LCF


        Note: If the information within the lot calibration file would lead to a change in result viewable within the test result display, than it is considered to be a 'significantly different' information.
        Due to clinical or regulatory reasons, Lumira may release an updated/newer version of units of measurement block in a lot calibration file on a USB upgrade stick, so the significant difference here may be intentional, so the lot file in this case is
        allowed to be saved on the instrument (regardless of units of measurement block being old or new). Units of measure information (local settings) will get updated if necessary as per V5P2-SSYSREQ-22280
        '''
        self.logging.info('Test Start: Incompatible LCF load via USB')
        #Carry out a settings install for DDimer LCF 1
        assert self.overwrite_and_program_new_lot_file(DDIMER_1000843_FILE0,
                                                       DDIMER_1000843_FILE), 'Error programming new tag.'
        self.settings_install_lcf(assay_first_load=False)

        #Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS", wrapped_command="file dir lot", test_step=False)
        assert DDIMER_1000843 in lot_list, "Lot file {} has not been found in lot dir".format(DDIMER_1000843)
        

        #Read UOM table
        uom_table_before = UnitOfMeasureTable.uom_table_list_all()
       
       
        #Turn off the instrument
        self.logging.debug('Powering off the instrument')
        self.power_off_uut()
        self.sleep(30)

        """Connect the USB drive to the instrument and power on"""
        self.mux.instrument()
        # Ensure USB drive has time to connect
        self.sleep(5)
        self.logging.debug('Connected USB drive to the instrument')
        self.logging.debug('Powering on the instrument')
        self.power_on_uut()

        #Verify LCF 1 and 2 are installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS", wrapped_command="file dir lot", test_step=False)
        assert DDIMER_1000843 in lot_list, "Lot file {} has not been removed from lot dir".format(DDIMER_1000843)
        assert LOT_CALIBRATION_FILE in lot_list, '"{}" LCF not loaded from USB'.format(LOT_NUMBER)
        assert LOT_SCRIPT_FILE in lot_list, '"{}" LSC not loaded from USB'.format(LOT_NUMBER) 

        #Read UOM table
        uom_table_after = UnitOfMeasureTable.uom_table_list_all()
        #Verify UOM table has been updated
        assert uom_table_after != uom_table_before, "UOM table hasn't changed"
        #Verify UOM table has been updated
        self.logging.info('Test End: Incompatible LCF load via USB')
