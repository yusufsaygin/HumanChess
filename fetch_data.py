"""Fetch the two original CSVs locally, verifying the exact training snapshots."""

import hashlib
import pathlib
import tempfile
import shutil
import urllib.request
import zipfile

SOURCES = [
    (
        "datasnaek/chess",
        "games.csv",
        "e7aadff104a610afb5403caf81c1461babecb0dc87760ff5eea7dc0e7a4a8129",
    ),
    (
        "adityajha1504/chesscom-user-games-60000-games",
        "club_games_data.csv",
        "a07b8530c107bc9088460ba636586fba63bcafef367053614b0a10b4ad8987d7",
    ),
]


def download(folder):
    folder.mkdir(exist_ok=True)
    for slug, name, expected in SOURCES:
        target = folder / name
        if target.exists():
            print("Already exists:", target)
            continue
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            archive = pathlib.Path(temp) / "games.zip"
            source = "https://www.kaggle.com/api/v1/datasets/download/" + slug
            with (
                urllib.request.urlopen(source, timeout=120) as response,
                archive.open("wb") as output,
            ):
                shutil.copyfileobj(response, output)
            with zipfile.ZipFile(archive) as files:
                if files.getinfo(name).file_size > 200_000_000:
                    raise ValueError("Unexpected file size")
                csv_path = pathlib.Path(files.extract(name, temp))
            with csv_path.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError("Dataset version changed: " + name)
            csv_path.rename(target)
            print("Verified:", target)


if __name__ == "__main__":
    download(pathlib.Path("raw"))
