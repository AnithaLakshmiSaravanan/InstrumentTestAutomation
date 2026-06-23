from __future__ import absolute_import

import os
import re
from io import BytesIO
from zipfile import ZipFile

import github3
from github3.exceptions import NotFoundError
from github3.repos.release import Release

from framework.logger.logger import get_logger

logger = get_logger(__name__, file_location=__name__ + '.log')


class RocheGithub:
    def __init__(self):
        owner = os.environ['GITHUB_OWNER']
        repo = os.environ['GITHUB_REPO']
        token = os.environ['GITHUB_API_TOKEN']
        print(f"Initializing RocheGithub with owner={owner}, repo={repo}")
        g = github3.login(token=token)
        self.repo = g.repository(owner, repo)

    def download_asset_matching(self, release: Release, regexp="", prefix="", suffix="", destination=None):
        for asset in release.original_assets:
            match = False
            if regexp:
                match = re.match(regexp, asset.name)
            elif prefix or suffix:
                match = str(asset.name).startswith(prefix) and str(asset.name).endswith(suffix)
            if match:
                logger.info(f"Downloading {asset.name} asset, please wait..")
                with BytesIO(b"") as filelike:
                    asset.download(path=filelike)
                    logger.debug("Downloaded")
                    if asset.name.endswith('.zip'):
                        release_path = os.path.splitext(os.path.join(destination, asset.name))[0]
                        self.extract_contents_from_zip(filelike, release_path)
                        logger.debug('Extracted asset contents to {}'.format(release_path))
                        contents = os.listdir(release_path)
                        logger.debug('Contents: {}'.format(contents))
                        if len(contents) == 1:
                            # Assume there's a top-level folder, and go inside it
                            release_path = os.path.join(release_path, contents[0])
                    else:
                        release_path = asset.name
                        with open(release_path, mode="wb") as f:
                            f.write(filelike.getbuffer())
                    # Return the new directory containing the asset
                    return release_path
        logger.info(f"Failed to find asset {prefix}..{suffix} / {regexp} in {release}")
        return None

    def get_release_by_tag(self, tag):
        """Get a published GitHub release with the specified `tag`.

            :param tag: Tag name.

        """
        logger.debug('Retrieving release with tag {}'.format(tag))
        return self.repo.release_from_tag(tag)

    def get_hash_for_tag(self, tag):
        tags = self.repo.tags()
        for t in tags:
            if t.name == tag:
                return t.commit.sha
        return None

    def does_release_exist(self, tag):
        try:
            release = self.get_release_by_tag(tag)
            return release
        except NotFoundError:
            return False

    def list_release_assets_for_tag(self, tag):
        """List the GitHub release assets for a given `tag`.

            :param tag: Tag name.

            :return: Release assets (if any) for the `tag`.

        """
        try:
            release = self.get_release_by_tag(tag)
        except Exception as e:
            logger.error('Error retrieving release assets for tag {}: {}'.format(tag, e))
            return []
        return release.original_assets

    def download_asset_for_tag(self, tag, destination=None, regexp=r'UpgradeImage.*[_-]CI.*\.zip'):
        """Download a GitHub asset for a given `tag` to the `destination` directory.

        If `destination` is `None`, archive contents are extracted to the current working directory.

            :param tag: str: Tag name of the asset to be downloaded from GitHub.
            :param destination: str: Directory to download to.
            :param regexp: str: Regular expression to match
            :return: Path to the new directory containing the extracted content.
        """
        release = self.get_release_by_tag(tag)
        return self.download_asset_matching(release, regexp=regexp, destination=destination)

    @staticmethod
    def extract_contents_from_zip(source, destination=None):
        """Extract the contents of an archive (`source`) to `destination`.

            :param source: Path to file or a file-like object.
            :param destination: Target directory to extract to.

            note::
                If `destination` is `None`, archive contents are extracted to the current working
                directory.

        """
        with ZipFile(source, mode='r') as zipped:
            zipped.extractall(destination)
