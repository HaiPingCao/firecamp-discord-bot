from pathlib import Path

folder_path = Path("cogs")
files = [f for f in folder_path.iterdir() if f.is_file()]
cogs = [f"cogs.{file.name[0:-3]}" for file in files if file.suffix == ".py"]
print(cogs)