import discord
from discord.ext import commands


def get_cogs():
    from pathlib import Path

    folder_path = Path(__file__).resolve().parents[1] / "cogs"

    return [
        f"cogs.{file.stem}"
        for file in folder_path.iterdir()
        if file.is_file() and file.suffix == ".py" and file.name != "__init__.py"
    ]


def get_git_branch() -> str:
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
        return "dev " + branch
    except subprocess.CalledProcessError:
        return "unknown"
    except Exception:
        return "unknown"


async def check_authorization(
    client: commands.Bot, interaction: discord.Interaction
) -> int:
    """Check if the user is authorized to use the command.
    Returns:
        0: Owner
        1: Admin
        -1: Not authorized
    """
    if await client.is_owner(interaction.user):
        return 0
    if interaction.permissions.administrator:
        return 1
    return -1
