from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.application.application import spectro_scan_self_tst
from framework.application.constants import SPECTRO_ST_PASSED
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.immuno.immuno_constants import ERROR
from tests_basic.basic_constants import LED_AS_WHITE_VALUE

LED_WARMUP_SECS = 2.25

class TestBiasStripLight(BaseTestGeneral):

    def setup(self):
        self.disable_led_check()

    def test_bias_strip_light(self):
        self.log_start("See how strip lights impact bias")

        on_log = ""
        off_log = ""
        brightnesses = list(range(0, 255, 5))
        for brightness in brightnesses:
            self.strip.write_pot(LED_LOOKUP["LED_0"], brightness)
            self.strip.write_pot(LED_LOOKUP["LED_1"], brightness)
            self.strip.write_pot(LED_LOOKUP["LED_2"], brightness)
            self.strip.write_pot(LED_LOOKUP["LED_3"], brightness)
            self.sleep(LED_WARMUP_SECS)

            on_log += self.wait_for_serial_output(SPECTRO_ST_PASSED, timeout=70,
                                                error_condition=ERROR,
                                                wrapped_command=spectro_scan_self_tst())

            self.strip.write_pot(LED_LOOKUP["LED_0"], 0)
            self.strip.write_pot(LED_LOOKUP["LED_1"], 0)
            self.strip.write_pot(LED_LOOKUP["LED_2"], 0)
            self.strip.write_pot(LED_LOOKUP["LED_3"], 0)
            self.sleep(0.5)

            off_log += self.wait_for_serial_output(SPECTRO_ST_PASSED, timeout=70,
                                                error_condition=ERROR,
                                                wrapped_command=spectro_scan_self_tst())


        _, _, on_biases = self._retrieve_plaque_cal_mean_diff_bias(on_log, findall=True)
        _, _, off_biases = self._retrieve_plaque_cal_mean_diff_bias(off_log, findall=True)
        self.logging.info("Brightnesses: {}\nOn Biases: {}\nOff Biases: {}".format(brightnesses, on_biases, off_biases))

        self.log_complete()
