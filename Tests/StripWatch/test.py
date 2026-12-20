import os
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "Tools" / "strip-watch.sh"


with tempfile.TemporaryDirectory() as tmp:
    tmp_dir = Path(tmp)
    source = tmp_dir / "Payload" / "Spotify.app"
    decoy = tmp_dir / "Payload" / "AAAOther.app"
    standalone_watch = tmp_dir / "Payload" / "Watch.app"
    placeholder = source / "com.apple.WatchPlaceholder" / "WatchApp.app" / "PlugIns" / "WatchIntentsExtension.appex"
    nested_watch = decoy / "PlugIns" / "Widget.watchkitapp"
    normal = source / "PlugIns" / "OpenSpotifySafariExtension.appex"
    placeholder.mkdir(parents=True)
    normal.mkdir(parents=True)
    decoy.mkdir(parents=True)
    standalone_watch.mkdir(parents=True)
    nested_watch.mkdir(parents=True)
    (decoy / "Executable").write_bytes(b"decoy")
    (standalone_watch / "Executable").write_bytes(b"watch")
    swift_support = tmp_dir / "SwiftSupport"
    swift_support.mkdir(parents=True)
    (swift_support / "SwiftSupport.dylib").write_bytes(b"swift")
    (swift_support / "SwiftSupportLink.dylib").symlink_to("SwiftSupport.dylib")
    (placeholder / "Executable").write_bytes(b"placeholder")
    (normal / "Executable").write_bytes(b"extension")
    (source / "Info.plist").write_bytes(b"info")

    ipa = tmp_dir / "test.ipa"
    subprocess.run(["zip", "-qyr", str(ipa), "."], cwd=tmp_dir, check=True)

    subprocess.run([SCRIPT, ipa], check=True)

    with zipfile.ZipFile(ipa) as archive:
        names = set(archive.namelist())
        assert "Payload/Spotify.app/com.apple.WatchPlaceholder/" not in names
        assert not any("WatchPlaceholder" in name or "/WatchApp.app/" in name for name in names)
        assert not any(name.startswith("Payload/Watch.app/") for name in names)
        assert not any(".watchkitapp/" in name for name in names)
        assert "Payload/Spotify.app/PlugIns/OpenSpotifySafariExtension.appex/Executable" in names
        assert "SwiftSupport/SwiftSupport.dylib" in names
        assert "Payload/AAAOther.app/Executable" in names
        link = archive.getinfo("SwiftSupport/SwiftSupportLink.dylib")
        assert stat.S_ISLNK(link.external_attr >> 16)
