# SIPgram third-party notices

The SIPgram license covers SIPgram. Each dependency keeps its own terms. Those terms apply to
copying, modifying and distributing that dependency. The SIPgram wheel declares dependencies
and does not bundle NTgCalls or the Debian base system.

## Python and native libraries

| Direct dependency | Purpose | License |
| --- | --- | --- |
| [aiohttp](https://github.com/aio-libs/aiohttp) | HTTP API | Apache-2.0 and MIT |
| [NTgCalls](https://github.com/pytgcalls/ntgcalls/tree/v3.0.2) | Telegram calls | LGPL-3.0 |
| [Telethon](https://github.com/LonamiWebs/Telethon) | Telegram API | MIT |
| [NumPy](https://numpy.org/) | Audio processing | BSD-3-Clause and the notices in the wheel |
| [PyYAML](https://pyyaml.org/) | Configuration | MIT |

The image includes `/app/licenses/python-packages.tsv` with exact versions and metadata paths
for direct and transitive dependencies. The latter include aiohappyeyeballs, aiosignal, attrs,
frozenlist, idna, multidict, propcache, pyaes, pyasn1, rsa, typing_extensions and yarl.
See the licenses in each installed distribution's
`.dist-info` directory, including notices for bundled native code. CPython has its own license
at `/usr/local/lib/python3.12/LICENSE.txt`.

The image loads NTgCalls 3.0.2 as a separate, replaceable Python extension. See the full
[LGPL v3](licenses/LGPL-3.0.txt) and [GPL v3](licenses/GPL-3.0.txt) in `/app/licenses/`.
You may replace the library with an interface-compatible modified version and reverse engineer
the combined work to debug your modifications to the library. See the
[replacement instructions](README.md#ntgcalls-source-and-replacement).

## Corresponding source

The [NTgCalls dependency release](https://github.com/vasmarfas/SIPgram/releases/tag/ntgcalls-3.0.2)
provides the official CPython 3.12 Linux wheels for x86_64 and aarch64, the matching
`ntgcalls-3.0.2-source.tar.gz` and `ntgcalls-3.0.2-native-source.tar.gz`. The first archive is
also in `/app/licenses/`. Its download URL and SHA256 are in `ntgcalls-source.txt`.

The wheels come from [upstream run 37661850256](https://github.com/pytgcalls/ntgcalls/actions/runs/37661850256).
The main archive contains [NTgCalls](https://github.com/pytgcalls/ntgcalls/tree/80e7de2308052ec64b2579c7809f6dfe3a2b97fd)
and both pinned submodules, [Oboe](https://github.com/google/oboe/tree/a81bb9f87d4105b84b682685d3bfbb5beca371d1)
and [pybind11](https://github.com/pybind/pybind11/tree/b0fa039cfdf22618599127fe52e70ad291d691e3).
It includes upstream build scripts, CMake files and `version.properties`.

The native archive includes FFmpeg 9.0.1, Opus 1.6.1 and OpenH264 2.6.0 source and the upstream
[FFmpeg](https://github.com/pytgcalls/ffmpeg/tree/v9.0.1),
[OpenH264](https://github.com/pytgcalls/openh264/tree/v2.6.0) and
[WebRTC](https://github.com/pytgcalls/webrtc-build/tree/m152.7977.0.3) build files and patches.
Use those build files for the exact upstream revisions and external build inputs. FFmpeg has
its own license and notices in `native/ffmpeg/`.

Debian package copyright and license files are in `/usr/share/doc/*/copyright` and
`/usr/share/common-licenses/`. The image's `/app/licenses/debian-packages.tsv` maps each binary
package, including libopus0, tini and ca-certificates, to its exact source package, version
and [Debian Snapshot](https://snapshot.debian.org/) URL. Download the matching `.dsc` and all files
it lists, including upstream tarballs, Debian changes and build instructions. Extract them with
`dpkg-source -x package.dsc`. Use the source version from the image, including its epoch.

For images with `/app/licenses/debian-source.txt`, the file links to the Debian source archive
in the dependency release. Its name contains the SHA256 of `debian-packages.tsv`. CI checks
both architectures before pushing the image and keeps existing archives when versions change.

To download all source packages from a container's inventory, use Python 3.11 or later in
the repository. The script checks the Snapshot file IDs and the SHA256 checksums in each
source descriptor. Verify Debian signatures with `dscverify` before rebuilding.

```sh
mkdir -p dist
docker cp sipgram:/app/licenses/debian-packages.tsv dist/debian-packages.tsv
python packaging/debian_sources.py dist/debian-packages.tsv dist/debian-sources
```

## Written source offer

For at least three years after the last distribution of each covered binary, and for as long
as I distribute it or offer support or spare parts for the corresponding product, I offer any
third party a complete machine-readable copy of the corresponding source of all GPL and LGPL
components I distribute in this image. This includes NTgCalls, covered native libraries and
Debian packages, modifications, interface definitions, build and installation scripts and any
installation information required by their licenses. The source is provided under the applicable
licenses, free to download or on a customary physical medium for no more than the actual cost
of physically supplying it.

Email [admin@vasmarfas.com](mailto:admin@vasmarfas.com). Include the image digest, platform and
component if available. Report missing files or broken links to the same address.

## Publishing an image

1. Before releasing an image, attach both source archives, both original wheels, their licenses
   and checksums to the public `ntgcalls-3.0.2` release. Include the two submodule trees in the
   source archive. GitHub's automatic source download leaves them empty.
2. Verify public downloads and the hashes in [image_licenses.py](packaging/image_licenses.py).
   For an offline dependency check, put the verified archives and wheels under `packaging/cache/`.
   Build without this cache in CI. The build rejects mismatched files.
3. Keep the image digest, platform, source archives, native build inputs, both TSV inventories
   and all corresponding Debian source packages for the offer period. Check that recipients can
   download each version and mirror missing sources in the release before distributing the image.
4. Link this notice and the dependency release from the image release notes. Keep old source
   downloads available when tags move. For a version change, publish a new dependency release
   and update the Dockerfile, checksums, source links and replacement instructions together.
