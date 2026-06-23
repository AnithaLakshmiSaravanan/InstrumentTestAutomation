"""
Created on 3 Jan 2018

@author: jgf

Provides the touch methods for the UI.
"""


def find_object_center(position, size):
    """Given the coordinates and size return the center position of the object


        :param tup position: coordinates of left top corner of object

        :param tup size: width and height of object

        :return tup (x,y): object center coordinates

    """

    width, height = size
    corner_x, corner_y = position

    x = corner_x + int(width * 0.5)
    y = corner_y + int(height * 0.5)

    return x, y


def get_touch_center_command(button):
    """Simple touch Method command generator.

        :param tup of tup button: position and size of object
        :return str: string command for interacting on uut console

     """
    position = button[0]
    size = button[1]
    x, y = find_object_center(position, size)
    command = f"GUI TOUCH {x} {y}"
    return command
