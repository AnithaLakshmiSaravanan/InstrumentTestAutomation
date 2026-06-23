"""
Created on 15 Aug 2017

@author: jgf
"""

from __future__ import absolute_import

import os
import socket
import sys
from ast import literal_eval

import six.moves.configparser

from framework.aws.aws import Aws
from framework.helpers.helpers import singleton
from framework.logger.logger import get_logger

# THESE MUST BE HERE TO LOAD THE DEFAULT CONFIG
FRAMEWORK_FOLDER = 'framework'
TESTS_FOLDER = 'tests'
DEFAULT_CONFIG_PATH = 'config/framework_config.ini'

# TODO:: These paths can be moved to config and loaded after first config
# read
FREYA_COMMANDS_PATH = 'config/freya_commands.ini'
AWS_CONFIG_FOLDER = 's3://ldx-artifact-store/Roche-Lumira/instrument-firmware/Rig-Calibration'
PER_UUT_CONFIG = os.path.join(os.path.expanduser('~'), 'uut_config.ini')

LOGGING = get_logger(__name__,
                     file_location=__name__ + '.log')


def _framework_config_error_log(path):
    msg = "*  {}{}{}Quiting{}".format(os.linesep, path, os.linesep, os.linesep)

    LOGGING.warn(
        "********************************************************")
    LOGGING.warn(
        "*                    FRAMEWORK ERROR                   *")
    LOGGING.warn(
        "********************************************************")
    LOGGING.warn(
        "*                                                      *")
    LOGGING.warn(
        "*                No config file found at:              *")
    LOGGING.warn(msg)
    LOGGING.warn(
        "********************************************************")
    sys.exit()


class Configuration(singleton):
    """Read configuration and setup default values
    """

    def __init__(self):
        super(Configuration, self).__init__()
        self.config = six.moves.configparser.ConfigParser()
        LOGGING.debug(self.config)

        current_location = os.path.dirname(os.path.abspath(__file__))

        if FRAMEWORK_FOLDER in current_location:
            base_location = current_location.split(FRAMEWORK_FOLDER)[0]

        elif TESTS_FOLDER in current_location:
            base_location = current_location.split(TESTS_FOLDER)[0]

        else:
            _framework_config_error_log(DEFAULT_CONFIG_PATH)
            return

        default_config = os.path.join(base_location, DEFAULT_CONFIG_PATH)
        default_config = os.path.abspath(default_config)

        freya_command_config = os.path.join(base_location, FREYA_COMMANDS_PATH)

        # we could do a config folder walk here
        if not os.path.isfile(default_config):
            _framework_config_error_log(default_config)
            sys.exit()

        if os.path.isdir(PER_UUT_CONFIG):
            try:
                per_uut_ini = os.path.join(PER_UUT_CONFIG, 'uut_config.ini')
                if os.path.isfile(per_uut_ini):
                    os.remove(per_uut_ini)
                os.rmdir(PER_UUT_CONFIG)
            except OSError as e:
                LOGGING.warning("Failed to clean up per UUT config directory {}: {}".format(PER_UUT_CONFIG, e))
        if not os.path.isfile(PER_UUT_CONFIG):
            LOGGING.info(f"No per UUT config found in {PER_UUT_CONFIG}, trying to copy from AWS")
            try:
                aws_path = "{}/{}/uut_config.ini".format(AWS_CONFIG_FOLDER, socket.gethostname())
                Aws.download(
                    aws_path,
                    PER_UUT_CONFIG
                )
                LOGGING.info("Dir {} contents: {}".format(aws_path, os.listdir(os.path.dirname(PER_UUT_CONFIG))))
            except Exception as e:
                LOGGING.info("Failed to copy per UUT config from AWS: {}".format(e))

        self.configs = [default_config]

        self._add_to_the_configs(freya_command_config, "Freya commands")
        self._add_to_the_configs(PER_UUT_CONFIG, "UUT")

        self.config_load()

    def _add_to_the_configs(self, path, description):
        if os.path.isfile(path):
            self.configs.append(path)
            msg = '{} config found: {}'.format(description, path)
            LOGGING.debug(msg)
        else:
            msg = 'no {} config found: {}'.format(description, path)
            LOGGING.debug(msg)

    # load the configuration
    def config_load(self):
        self.config.read(self.configs)

    # load the configuration
    def config_reload(self):
        self.config = six.moves.configparser.ConfigParser()
        self.config.read(self.configs)

    # TODO:: All getters should have error handling.
    def getboolean(self, section, option):
        """get boolean value from config"""
        return self.config.getboolean(section, option)

    def getint(self, section, option):
        """get integer value from config"""
        return self.config.getint(section, option)

    def getfloat(self, section, option):
        """get float value from config"""
        return self.config.getfloat(section, option)

    def get(self, section, option):
        """get string value from config"""
        return self.config.get(section, option)

    def get_list(self, section, option):
        return literal_eval(self.get(section, option))

    @property
    def console_level(self):
        """default console log level"""
        return self.get('LOG', 'console_level')

    @property
    def log_location(self):
        """default log location"""
        return self.get('LOG', 'location')

    @property
    def internal_flash_location(self):
        """default flash file location"""
        return f"{os.environ.get('HOME', '/home/pi')}/firmware_int.hex"

    @property
    def default_out_pi_pins(self):
        """default GPIO channel:pin map"""
        pins = dict(self.config.items('OUT_PI_PINS'))
        for item in pins.keys():
            pins[item] = int(pins[item])
        msg = 'pins are set to: {!s}'.format(pins)
        LOGGING.debug(msg)
        return pins

    @property
    def default_in_pi_pins(self):
        pins = dict(self.config.items('INPUT_PI_PINS'))
        LOGGING.info(pins)
        return pins

    @property
    def hardware_version(self):
        hardware_version = self.get(
            'TARGET_HARDWARE_REVISION', 'hardware_revision')
        msg = '*** Setting hardware version: "{}"'.format(hardware_version)
        LOGGING.debug(msg)
        return hardware_version
