import config


def get_cogs():
    from pathlib import Path

    folder_path = Path(__file__).resolve().parents[1] / "cogs"

    return [
        f"cogs.{file.stem}"
        for file in folder_path.iterdir()
        if file.is_file() and file.suffix == ".py" and file.name != "__init__.py"
    ]


def get_version() -> str:
    import subprocess

    try:
        # Runs the git command and captures the output
        branch = (
            subprocess.check_output(
                ["git", "rev-parse", "--abbrev-ref", "HEAD"], stderr=subprocess.STDOUT
            )
            .decode("utf-8")
            .strip()
        )
        return "dev" + branch
    except subprocess.CalledProcessError:
        return "unknown"
    except Exception:
        return "unknown"


def check_authorization(user_id: int) -> bool:
    for uid in config.BOT_OWNER_UID:
        if str(user_id) == str(uid):
            return True
    return False
