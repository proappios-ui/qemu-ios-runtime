# QEMU iOS Runtime

Pinned arm64 iOS builds of the UTM QEMU runtime used by Network Tools AI.
This repository contains runtime build support, licenses and release manifests.
It does not contain Network Tools AI app source, backend code, privacy pages,
user data, Apple signing credentials or the Alpine guest image.

## Snapshot

- Date: 2026-12-02
- UTM source: v5.0.9-2
- QEMU: 10.0.12-utm, aarch64-softmmu
- Host target: arm64 iOS, minimum 15.0; original SDK/toolchain recorded in the source asset
- Execution: TCTI threaded interpreter, no JIT
- Native frameworks: 22, each paired with a genuine matching dSYM
- libslirp: 4.9.1, with the supplied app-specific Darwin IPv4 ICMP/UDP patch
- Original exported runtime symbols retained; dependency binding checks recorded

The runtime is a fixed vendored dependency. Routine app or guest updates must
not download or rebuild it. A deliberate runtime update produces a separate
candidate and a new complete binary/dSYM set.

## Downloads

Create Release `ios-arm64-2026-12-02` and upload the original assets listed in
[release-manifest.json](release-manifest.json), plus `SHA256SUMS`:

- [Corresponding native runtime source](https://github.com/proappios-ui/qemu-ios-runtime/releases/download/ios-arm64-2026-12-02/qemu-ios-runtime-sources-2026-12-02.tar.gz)
- [Native frameworks and matching dSYMs](https://github.com/proappios-ui/qemu-ios-runtime/releases/download/ios-arm64-2026-12-02/qemu-ios-runtime-binaries-dSYMs-2026-12-02.zip)

These download links become available after those assets are published.
Do not commit the large release archives into ordinary Git history. Verify
SHA-256 before extraction and retain historical assets for distributed builds.

## Source and rebuilding

The source asset contains original pinned upstream archives, the UTM patches,
the Darwin IPv4 libslirp patch, build recipes, toolchain details and the ABI
reference. The public upstream UTM source is retained as a build input; its
files are not Network Tools AI's proprietary Swift application.

Extract the source archive, read its README, then run:

```sh
./SourceBuild/prepare-workdir.sh /absolute/empty/build-path-without-spaces
cd /absolute/empty/build-path-without-spaces
./bootstrap-tools.sh
./rebuild.sh
```

Xcode command line tools, native GLib code generators, gettext, Python 3 and
access to the pinned build-tool/subproject dependencies are prerequisites.
This is a source rebuild recipe, not a byte-for-byte reproducibility claim:
compiler/SDK changes and linker UUID generation can change executable UUIDs.
Every replacement executable must retain its own matching genuine dSYM.

## Using the binaries

The binary asset contains `Frameworks/`, `dSYMs/` and `source-build.json`.
Verify the UUID and hashes in that manifest. Embed the complete dependency
closure and sign each framework with the consuming application's identity.
Copy the matching dSYMs into the Xcode archive symbol directory. Source binary
hashes refer to the supplied binaries before consumer code signing.

Guest images, terminal UI, entitlements, app lifecycle and integration are the
consumer's responsibility. The Alpine guest and its corresponding sources are
separate distributions and are not part of this QEMU-only repository.

## Validation and limits

The snapshot passed 22 binary/dSYM UUID and integrity checks, preservation of
original exports, 7,605 original/rebuilt dependency binding checks, Debug and
Release embedding, ad-hoc framework signature checks, and source-line
symbolication of QEMU init/main-loop/cleanup and SLiRP entry points.
Full LLVM DWARF verification completed for 21 native dependencies; the QEMU
full verifier exceeded its time limit on large TCTI units. QEMU UUID, DWARF
presence and representative address-to-source symbolication were verified.
A complete Apple Distribution export and physical-iPhone test of this
recompiled set were not completed in the build environment. Perform those
checks before relying on a new consuming-app release.

## Licensing

QEMU is distributed under GNU GPL version 2; see [COPYING](COPYING),
[NOTICE](NOTICE), file-level notices and [component-notices.json](component-notices.json).
Bundled dependencies retain their respective licenses. The native OpenSSL
1.1.1b library uses the OpenSSL/Original SSLeay licenses, not Apache-2.0.
License texts and component notices are in [Licenses](Licenses) and the original
source archives. No upstream endorsement is implied. QEMU is a trademark of
Fabrice Bellard.

Publishing this source bundle does not determine the licensing of a separately
developed application or establish that a proprietary integration complies
with the GPL or any app-store terms. Consumers must assess the combined work
and their distribution conditions. Preserve source access, notices and rights
required by the applicable component licenses.
