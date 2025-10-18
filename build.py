import PyInstaller.__main__
import platform
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "api" / "templates"
STATIC_DIR = BASE_DIR / "api" / "static"


def build_for_current_platform():
    system = platform.system().lower()
    if system not in {"windows", "darwin", "linux"}:
        print(f"Unsupported platform: {system}")
        return

    data_separator = ";" if system == "windows" else ":"
    common_data = build_common_data_options(data_separator)

    build_main_executable(data_separator, common_data)
    build_launcher_executable(data_separator, common_data)


def build_common_data_options(separator: str) -> list:
    data_options = []

    # Include .env if present
    env_path = BASE_DIR / ".env"
    if env_path.exists():
        data_options.append(f"--add-data={env_path}{separator}.")

    if TEMPLATE_DIR.exists():
        data_options.append(
            f"--add-data={TEMPLATE_DIR}{separator}api{os.sep}templates"
        )
    if STATIC_DIR.exists():
        data_options.append(
            f"--add-data={STATIC_DIR}{separator}api{os.sep}static"
        )

    return data_options


def build_main_executable(separator: str, common_data: list):
    PyInstaller.__main__.run(
        [
            str(BASE_DIR / "main.py"),
            "--onefile",
            "--name=blackboxai2api",
            "--noconfirm",
            *common_data,
        ]
    )


def build_launcher_executable(separator: str, common_data: list):
    PyInstaller.__main__.run(
        [
            str(BASE_DIR / "launcher.py"),
            "--onefile",
            "--name=blackboxai2api-launcher",
            "--noconfirm",
            *common_data,
        ]
    )


if __name__ == "__main__":
    build_for_current_platform()
