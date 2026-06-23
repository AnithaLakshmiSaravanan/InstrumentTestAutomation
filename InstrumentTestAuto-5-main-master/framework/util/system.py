from __future__ import absolute_import
import os
import re
import tempfile
from contextlib import contextmanager
from shutil import rmtree


class UndefinedEnvironmentVariableError(Exception):
    def __init__(self, env_name):
        Exception.__init__(self, "Environment variable '{}' is required but not defined".format(env_name))


def require_env(name, default=None):
    """ Shorthand for requiring an environment variable.

    If not defined, or empty, attempt to assign a default.
    If default itself is not supplied,
     raise UndefinedEnvironmentVariableError
    """
    value = os.getenv(name, default)
    if not value:
        raise UndefinedEnvironmentVariableError(name)

    return value


def require_all_envs(env_name_list):
    """ Shorthand for requiring multiple environment variables.

    If an env is not defined, or is defined as an empty string,
     raises an UndefinedEnvironmentVariableError

    Returns a dictionary of environment variables mapped to their values
    """
    return {name: require_env(name) for name in env_name_list}


def ensure_output_location(file_path):
    """ Ensure the output location's parent directories exist by making them if missing.
    """
    parent_dir = os.path.abspath("{}/..".format(file_path))
    if not os.path.isdir(parent_dir):
        os.makedirs(parent_dir)

    return file_path


def workspace_file(path, *args, **kwargs):
    """ Create a file in the workspace and return its handler.
    Can be used in the same way as "open(...)"
    """
    full_path = "{}/{}".format(require_env("WORKSPACE"), path)
    ensure_output_location(full_path)
    return open(full_path, *args, **kwargs)


def split_lines(multi_section_string, split_pattern=r"(?:\r\n|\r|\n)"):
    """ Generic utility for comprehensive splitting across a split pattern.

    Splits a multi-section string into a list of its sections,
     using the spit_pattern regex as delimiter. By default,
     splits along common known line terminators.

    If the pattern uses a captureing group `(characters)`, then the contents of
     group(0) (the full match) will be included in the split strings list.

    To exclude them, use non-capturing groups `(?:characters)`
    """
    return re.split(split_pattern, multi_section_string)


@contextmanager
def cd(newdir):
    """Change the working directory."""
    prevdir = os.getcwd()
    os.chdir(os.path.expanduser(newdir))
    try:
        yield
    finally:
        os.chdir(prevdir)


@contextmanager
def tempdir():
    """Create a temporary directory in the most secure manner possible.

    On completion of the context, the newly created temporary directory and all its contents
    are removed from the filesystem.

    """
    dirpath = tempfile.mkdtemp()
    try:
        with cd(dirpath):
            yield dirpath
    finally:
        rmtree(dirpath)
