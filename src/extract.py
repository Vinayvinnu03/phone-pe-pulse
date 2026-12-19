import subprocess
from pathlib import Path

REPO_URL = "https://github.com/PhonePe/pulse.git"
TARGET = Path("data/pulse")


def clone_repo():
    if TARGET.exists():
        print("Repo already cloned.")
        return
    subprocess.run(["git", "clone", REPO_URL, str(TARGET)], check=True)
    print("Clone complete.")


if __name__ == "__main__":
    clone_repo()