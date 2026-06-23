'''
Created on 26 Oct 2020

@author: NickHolt
'''
from __future__ import absolute_import
import csv
import os
import re
import time
import traceback

from framework.test.test import BaseTestCase
from .calibrate_base_class import CalibrateInrBase

from framework.hardware import hardware
from framework.SCPI.SCPI_socket import SCPI_sock_connect, SCPI_sock_send, SCPI_sock_query, SCPI_sock_close


DO_SCPI = False
SCPI_Address = '10.0.0.132'
SCPI_Curr_Range = "2mA"
SCPI_Curr_Speed = "0.3"
SCPI_Num_Samples = "3"

LED_WARMUP_SECS = 2.25
LED_SCANS = 35

assert LED_SCANS > LED_WARMUP_SECS * 10.0, "There aren't enough scans being performed to get a good result"

RANGE_START = 25
RANGE_END = 120

uA = 10**6
START_WL = 500
FINISH_WL = 550

SCAN_CHANNEL = 15
NO_LED_SCAN_LEVEL = 1950

SCAN_PATTERN = re.compile(r'.*spectrumIndex=(?P<sp_index>\d+),.*,numberPixels=(?P<num_pixels>\d+),windowStartWavelength=(?P<start_wavel>\d+\.{0,1}\d*)\s*,pixelData=(?P<pixel_data>.*)\s*,.*}}')
CENTRE_PATTERN = re.compile(r'Centre Position: (?P<centre_pos>\d+)')

LEDS = list(range(4))

CHANNEL_EDGES = [
                 (900, 1800),
                 (1700, 2700),
                 (2500, 3500),
                 (3500, 4100),
                ]

EDGE_SCAN_LIMIT = 3150


class ScpiInterface():
    DO_SCPI = "DO_SCPI" in os.environ
    scpi_session = None

    def get_dc_current(self):
        reading = 0.0
        samples = []
        if self.scpi_session is not None:
            resp = SCPI_sock_query(self.scpi_session, 'READ?')
            BaseTestCase.logging.info("   SCPI Response: {}".format(resp))
            resp_list = resp.strip().split(",")
            for samp in resp_list:
                samples.append(float(samp))
            
            reading = round((sum(samples) / len(samples)) * uA, 4)
        
        return reading
    
    
    def open(self, ip_address=None):
        if self.DO_SCPI and (ip_address is not None):
            self.scpi_session = SCPI_sock_connect(ip_address)
            assert self.scpi_session is not None, "Failed to open SCPI Channel"
    
            SCPI_sock_send(self.scpi_session, 'CONF:CURR:DC {}'.format(SCPI_Curr_Range))
            SCPI_sock_send(self.scpi_session, 'CURR:DC:NPLC {}'.format(SCPI_Curr_Speed))
            
            time.sleep(0.5)
            SCPI_sock_send(self.scpi_session, 'SAMP:COUN {}'.format(SCPI_Num_Samples))
    
    
    def _output_csv_data(self):
        csvheader = ["Level"]
        for led in LEDS:
            csvheader.append(self.__led_key(led))
            
        csv_filename = os.path.join(os.environ["WORKSPACE"], "led_data.csv")
        
        with open(csv_filename, "wb") as csvf:
            data_writer = csv.writer(csvf, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)
            data_writer.writerow(csvheader)
            for idx, i in enumerate(range(RANGE_START, RANGE_END + 1)):
                csvrow = [i]
                for led in LEDS:
                    csvrow.append(self.led_dc_data[self.__led_key(led)][idx])
                data_writer.writerow(csvrow)
    
    
    def close(self):
        if self.DO_SCPI:
            SCPI_sock_close(self.scpi_session)
            self._output_csv_data()


