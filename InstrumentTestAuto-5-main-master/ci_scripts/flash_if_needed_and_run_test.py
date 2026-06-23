import glob
import os
import re
import sys

from framework.aws.aws import Aws
from framework.services.github import RocheGithub
from ci_scripts.hex_maker import make_hexes

HASH_FILE_FROM_AWS = "git.hash"
PATH_INT_FLASH = f"{os.environ.get('HOME', '/home/pi')}/firmware_int.hex"
PATH_EXT_FLASH = f"{os.environ.get('HOME', '/home/pi')}/firmware_ext.hex"
DEFAULT_HEX = "8256_9536_pociFirmware"
PYTEST_ARGS = "-vv -l -s --log-level=DEBUG"
DOWNLOAD_PATH = "."
AWS_PREFIX = "s3://ldx-artifact-store/Roche-Lumira/instrument-firmware/Release-Artifacts"
FORCE_INSTALL = "FORCE_INSTALL"
ENVVAR_HASH = "SHA_TO_ENSURE"


def find_file(path, pattern, suffix):
    for filename in os.listdir(path):
        if filename.endswith(suffix) and re.search(pattern, filename):
            return filename
    return None


def remove_old_files(path):
    """
    Removes all files ending with '.hex' in the given path.

    Parameters:
    path (str): The directory path where the .hex files will be removed.

    """
    # Get a list of all .hex files in the directory
    hex_files = glob.glob(os.path.join(path, "*.hex")) + glob.glob(os.path.join(path, "*.hash"))

    # Loop through and remove each file
    for file in hex_files:
        try:
            os.remove(file)
            print(f"Removed: {file}")
        except Exception as e:
            print(f"Error removing {file}: {e}")


def get_hex_from_aws(path: str, pattern):
    # If path ends with .hex, strip the filename to get the folder path
    if path.strip().lower().endswith('.hex'):
        print("Warning: Path ends with .hex, stripping filename to get folder path")
        last_slash = path.rfind('/')
        if last_slash != -1:
            path = path[:last_slash + 1]
        else:
            print("Warning: Could not strip filename from path because it contains no '/'")
    print(f"Fetching hex matching {pattern} from {path}")
    path = path.replace('https://artifact-store.tools.lumiradx.com/',
                        's3://ldx-artifact-store/')

    listing = Aws.list(path)
    hex_present = any(item['type'] == 'file' and item['name'].endswith('.hex') for item in listing)
    if not hex_present:
        # Find numbered folders in directory entries
        numbered_folders = []
        for item in listing:
            if item['type'] == 'directory':
                match = re.fullmatch(r'(\d+)/', item['name'])
                if match:
                    numbered_folders.append(match.group(1))
        if numbered_folders:
            highest = max(numbered_folders, key=lambda x: int(x))
            path = path.rstrip('/') + f"/{highest}/Firmware/Debug/"
            print(f"No .hex found, using numbered folder: {highest}, new path: {path}")
    Aws.copy(path, DOWNLOAD_PATH,
             includes=["*.hash", f"{pattern}*.hex"])
    try:
        with open(HASH_FILE_FROM_AWS, "r") as f_hash:
            match = re.search(r'[A-Fa-f0-9]+', f_hash.readlines()[0])
            assert match, "Could not find hash in AWS hash file"
            expected_hash = match.group(0)
            # Setting SHA_TO_ENSURE is used to check if this SW is already used on this rig. On first boot,
            # it is compared with the SHA of the software that is already installed on instrument. If it is the same,
            # the test will just carry on to the actual test. If not, it will get flashed with the software we've
            # just downloaded.
            os.environ[ENVVAR_HASH] = expected_hash
    except FileNotFoundError:
        # If no hash but there is a hex, we want to force install
        print("Warning: Did not get hash from AWS, forcing install")
        os.environ[ENVVAR_HASH] = FORCE_INSTALL
    hex_file = find_file(DOWNLOAD_PATH, pattern, ".hex")
    print(f"Hex file: {hex_file}, SHA {os.environ[ENVVAR_HASH]}")
    make_hexes(hex_file, PATH_INT_FLASH, PATH_EXT_FLASH)


def get_hex_from_github(tag, pattern):
    gh = RocheGithub()
    release_exists = gh.does_release_exist(tag)
    if not release_exists:
        return False
    else:
        expected_hash = gh.get_hash_for_tag(tag)
        os.environ[ENVVAR_HASH] = expected_hash
        hex_path = gh.download_asset_for_tag(tag, regexp=fr"^{pattern}.*\.hex$")
        print(f"*** hex_path: {hex_path}\nhex_path exists: {os.path.exists(hex_path)}\n"
              f"directory:{os.path.dirname(hex_path)}")
        make_hexes(hex_path, PATH_INT_FLASH, PATH_EXT_FLASH)
        return True


def prepare_flash_files_on_rig(requested_version):
    """
    Get the requested version from artifact store on AWS, or GitHub
    @param requested_version: str: either AWS path or GitHub release tag with optional :CI or :Debug suffix (default CI)
    @return: None
    """
    print("Clearing old hexes and hashes")
    remove_old_files(DOWNLOAD_PATH)
    if requested_version:
        print("Requested version: {}".format(requested_version))
        if 'artifact-store' in requested_version:
            get_hex_from_aws(requested_version, pattern=DEFAULT_HEX)
        else:
            if ':' in requested_version:
                tag, variant = requested_version.split(':')
            else:
                tag = requested_version
                variant = 'CI'
            if 'CI' in variant:
                pattern = r"8256_9536_pociFirmware_Release[_-]CI"
            else:
                pattern = r"8256_9536_pociFirmware_Debug"
            release_exists_in_github = get_hex_from_github(tag, pattern)
            if not release_exists_in_github:
                # Release from old repo now in AWS
                # need to fix prefix here!
                get_hex_from_aws(f"{AWS_PREFIX}/{tag}/",
                                 pattern=pattern
                                 )
        os.system(f"head -2 {os.environ.get('HOME', '/home/pi')}/firmware_ext.hex")


def run_test(test_path: str, test_folder=None):
    """
    Run a test
    @param test_path: str: directory or python file(s) to run test
    @param test_folder: str: optional folder to prepend to test_path if test_path is not a directory or file path
    @return: None
    """
    if test_folder:
        # Specific tests from a folder
        test_list = [os.path.join(test_folder, test) for test in test_path.split()]
        if test_list:
            test_execution = ' '.join(test_list)
        else:
            test_execution = test_folder
    else:
        test_execution = test_path
    os.system(
        f"{sys.executable} -m pytest {PYTEST_ARGS} --junitxml={os.environ.get('RESULTS', '')} {test_execution}"
    )


if __name__ == "__main__":
    prepare_flash_files_on_rig(os.environ.get('RELEASE_TO_ENSURE', ''))
    if os.environ.get(FORCE_INSTALL, "false") == "true":
        os.environ[ENVVAR_HASH] = FORCE_INSTALL
    run_test(os.environ['TEST_PATH'], os.environ.get('TEST_FOLDER', None))
