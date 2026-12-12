"""Verified, optional desktop updates; user assets and saves stay in place.

Updated runtimes live in the user's data directory. The original executable
remains a launcher, so replacing a running Windows executable is unnecessary.
No update is installed without the player accepting the startup prompt.
"""
from datetime import datetime, timezone
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = 'lozza/nemos-reef-revival'
API = f'https://api.github.com/repos/{REPOSITORY}/releases?per_page=100'
METADATA = 'desktop-update-info.json'
ASSETS = {'windows-x64': 'NemosReef-Windows-x64.zip',
          'linux-x86_64': 'NemosReef-Linux-x86_64.tar.gz'}
EXECUTABLES = {'windows-x64': 'NemosReef.exe', 'linux-x86_64': 'NemosReef'}
MAX_DOWNLOAD = 256 * 1024 * 1024
MAX_UNPACKED = 1024 * 1024 * 1024
MAX_FILES = 20000
PRIVATE_SUFFIXES = {'.apk', '.mp3', '.ogg', '.db', '.sqlite', '.sqlite3', '.log'}
PRIVATE_DIRECTORIES = {'server-data', 'client-data', 'work', 'backups'}


class UpdateError(ValueError):
    pass


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def timestamp(value):
    try:
        result = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if result.tzinfo is None:
            raise ValueError()
        return result.timestamp()
    except (AttributeError, TypeError, ValueError):
        raise UpdateError('Invalid release date') from None


def platform_key():
    if platform.machine().lower() not in ('amd64', 'x86_64'):
        return None
    return {'win32': 'windows-x64', 'linux': 'linux-x86_64'}.get(sys.platform)