class TestLedLevel(CalibrateInrBase):
    
    def setup(self):
        super(TestLedLevel, self).setup()
        self.led_dc_data = {self.__led_key(led):[] for led in LEDS}
        self.led_bit_data = {self.__led_key(led):[] for led in LEDS}
        self.normalized_inr_data = []
        self.scpi = ScpiInterface()
    
    
    def __led_key(self, led):
        return "LED{}".format(led)
    
    
    @classmethod
    def setup_class(cls):
        cls._reset_all_leds()
        super(TestLedLevel, cls).setup_class()
    
    
    @classmethod
    def teardown_class(cls):
        cls._reset_all_leds()
        cls.heater_post_check = False
        super(TestLedLevel, cls).teardown_class(format_sd=True)
    
    
    def _wait_for_head_homed_ack(self):
        self.wait_for_serial_output(
            "NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:Spectro Motor}}",
            timeout=90,
            wrapped_command=hardware.home_head()
        )
        
        time.sleep(0.5)
    
    
    def _move_head_to_led_pos(self, led):
        assert isinstance(led, int), "_move_head_to_led_pos:: led should be an integer value between 0 and 3"
        assert 0 <= led <= 3, "_move_head_to_led_pos:: led should be an integer value between 0 and 3"
        
        self.wait_for_serial_output(
            "NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:Spectro Motor}}",
            wrapped_command="ins sppos {}".format(3 - led)
        )
        
        time.sleep(0.5)
    
    
    def _turn_off_spectrometer_led(self):
        self.wait_for_serial_output(
            "RSP:{TYPE:spled, STATUS:OK_STATUS",
            wrapped_command="ins spled 0"
        )
    
    
    def _start_temporal_scan(self, scans=550):
        self.wait_for_serial_output("LOG: SPECTROMETER: DARK MEAS COMPLETE",
            wrapped_command="ins sptm {} 100 3 50 {} {} 0".format(scans, START_WL, FINISH_WL)
        )
    
    
    def _complete_temporal_scan(self):
        self.wait_for_serial_output(
            "NAME:XMSG_SPECTRO_SCAN_DATA_COMPLETED, PAYLOAD:{SOURCE:SpectroScan}}",
            timeout=20
        )
        
        time.sleep(0.5)
        self._turn_off_spectrometer_led()
    
    
    def _perform_spatial_scan(self, num_of_spectra=3):
        assert isinstance(num_of_spectra, int) and num_of_spectra > 0, "_perform_spatial_scan:: Number of requested Spectra is invalid : {}".format(num_of_spectra)
        cmd = "INS SPSC 0 0"
        
        if num_of_spectra < 3:
            cmd += " 10 {}".format(num_of_spectra)
        
        self.wait_for_serial_output("NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:SpectroScan}",
                                    timeout=20,
                                    wrapped_command=cmd
                                    )
        
        time.sleep(1)
    
    
    def _get_channel_centre_from_spectral_data(self):
        channel_centre = 0
        serial_data = self.wait_for_serial_output("LOG: MEAS_STATE_IDLE",
                                                  error_condition="RSP:{TYPE:SCDLS, STATUS:ERROR",
                                                  wrapped_command="INS SCDLS 0"
                                                  )
        
        if serial_data:
            serial_str = str(serial_data.replace("\r", ""))
            serial_lines = serial_str.split("\n")
            
            for line in serial_lines:
                l = line.strip()
                matched_parts = re.match(CENTRE_PATTERN, l)
                if matched_parts:
                    channel_centre = int(matched_parts.group("centre_pos"))
        
        return channel_centre
    
    
    def _get_channel_centre_position(self, left_edge, right_edge):
        self._set_scan_window(left_edge, right_edge)        
        self._perform_spatial_scan(num_of_spectra=1)
        centre_pos = self._get_channel_centre_from_spectral_data()
        
        return centre_pos
    
    
    def _find_and_verify_the_scan_window(self, led):
        channel = 3 - led
        
        for lvl in (55, 65, 75):
            self._set_led_level(led=led, lvl=lvl)
            (left_edge, right_edge) = CHANNEL_EDGES[channel]
            
            centre_position = self._get_channel_centre_position(left_edge, right_edge)
            self.logging.info('_get_channel_centre_position returned {}'.format(centre_position))
            
            if centre_position > 0:
                break
        
        # ensure the Spectormeter LED is Off
        self._turn_off_spectrometer_led()
        self._set_led_level(led=led, lvl=0)
        
        assert centre_position > 0, "_get_channel_centre_position:: persistent error from SCDLS command"
        
        return (left_edge, right_edge, centre_position)
    
    
    def _extract_inr_sprectral_data(self, spdg_data):
        scan_ave_data = []
        
        for scan_data in spdg_data:
            sd = [float(x) for x in scan_data[SCAN_CHANNEL-4:SCAN_CHANNEL+5]]
            scan_ave_data.append(sum(sd)/9.0)
        
        return scan_ave_data
        
    
    def get_inr_data_value_at_led_value(self, led, i):
        def average(iterable):
            return sum(iterable)/len(iterable)
        
        self._start_temporal_scan(LED_SCANS) # 3.5 seconds
        self._set_led_level(led=led, lvl=i, sleep=LED_WARMUP_SECS)
        self._complete_temporal_scan()
        
        #self.led_dc_data[key].append(self.scpi.get_dc_current())
        self._set_led_level(led=led, lvl=0, sleep=1.0)
        
        (_status, spdg_data) = self.get_spdg()
        inr_bandwidth_data = self._extract_inr_sprectral_data(spdg_data)
        #exclude the WARMUP results at the edge, and take an average of the data
        inr_bandwidth_data = inr_bandwidth_data[int(LED_WARMUP_SECS * 10): ]
        return [i, int(average(inr_bandwidth_data))]
    
    
    def test_led_lvl(self):
        global  RANGE_START
        led_white_value = 0
        self.logging.info('*** Test Start: LED Level Test')
        try:
            self.scpi.open(SCPI_Address)
            
            channels = []
            led = 0
            
            self.logging.info('LED{} : _find_and_verify_the_scan_window'.format(led))
            self._reset_all_leds()
            
            (left_edge, right_edge, centre_position) = self._find_and_verify_the_scan_window(led)
            channels.append((left_edge, right_edge, centre_position))
            
            self._wait_for_head_homed_ack()
            self._move_head_to_led_pos(3)
            
            if self.REVISED_CI_BOARD:
                RANGE_START = 45
            
            spectro_base = self.get_inr_data_value_at_led_value(led, 0)[1]
            self.logging.info("\nSpectrometer Base level is {}\n".format(spectro_base))
            spectro_limits = (spectro_base + 17750, spectro_base + 22500)
            
            for i in range(RANGE_START, RANGE_END + 1):
                inr_data = self.get_inr_data_value_at_led_value(led, i)
                self.normalized_inr_data.append(inr_data)
                self.logging.info('{} : {:.2f}'.format(i, inr_data[1]))
                if inr_data[1] > spectro_limits[1]:
                    break
            
            self.logging.info('\n\n LED Scans Complete:\n\n')
            led_uppr_white_value = None
            led_lwr_white_value = None

            with open("/tmp/inr_cal.log", "w") as icl:
                for [led_level, spectral_value] in self.normalized_inr_data:
                    if (spectral_value > spectro_limits[0]) and (led_lwr_white_value is None):
                        led_lwr_white_value = led_level
                    if spectral_value < spectro_limits[1]:
                        led_uppr_white_value = led_level
                    self.logging.info('{:3d} : {:.2f}'.format(led_level, spectral_value))
                    icl.write('{:3d} : {:.2f}\n'.format(led_level, spectral_value))
            
            self.logging.info("\n\nPreliminary INR White Value Range: {} -  {} \n".format(led_lwr_white_value,
                                                                                          led_uppr_white_value))
            
            assert led_lwr_white_value is not None, "Failed to find a value where the reading was 17750 above the baseline"
            assert led_uppr_white_value is not None,"LED Upper level is None: Shouldn't be possible to get this error"
            
            # choose the larger of:
            #    : The lowest value plus 1
            #    : The integer average of the lower and upper values
            led_white_value = max([led_lwr_white_value + 1, (led_lwr_white_value + led_uppr_white_value) // 2])
            led_initial_drop = 30 + ((led_white_value - 30) * 2) // 3
            self.logging.info("\n\n Assigning an LED WHITE VALUE of {}".format(led_white_value))
            self.logging.info("Assigning an LED INITIAL DROP of {}".format(led_initial_drop))
            
            self.logging.info('\n\nChannel Details:\n\n')
            for idx, chan in enumerate(channels):
                self.logging.info("test_led_lvl::LED {} : left={}  right={}  centre={}".format(idx,
                                                                                               chan[0],
                                                                                               chan[1],
                                                                                               chan[2]))
            
            self.scpi.close()
            
            # Update the local configuration and reload the config from disk
            self._update_ini_file(led_white_value, initial_drop=led_initial_drop)
            
        except:
            self.logging.error(traceback.format_exc())
            raise
        
        finally:
            self._set_scan_window(CHANNEL_EDGES[0][0], CHANNEL_EDGES[0][1])
