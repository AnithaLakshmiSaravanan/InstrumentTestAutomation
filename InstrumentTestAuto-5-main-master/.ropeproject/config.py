# .ropeproject/config.py

# List of resources to ignore in the project
def set_prefs(prefs):
    prefs["ignored_resources"] = [
        'node_modules',       # Example for ignoring a directory
        '.git',               # Ignore version control directories
        '.venv',              # Ignore virtual environments
        '__pycache__',        # Ignore Python cache directories
        'ci',  # Specify the directory you want to ignore
        'campaign',
        'test_development',
        'jama_utils',
    ]
