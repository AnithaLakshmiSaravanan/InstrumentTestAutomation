"""Module for GPIO strip control"""

from __future__ import absolute_import
from __future__ import print_function
import time
from framework.GPIO.GPIO import LOGGING
from framework.GPIO.common import GpioSingleton, h595_Shifter
from framework.GPIO.gpio_constants import (
    RELAY_PIN_RANGE, RELAY_TO_REG_LOOKUP, LED_LOOKUP, STRIP_PIN_TO_RELAY_LOOKUP, DETECT_PIN_TO_REGISTER_LOOKUP,
    BLADDER_PIN_TO_REGISTER_LOOKUP, CHANNEL_1_FLAG, CHANNEL_2_FLAG, CHANNEL_3_FLAG, CHANNEL_4_FLAG,
    MAX_CHANNEL_POSITION, MIN_CHANNEL_POSITION, CONFIGURABLE_PIN_TABLE_OFFSET, interface_board

    )
from framework.immuno.immuno_constants import LED_AS_WHITE_VALUE

assert interface_board in ('inr', 'immuno'), 'Invalid interface board config: {}'.format(interface_board)


class StripCtrl(GpioSingleton):
    """Class to control the state of the strip-related relays on the CI Main Board."""
    def __init__(self):
        if super(StripCtrl, self).__init__():
            self.h595 = h595_Shifter()
            self.write_pot = self.h595.write_pot
    
    
    def cleanup(self):
        self.h595.cleanup()
    
    
    def configure(self, assay):
        COVID_ANTI_ASSAYS = ('covid_anti', 'covid_anti_flu', 'covid_anti_rsv')
        CRP_SIMILAR_ASSAYS = ('crp', 'NTproBNP', 'HbA1c')

        # Populate pin assignment table with default mapping.
        # Must be remapped using calls to map_strip_pin method if SOP command is used
        # by assay

        LOGGING.info("configure:: for assay {} and board {}".format(assay, interface_board))

        if assay == 'inr' and (interface_board == 'inr' or interface_board == 'immuno'):
            self.chan_posn_to_pin_lookup = [
                [None, None],  # Pin1...
                [None, None],
                [None, None],
                [1, 3],
                [None, None],
                [None, None],
                [1, 2],
                [None, None],
                [1, 1],
                [1, 0],
                [None, None],
                [None, None],
                [None, None],
                [None, None],
                [None, None]   # ...Pin15
            ]
        elif (assay == 'immuno') and interface_board == 'immuno':
            self.chan_posn_to_pin_lookup = [
                [None, None],  # Pin1...
                [None, None],
                [None, None],
                [1, 0],
                [1, 2],
                [1, 1],
                [2, 0],
                [2, 2],
                [2, 1],
                [3, 0],
                [3, 2],
                [3, 1],
                [4, 0],
                [4, 2],
                [4, 1]  # ...Pin15
            ]
        elif (assay in COVID_ANTI_ASSAYS) and interface_board == 'immuno':
            self.chan_posn_to_pin_lookup = [
                [None, None],  # Pin1...
                [None, None],
                [None, None],
                [1, 0],
                [1, 1],
                [1, 2],
                [2, 0],
                [2, 1],
                [2, 2],
                [3, 0],
                [3, 1],
                [3, 2],
                [4, 0],
                [4, 1],
                [4, 2]  # ...Pin15
            ]

        elif (assay in CRP_SIMILAR_ASSAYS) and interface_board == 'immuno':
            self.chan_posn_to_pin_lookup = [
                [None, None],  # Pin1...
                [None, None],
                [None, None],
                [1, 1],
                [1, 2],
                [1, 0],
                [2, 0],
                [2, 2],
                [2, 1],
                [3, 0],
                [3, 2],
                [3, 1],
                [4, 0],
                [4, 2],
                [4, 1]  # ...Pin15

            ]

        elif (assay == 'covid_sero') and interface_board == 'immuno':
            self.chan_posn_to_pin_lookup = [
                [None, None],  # Pin1...
                [None, None],
                [None, None],
                [1, 1],
                [1, 2],
                [1, 0],
                [2, 1],
                [2, 2],
                [2, 0],
                [3, 1],
                [3, 2],
                [3, 0],
                [4, 1],
                [4, 2],
                [4, 0]  # ...Pin15
            ]

        elif (assay == 'covid_anti_ultra' or assay == 'covid_anti_ultra_pooled') and interface_board == 'immuno':
            self.chan_posn_to_pin_lookup = [
                [None, None],  # Pin1...
                [None, None],
                [None, None],
                [4, 0],
                [1, 1],
                [1, 2],
                [2, 0],
                [2, 1],
                [2, 2],
                [3, 0],
                [4, 1],
                [3, 2],
                [1, 0],
                [4, 2],
                [3, 1]  # ...Pin15
            ]

        elif (assay == 'strepA') and interface_board == 'immuno':
            self.chan_posn_to_pin_lookup = [
                [None, None],  # Pin1...
                [None, None],
                [None, None],
                [None, None],
                [None, None],
                [None, None],
                [None, None],
                [1, 0],
                [None, None],
                [None, None],
                [1, 1],
                [None, None],
                [None, None],
                [1, 2],
                [None, None] # ...Pin15
            ]
        else:
            err_msg = 'Invalid assay/interface board combination in config: ' + assay + ' / ' + interface_board
            assert False, err_msg
    
    def _get_strip_pin_from_map(self, channel_flag, position):
        if channel_flag == CHANNEL_1_FLAG:
            channel = 1
        elif channel_flag == CHANNEL_2_FLAG:
            channel = 2
        elif channel_flag == CHANNEL_3_FLAG:
            channel = 3
        elif channel_flag == CHANNEL_4_FLAG:
            channel = 4
        else:
            raise AssertionError('Invalid channel flag')
        if position > MAX_CHANNEL_POSITION or position < MIN_CHANNEL_POSITION:
            raise AssertionError('Invalid position')
        for index, item in enumerate(self.chan_posn_to_pin_lookup):
            if item[0] == channel and item[1] == position:
                return index


    def map_strip_pin(self, pin, channel_flag, position):
        """Map/remap a strip pin
                   (Use following a SOP command, takes same args as SOP command)

                    :param int channel_flag: the channel mask of the new pin mapping

                    :param int position: the new strip position
        """

        if channel_flag == CHANNEL_1_FLAG:
            channel = 1
        elif channel_flag == CHANNEL_2_FLAG:
            channel = 2
        elif channel_flag == CHANNEL_3_FLAG:
            channel = 3
        elif channel_flag == CHANNEL_4_FLAG:
            channel = 4
        else:
            raise AssertionError('Invalid channel flag')
        if position > MAX_CHANNEL_POSITION or position < MIN_CHANNEL_POSITION:
            raise AssertionError('Invalid position')
        self.chan_posn_to_pin_lookup[pin + CONFIGURABLE_PIN_TABLE_OFFSET] = [channel, position]


    def _close_all_contacts(self):
        """set all relays to on"""
        for pin in RELAY_PIN_RANGE:
            self.h595.set_register_bit(pin)
        self.h595.write_register_data()


    def _open_all_contacts(self):
        """set all relays to off"""
        for pin in RELAY_PIN_RANGE:
            self.h595.clear_register_bit(pin)
        self.h595.write_register_data()


    def insert_strip(self):
        """Insert a test strip into the UUT"""
        LOGGING.info('Inserting Strip')
        self.h595.set_relay(DETECT_PIN_TO_REGISTER_LOOKUP["STRIP_DETECT"])


    def remove_strip(self):
        """Remove a strip"""
        LOGGING.info('Remove strip')
        for led in LED_LOOKUP.keys():
            self.h595.write_pot(LED_LOOKUP[led], 0)
        
        for relay in STRIP_PIN_TO_RELAY_LOOKUP:
            self.h595.clear_register_bit(RELAY_TO_REG_LOOKUP[relay])
        self.h595.write_register_data()


    def add_sample(self):
        """Add a sample to the strip"""
        LOGGING.info('Adding Sample')
        self.h595.set_relay(DETECT_PIN_TO_REGISTER_LOOKUP["SAMPLE_DETECT"])
        
        
    def clear_sample(self):
        """Add a sample to the strip"""
        LOGGING.info('Adding Sample')
        self.h595.clear_relay(DETECT_PIN_TO_REGISTER_LOOKUP["SAMPLE_DETECT"])


    def set_bladder_down(self, bladder_id):
        LOGGING.info('Simulate bladder DOWN, id = ' + str(bladder_id))
        self.h595.set_relay(BLADDER_PIN_TO_REGISTER_LOOKUP[bladder_id])


    def clear_bladder_down(self, bladder_id):
        LOGGING.info('Simulate bladder UP, id = ' + str(bladder_id))
        self.h595.clear_relay(BLADDER_PIN_TO_REGISTER_LOOKUP[bladder_id])


    def set_fluid_channel_and_position(self, channel, position):
        """Trigger the fluid at given channel and position

                    :param int channel: the channel to set

                    :param int position: the position to set

        """
        LOGGING.info('Setting fluid channel: {!s} position {!s}: '.format(
            channel, position))
        self.h595._show_port_status()
        # Need to convert to channel_mask
        if channel == 1:
            channel_flag = CHANNEL_1_FLAG
        elif channel == 2:
            channel_flag = CHANNEL_2_FLAG
        elif channel == 3:
            channel_flag = CHANNEL_3_FLAG
        elif channel == 4:
            channel_flag = CHANNEL_4_FLAG
        else:
            raise AssertionError('Invalid channel')
        if position > MAX_CHANNEL_POSITION or position < MIN_CHANNEL_POSITION:
            raise AssertionError('Invalid position')

        self.h595.set_relay(RELAY_TO_REG_LOOKUP[STRIP_PIN_TO_RELAY_LOOKUP[self._get_strip_pin_from_map(channel_flag, position)]])


    def clear_fluid_channel_and_position(self, channel, position):
        """Unset the fluid at given channel and position

                    :param int channel: the channel to unset

                    :param int position: the position to unset

        """
        LOGGING.info('Clearing fluid channel: {!s} position: {!s} '.format(
            channel, position))
        self.h595._show_port_status()
        # Need to convert to channel_mask
        if channel == 1:
            channel_flag = CHANNEL_1_FLAG
        elif channel == 2:
            channel_flag = CHANNEL_2_FLAG
        elif channel == 3:
            channel_flag = CHANNEL_3_FLAG
        elif channel == 4:
            channel_flag = CHANNEL_4_FLAG
        else:
            raise AssertionError('Invalid channel')
        if position > MAX_CHANNEL_POSITION or position < MIN_CHANNEL_POSITION:
            raise AssertionError('Invalid position')
        self.h595.clear_relay(RELAY_TO_REG_LOOKUP[STRIP_PIN_TO_RELAY_LOOKUP[self._get_strip_pin_from_map(channel_flag, position)]])


    # Legacy interface used by INR tests only
    def set_sample_detect_2(self):
        """Trigger the 2nd sample detect connection"""
        LOGGING.info('Setting sample detect 2')
        self.set_fluid_channel_and_position(1, 0)
        
    
    def clear_sample_detect_2(self):
        """Trigger the 2nd sample detect connection"""
        LOGGING.info('Setting sample detect 2')
        self.clear_fluid_channel_and_position(1, 0)


    def fluid_position_1_chan_1(self):
        """Trigger the fluid at position 1 - FD3 - channel 1"""
        LOGGING.info('Setting fluid position 1 - FD3 - channel 1')
        self.set_fluid_channel_and_position(1, 1)


    def fluid_position_2_chan_1(self):
        """Trigger the fluid at position 2 - FD4 - channel 1"""
        LOGGING.info('Setting fluid position 2 - FD4 - channel 1')
        self.set_fluid_channel_and_position(1, 2)
        
    def clear_fluid_position_1_channel_1(self):
        """Clear fluid at position 1 - FD3 - channel 1"""
        LOGGING.info('Clearing fluid at position 1 - FD3 - channel 1')
        self.clear_fluid_channel_and_position(1, 1)

    def clear_fluid_position_2_channel_1(self):
        """Clear fluid at position 2 - FD4 - channel 1"""
        LOGGING.info('Clearing fluid at position 2 - FD4 - channel 1')
        self.clear_fluid_channel_and_position(1, 2)
        
    def fluid_position_3_channel_1(self):
        """Trigger the 3rd - FD6 - sample detect connection"""
        LOGGING.info('Setting fluid at position 3 - FD6 - channel 1')
        self.set_fluid_channel_and_position(1, 3)

