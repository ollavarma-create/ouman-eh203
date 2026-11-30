"""Stage documentation and dependency notices alongside a Nuitka distribution."""
from importlib.metadata import distribution
from pathlib import Path
import shutil
import sys
import subprocess

def stage_package_metadata(package, target):
    """Preserve installed metadata without reserializing email headers."""
    metadata = package.read_text('METADATA')
    if metadata is None:
        metadata = package.read_text('PKG-INFO')
    if metadata is None:
        raise RuntimeError(f'Missing distribution metadata for {target.name}')
    (target / 'metadata.txt').write_text(metadata, encoding='utf-8')


def main():
    root=Path(__file__).resolve().parents[1]
    dist=Path(sys.argv[1]).resolve()
    if not dist.is_dir():
        raise SystemExit('Missing standalone distribution')
    docs=dist/'documentation'
    docs.mkdir(exist_ok=True)
    # Preserve relative Markdown links in the offline documentation.
    for path in ('README.md','LICENSE'):
        shutil.copy2(root/path,docs/path)
    for path in (root/'docs').glob('*.md'):
        output=docs/'docs'/path.name
        output.parent.mkdir(exist_ok=True)
        shutil.copy2(path,output)
    shutil.copy2(root/'packaging/THIRD_PARTY.md',docs/'THIRD_PARTY.md')
    licenses=docs/'licenses'
    licenses.mkdir(exist_ok=True)
    for name in ('PySide6','PySide6-Essentials','PySide6-Addons','shiboken6','pyserial','Nuitka'):
        package=distribution(name)
        target=licenses/name
        target.mkdir(exist_ok=True)
        stage_package_metadata(package, target)
        for entry in package.files or ():
            parts=tuple(p.lower() for p in entry.parts)
            if ('licenses' in parts or entry.name.lower().startswith(('license','copying','notice'))) and not entry.is_absolute():
                source=Path(package.locate_file(entry))
                if source.is_file():
                    relative=Path(*entry.parts)
                    if '..' in relative.parts:
                        continue
                    output=target/relative
                    output.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(source,output)
    for path in (Path(sys.base_prefix)/'LICENSE.txt',Path(sys.base_prefix)/'LICENSE'):
        if path.is_file():
            shutil.copy2(path,licenses/'Python-LICENSE.txt')
            break
    (docs/'build-dependencies.txt').write_text(
        subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True),encoding='utf-8')


if __name__ == '__main__':
    main()
