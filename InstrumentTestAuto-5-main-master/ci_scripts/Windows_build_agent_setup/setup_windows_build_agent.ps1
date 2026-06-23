# Install chocolatey
# Taken from https://chocolatey.org/install
# retrieved October 2021

Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# +++++

$required_packages = @(
    # Base requirement for builds
    "cmake",
    "ninja",
    "git",
    "git-lfs",

    # Java environment for agents
    "jdk11",

    # Install both.
    # You can run "py -2 my_script.py"
    #          or "py -3 my_script.py"
    #   to run the appropriate version.
    "python",
    "python3",

    # Some generally useful tools
    "grep",
    "nano",
    "less"
)

choco install -y $required_packages

# We need to add CMake and Ninja to the system path permanently
# Ninja gets installed to the base chocolatey directory
[Environment]::SetEnvironmentVariable(
    "Path",
    $env:Path + ";C:\Program Files\CMake\bin;C:\ProgramData\chocolatey\bin",
    "Machine"
    )