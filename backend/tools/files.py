
import os
import shutil
import stat
from pathlib import Path
from datetime import datetime


class EzraFiles:

    def __init__(self):
        self.home = Path.home().resolve()
        self.max_results = 100

        self.allowed_directories = [
            self.home / "Desktop",
            self.home / "Documents",
            self.home / "Downloads",
            self.home / "Pictures",
            self.home / "Music",
            self.home / "Videos",
        ]

        self.aliases = {
            "desktop": self.home / "Desktop",
            "documents": self.home / "Documents",
            "downloads": self.home / "Downloads",
            "pictures": self.home / "Pictures",
            "music": self.home / "Music",
            "videos": self.home / "Videos",
        }

    def resolve_path(self, path):

        path = str(path).strip()

        if not path:
            raise ValueError("Path cannot be empty.")

        if path.lower() in self.aliases:
            resolved = self.aliases[path.lower()].resolve()
        else:
            candidate = Path(path).expanduser()

            if not candidate.is_absolute():
                candidate = self.home / candidate

            resolved = candidate.resolve()

        allowed = any(
            resolved.is_relative_to(directory)
            for directory in self.allowed_directories
        )

        if not allowed:
            raise PermissionError(
                "Access denied. Path is outside approved directories."
            )

        relative = resolved.relative_to(self.home)

        if any(part.startswith(".") for part in relative.parts):
            raise PermissionError(
                "Access to hidden files is restricted."
            )

        return resolved

    @staticmethod
    def error(message):
        return {
            "success": False,
            "message": str(message),
        }

    def list_directory(self, path):

        try:
            directory = self.resolve_path(path)

            if not directory.is_dir():
                return self.error("Directory not found.")

            items = []

            for item in directory.iterdir():

                if item.name.startswith(".") or item.is_symlink():
                    continue

                items.append({
                    "name": item.name,
                    "type": (
                        "folder" if item.is_dir()
                        else "file"
                    ),
                })

            items.sort(
                key=lambda item: (
                    item["type"] != "folder",
                    item["name"].lower(),
                )
            )

            return {
                "success": True,
                "directory": str(directory),
                "total_items": len(items),
                "items": items[:self.max_results],
                "truncated": len(items) > self.max_results,
            }

        except (OSError, ValueError) as error:
            return self.error(error)

    def create_folder(self, path):

        try:
            directory = self.resolve_path(path)

            directory.mkdir(
                parents=True,
                exist_ok=False,
            )

            return {
                "success": True,
                "path": str(directory),
                "message": "Folder created successfully.",
            }

        except (OSError, ValueError) as error:
            return self.error(error)

    def get_file_info(self, path):

        try:
            file = self.resolve_path(path)

            if not file.is_file():
                return self.error("File not found.")

            info = file.stat()

            return {
                "success": True,
                "name": file.name,
                "path": str(file),
                "extension": file.suffix,
                "size_bytes": info.st_size,
                "size_mib": round(
                    info.st_size / (1024 ** 2), 2
                ),
                "modified": datetime.fromtimestamp(
                    info.st_mtime
                ).isoformat(),
            }

        except (OSError, ValueError) as error:
            return self.error(error)

    def search_files(self, query, directory="documents"):

        try:
            root = self.resolve_path(directory)

            query = str(query).strip().lower()

            if not query:
                return self.error("Search query cannot be empty.")

            if not root.is_dir():
                return self.error("Directory not found.")

            results = []

            for current, folders, files in os.walk(
                root,
                followlinks=False,
            ):

                folders[:] = [
                    folder for folder in folders
                    if not folder.startswith(".")
                    and not (Path(current) / folder).is_symlink()
                ]

                for name in files:

                    if name.startswith("."):
                        continue

                    file = Path(current) / name

                    if file.is_symlink():
                        continue

                    if query in name.lower():

                        results.append(str(file))

                        if len(results) > self.max_results:
                            return {
                                "success": True,
                                "results": results[:self.max_results],
                                "truncated": True,
                            }

            return {
                "success": True,
                "results": results,
                "truncated": False,
            }

        except (OSError, ValueError) as error:
            return self.error(error)

    def copy_file(self, source, destination):

        try:
            source = self.resolve_path(source)
            destination = self.resolve_path(destination)

            if not source.is_file():
                return self.error("Source file not found.")

            if destination.is_dir():
                destination = self.resolve_path(
                    destination / source.name
                )

            if destination.exists():
                return self.error("Destination already exists.")

            if not destination.parent.is_dir():
                return self.error("Destination folder not found.")

            with source.open("rb") as input_file:
                with destination.open("xb") as output_file:
                    shutil.copyfileobj(
                        input_file,
                        output_file,
                    )

            return {
                "success": True,
                "source": str(source),
                "destination": str(destination),
                "message": "File copied successfully.",
            }

        except (OSError, ValueError) as error:
            return self.error(error)

    def move_file(self, source, destination):

        try:
            source = self.resolve_path(source)
            destination = self.resolve_path(destination)

            if not source.is_file():
                return self.error("Source file not found.")

            if destination.is_dir():
                destination = self.resolve_path(
                    destination / source.name
                )

            if destination.exists():
                return self.error("Destination already exists.")

            if not destination.parent.is_dir():
                return self.error("Destination folder not found.")

            if not stat.S_ISREG(source.stat().st_mode):
                return self.error("Only regular files are supported.")

            # Create a hard link without overwriting an existing file.
            # Remove the original only after the link succeeds.
            os.link(source, destination)
            source.unlink()

            return {
                "success": True,
                "destination": str(destination),
                "message": "File moved successfully.",
            }

        except (OSError, ValueError) as error:
            return self.error(error)

    def rename_file(self, path, new_name):

        try:
            source = self.resolve_path(path)

            new_name = str(new_name).strip()

            if (
                not new_name
                or new_name in {".", ".."}
                or "/" in new_name
                or "\\" in new_name
                or new_name.startswith(".")
            ):
                return self.error("Invalid file name.")

            destination = source.parent / new_name

            return self.move_file(source, destination)

        except (OSError, ValueError) as error:
            return self.error(error)
