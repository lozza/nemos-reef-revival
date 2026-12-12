"""Updater regressions use synthetic archives and private temporary player data."""
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'desktop'))
import desktop_paths
import desktop_updates as updates


def current(platform='windows-x64'):
    return {'schema': 1, 'repository': updates.REPOSITORY, 'platform': platform,
            'tag': 'windows-v0.1.0-beta.1' if platform == 'windows-x64' else 'linux-2026.12.05',
            'built_at': '2026-12-04T12:00:00+00:00'}


def release(tag='windows-v0.1.0-beta.2', platform='windows-x64', date='2026-12-12T12:00:00Z'):
    return {'tag_name': tag, 'draft': False, 'prerelease': True, 'published_at': date,
            'assets': [{'id': 123, 'name': updates.ASSETS[platform], 'size': 200,
                        'digest': 'sha256:' + 'a' * 64,
                        'browser_download_url': f'https://github.com/{updates.REPOSITORY}/releases/download/{tag}/{updates.ASSETS[platform]}'}]}


def windows_archive(tag='windows-v0.1.0-beta.2', extra=None):
    info = current()
    info['tag'] = tag
    info['built_at'] = '2026-12-11T12:00:00+00:00'
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as archive:
        archive.writestr('NemosReef/NemosReef.exe', b'synthetic executable')
        archive.writestr('NemosReef/_internal/runtime.dll', b'synthetic runtime')
        archive.writestr('NemosReef/' + updates.METADATA, json.dumps(info))
        if extra:
            archive.writestr(*extra)
    return stream.getvalue()


def candidate(data, tag='windows-v0.1.0-beta.2'):
    value = updates.select_release([release(tag)], current())
    value['sha256'] = hashlib.sha256(data).hexdigest()
    value['size'] = len(data)
    return value


