#!/usr/bin/env python3
"""Generate a glass overlay from the icons installed on this computer."""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import base64
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gio,GdkPixbuf
from PIL import Image,ImageDraw,ImageFilter

NAME = 'NetSkyDiver-Glass-XFCE'
OVERLAY = NAME + '-Menu'
DATA = Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')
STATE = Path(os.environ.get('XDG_STATE_HOME') or Path.home()/'.local/state') / 'netskydiver-glass-xfce'
root = DATA / 'icons' / OVERLAY
local = DATA / 'applications'
manifest = STATE / 'menu-overrides.json'
sizes_hq = [256, 128, 96, 64, 48]
sizes_lq = [32, 24, 22, 16]
sizes = sizes_hq + sizes_lq
source = Gtk.IconTheme.new(); source.set_custom_theme('breeze-dark')
fallback = Gtk.IconTheme.new(); fallback.set_custom_theme('Adwaita')
base_theme = Gtk.IconTheme.new(); base_theme.set_custom_theme(NAME)
created = set()
_gtk_lock = threading.Lock()
_created_lock = threading.Lock()
SHADOW_LUT = [round(p * 0.7) for p in range(256)]

def gradient(stops):
    row=Image.new('RGBA',(1,256))
    for (a,c),(b,d) in zip(stops,stops[1:]):
        for y in range(a,b+1):
            t=(y-a)/max(1,b-a)
            row.putpixel((0,y),tuple(round(i+(j-i)*t) for i,j in zip(c,d)))
    return row.resize((256,256))

def glass_plate():
    base=Image.new('RGBA',(256,256)); draw=ImageDraw.Draw(base)
    draw.rounded_rectangle((13,9,242,241),radius=49,fill=(113,174,208,255),outline=(189,231,250,255),width=4)
    draw.rounded_rectangle((19,15,236,235),radius=43,fill=(25,58,87,255),outline=(72,133,173,255),width=3)
    mask=Image.new('L',(256,256)); ImageDraw.Draw(mask).rounded_rectangle((23,19,232,231),radius=39,fill=255)
    colors=gradient([(0,(139,184,212,255)),(122,(51,94,129,255)),(124,(20,47,78,255)),(219,(6,24,46,255)),(255,(25,60,87,255))])
    base.paste(colors,(0,0),mask)
    ImageDraw.Draw(base).line((54,17,200,17),fill=(234,249,255,255),width=3)
    return base
plate=glass_plate()

def render(name, path=None):
    if not name or Path(name).name != name:
        return False
    with _gtk_lock:
        original = base_theme.lookup_icon(name, 256, 0)
        if original and original.get_filename() and f'/{NAME}/' in original.get_filename():
            return True
        if (root / '256x256/apps' / f'{name}.png').exists():
            return True
        if not path:
            info = source.lookup_icon(name, 192, Gtk.IconLookupFlags.FORCE_SIZE)
            if not info:
                info = fallback.lookup_icon(name, 192, Gtk.IconLookupFlags.FORCE_SIZE)
            if not info:
                return False
            path = info.get_filename()
    if not path or not Path(path).exists():
        return False
    try:
        if str(path).lower().endswith(('.svg', '.xpm')):
            with _gtk_lock:
                pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 192, 192, True)
                mode = 'RGBA' if pix.get_has_alpha() else 'RGB'
                icon = Image.frombytes(mode, (pix.get_width(), pix.get_height()), pix.get_pixels(), 'raw', mode, pix.get_rowstride()).convert('RGBA')
        else:
            icon = Image.open(path).convert('RGBA')
        bbox = icon.getbbox()
        if not bbox:
            return False
        icon = icon.crop(bbox)
        ratio = 164 / max(icon.size)
        icon = icon.resize(tuple(max(1, round(n*ratio)) for n in icon.size), Image.Resampling.LANCZOS)
        x = (256 - icon.width) // 2
        y = (256 - icon.height) // 2
        mask = Image.new('L', (256, 256))
        mask.paste(icon.getchannel('A'), (x, y+5))
        shadow = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
        shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(4)).point(SHADOW_LUT))
        result = Image.alpha_composite(plate, shadow)
        result.alpha_composite(icon, (x, y))
        for size in sizes_hq:
            result.resize((size, size), Image.Resampling.LANCZOS).save(root / f'{size}x{size}/apps/{name}.png')
        for size in sizes_lq:
            result.resize((size, size), Image.Resampling.BILINEAR).save(root / f'{size}x{size}/apps/{name}.png')
        del icon, mask, shadow, result
        with _created_lock:
            created.add(name)
        return True
    except Exception as e:
        print('ERROR', name, str(e))
        return False


def encode(data):
    return base64.b64encode(data).decode('ascii')


def write_manifest(entries):
    STATE.mkdir(parents=True, exist_ok=True)
    tmp = manifest.with_suffix('.tmp')
    tmp.write_text(json.dumps(entries, indent=2))
    tmp.replace(manifest)


