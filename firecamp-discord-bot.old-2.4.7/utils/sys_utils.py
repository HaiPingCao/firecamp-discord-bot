

def get_cogs():
    from pathlib import Path
    folder_path = Path("cogs")
    files = [f for f in folder_path.iterdir() if f.is_file()]
    cogs = [f"cogs.{file.name[0:-3]}" for file in files if file.suffix == ".py"]
    return cogs

def get_version():
    import subprocess

    try:
        # Runs the git command and captures the output
        branch = subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"], 
            stderr=subprocess.STDOUT
        ).decode("utf-8").strip()
        return branch
    except subprocess.CalledProcessError:
        return "-"