class DesktopUpdatesTests(unittest.TestCase):
    def setUp(self):
        # Keep all synthetic player data inside this checkout, including on
        # Windows installations whose system Temp is redirected by the host.
        self.temporary = tempfile.TemporaryDirectory(prefix='.update-test-', dir=ROOT)
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name)
        self.cache = self.folder / 'private-state' / 'updates'

    def stage(self, data=None, tag='windows-v0.1.0-beta.2'):
        data = data if data is not None else windows_archive(tag)
        with patch.object(updates, 'open_url', return_value=io.BytesIO(data)):
            return updates.stage_update(candidate(data, tag), self.cache)

    def test_prereleases_use_the_correct_os_and_newer_publish_date(self):
        releases = [release(), release('linux-2026.12.20', 'linux-x86_64', '2026-12-20T12:00:00Z'),
                    release('windows-v0.0.9', date='2026-12-01T00:00:00Z')]
        self.assertEqual(updates.select_release(releases, current())['tag'], 'windows-v0.1.0-beta.2')
        linux = updates.select_release(releases, current('linux-x86_64'))
        self.assertEqual(linux['tag'], 'linux-2026.12.20')

    def test_current_release_publish_date_prevents_downgrades(self):
        newer_current = release(current()['tag'], date='2026-12-13T00:00:00Z')
        self.assertIsNone(updates.select_release([release(), newer_current], current()))

    def test_drafts_wrong_assets_unhashed_and_foreign_downloads_are_ignored(self):
        for field, value in [('digest', None), ('name', 'source.zip'),
                             ('browser_download_url', 'https://example.com/update.zip'),
                             ('size', updates.MAX_DOWNLOAD + 1)]:
            item = release()
            item['assets'][0][field] = value
            self.assertIsNone(updates.select_release([item], current()))
        item = release()
        item['draft'] = True
        self.assertIsNone(updates.select_release([item], current()))

    def test_bad_digest_and_partial_downloads_never_activate_an_update(self):
        data = windows_archive()
        for value in ({**candidate(data), 'sha256': 'b' * 64},
                      {**candidate(data), 'size': len(data) + 10}):
            with patch.object(updates, 'open_url', return_value=io.BytesIO(data)):
                with self.assertRaises(updates.UpdateError):
                    updates.stage_update(value, self.cache)
            self.assertFalse((self.cache / 'active.json').exists())
            self.assertEqual(list((self.cache / 'versions').iterdir()), [])

    def test_archive_traversal_and_player_files_are_rejected(self):
        for name in ('NemosReef/../../outside', 'NemosReef/../outside', '/NemosReef/file',
                     'NemosReef/C:/outside', 'NemosReef/CON.txt',
                     'NemosReef/trailing.', 'NemosReef/nemo.apk',
                     'NemosReef/music/music0.mp3', 'NemosReef/server-data/reef.db'):
            with self.subTest(name=name):
                with self.assertRaises(updates.UpdateError):
                    self.stage(windows_archive(extra=(name, 'private')))
        self.assertFalse((self.folder / 'outside').exists())
        # Windows' zipfile normalizes backslashes on read; the independent
        # path validator still rejects them before any filesystem operation.
        with self.assertRaises(updates.UpdateError):
            updates.member_path('NemosReef\\outside')

    def test_archive_size_and_duplicate_path_limits(self):
        with patch.object(updates, 'MAX_UNPACKED', 1):
            with self.assertRaises(updates.UpdateError):
                self.stage()
        with self.assertRaises(updates.UpdateError):
            self.stage(windows_archive(extra=('NemosReef/nemosreef.EXE', 'duplicate')))

    def test_linux_archive_rejects_links_outside_runtime_and_device_files(self):
        for name, kind, target in [('NemosReef/escape', tarfile.SYMTYPE, '../../outside'),
                                   ('NemosReef/device', tarfile.CHRTYPE, '')]:
            data = io.BytesIO()
            with tarfile.open(fileobj=data, mode='w:gz') as archive:
                item = tarfile.TarInfo(name)
                item.type, item.linkname = kind, target
                archive.addfile(item)
            archive_path = self.folder / ('fixture-' + kind.decode() + '.tar.gz')
            archive_path.write_bytes(data.getvalue())
            with self.assertRaises(updates.UpdateError):
                updates.extract_runtime(archive_path, self.folder / ('extract-' + kind.decode()), 'linux-x86_64')

    def test_linux_archive_preserves_executable_permission(self):
        data = io.BytesIO()
        with tarfile.open(fileobj=data, mode='w:gz') as archive:
            item = tarfile.TarInfo('NemosReef/NemosReef')
            item.mode, item.size = 0o755, 4
            archive.addfile(item, io.BytesIO(b'ELF!'))
        archive_path = self.folder / 'linux.tar.gz'
        archive_path.write_bytes(data.getvalue())
        bundle = updates.extract_runtime(archive_path, self.folder / 'linux', 'linux-x86_64')
        self.assertEqual((bundle / 'NemosReef').read_bytes(), b'ELF!')
        if os.name != 'nt':
            self.assertEqual((bundle / 'NemosReef').stat().st_mode & 0o777, 0o755)

    def test_metadata_mismatch_and_tampered_executable_fail_closed(self):
        data = windows_archive(tag='windows-wrong')
        with self.assertRaises(updates.UpdateError):
            self.stage(data)
        receipt = self.stage()
        executable = updates.cached_executable(self.cache, receipt)
        executable.write_bytes(b'changed')
        with self.assertRaises(updates.UpdateError):
            updates.activate(self.cache, receipt)
        self.assertFalse((self.cache / 'active.json').exists())

    def test_staging_activation_and_rollback_preserve_player_files(self):
        player = self.folder / 'original-game'
        save = self.folder / 'private-state' / 'work' / 'play' / 'reef.db'
        save.parent.mkdir(parents=True)
        (player / 'music').mkdir(parents=True)
        files = {player / 'nemo.apk': b'own APK', player / 'music' / 'music0.mp3': b'own music', save: b'own save'}
        for path, content in files.items():
            path.write_bytes(content)
        first = self.stage()
        updates.activate(self.cache, first)
        second = self.stage(windows_archive('windows-v0.1.0-beta.3'), 'windows-v0.1.0-beta.3')
        updates.activate(self.cache, second)
        updates.rollback(self.cache, second['tag'])
        self.assertEqual(updates.read_json(self.cache / 'active.json')['current'], first)
        self.assertIn(second['tag'], updates.read_json(self.cache / 'failed.json'))
        for path, content in files.items():
            self.assertEqual(path.read_bytes(), content)
        self.assertTrue(updates.cached_executable(self.cache, first).exists())

    def test_failed_process_launch_restores_previous_runtime_selection(self):
        first = self.stage()
        updates.activate(self.cache, first)
        before = updates.read_json(self.cache / 'active.json')
        second = self.stage(windows_archive('windows-v0.1.0-beta.3'), 'windows-v0.1.0-beta.3')
        with patch.object(updates, 'launch_updated', side_effect=OSError('Cannot start')):
            with self.assertRaises(OSError):
                updates.install_and_launch(self.cache, second, self.folder)
        self.assertEqual(updates.read_json(self.cache / 'active.json'), before)

    def test_pointer_cannot_escape_update_cache(self):
        with self.assertRaises(updates.UpdateError):
            updates.cached_executable(self.cache, {'identity': '../../outside'})

    def test_updated_game_uses_original_asset_folder(self):
        assets = self.folder / 'original assets'
        with patch.object(sys, 'frozen', True, create=True), patch.dict(os.environ, {'NEMO_ASSET_HOME': str(assets)}):
            self.assertEqual(desktop_paths.project_root(), assets.resolve())
        with patch.object(updates.subprocess, 'Popen') as spawn:
            updates.launch_updated(self.folder / 'NemosReef.exe', assets)
        self.assertEqual(spawn.call_args.kwargs['env']['NEMO_ASSET_HOME'], str(assets.resolve()))
        self.assertEqual(spawn.call_args.kwargs['env']['PYINSTALLER_RESET_ENVIRONMENT'], '1')

    def test_offline_check_continues_play_and_does_not_offer_or_install(self):
        with patch.object(sys, 'frozen', True, create=True), \
             patch.object(updates, 'platform_key', return_value='windows-x64'), \
             patch.object(updates, 'read_info', return_value=current()), \
             patch.object(updates, 'fetch_releases', side_effect=OSError('Offline')), \
             patch.object(updates, 'offer_update') as offer, \
             patch.object(updates.sys, 'argv', ['NemosReef.exe']), \
             patch.object(desktop_paths, 'desktop_directory', return_value=self.folder):
            self.assertFalse(updates.maybe_update())
        offer.assert_not_called()

    def test_server_self_test_and_headless_modes_never_check_network(self):
        for flag in ('--server-child', '--self-test', '--hidden'):
            with patch.object(sys, 'frozen', True, create=True), \
                 patch.object(sys, 'argv', ['NemosReef.exe', flag]), \
                 patch.object(updates, 'fetch_releases') as fetch:
                self.assertFalse(updates.maybe_update())
            fetch.assert_not_called()


if __name__ == '__main__':
    unittest.main()
