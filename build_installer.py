"""Build a per-user Windows MSI from the tested portable release (Windows Python 3.11)."""

import msilib as msi
from msilib import schema, sequence
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
NAME = "House of Dragons"
DIST = ROOT / "dist"
UPGRADE = "{64F8A6A9-BC2D-48E5-B62C-33D4E17E28B7}"


def package(source, output):
    db = msi.init_database(str(output), schema, NAME, msi.gen_uuid(), "1.0.0", NAME)
    summary = db.GetSummaryInformation(2)
    summary.SetProperty(msi.PID_WORDCOUNT, 10)  # Compressed, no elevation needed
    summary.Persist()
    msi.add_data(
        db,
        "Property",
        [
            ("UpgradeCode", UPGRADE),
            ("SecureCustomProperties", "OLDPRODUCTS"),
            ("ARPPRODUCTICON", "Dragon.ico"),
        ],
    )
    msi.add_data(
        db, "Upgrade", [(UPGRADE, None, "1.0.0", None, 512, None, "OLDPRODUCTS")]
    )
    actions = [
        (action, condition, 1501 if action == "RemoveExistingProducts" else order)
        for action, condition, order in sequence.InstallExecuteSequence
    ]
    msi.add_data(db, "InstallExecuteSequence", actions)
    msi.add_data(db, "AdminExecuteSequence", sequence.AdminExecuteSequence)
    msi.add_data(
        db, "Icon", [("Dragon.ico", msi.Binary(str(ROOT / "data" / "dragon.ico")))]
    )
    cab = msi.CAB("game.cab")
    root = msi.Directory(db, cab, None, str(source), "TARGETDIR", "SourceDir")
    local = msi.Directory(db, cab, root, "", "LocalAppDataFolder", ".")
    msi.Directory(db, cab, root, "", "DesktopFolder", ".")
    msi.Directory(db, cab, root, "", "ProgramMenuFolder", ".")
    install = msi.Directory(
        db, cab, local, "", "INSTALLDIR", "DRAGONS|House of Dragons"
    )
    feature = msi.Feature(db, "Game", NAME, NAME, 1)
    dirs = {source: install}
    for path in sorted(source.rglob("*")):
        parent = dirs[path.parent]
        if path.is_dir():
            dirs[path] = msi.Directory(
                db,
                cab,
                parent,
                path.name,
                f"Dir{len(dirs)}",
                parent.make_short(path.name) + "|" + path.name,
            )
            continue
        if not parent.component:
            parent.start_component(feature=feature, flags=0, keyfile=path.name)
        file_id = parent.add_file(path.name)
        if path == source / (NAME + ".exe"):
            for dest in ("DesktopFolder", "ProgramMenuFolder"):
                msi.add_data(
                    db,
                    "Shortcut",
                    [
                        (
                            dest + "Link",
                            dest,
                            "DRAGONS|House of Dragons",
                            parent.component,
                            f"[#{file_id}]",
                            None,
                            NAME,
                            None,
                            "Dragon.ico",
                            0,
                            1,
                            "INSTALLDIR",
                        )
                    ],
                )
    cab.commit(db)
    db.Commit()


if __name__ == "__main__":
    with TemporaryDirectory(dir=DIST) as work:
        with ZipFile(DIST / (NAME + ".zip")) as archive:
            archive.extractall(work)
        installer = Path(work) / (NAME + " Setup.msi")
        package(Path(work) / NAME, installer)
        print(installer.replace(DIST / installer.name))
