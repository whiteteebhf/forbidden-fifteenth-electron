"""Reassemble the versioned ZIP from the verified release files.

Run from any directory with Python 3.12. The output is under build/ next
to this script. No source or manifest is changed, and no unlisted file
is packaged. This checks consistency with a manifest you have already trusted.
"""

import re
import stat
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
BASENAME = "forbidden-fifteenth-electron-v1.0.0"
STAMP = (2026, 12, 31, 12, 0, 0)


def inventory():
    contents = (ROOT / "SHA256SUMS").read_bytes()
    files = {"SHA256SUMS": contents}
    for row in contents.decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9_./-]+)", row)
        if match is None:
            raise ValueError("Invalid entry in SHA256SUMS")
        digest, name = match.groups()
        path = PurePosixPath(name)
        if (
            name in files
            or path.is_absolute()
            or ".." in path.parts
            or path.as_posix() != name
            or not path.parts
        ):
            raise ValueError(f"Invalid or duplicate path: {name}")
        source = ROOT / path
        if source.resolve() != source or not source.is_file():
            raise ValueError(f"Expected a regular file: {name}")
        data = source.read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {name}")
        files[name] = data
    if files.get("repack.py") != Path(__file__).read_bytes():
        raise ValueError("This script is absent from the release manifest")
    return files


def main():
    files = inventory()
    output = ROOT / "build"
    output.mkdir(exist_ok=True)
    if output.is_symlink():
        raise ValueError("Expected a local build directory")
    with TemporaryDirectory(dir=output) as tmp:
        archive = Path(tmp) / (BASENAME + ".zip")
        with ZipFile(archive, "w") as package:
            for name, data in sorted(files.items()):
                info = ZipInfo(f"{BASENAME}/{name}", STAMP)
                info.create_system = 3
                mode = 0o755 if name.endswith(".sh") or name == "check_release.py" else 0o644
                info.external_attr = (stat.S_IFREG | mode) << 16
                package.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(archive) as package:
            if len(package.namelist()) != len(files) or package.testzip() is not None:
                raise ValueError("Invalid archive")
            for name, data in files.items():
                if package.read(f"{BASENAME}/{name}") != data:
                    raise ValueError(f"Archive mismatch: {name}")
        checksum = sha256(archive.read_bytes()).hexdigest() + "  " + archive.name
        receipt = archive.with_suffix(".zip.sha256")
        receipt.write_bytes((checksum + "\n").encode("ascii"))
        for item in (archive, receipt):
            dest = output / item.name
            if dest.is_symlink() or (dest.exists() and item.read_bytes() != dest.read_bytes()):
                raise FileExistsError(f"Refusing to overwrite {dest}")
        for item in (archive, receipt):
            dest = output / item.name
            if not dest.exists():
                item.rename(dest)
    print(f"Verified {len(files) - 1} files and packaged them with SHA256SUMS in build/")
    print(checksum)


if __name__ == "__main__":
    main()
