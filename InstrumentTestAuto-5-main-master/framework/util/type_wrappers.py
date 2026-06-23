""" Convenience data types and type extensions for more intuitive programming and notations
"""

from __future__ import absolute_import
import re


# Generate once; used in name check
DICT_PROPERTIES = dir(dict)


class AttriDict(dict):
    """ QOL convenience class for referencing dictionary (`dict`) properties by name.

    Allows for more intuitive, less adorned notation than plain dictionaries.
    
    Supports all normal dictionary operations, and can be passed in place of a dict.

    This allows for notation such as

        uut_info = AttriDict()

        uut_info.version = AttriDict()
        uut_info.version.major = 1
        uut_info.version.minor = 25

        uut_info.hardware = "V5E2"

    Which allows such equivalent notations using attributes or dereferences.

        print uut_info.version.minor

        # same as
        print uut_info["version"]["minor"]


    The prior definition is equivalent to the following -
      note that nested dictionaries are converted to AttriDict instances

        uut_info = {"version": {"major":1, "minor":25}, "hardware": "V5E2"}
        uut_info = AttriDict(uut_info)


    Can be used as a "named holder object" to pass arbitrary result objects around, rather than
     loose tuples of unnamed information that the caller needs to unpack and name:
    

        def _some_helper(self):
            timeouts = AttriDict()

            (timeouts.start, timeouts.end) = get_test_timings()

            timeouts.duration = timeouts.end - timeouts.start

            return timeouts
        

        def test_something(self):
            tout = self._some_helper()
            self.logging("Found execution duration: {}".format(tout.duration) )
    
    """

    def __init__(self, base_dict=None):
        """ Convert a dictionary to an Attributed Dictionary

        Converts any nested dictrionaries into Attributed Dictionaries in turn

        If no base_dict is supplied, creates an empty Attributed Dictionary.
        """
        if base_dict is None:
            base_dict = {}
        
        # Initialise this object's dict-contents to those of the base dict
        super(AttriDict, self).__init__(base_dict)

        for k,v in base_dict.items():
            # Convert any nested `dict` objects to AttriDict
            if type(v) is dict:
                v = AttriDict(v)
                self[k] = v

            # We can only set the key as an attribute if it conforms to normal
            #  variable-naming convention
            if self.__is_valid_var_name(k):
                self.__setattr__(k,v)


    def __is_valid_var_name(self, name):
        valid_name = re.match("^[a-zA-Z_][a-zA-Z0-9_]*$", name) is not None
        name_is_predefined = name in DICT_PROPERTIES

        return valid_name and not name_is_predefined


    # The rest of these functions are to implement simultaneous managemenr
    #  of items ("thing['name']" bracket notation)
    #  and attributes ("thing.name" dot notation)

    def __setitem__(self, k, v):
        sup = super(AttriDict, self)
        sup.__setitem__(k,v)
        if self.__is_valid_var_name(k):
            sup.__setattr__(k,v)


    def __getitem__(self, k):
        return super(AttriDict, self).__getitem__(k)


    def __delitem__(self, k):
        sup = super(AttriDict, self)
        sup.__delitem__(k)
        if self.__is_valid_var_name(k):
            sup.__delattr__(k)


    def __setattr__(self, k, v):
        sup = super(AttriDict, self)
        sup.__setitem__(k,v)
        sup.__setattr__(k,v)


    def __getattr__(self, k):
        return super(AttriDict, self).__getitem__(k)


    def __delattr__(self, k):
        sup = super(AttriDict, self)
        sup.__delitem__(k)
        sup.__delattr__(k)
