#!/usr/bin/env python3
"""Build architecture-independent release packages without installing them."""
from pathlib import Path
import gzip
import hashlib
import shutil
import stat
import subprocess
import tarfile
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / 'release'
NAME = 'netskydiver-glass-xfce'
VERSION = '1.1.0'
DESCRIPTION = 'NetSkyDiver Glass XFCE theme with icons, wallpapers and panel layout'
ARCH_DEPS = ['python', 'python-gobject', 'python-pillow', 'xfconf', 'xfce4-panel', 'xfce4-settings', 'xfdesktop', 'gtk3', 'fontconfig', 'adwaita-icon-theme']
DEB_DEPS = 'python3, python3-gi, python3-pil, gir1.2-gtk-3.0, gtk-update-icon-cache, xfconf, xfce4-panel, xfce4-settings, xfdesktop4, libgtk-3-0, fontconfig, adwaita-icon-theme'


def run(*args):
    subprocess.run(args, check=True)


def source_archive():
    archive = RELEASE / f'{NAME}-{VERSION}.tar.gz'
    with tarfile.open(archive, 'w:gz') as tar:
        for path in sorted(ROOT.rglob('*')):
            relative = path.relative_to(ROOT)
            if any(part in ('release', '__pycache__', '.git') for part in relative.parts):
                continue
            if path.is_file():
                tar.add(path, arcname=f'{NAME}-{VERSION}/{relative}', recursive=False)
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    pkgbuild = (ROOT / 'packaging/PKGBUILD').read_text().replace("sha256sums=('SKIP')", f"sha256sums=('{checksum}')")
    (RELEASE / 'PKGBUILD').write_text(pkgbuild)
    shutil.copy2(ROOT / 'packaging/netskydiver-glass-xfce.SlackBuild', RELEASE)
    return archive


def stage(target):
    target.mkdir()
    run('bash', str(ROOT / 'packaging/stage.sh'), str(target))


def deb_package(target):
    stage(target)
    fonts = target / 'usr/share/fonts/truetype/netskydiver-glass-xfce'
    fonts.parent.mkdir(parents=True, exist_ok=True)
    (target / 'usr/share/fonts/TTF/NetSkyDiver-Glass-XFCE').rename(fonts)
    (target / 'usr/share/fonts/TTF').rmdir()
    doc = target / 'usr/share/doc/netskydiver-glass-xfce'
    (doc / 'copyright').write_text((ROOT / 'LICENSE').read_text() + '\n\nBundled fonts:\n' + (ROOT / 'fonts/OFL.txt').read_text())
    metadata = target / 'DEBIAN'
    metadata.mkdir()
    size = sum(path.stat().st_size for path in target.rglob('*') if path.is_file())
    (metadata / 'control').write_text(
        f'Package: {NAME}\nVersion: {VERSION}-1\nArchitecture: all\n'
        f'Maintainer: NetSkyDiver\nSection: utils\nPriority: optional\n'
        f'Installed-Size: {(size + 1023) // 1024}\nDepends: {DEB_DEPS}\n'
        f'Description: {DESCRIPTION}\n XFCE blue glass appearance, icons, original wallpapers and a portable panel profile.\n')
    run('dpkg-deb', '--root-owner-group', '--build', str(target), str(RELEASE / f'{NAME}_{VERSION}-1_all.deb'))


def arch_package(target):
    stage(target)
    entries = sorted(target.rglob('*'))
    size = sum(path.stat().st_size for path in entries if path.is_file())
    fields = [f'pkgname = {NAME}', f'pkgbase = {NAME}', f'pkgver = {VERSION}-1',
              f'pkgdesc = {DESCRIPTION}', f'builddate = {int(time.time())}',
              'packager = NetSkyDiver', f'size = {size}', 'arch = any',
              'license = MIT', 'license = OFL-1.1', 'xdata = pkgtype=pkg']
    fields.extend(f'depend = {dependency}' for dependency in ARCH_DEPS)
    (target / '.PKGINFO').write_text('\n'.join(fields) + '\n')
    entries.append(target / '.PKGINFO')
    mtree = ['#mtree']
    for path in sorted(entries):
        relative = './' + path.relative_to(target).as_posix()
        info = path.stat()
        mode = stat.S_IMODE(info.st_mode)
        line = f'{relative} uid=0 gid=0 mode={mode:o} time={int(info.st_mtime)}.0'
        if path.is_dir():
            line += ' type=dir'
        else:
            data = path.read_bytes()
            line += f' type=file size={len(data)} md5digest={hashlib.md5(data).hexdigest()} sha256digest={hashlib.sha256(data).hexdigest()}'
        mtree.append(line)
    with gzip.open(target / '.MTREE', 'wt') as file:
        file.write('\n'.join(mtree) + '\n')
    run('tar', '--sort=name', '--owner=0', '--group=0', '--numeric-owner', '-I', 'zstd -19', '-cf',
        str(RELEASE / f'{NAME}-{VERSION}-1-any.pkg.tar.zst'), '-C', str(target), '.PKGINFO', '.MTREE', 'usr')


def slack_package(target):
    stage(target)
    (target / 'install').mkdir()
    shutil.copy2(ROOT / 'packaging/slack-desc', target / 'install/slack-desc')
    run('tar', '--sort=name', '--owner=0', '--group=0', '--numeric-owner', '-cJf',
        str(RELEASE / f'{NAME}-{VERSION}-noarch-1_netsky.txz'), '-C', str(target), '.')


if __name__ == '__main__':
    RELEASE.mkdir(exist_ok=True)
    source_archive()
    with tempfile.TemporaryDirectory(prefix='netskydiver-build-') as tmp:
        deb_package(Path(tmp) / 'deb')
        arch_package(Path(tmp) / 'arch')
        slack_package(Path(tmp) / 'slack')
    with (RELEASE / 'SHA256SUMS').open('w') as checksums:
        for path in sorted(RELEASE.iterdir()):
            if path.is_file() and path.name != 'SHA256SUMS':
                checksums.write(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n')