def write_update_info(bundle, platform_name, tag, source_ref=''):
    """Called by release packagers, not inferred from the other OS's latest tag."""
    prefix = 'windows-' if platform_name == 'windows-x64' else 'linux-'
    if platform_name not in ASSETS or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,99}', tag or '') or not tag.startswith(prefix):
        raise UpdateError('A matching platform release tag is required')
    result = {'schema': 1, 'repository': REPOSITORY, 'platform': platform_name,
              'tag': tag, 'built_at': utc_now(), 'source_ref': source_ref}
    atomic_json(Path(bundle) / METADATA, result)
    return result


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    with temporary.open('w', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def read_info(bundle):
    info = read_json(Path(bundle) / METADATA)
    if info.get('schema') != 1 or info.get('repository') != REPOSITORY or info.get('platform') not in ASSETS:
        raise UpdateError('Unsupported desktop update metadata')
    timestamp(info.get('built_at'))
    if not isinstance(info.get('tag'), str):
        raise UpdateError('Missing desktop version')
    return info


def select_release(releases, current):
    """Both OSes ship prereleases; GitHub's /latest endpoint is unsuitable."""
    current_time = timestamp(current['built_at'])
    for release in releases:
        if release.get('tag_name') == current['tag'] and not release.get('draft'):
            current_time = timestamp(release.get('published_at'))
            break
    prefix = 'windows-' if current['platform'] == 'windows-x64' else 'linux-'
    choices = []
    for release in releases:
        tag = release.get('tag_name', '')
        if release.get('draft') or not isinstance(tag, str) or not tag.startswith(prefix) or tag == current['tag']:
            continue
        try:
            published = timestamp(release.get('published_at'))
        except UpdateError:
            continue
        if published <= current_time:
            continue
        for asset in release.get('assets', []):
            digest = asset.get('digest', '')
            if asset.get('name') != ASSETS[current['platform']] or not isinstance(digest, str) or not re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
                continue
            size = asset.get('size')
            if not isinstance(size, int) or not 0 < size <= MAX_DOWNLOAD:
                continue
            url = asset.get('browser_download_url', '')
            parsed = urllib.parse.urlsplit(url)
            if parsed.scheme != 'https' or parsed.netloc != 'github.com' or not parsed.path.startswith(f'/{REPOSITORY}/releases/download/'):
                continue
            choices.append((published, {'tag': tag, 'published_at': release['published_at'],
                'platform': current['platform'], 'asset_id': asset.get('id'), 'size': size,
                'sha256': digest[7:], 'url': url}))
    return max(choices, key=lambda entry: entry[0])[1] if choices else None


class SafeRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlsplit(newurl)
        if parsed.scheme != 'https' or parsed.hostname not in {
            'github.com', 'api.github.com', 'release-assets.githubusercontent.com',
            'objects.githubusercontent.com', 'github-releases.githubusercontent.com'}:
            raise UpdateError('Unexpected release download destination')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_url(url, timeout):
    request = urllib.request.Request(url, headers={
        'User-Agent': 'NemosReefRevival-Desktop-Updater/1',
        'Accept': 'application/vnd.github+json' if url == API else 'application/octet-stream'})
    return urllib.request.build_opener(SafeRedirects()).open(request, timeout=timeout)


def fetch_releases():
    with open_url(API, 3) as response:
        body = response.read(4 * 1024 * 1024 + 1)
    if len(body) > 4 * 1024 * 1024:
        raise UpdateError('Release list is too large')
    result = json.loads(body)
    if not isinstance(result, list):
        raise UpdateError('Invalid release list')
    return result


def download(candidate, destination, progress=lambda done, total: None):
    digest = hashlib.sha256()
    count = 0
    with open_url(candidate['url'], 15) as source, Path(destination).open('xb') as output:
        while chunk := source.read(256 * 1024):
            count += len(chunk)
            if count > candidate['size'] or count > MAX_DOWNLOAD:
                raise UpdateError('Release download exceeded its expected size')
            digest.update(chunk)
            output.write(chunk)
            progress(count, candidate['size'])
    if count != candidate['size'] or digest.hexdigest() != candidate['sha256']:
        raise UpdateError('Release download failed its SHA-256 check')


def member_path(name):
    # Check Windows syntax even on Linux: archives must be portable and must
    # never contain game assets, databases or writable state.
    path = PurePosixPath(name)
    if not name or '\\' in name or ':' in name or path.is_absolute() or '..' in path.parts or not path.parts or path.parts[0] != 'NemosReef':
        raise UpdateError('Unsafe release archive path')
    if any(part.lower() in PRIVATE_DIRECTORIES for part in path.parts) or path.suffix.lower() in PRIVATE_SUFFIXES:
        raise UpdateError('Release archive contains game files or save data')
    reserved = {'con', 'prn', 'aux', 'nul'} | {f'{prefix}{i}' for prefix in ('com', 'lpt') for i in range(1, 10)}
    if any(part.endswith((' ', '.')) or any(ord(c) < 32 for c in part) or
           part.split('.')[0].lower() in reserved for part in path.parts):
        raise UpdateError('Unsupported release filename')
    return path


@contextmanager
def runtime_archive(archive, platform_name):
    # Validation can raise before extraction begins. Always close the archive
    # first, including on Windows where an open ZIP prevents stage cleanup.
    with (zipfile.ZipFile(archive) if platform_name == 'windows-x64' else tarfile.open(archive, 'r:gz')) as source:
        records = []
        if platform_name == 'windows-x64':
            for item in source.infolist():
                if stat.S_ISLNK(item.external_attr >> 16):
                    raise UpdateError('Windows release cannot contain symbolic links')
                records.append((member_path(item.filename), item.file_size, 'dir' if item.is_dir() else 'file', item))
        else:
            for item in source.getmembers():
                kind = 'dir' if item.isdir() else 'file' if item.isfile() else 'link' if item.issym() else None
                if kind is None:
                    raise UpdateError('Unsupported release archive entry')
                records.append((member_path(item.name), item.size, kind, item))
        yield source, records


def extract_runtime(archive, destination, platform_name):
    """Extract without following archive links or writing outside a fresh stage."""
    destination = Path(destination)
    destination.mkdir(exist_ok=False)
    with runtime_archive(archive, platform_name) as (source, records):
        if len(records) > MAX_FILES or sum(r[1] for r in records) > MAX_UNPACKED:
            raise UpdateError('Release archive exceeded extraction limits')
        seen, links = set(), set()
        for path, size, kind, item in records:
            key = str(path).casefold() if platform_name == 'windows-x64' else str(path)
            if key in seen:
                raise UpdateError('Duplicate release archive path')
            seen.add(key)
            if kind == 'link':
                links.add(path)
        for path, _, kind, item in records:
            if any(parent in links for parent in path.parents):
                raise UpdateError('Release file traverses a symbolic link')
            target = destination.joinpath(*path.parts)
            if kind == 'dir':
                target.mkdir(parents=True, exist_ok=True)
            elif kind == 'file':
                target.parent.mkdir(parents=True, exist_ok=True)
                reader = source.open(item) if platform_name == 'windows-x64' else source.extractfile(item)
                with reader, target.open('xb') as output:
                    shutil.copyfileobj(reader, output)
                if platform_name != 'windows-x64':
                    target.chmod(item.mode & 0o755)
        for path, _, kind, item in records:
            if kind != 'link':
                continue
            target = destination.joinpath(*path.parts)
            link = PurePosixPath(item.linkname)
            if link.is_absolute() or '\\' in item.linkname or ':' in item.linkname:
                raise UpdateError('Unsafe release symbolic link')
            resolved = (target.parent / item.linkname).resolve()
            if not resolved.is_relative_to((destination / 'NemosReef').resolve()):
                raise UpdateError('Release symbolic link escapes the runtime')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(item.linkname)
    return destination / 'NemosReef'


def stage_update(candidate, cache, progress=lambda done, total: None):
    cache = Path(cache).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    versions = cache / 'versions'
    versions.mkdir(exist_ok=True)
    # Digest-derived folder names never use arbitrary tag/path text.
    identity = candidate['sha256']
    final = versions / identity
    if final.exists():
        raise UpdateError('This runtime is already staged; check the update cache')
    with tempfile.TemporaryDirectory(prefix='stage-', dir=cache) as folder:
        folder = Path(folder).resolve()
        if folder.parent != cache:
            raise UpdateError('Invalid update staging directory')
        archive = folder / 'download'
        download(candidate, archive, progress)
        bundle = extract_runtime(archive, folder / 'unpacked', candidate['platform'])
        info = read_info(bundle)
        if info['tag'] != candidate['tag'] or info['platform'] != candidate['platform']:
            raise UpdateError('Release metadata does not match its GitHub release')
        executable = bundle / EXECUTABLES[candidate['platform']]
        if not executable.is_file() or executable.is_symlink():
            raise UpdateError('Release executable is missing')
        receipt = {**candidate, 'identity': identity, 'built_at': info['built_at'],
                   'executable_sha256': hashlib.sha256(executable.read_bytes()).hexdigest()}
        receipt.pop('url', None)
        atomic_json(bundle / 'update-receipt.json', receipt)
        os.replace(bundle, final)
    return receipt


def cached_executable(cache, receipt):
    identity = receipt.get('identity', '')
    if not re.fullmatch(r'[0-9a-f]{64}', identity):
        raise UpdateError('Invalid installed update identity')
    versions = (Path(cache) / 'versions').resolve()
    bundle = versions / identity
    if bundle.resolve().parent != versions:
        raise UpdateError('Installed update escapes its cache')
    info = read_info(bundle)
    if info['tag'] != receipt.get('tag') or info['platform'] != receipt.get('platform'):
        raise UpdateError('Installed update metadata changed')
    executable = bundle / EXECUTABLES[info['platform']]
    if executable.is_symlink() or hashlib.sha256(executable.read_bytes()).hexdigest() != receipt.get('executable_sha256'):
        raise UpdateError('Installed update executable changed')
    return executable


def activate(cache, receipt):
    cached_executable(cache, receipt)
    active = Path(cache) / 'active.json'
    previous = read_json(active).get('current') if active.exists() else None
    atomic_json(active, {'current': receipt, 'previous': previous})


def rollback(cache, tag):
    """A failed updated launcher falls back on the next launch; never touch saves."""
    path = Path(cache) / 'active.json'
    if not path.exists():
        return
    state = read_json(path)
    if (state.get('current') or {}).get('tag') != tag:
        return
    atomic_json(path, {'current': state.get('previous'), 'previous': None})
    failures = Path(cache) / 'failed.json'
    failed = read_json(failures) if failures.exists() else []
    atomic_json(failures, sorted(set(failed + [tag])))


def launch_updated(executable, assets):
    env = os.environ.copy()
    env['NEMO_ASSET_HOME'] = str(Path(assets).resolve())
    # The new frozen runtime outlives this launcher and must use its own bundle.
    env['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
    options = {'creationflags': subprocess.CREATE_NO_WINDOW} if sys.platform == 'win32' else {}
    return subprocess.Popen([str(executable), *sys.argv[1:]], cwd=Path(executable).parent, env=env, **options)


def install_and_launch(cache, receipt, assets):
    executable = cached_executable(cache, receipt)
    active = Path(cache) / 'active.json'
    previous = read_json(active) if active.exists() else {'current': None, 'previous': None}
    activate(cache, receipt)
    try:
        launch_updated(executable, assets)
    except Exception:
        atomic_json(active, previous)
        raise
    return True


def maybe_update():
    """Only frozen, interactive desktop launches check; failures never block play."""
    if not getattr(sys, 'frozen', False) or os.environ.get('NEMO_DISABLE_UPDATES') == '1' or any(
            arg in sys.argv for arg in ('--self-test', '--hidden', '--server-child')):
        return False
    from desktop_paths import desktop_directory, project_root
    bundle = Path(sys.executable).resolve().parent
    cache = desktop_directory() / 'updates'
    try:
        current = read_info(bundle)
        if current['platform'] != platform_key():
            return False
        active = cache / 'active.json'
        if active.exists():
            receipt = read_json(active).get('current')
            if receipt and receipt['tag'] != current['tag'] and timestamp(receipt['published_at']) > timestamp(current['built_at']):
                executable = cached_executable(cache, receipt)
                launch_updated(executable, project_root())
                return True
        candidate = select_release(fetch_releases(), current)
        failures = cache / 'failed.json'
        if not candidate or failures.exists() and candidate['tag'] in read_json(failures):
            return False
        return offer_update(candidate, cache, project_root())
    except Exception as error:
        print(f'Update check skipped ({type(error).__name__}); continuing with this version.', flush=True)
        return False


def offer_update(candidate, cache, assets):
    import tkinter as tk
    from tkinter import messagebox, ttk
    root = tk.Tk()
    root.withdraw()
    try:
        if not messagebox.askyesno("Nemo's Reef update", f"Update to {candidate['tag']}?\n\n"
                "Your reef, APK and music stay where they are.\nThe new version will open when the download is ready.", parent=root):
            return False
        root.title("Updating Nemo's Reef")
        root.geometry('400x115')
        label = tk.StringVar(value='Downloading update…')
        ttk.Label(root, textvariable=label, padding=12).pack()
        bar = ttk.Progressbar(root, maximum=candidate['size'], length=350)
        bar.pack(padx=15, pady=8)
        cancelled = False

        def cancel():
            nonlocal cancelled
            cancelled = True

        def progress(done, total):
            root.update()
            if cancelled:
                raise UpdateError('Update cancelled')
            bar['value'] = done
            label.set(f'Downloading update… {done * 100 // total}%')

        root.protocol('WM_DELETE_WINDOW', cancel)
        root.deiconify()
        root.update()
        receipt = stage_update(candidate, cache, progress)
        return install_and_launch(cache, receipt, assets)
    except Exception:
        messagebox.showwarning("Nemo's Reef update", 'The update could not be installed. '
            'Your current game and save are unchanged. Starting this version instead.', parent=root)
        return False
    finally:
        root.destroy()