def restore_overrides():
    if not manifest.exists():
        return
    entries = json.loads(manifest.read_text())
    remaining = {}
    for name, entry in entries.items():
        target = local / name
        if target.exists() and encode(target.read_bytes()) != entry['generated']:
            print(f'Preserving modified desktop entry: {target}')
            remaining[name] = entry
            continue
        if entry['original'] is None:
            target.unlink(missing_ok=True)
        else:
            target.write_bytes(base64.b64decode(entry['original']))
    if remaining:
        write_manifest(remaining)
    else:
        manifest.unlink()


def _icon_available(name):
    return (root / '256x256/apps' / f'{name}.png').exists()


def generate():
    root.mkdir(parents=True, exist_ok=True)
    dirs = [f'{size}x{size}/apps' for size in sizes]
    sections = ['[Icon Theme]', 'Name=NetSkyDiver Glass XFCE (full menu)',
                f'Inherits={NAME},breeze-dark,Adwaita,hicolor', 'Directories=' + ','.join(dirs)]
    for size, directory in zip(sizes, dirs):
        (root / directory).mkdir(parents=True, exist_ok=True)
        sections.extend(['', f'[{directory}]', f'Size={size}', 'Context=Applications', 'Type=Fixed'])
    (root / 'index.theme').write_text('\n'.join(sections) + '\n')

    render_tasks = []

    for directory in (os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share').split(':'):
        for entry in (Path(directory) / 'desktop-directories').glob('*.directory'):
            match = re.search(r'^Icon=(.+)$', entry.read_text(), re.M)
            if match:
                icon_name = match[1]
                stem = Path(icon_name).stem if Path(icon_name).suffix.lower() in ('.png', '.svg', '.xpm') else icon_name
                render_tasks.append((stem, None))

    for name in ['system-log-out', 'system-shutdown', 'system-lock-screen', 'preferences-system',
                 'application-exit', 'xfce4-settings-manager', 'org.xfce.settings.manager',
                 'system-run', 'help-browser', 'applications-other', 'application-x-executable']:
        render_tasks.append((name, None))

    entries = json.loads(manifest.read_text()) if manifest.exists() else {}
    local.mkdir(parents=True, exist_ok=True)

    # Resolve generic fallback icon path (Gtk: main thread only)
    with _gtk_lock:
        _gen = source.lookup_icon('application-x-executable', 192, 0) or \
               fallback.lookup_icon('application-x-executable', 192, 0)
        generic_path = _gen.get_filename() if _gen else None

    # Collect app tasks (Gio/Gtk calls: main thread only)
    # app_tasks entries: ('path', app_id, app_filename, icon_name)
    #                 or ('themed', app_id, app_filename, [icon_names])
    app_tasks = []
    for app in Gio.AppInfo.get_all():
        if not app.should_show() or not app.get_filename():
            continue
        icon = app.get_icon()
        raw = icon.to_string() if icon else ''
        if raw.startswith('/') or not raw:
            app_id = app.get_id()
            if not app_id or Path(app_id).name != app_id or app_id in entries:
                continue
            name = 'netsky-menu-' + re.sub(r'[^A-Za-z0-9._-]', '-', app_id.removesuffix('.desktop'))
            if 'android-studio' in name:
                name = 'netsky-glass-android-studio'
            if not raw:
                name = 'application-x-executable'
            render_tasks.append((name, raw or None))
            app_tasks.append(('path', app_id, app.get_filename(), name))
        else:
            names = icon.get_names() if isinstance(icon, Gio.ThemedIcon) else [raw]
            for n in names:
                render_tasks.append((n, None))
            app_tasks.append(('themed', app.get_id(), app.get_filename(), names))

    # Render all icons in parallel (PIL runs concurrently; Gtk calls are locked inside render())
    max_workers = min(8, os.cpu_count() or 4)
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(render, name, path): (name, path) for name, path in render_tasks}
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                name, _ = futures[future]
                print('ERROR', name, str(e))

    # Apply fallback for themed icons that resolved to nothing (Gtk: sequential)
    for task in app_tasks:
        if task[0] == 'themed':
            _, _app_id, _app_filename, names = task
            if generic_path and not any(_icon_available(n) for n in names):
                render(names[0], generic_path)

    # Write desktop entries for path-icon apps that got a new icon (batch, then one manifest write)
    new_entries = {}
    for task in app_tasks:
        if task[0] != 'path':
            continue
        _, app_id, app_filename, name = task
        if not _icon_available(name):
            continue
        target = local / app_id
        original_text = Path(app_filename).read_text()
        if re.search(r'^Icon=.*$', original_text, re.M):
            new_text = re.sub(r'^Icon=.*$', f'Icon={name}', original_text, count=1, flags=re.M)
        else:
            new_text = original_text.replace('[Desktop Entry]', '[Desktop Entry]\nIcon=' + name, 1)
        if new_text == original_text:
            continue
        new_entries[app_id] = {
            'original': encode(target.read_bytes()) if target.exists() else None,
            'generated': encode(new_text.encode()),
        }
        target.write_text(new_text)

    if new_entries:
        entries.update(new_entries)
        write_manifest(entries)

    subprocess.run(['gtk-update-icon-cache', '-f', str(root)], check=True)
    print(f'Generated {len(created)} glass icons.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore', action='store_true')
    args = parser.parse_args()
    if args.restore:
        restore_overrides()
    else:
        generate()
