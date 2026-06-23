from __future__ import absolute_import
from framework.immuno.base_test_immuno import BaseTestImmuno


# FIXME - need to see if restart is needed against EVERY test on EVERY API test
# This causes a tremendously long API test run otherwise

class BaseClassApi(BaseTestImmuno):

    @classmethod
    def setup_class(cls):
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls, format_sd=True):
        pass  # Performed as part of "test teardown"

    def setup(self):
        """Always run at the start of each test"""
        super(BaseClassApi, self).setup_class()
        return super(BaseClassApi, self).setup()


    def teardown(self, format_sd=False):
        """Always run at the end of each test"""
        super(BaseClassApi, self).teardown_class(format_sd=format_sd)


    SPST_CMD_ARG = "SPST 2 1 1.5 1.6; SPST 3 1 2.0 2.2; SPST 4 1 2.0 2.2; SPST 5 1 2.0 2.2; \
                SPST 6 1 2.0 2.2; SPST 7 1 2.0 2.2; SPST 8 1 2.0 2.2; SPST 9 1 2.5 2.7; \
                SPST 10 1 2.0 2.2; SPST 11 1 2.0 2.2; SPST 12 1 2.5 2.7; SPST 13 1 2.0 2.2; SPST 0 1 2.0 2.2"


    def send_raw_ins_serial_cmd(self, cmd_str_with_args, expected_string):
        """Send semicolon separated sequence of serial commands to instrument """
        cmd_list = cmd_str_with_args.split(';')
        for cmd in cmd_list:
            status = self.wait_for_serial_output(
                expected_string,
                wrapped_command="ins " + cmd,
                test_step=False,
                timeout=180
            )
            assert status

    def simulate_fluid_move_set(self, channels, target_position, ramp_speed=2.5, timeout=65,
                                compensation_mode=0, overshoot_compensation=0, dry_check_enabled=0,
                                minimum_timeout=0):

        MIN_TARGET_POSITION = 1
        MAX_SIMULATED_TARGET_POSITION = 4

        target_position = int(target_position)
        channels = int(channels)
        # Only simulate valid target positions
        if MAX_SIMULATED_TARGET_POSITION > target_position > MIN_TARGET_POSITION:
            # if bit is set in mask, set fluid channel and position
            self.logging.info("Simulate fluid move for channel mask: " + str(channels))
            for bit_position in range(0, 4):
                if channels & (1 << bit_position):
                    self.logging.info("SETTING channel: " + str(bit_position))
                    self.wait_for_serial_output("", timeout=2, test_step=True,
                        wrapped_command=self.strip.set_fluid_channel_and_position(bit_position + 1,
                                                                                  target_position - 2))


    def setup_initial_fluid_position(self, initial_position_args, cmd_str_with_args = SPST_CMD_ARG):

        BLADDER_HOME_POSITION = 0
        BLADDER_COMPRESS_POSITION = 1
        FLUID_FIRST_POSITION = 2
        CH1_MASK = 1
        CH2_MASK = CH1_MASK << 1
        CH3_MASK = CH2_MASK << 1
        CH4_MASK = CH3_MASK << 1

        initial_channel_mask = int(initial_position_args[0])
        self.logging.info("initial_channel_mask " + str(initial_channel_mask))
        initial_position = int(initial_position_args[1])
        self.logging.info("initial_position " + str(initial_position))

        self.logging.info("OPENING DOOR!")
        self._open_the_door(wait_for_a_response=False)

        self.logging.info("INSERTING_STRIP!")
        self.wait_for_serial_output("NAME:XMSG_STRIP_DETECTED", timeout=10, test_step=True,
                                    wrapped_command=self.strip.insert_strip())

        self.sleep(1)

        self.send_raw_ins_serial_cmd(cmd_str_with_args=cmd_str_with_args, expected_string="OK_STATUS")

        if initial_position >= BLADDER_HOME_POSITION:
            # Ensure all channels are home
            self.send_raw_ins_serial_cmd("fmov 15 0", "FMOVE_CMPLT")

        if initial_position >= BLADDER_COMPRESS_POSITION:
            self.sleep(0.9)
            cmd = "fmov " + str(initial_channel_mask) + ' 1 60'  # Use 60 for maximum ramp speed
            self.send_raw_ins_serial_cmd(cmd, "STATUS:OK_COMMAND_ACCEPTED")

            if initial_channel_mask & CH1_MASK:
                self.wait_for_serial_output("A1_BLDR_DOWN", timeout=10, test_step=True,
                                            wrapped_command=self.strip.set_bladder_down("CH1_BLADDER"))
                self.strip.clear_bladder_down("CH1_BLADDER")
            if initial_channel_mask & CH2_MASK:
                self.wait_for_serial_output("B2_BLDR_DOWN", timeout=10, test_step=True,
                                           wrapped_command=self.strip.set_bladder_down("CH2_BLADDER"))
                self.strip.clear_bladder_down("CH2_BLADDER")
            if initial_channel_mask & CH3_MASK:
                self.wait_for_serial_output("A3_BLDR_DOWN", timeout=10, test_step=True,
                                            wrapped_command=self.strip.set_bladder_down("CH3_BLADDER"))
                self.strip.clear_bladder_down("CH3_BLADDER")
            if initial_channel_mask & CH4_MASK:
                self.wait_for_serial_output("B4_BLDR_DOWN", timeout=10, test_step=True,
                                            wrapped_command=self.strip.set_bladder_down("CH4_BLADDER"))
                self.strip.clear_bladder_down("CH4_BLADDER")

            self.wait_for_serial_output("NAME:XMSG_SAMPLE_DETECTED", timeout=10, test_step=True,
                                        wrapped_command=self.strip.add_sample())

            self.sleep(1)

            self._close_the_door(wait_for="NAME:XMSG_DOOR_CLOSED")

        if initial_position >= FLUID_FIRST_POSITION:
            # Execute all fluid moves to get to test initial position
            for current_target in range(2, initial_position + 1):
                cmd = "fmov " + str(initial_channel_mask) + ' ' + str(current_target)
                self.send_raw_ins_serial_cmd(cmd, "STATUS:OK_COMMAND_ACCEPTED")
                self.simulate_fluid_move_set(initial_channel_mask, current_target)
                self.sleep(0.5)

            self.logging.info("end of setup")


    def simulate_fluid_move_unset(self, channels, target_position, ramp_speed=2.5, timeout=65,
                                  compensation_mode=0, overshoot_compensation=0, dry_check_enabled=0,
                                  minimum_timeout=0):

        MIN_TARGET_POSITION = 1
        MAX_SIMULATED_TARGET_POSITION = 4

        target_position = int(target_position)
        channels = int(channels)
        # Only simulate valid target positions
        if MAX_SIMULATED_TARGET_POSITION > target_position > MIN_TARGET_POSITION:
            # if bit is set in mask, clear fluid channel and position
            self.logging.info("Simulate fluid move for channel mask: " + str(channels))
            for bit_position in range(0, 4):
                if channels & (1 << bit_position):
                    self.logging.info("UNSETTING channel: " + str(bit_position))
                    self.wait_for_serial_output("", timeout=2, test_step=True,
                        wrapped_command=self.strip.clear_fluid_channel_and_position(bit_position + 1,
                                                                                    target_position - 2))


