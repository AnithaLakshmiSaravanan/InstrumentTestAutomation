"""
Module for USB storage interfaces connected to the USB switch and multiplexer.
"""

from __future__ import absolute_import
import os
import re
import shutil
import subprocess
from contextlib import contextmanager

from framework.logger.logger import get_logger

logger = get_logger(__name__, file_location=__name__ + '.log')


@contextmanager
def mounted_usb_drive(mountpoint, exists_ok=False, device='/dev/sda1',):
    """Mounted USB drive interface.

    Performs setup and teardown of USB drive resource on a Raspberry Pi.
    @param mountpoint: str: where to mount USB
    @param device: str: USB device
    @param exists_ok: bool: If exist_ok is false (the default), a `ValueError` is raised if the target
    directory already exists. If exist_ok is true, exceptions will be ignored
    @return: usb drive instance

    """
    if not exists_ok and os.path.exists(mountpoint):
        raise ValueError('"{}" mount point already exists.'.format(mountpoint))
    try:
        # Mount if the USB drive is not already mounted / was automatically mounted
        if not os.path.ismount(mountpoint):
            subprocess.check_call(['sudo', 'mkdir', '-p', mountpoint])
            subprocess.check_call(['sudo', 'mount', device, mountpoint])
        yield _UsbDrive(mountpoint)
    finally:
        # Unmount USB drive
        subprocess.call(['sudo', 'umount', device])
        logger.info("Unmounted USB drive")


class _UsbDrive:

    """USB drive interface.

    .. note::
        Private since `_UsbDrive` should only be created with an appropriate
        context manager, e.g., `mounted_usb_drive`.

    """

    def __init__(self, path):
        assert os.path.isdir(path), 'Not a directory'
        assert os.path.ismount(path), 'Not a mount point'
        self._path = path

    @property
    def path(self):
        return self._path

    def mkdir(self, path, parents=False, exist_ok=False):
        """Create a directory or directory tree on the USB drive.

        If parents is false (the default), a missing parent raises `OSError`. If
        parents is true, any missing parents of this path are created as needed.

        If exist_ok is false (the default), a `ValueError` is raised if the target
        directory already exists. If exist_ok is true, exceptions will be ignored
        (same behavior as the POSIX mkdir -p command)

        """
        directory = os.path.join(self.path, path)
        if not exist_ok and os.path.exists(directory):
            raise ValueError('"{}" directory already exists.'.format(directory))
        elif os.path.exists(directory):
            logger.debug('Directory already exists: "{}"'.format(directory))
            return None
        elif parents:
            logger.debug(
                'Creating leaf directory and all intermediate ones: "{}"'.format(directory)
            )
            os.makedirs(directory)
        else:
            logger.debug('Creating directory: "{}"'.format(directory))
            os.mkdir(directory)

    def copy(self, source, destination):
        """Copy file or contents of directory tree to the USB drive."""
        usb_destination = os.path.join(self.path, destination)
        if os.path.isfile(source) or os.path.islink(source):
            # Check if the destination for the file requires a directory tree
            subfolders, _ = os.path.split(os.path.relpath(usb_destination, self.path))
            if subfolders:
                self.mkdir(subfolders, parents=True, exist_ok=True)
            logger.debug('Copying file from "{}" to "{}"'.format(source, usb_destination))
            shutil.copy2(source, usb_destination)
        elif os.path.isdir(source):
            logger.debug('Copying directory tree from "{}" to "{}"'.format(source, usb_destination))
            shutil.copytree(source, usb_destination)
        else:
            what_is_there = os.path.listdir(os.path.dirname(source))
            logger.debug(f"Could not find file. Directory contents: {what_is_there}")
            raise ValueError('"{}" is neither a file nor a directory.'.format(source))

    def delete(self, path, strict=True):
        """Delete file or directory and its contents in the USB drive."""
        usb_path = os.path.join(self.path, path)
        if os.path.isfile(usb_path) or os.path.islink(usb_path):
            os.remove(usb_path)
            logger.debug('Deleting file: "{}"'.format(usb_path))
        elif os.path.isdir(usb_path):
            logger.debug('Deleting directory tree: "{}"'.format(usb_path))
            shutil.rmtree(usb_path)
        else:
            logger.info(f"Warning: {usb_path} not found on USB stick when attempting to delete")
            if strict:
                raise ValueError('"{}" is neither a file nor a directory.'.format(usb_path))


def list_usb_devices():
    """List USB devices connected to a Raspberry Pi."""
    command = ['sudo', 'blkid', '-o', 'device']
    try:
        devices = subprocess.check_output(command, universal_newlines=True)
    except subprocess.CalledProcessError as e:
        logger.error('Failed to retrieve USB devices: {}'.format(e))
        return []
    else:
        return re.findall(r'/dev/sd[a-z]\d+', devices)
