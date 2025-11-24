"""
import asyncio
import aiofiles
import argparse
import logging
import os
import shutil
from pathlib import Path
from faker import Faker

# ---------------- Logging ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

fake = Faker()

# ---------------- Constants ----------------
DEFAULT_SOURCE = Path(__file__).parent / "source_folder"
DEFAULT_OUTPUT = Path(__file__).parent / "output_folder"

# ---------------- Utility ----------------
def ensure_empty_folder(folder: Path):
    # Ensure folder exists and is empty.
    if folder.exists():
        for item in folder.iterdir():
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
    else:
        folder.mkdir(parents=True)

async def generate_dummy_files(folder: Path, count: int = 300):
    # Generate dummy files of different formats into source_folder.
    folder.mkdir(exist_ok=True)
    extensions = [".txt", ".json", ".csv"]

    for i in range(count):
        ext = extensions[i % len(extensions)]
        file_path = folder / f"file_{i}{ext}"

        async with aiofiles.open(file_path, mode="w", encoding="utf-8") as f:
            if ext == ".txt":
                await f.write(fake.text())
            elif ext == ".json":
                await f.write(str({"name": fake.name(), "email": fake.email()}))
            elif ext == ".csv":
                await f.write(f"{fake.name()},{fake.address()},{fake.phone_number()}")

    logging.info(f"Generated {count} files in {folder}")

async def generate_dummy_files_if_needed(folder: Path, count: int = 300):
    # Generate dummy files only if folder is empty.
    if any(folder.iterdir()):
        logging.info(f"Source folder {folder} вже містить файли, генерація пропущена.")
        return
    await generate_dummy_files(folder, count)

# ---------------- Async File Operations ----------------
async def read_folder(folder: Path):
    # Recursively read all files in folder.
    files = []
    for root, _, filenames in os.walk(folder):
        for name in filenames:
            files.append(Path(root) / name)
    return files

async def copy_file(file: Path, output_folder: Path):
    # Copy file into subfolder based on extension.
    ext = file.suffix.lstrip(".")
    target_dir = output_folder / ext
    target_dir.mkdir(parents=True, exist_ok=True)

    target_file = target_dir / file.name
    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, shutil.copy2, file, target_file)
        logging.info(f"Copied {file} -> {target_file}")
    except Exception as e:
        logging.error(f"Error copying {file}: {e}")

async def distribute_files(source: Path, output: Path):
    # Distribute files by extension into output folder.
    output.mkdir(exist_ok=True)
    files = await read_folder(source)
    tasks = [copy_file(file, output) for file in files]
    await asyncio.gather(*tasks)

# ---------------- Main ----------------
async def main():
    parser = argparse.ArgumentParser(description="Async file distributor")
    parser.add_argument("--source", type=str, help="Source folder path")
    parser.add_argument("--output", type=str, help="Output folder path")
    parser.add_argument("--count", type=int, default=300, help="Number of files to generate in default source folder")
    args = parser.parse_args()

    # Step 1: Source folder
    source_folder = Path(args.source) if args.source else DEFAULT_SOURCE
    source_folder.mkdir(exist_ok=True)

    # Step 2: Generate files only if empty
    await generate_dummy_files_if_needed(source_folder, count=args.count)

    # Step 3: Output folder
    output_folder = Path(args.output) if args.output else DEFAULT_OUTPUT
    if output_folder == DEFAULT_OUTPUT:
        ensure_empty_folder(output_folder)  # завжди очищаємо дефолтну
    else:
        output_folder.mkdir(exist_ok=True)

    print(f"Using source folder: {source_folder}")
    print(f"Using output folder: {output_folder}")

    # Step 4: Distribute files asynchronously
    await distribute_files(source_folder, output_folder)
    logging.info("File distribution completed.")

if __name__ == "__main__":
    asyncio.run(main())   # правильний запуск
"""

import asyncio
import aiofiles
import logging
import os
import shutil
from pathlib import Path
from faker import Faker

# ---------------- Logging ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

fake = Faker()

# ---------------- Constants ----------------
DEFAULT_SOURCE = Path(__file__).parent / "source_folder"
DEFAULT_OUTPUT = Path(__file__).parent / "output_folder"

# ---------------- Utility ----------------
def ensure_empty_folder(folder: Path):
    """Ensure folder exists and is empty."""
    if folder.exists():
        for item in folder.iterdir():
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
    else:
        folder.mkdir(parents=True)

async def generate_dummy_files(folder: Path, count: int = 300):
    """Generate dummy files of different formats into source_folder."""
    folder.mkdir(exist_ok=True)
    extensions = [".txt", ".json", ".csv"]

    for i in range(count):
        ext = extensions[i % len(extensions)]
        file_path = folder / f"file_{i}{ext}"

        async with aiofiles.open(file_path, mode="w", encoding="utf-8") as f:
            if ext == ".txt":
                await f.write(fake.text())
            elif ext == ".json":
                await f.write(str({"name": fake.name(), "email": fake.email()}))
            elif ext == ".csv":
                await f.write(f"{fake.name()},{fake.address()},{fake.phone_number()}")

    logging.info(f"Generated {count} files in {folder}")

async def generate_dummy_files_if_needed(folder: Path, count: int = 300):
    """Generate dummy files only if folder is empty."""
    if any(folder.iterdir()):
        logging.info(f"Source folder {folder} вже містить файли, генерація пропущена.")
        return
    await generate_dummy_files(folder, count)

# ---------------- Async File Operations ----------------
async def read_folder(folder: Path):
    """Recursively read all files in folder."""
    files = []
    for root, _, filenames in os.walk(folder):
        for name in filenames:
            files.append(Path(root) / name)
    return files

async def copy_file(file: Path, output_folder: Path):
    """Copy file into subfolder based on extension."""
    ext = file.suffix.lstrip(".")
    target_dir = output_folder / ext
    target_dir.mkdir(parents=True, exist_ok=True)

    target_file = target_dir / file.name
    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, shutil.copy2, file, target_file)
        logging.info(f"Copied {file} -> {target_file}")
    except Exception as e:
        logging.error(f"Error copying {file}: {e}")

async def distribute_files(source: Path, output: Path):
    """Distribute files by extension into output folder."""
    output.mkdir(exist_ok=True)
    files = await read_folder(source)
    tasks = [copy_file(file, output) for file in files]
    await asyncio.gather(*tasks)

# ---------------- Main ----------------
async def main():
    # Step 1: Ask user for source folder
    user_source = input(
        f"Використати стандартну source_folder ({DEFAULT_SOURCE})? "
        f"Натисни Enter або введи свій шлях: "
    ).strip()
    source_folder = Path(user_source) if user_source else DEFAULT_SOURCE
    source_folder.mkdir(exist_ok=True)

    # Step 2: Generate files only if empty
    await generate_dummy_files_if_needed(source_folder, count=300)

    # Step 3: Ask user for output folder
    user_output = input(
        f"Використати стандартну output_folder ({DEFAULT_OUTPUT})? "
        f"Натисни Enter або введи свій шлях: "
    ).strip()
    output_folder = Path(user_output) if user_output else DEFAULT_OUTPUT

    if output_folder == DEFAULT_OUTPUT:
        ensure_empty_folder(output_folder)  # завжди очищаємо дефолтну
    else:
        output_folder.mkdir(exist_ok=True)

    print(f"Source folder: {source_folder}")
    print(f"Output folder: {output_folder}")

    # Step 4: Distribute files asynchronously
    await distribute_files(source_folder, output_folder)
    logging.info("File distribution completed.")

if __name__ == "__main__":
    asyncio.run(main())
    