# Standalone Test Harness - intended for the debug of this module with H/W only
if __name__ == "__main__" and interface_board == 'immuno':

    import pprint as pp

    immuno_strip_config = StripCtrl()
    immuno_strip_config.configure('immuno')

    # Verify pin remapping - use same args as SOP commands
    print("pin map BEFORE:")
    pp.pprint(immuno_strip_config.chan_posn_to_pin_lookup)
    immuno_strip_config.map_strip_pin(2, 1, 1)
    immuno_strip_config.map_strip_pin(3, 1, 2)
    immuno_strip_config.map_strip_pin(4, 1, 0)
    immuno_strip_config.map_strip_pin(5, 2, 1)
    immuno_strip_config.map_strip_pin(6, 2, 2)
    immuno_strip_config.map_strip_pin(7, 2, 0)
    immuno_strip_config.map_strip_pin(8, 4, 1)
    immuno_strip_config.map_strip_pin(9, 4, 2)
    immuno_strip_config.map_strip_pin(10, 4, 0)
    immuno_strip_config.map_strip_pin(11, 8, 1)
    immuno_strip_config.map_strip_pin(12, 8, 2)
    immuno_strip_config.map_strip_pin(13, 8, 0)
    print("pin map AFTER:")
    pp.pprint(immuno_strip_config.chan_posn_to_pin_lookup)

    # Try to remap already mapped pin
    immuno_strip_config.map_strip_pin(11, 8, 1)

    pp.pprint(immuno_strip_config.chan_posn_to_pin_lookup)

    # Read pin from map
    print(immuno_strip_config._get_strip_pin_from_map(8, 1))

    # Verify contacts/LEDs
    immuno_strip_config.insert_strip()
    time.sleep(5)
    immuno_strip_config.add_sample()
    time.sleep(5)
    immuno_strip_config.write_pot(LED_LOOKUP["LED_0"], LED_AS_WHITE_VALUE)
    time.sleep(5)
    immuno_strip_config.write_pot(LED_LOOKUP["LED_1"], LED_AS_WHITE_VALUE)
    time.sleep(5)
    immuno_strip_config.write_pot(LED_LOOKUP["LED_2"], LED_AS_WHITE_VALUE)
    time.sleep(5)
    immuno_strip_config.write_pot(LED_LOOKUP["LED_3"], LED_AS_WHITE_VALUE)
    time.sleep(5)
    immuno_strip_config.remove_strip()
    time.sleep(5)
    immuno_strip_config._open_all_contacts()

    immuno_strip_config.set_fluid_channel_and_position(4, 1)
    time.sleep(5)
    immuno_strip_config.clear_fluid_channel_and_position(4, 1)

    immuno_strip_config.set_bladder_down("CH1_BLADDER")
    time.sleep(5)
    immuno_strip_config.clear_bladder_down("CH1_BLADDER")

    immuno_strip_config.set_bladder_down("CH2_BLADDER")
    time.sleep(5)
    immuno_strip_config.clear_bladder_down("CH2_BLADDER")

    immuno_strip_config.set_bladder_down("CH3_BLADDER")
    time.sleep(5)
    immuno_strip_config.clear_bladder_down("CH3_BLADDER")

    immuno_strip_config.set_bladder_down("CH4_BLADDER")
    time.sleep(5)
    immuno_strip_config.clear_bladder_down("CH4_BLADDER")
