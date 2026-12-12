# Desktop updates

This branch adds update-on-start for the next Windows and Linux builds. The public
5 December downloads do not contain the updater; players need one manual upgrade
to the first updater-enabled release.

The app checks the project's GitHub releases and offers a newer build for the
player's own platform, including published betas. Choosing **No** starts the current
game. Offline checks and GitHub failures also continue normally.

The download must match the release asset's SHA-256 digest. The updater validates
archive paths and metadata, then installs the runtime under the normal desktop
data directory's `updates/versions` folder. It never extracts over an existing
installation. The original executable launches the selected updated runtime on
later starts. The APK and music are read from the original folder; saves keep
their existing location. Old runtime versions are retained.

Failure to start the new executable restores the previous selection. Python
launcher/game errors roll back the selection for the next launch and suppress
that failed release. Native process crashes are not covered by that error handler.
Set `NEMO_DISABLE_UPDATES=1` to bypass update checking and redirection.

## Preparing a release

Use the normal platform build, with no original game files in the public archive.
The release tag must match the metadata written by the platform packager:

```powershell
python desktop/build_portable.py --runtime-only
python desktop/package_windows_release.py --source desktop/dist/BUILD/NemosReef --output release-staging --version v0.1.0-beta.2 --source-ref COMMIT
python desktop/verify_update_archive.py release-staging/NemosReef-Windows-x64.zip --platform windows-x64 --work build/update-roundtrip
```

Publish that archive under **windows-v0.1.0-beta.2**. For Linux:

```sh
python desktop/build_linux_portable.py
python desktop/package_linux_release.py --bundle desktop/linux-dist/NemosReef --output NemosReef-Linux-x86_64.tar.gz --tag linux-RELEASE --source-ref COMMIT
xvfb-run -a python desktop/verify_update_archive.py NemosReef-Linux-x86_64.tar.gz --platform linux-x86_64 --work build/update-roundtrip
```

Publish using exactly the chosen `linux-RELEASE` tag. Upload the named platform
archive and its checksum. The GitHub release asset must expose a SHA-256 `digest`;
draft releases and assets without it are ignored. Do not publish the CI artifact's
temporary test tag as a player release.

## Checks

`python -m unittest discover -s tests -p test_desktop_updates.py -v` covers platform
selection, prereleases, damaged downloads, archive traversal, extraction limits,
metadata mismatch, asset/save preservation, failed launch rollback and offline use.
The archive verifier then extracts the real built runtime through the same code
and runs its packaged synthetic self-test without an APK or save.

Runtime relaunch follows PyInstaller's restart contract:
https://pyinstaller.org/en/stable/common-issues-and-pitfalls.html#using-sys-executable-to-spawn-subprocesses-that-outlive-the-application-process-implementing-application-restart
