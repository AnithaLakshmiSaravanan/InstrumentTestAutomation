import os
import re
import subprocess
import sys
from datetime import datetime

git = r"C:\Program Files\Git\mingw64\bin\git.exe"

def get_modified_lines(file_path, since_date, user_match, ignore_start):
    try:
        # Convert since_date to datetime object
        since_date = datetime.strptime(since_date, '%Y-%m-%d')

        # Run the 'git blame' command
        result = subprocess.run([git, 'blame', '--show-email', '--date=short', file_path], capture_output=True, text=True)

        # Check for errors
        if result.returncode != 0:
            print(f"Error running git blame: {result.stderr}")
            return

        modified_lines = []

        # Process the output of 'git blame'
        for line in result.stdout.splitlines():
            parts = line.split()
            if parts[-1].startswith(ignore_start):
                continue
            if user_match not in parts[1]:
                continue
            commit_date = parts[2]
            commit_date = datetime.strptime(commit_date, '%Y-%m-%d')

            if commit_date >= since_date:
                modified_lines.append(line)

        return modified_lines

    except Exception as e:
        print(f"An error occurred: {e}")
        return []


if __name__ == "__main__":
    if len(sys.argv) != 5:
        script_name = os.path.basename(__file__)
        print(f"Usage: python {script_name} <file_path> <since_date> <user_match> <ignore-start>")
        print("Show the lines modified by user_match in the specified file since a date")
        print(f"Example: python {script_name} campaign.csv 2025-01-01 andrew ,,,")
        sys.exit(1)

    file_path = sys.argv[1]
    since_date = sys.argv[2]
    user_match = sys.argv[3]
    ignore_start = sys.argv[4]

    modified_lines = get_modified_lines(file_path, since_date, user_match, ignore_start)
    for line in modified_lines:
        print(line)
    print(f"Count: {len(modified_lines)} lines")
