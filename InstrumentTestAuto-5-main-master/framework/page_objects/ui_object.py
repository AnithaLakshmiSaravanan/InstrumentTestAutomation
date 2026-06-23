from __future__ import absolute_import
from framework.config.dynamic import Dynamic
from framework.config.ui_version import UIVersion
from framework.test.base_constants import OK_STATUS, GUI_CMD_OK
from framework.test.screenshot_delimiters import START_SCREENSHOT, END_SCREENSHOT


class UIObject(Dynamic):
    """
    Object to handle items on our UI. Inherit from Dynamic so can be used in DynamicConfig

    We can either declare with a dictionary for old and new UIs, or wrap UIObject around the existing declaration
    and then use the alt method to add the behaviour for the new version.
    """

    def __init__(self, *args):
        """
        Can initialise UIObjects with:
            (x, y), (width, height)   ... 2 tuples
            ((x, y), (width, height)) ... tuple of tuples
            x, y, width, height       ... 4 numbers
            function                  ... function to be called to touch that item
            "API CALL"                ... string of the command to sent to Instrument to touch that item
            {dictionary}              ... dictionary with keys of UIVersion and values of any of the above
        """
        self._dictionary = {}
        self._default = None
        value = self._interpret_args(args)
        if isinstance(value, str) or callable(value) or isinstance(value, tuple):
            self._default = value
        elif isinstance(value, dict):
            self._dictionary = value
        else:
            raise TypeError("Unexpected initial value of UIObject")

    @staticmethod
    def _interpret_args(args):
        """ Determine which of the many allowed arguments we're dealing with and return a unified result
        """
        if len(args) == 4:
            x, y, w, h = args
            return ((x, y), (w, h))
        elif len(args) == 2:
            return (args[0], args[1])
        elif len(args) == 1:
            return args[0]
        else:
            raise TypeError("Unexpected value for UIObject")

    @property
    def coords(self):
        """
        Return coordinates for current UI version, or TypeError if they are not coordinates
        """
        val = self.val
        if isinstance(val, tuple):
            return val
        else:
            raise TypeError("UIObject is not set to be co-ordinates")

    @property
    def val(self):
        """
        Return the value for current UI version, whatever type that may be, or default if
        no value set for that version
        """
        return self._dictionary.get(UIVersion.ui_version, self._default)

    def alt(self, *args, version):
        """
        Add an alternative value for when UI version is <version>
        """
        self._dictionary[version] = self._interpret_args(args)

    def touch(self, wait_for=None,
              timeout: int = 5,
              clear_timestamps: bool = True,
              test_step: bool = False):
        """
        Touch the UI Object. If co-ordinates are specified for this UI version, use them,
        otherwise try and pass the val into wait_for_serial_output (function or string)
        """
        # Lazy Import to avoid circular import error
        from framework.test.test import BaseTestCase
        try:
            coords = self.coords
            if wait_for is None:
                wait_for = GUI_CMD_OK
            return BaseTestCase.touch_ui_object(coords,
                                                wait_for=wait_for,
                                                timeout=timeout,
                                                clear_timestamps=clear_timestamps,
                                                test_step=test_step)
        except TypeError:
            # Assume API call if not co-ordinates
            if wait_for is None:
                wait_for = OK_STATUS
            return BaseTestCase.wait_for_serial_output(wait_for,
                                                       wrapped_command=self.val,
                                                       test_step=test_step,
                                                       timeout=timeout,
                                                       clear_timestamps=clear_timestamps)

    def drag(self,
             offsetx: int = 0,
             offsety: int = 0,
             steps: int = 5,
             wait_for=GUI_CMD_OK,
             test_step: bool = False):
        """
        Touch the UI Object. If co-ordinates are specified for this UI version, use them,
        otherwise try and pass the val into wait_for_serial_output (function or string)
        """
        # Lazy Import to avoid circular import error
        from framework.test.test import BaseTestCase
        try:
            coords = self.coords
            return BaseTestCase.drag(coords,
                                     offsetx=offsetx,
                                     offsety=offsety,
                                     steps=steps,
                                     wait_for=wait_for,
                                     test_step=test_step)
        except TypeError:
            raise TypeError("UIObject is not set to be co-ordinates, cannot drag")

    def get_pixels(self, title=""):
        """
        Return the pixels for this UI Object. Must be co-ordinates for the object

        NB Screen grab does not handle animations, so avoid using this during animations, especially
        screen transitions: wait for the new screen log message first or you may get a half-updated image.
        """
        # Lazy Import to avoid circular import error
        from framework.test.test import BaseTestCase
        try:
            ((x, y), (width, height)) = self.coords
            BaseTestCase.logging.info(f"{START_SCREENSHOT} {title}")
            pixels = BaseTestCase.get_pixels(x, y, x + width - 1, y + height - 1)
            BaseTestCase.logging.info(f"{END_SCREENSHOT} {title}")
            return pixels
        except TypeError:
            raise TypeError("UIObject is not set to be co-ordinates, cannot drag")
