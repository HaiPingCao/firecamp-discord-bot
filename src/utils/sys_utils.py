from collections.abc import Callable

import discord
from discord import app_commands


# Populate with Discord user IDs that have bot-level admin access.
BOT_ADMIN_IDS: set[int] = {
    841524772503945237,
}

def is_bot_admin() -> Callable:
    """
    Requires the invoking user to be in BOT_ADMIN_IDS.
    Guild admins do NOT implicitly pass this check.
    """
    async def predicate(interaction: discord.Interaction) -> bool:
        if interaction.user.id in BOT_ADMIN_IDS:
            return True
        raise app_commands.CheckFailure("This command is restricted to bot administrators.")
    return app_commands.check(predicate)

def get_cogs():
    from pathlib import Path

    folder_path = Path(__file__).resolve().parents[1] / "cogs"

    return [
        f"cogs.{file.stem}"
        for file in folder_path.iterdir()
        if file.is_file() and file.suffix == ".py" and file.name != "__init__.py"
    ]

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
    except Exception:
        return "-"
