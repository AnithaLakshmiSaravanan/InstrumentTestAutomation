from __future__ import absolute_import
import numpy as np

def mean(data_list, cast=None):
    """ Calculate the average value of elements in the list.

    Optionally, cast the value to a type using the supplied callable.
    This can be used to parse string values, or pre-process each value.

    @param data_list : list of values

    @param cast : a callable that takes a value as input, and returns a converted value as output
                  Can be a type, a function, a supplied lambda, etc

    @return : float, the calculated mean
    """
    if cast:
        return sum([cast(d) for d in data_list]) / len(data_list)
    else:
        return sum(data_list) / len(data_list)

def calculate_cv_percentage(data):
    """
    Calculate the Coefficient of Variation (CV) of a list of data.   CV is standard deviation / mean
    @param data: list: list of numbers to calculate the CV of
    @return: Coefficient of Variation as percentage
    """
    mean = np.mean(data)
    std_dev = np.std(data)

    cv = 100.0 * std_dev / mean

    return cv
