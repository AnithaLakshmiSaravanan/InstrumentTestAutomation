"""
Wrapper for aws command line (now uses boto3)
"""
import os
import fnmatch
import boto3
from botocore.exceptions import ClientError
from urllib.parse import urlparse


def normalize_includes(includes):
    if includes is None:
        return []
    if isinstance(includes, str):
        return [includes]
    return list(includes)


def match_includes(filename, includes):
    if not includes:
        return True  # If no includes, include everything
    for pattern in includes:
        if fnmatch.fnmatch(filename, pattern):
            return True
    return False


class Aws:
    @staticmethod
    def copy(source, destination=".", includes=None, recursive=True):
        """
        Copies data to/from S3, with an option to control recursion and include patterns.
        Args:
            source (str): The source path (e.g., "s3://my-bucket/file.txt").
            destination (str): The destination path (e.g., "." or "s3://my-bucket/").
            includes (str or list): Glob pattern(s) to include (e.g. "*.hex" or ["*.hex", "*.hash"]). If None, gets all
            recursive (bool): If True, copies directories recursively (only for S3 <-> local).
        """
        s3 = boto3.resource('s3')
        s3_client = boto3.client('s3')
        includes = normalize_includes(includes)

        def is_s3(path):
            return path.startswith('s3://')

        def parse_s3_url(url):
            parsed = urlparse(url)
            _bucket = parsed.netloc
            _key = parsed.path.lstrip('/')
            return _bucket, _key

        try:
            if is_s3(source) and not is_s3(destination):
                # S3 to local
                bucket, key = parse_s3_url(source)
                if recursive:
                    paginator = s3_client.get_paginator('list_objects_v2')
                    for page in paginator.paginate(Bucket=bucket, Prefix=key):
                        for obj in page.get('Contents', []):
                            rel_path = obj['Key'][len(key):].lstrip('/')
                            if not rel_path:
                                rel_path = os.path.basename(obj['Key'])
                            if not match_includes(rel_path, includes):
                                continue
                            local_path = os.path.join(destination, rel_path)
                            os.makedirs(os.path.dirname(local_path), exist_ok=True)
                            print(f"Downloading s3://{bucket}/{obj['Key']} to {local_path}")
                            s3.Bucket(bucket).download_file(obj['Key'], local_path)
                else:
                    # Single file
                    filename = os.path.basename(key)
                    if match_includes(filename, includes):
                        print(f"Downloading s3://{bucket}/{key} to {destination}")
                        s3.Bucket(bucket).download_file(key, destination)
            elif not is_s3(source) and is_s3(destination):
                # Local to S3
                bucket, key = parse_s3_url(destination)
                if recursive and os.path.isdir(source):
                    for root, dirs, files in os.walk(source):
                        for file in files:
                            rel_path = os.path.relpath(os.path.join(root, file), source)
                            if not match_includes(rel_path, includes):
                                continue
                            abs_path = os.path.join(root, file)
                            s3_key = os.path.join(key, rel_path).replace('\\', '/')
                            print(f"Uploading {abs_path} to s3://{bucket}/{s3_key}")
                            s3.Bucket(bucket).upload_file(abs_path, s3_key)
                else:
                    if match_includes(os.path.basename(source), includes):
                        print(f"Uploading {source} to s3://{bucket}/{key}")
                        s3.Bucket(bucket).upload_file(source, key)
            elif is_s3(source) and is_s3(destination):
                # S3 to S3 copy (no pattern filtering)
                src_bucket, src_key = parse_s3_url(source)
                dst_bucket, dst_key = parse_s3_url(destination)
                copy_source = {'Bucket': src_bucket, 'Key': src_key}
                print(f"Copying s3://{src_bucket}/{src_key} to s3://{dst_bucket}/{dst_key}")
                s3.Bucket(dst_bucket).copy(copy_source, dst_key)
            else:
                raise ValueError("At least one of source or destination must be an S3 path.")
            print("Success!")
        except ClientError as e:
            print(f"AWS error: {e}")
        except Exception as e:
            print(f"Error: {e}")

    @staticmethod
    def list(location):
        """
        List immediate children of an S3 prefix, returning a list of dicts with type ('file' or 'directory') and name.
        Files at the given level are returned as {'type': 'file', 'name': ...}.
        Subdirectories are returned as {'type': 'directory', 'name': ...}.
        Raises ClientError if the AWS request fails so callers are not silently misled.
        """
        if not location.startswith('s3://'):
            raise ValueError("Only s3:// locations are supported for list().")
        s3 = boto3.client('s3')
        bucket, prefix = urlparse(location).netloc, urlparse(location).path.lstrip('/')
        if prefix and not prefix.endswith('/'):
            prefix += '/'
        paginator = s3.get_paginator('list_objects_v2')
        results = []
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix, Delimiter='/'):
            for obj in page.get('Contents', []):
                rel_key = obj['Key'][len(prefix):]
                if rel_key:
                    results.append({'type': 'file', 'name': rel_key})
            for cp in page.get('CommonPrefixes', []):
                rel_prefix = cp['Prefix'][len(prefix):]
                results.append({'type': 'directory', 'name': rel_prefix})
        print(f"Objects in {location}:")
        for entry in results:
            if entry['type'] == 'directory':
                print(f"[DIR] {entry['name']}")
            else:
                print(f"[FILE] {entry['name']}")
        return results

    @staticmethod
    def download(s3_path, local_path):
        """
        Download a single file from S3 to a local path.
        Args:
            s3_path (str): S3 URI (e.g., s3://bucket/key)
            local_path (str): Local file path to save the file
        """
        s3 = boto3.resource('s3')

        def parse_s3_url(url):
            parsed = urlparse(url)
            _bucket = parsed.netloc
            _key = parsed.path.lstrip('/')
            return _bucket, _key

        bucket, key = parse_s3_url(s3_path)
        try:
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            print(f"Downloading {s3_path} to {local_path}")
            s3.Bucket(bucket).download_file(key, local_path)
            print("Success!")
        except ClientError as e:
            print(f"AWS error: {e}")
        except Exception as e:
            print(f"Error: {e}")

    @staticmethod
    def upload(local_path, s3_path):
        """
        Upload a single file from a local path to S3.
        Args:
            local_path (str): Local file path to upload
            s3_path (str): S3 URI (e.g., s3://bucket/key)
        """
        s3 = boto3.resource('s3')

        def parse_s3_url(url):
            parsed = urlparse(url)
            _bucket = parsed.netloc
            _key = parsed.path.lstrip('/')
            return _bucket, _key

        bucket, key = parse_s3_url(s3_path)
        try:
            print(f"Uploading {local_path} to {s3_path}")
            s3.Bucket(bucket).upload_file(local_path, key)
            print("Success!")
        except ClientError as e:
            print(f"AWS error: {e}")
        except Exception as e:
            print(f"Error: {e}")
