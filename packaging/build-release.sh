#!/usr/bin/env bash
# Сборка релизных пакетов OpenCode Infinite (Rune) RU.
#
#   ./packaging/build-release.sh            собрать всё в _dist/
#
# Требуется уже подготовленный каталог app/ (см. README, раздел «Сборка из
# исходников»). Скрипт ничего не скачивает — только упаковывает то, что лежит
# в app/.
set -euo pipefail

REPO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
# APP_SRC — каталог с подготовленными бинарниками (по умолчанию app/ внутри репозитория,
# затем соседний _stage/rune/app для локальной сборки)
APP_SRC="${APP_SRC:-$REPO/app}"
if [[ ! -x "$APP_SRC/opencode-desktop" && -x "$REPO/../_stage/rune/app/opencode-desktop" ]]; then
  APP_SRC="$REPO/../_stage/rune/app"
fi
DIST="${DIST:-$REPO/_dist}"
BUILD="$DIST/_build"

PKGNAME="opencode-infinite-rune"
PKGDISPLAY="OpenCode Infinite (Rune, RU)"
LAUNCHER="opencode-infinite-rune-ru"
ICON="opencode-infinite-rune"
HOMEPAGE="https://github.com/qubertuwu/opencode-infinite-rune-linux-ru"
MAINT="qubertuwu <qubertuwu@users.noreply.github.com>"

VERSION="$(tr -dc '0-9.\n' < "$APP_SRC/opencode-cli.version" 2>/dev/null | head -1)"
VERSION="${VERSION:-2.65.0}"
SLUG="$PKGNAME-$VERSION-linux-x64"

if [[ ! -x "$APP_SRC/opencode-desktop" ]]; then
  echo "Ошибка: нет $APP_SRC/opencode-desktop" >&2
  echo "Сначала подготовьте app/ по инструкции из README." >&2
  exit 1
fi

DOCS=(README.md LICENSE COPYING NOTICE.md UPSTREAM-LICENSE.txt)

echo "Версия приложения: $VERSION"
rm -rf "$BUILD"
mkdir -p "$BUILD" "$DIST"

# ---------- общий каталог с файлами порта ----------
LAYOUT="$BUILD/layout"
mkdir -p "$LAYOUT"
cp -a "$APP_SRC" "$LAYOUT/app"
cp -a "$REPO/run.sh" "$REPO/stop.sh" "$REPO/install.sh" "$REPO/uninstall.sh" "$LAYOUT/"
for f in "${DOCS[@]}"; do cp -a "$REPO/$f" "$LAYOUT/"; done
cp -a "$REPO/docs" "$REPO/patches" "$REPO/icons" "$LAYOUT/"
chmod 755 "$LAYOUT"/{run.sh,stop.sh,install.sh,uninstall.sh}
find "$LAYOUT/app" -maxdepth 1 -type f -name 'opencode-*' -exec chmod 755 {} +

cat > "$BUILD/$ICON.desktop" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=$PKGDISPLAY
Comment=OpenCode Infinite with Russian UI, isolated in a private sandbox
Comment[ru]=OpenCode Infinite с русским интерфейсом в изолированной песочнице
Exec=/opt/$PKGNAME/run.sh
TryExec=/opt/$PKGNAME/run.sh
Icon=$ICON
Terminal=false
Categories=Development;IDE;TextEditor;
Keywords=code;editor;ai;opencode;rune;ru;
StartupWMClass=opencode-rune
EOF

size_kb() { du -sk --exclude=.PKGINFO --exclude=.MTREE "$1" | cut -f1; }

# ---------- 1. универсальный tar.gz ----------
echo "→ tar.gz"
TARROOT="$BUILD/$SLUG"
mkdir -p "$TARROOT"
cp -a "$LAYOUT/." "$TARROOT/"
tar -C "$BUILD" --owner=0 --group=0 -czf "$DIST/$SLUG.tar.gz" "$SLUG"

# ---------- 2. .deb ----------
echo "→ deb"
DEB="$BUILD/deb"
mkdir -p "$DEB/DEBIAN" "$DEB/opt/$PKGNAME" "$DEB/usr/bin" \
  "$DEB/usr/share/applications" \
  "$DEB/usr/share/icons/hicolor/256x256/apps" \
  "$DEB/usr/share/doc/$PKGNAME"

cp -a "$LAYOUT/." "$DEB/opt/$PKGNAME/"
ln -sfn "/opt/$PKGNAME/run.sh" "$DEB/usr/bin/$LAUNCHER"
install -m 644 "$LAYOUT/icons/$ICON.png" "$DEB/usr/share/icons/hicolor/256x256/apps/$ICON.png"
install -m 644 "$BUILD/$ICON.desktop" "$DEB/usr/share/applications/$LAUNCHER.desktop"
install -m 644 "$LAYOUT/README.md" "$LAYOUT/COPYING" "$LAYOUT/NOTICE.md" \
  "$DEB/usr/share/doc/$PKGNAME/"

DEPS="bubblewrap | bubblewrap-suid, libc6 (>= 2.31), libgtk-3-0 | libgtk-3-0t64, libnss3, libgbm1, libasound2 | libasound2t64, libxss1, libxtst6, libatspi2.0-0 | libatspi2.0-0t64, libsecret-1-0, xdg-utils"

cat > "$DEB/DEBIAN/control" <<EOF
Package: $PKGNAME
Version: $VERSION
Section: devel
Priority: optional
Architecture: amd64
Maintainer: $MAINT
Installed-Size: $(size_kb "$DEB")
Depends: $DEPS
Recommends: xdg-desktop-portal
Homepage: $HOMEPAGE
Description: $PKGDISPLAY sandboxed
 Unofficial Linux x64 build of OpenCode Infinite 2.65.0 with a Russian
 interface. The app runs inside a private bubblewrap sandbox and does not
 touch the regular OpenCode configuration or the home directory.
 .
 Application license: GNU GPL v3 (see /usr/share/doc/$PKGNAME).
EOF

cat > "$DEB/DEBIAN/postinst" <<EOF
#!/bin/sh
set -e
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database -q /usr/share/applications || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
exit 0
EOF
cat > "$DEB/DEBIAN/postrm" <<EOF
#!/bin/sh
set -e
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database -q /usr/share/applications || true
exit 0
EOF
chmod 755 "$DEB/DEBIAN/postinst" "$DEB/DEBIAN/postrm"
dpkg-deb -Zxz --root-owner-group --build "$DEB" "$DIST/${PKGNAME}_${VERSION}_amd64.deb" >/dev/null

# ---------- 3. .rpm ----------
echo "→ rpm"
# rpmbuild не переносит пробелы в путях (а рабочий каталог их содержит),
# поэтому весь rpm-сборщик живёт во временном каталоге без пробелов.
RPMROOT="$(mktemp -d "${TMPDIR:-/tmp}/rune-rpmroot.XXXXXX")"
mkdir -p "$RPMROOT"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS}
# копия раскладки порта для секции %install
RPMSTAGE="$(mktemp -d "${TMPDIR:-/tmp}/rune-rpm.XXXXXX")"
cp -a "$LAYOUT/." "$RPMSTAGE/"
trap 'rm -rf "$RPMSTAGE" "$RPMROOT"' EXIT

cat > "$RPMROOT/SPECS/$PKGNAME.spec" <<EOF
Name:           $PKGNAME
Version:        $VERSION
Release:        1%{?dist}
Summary:        $PKGDISPLAY sandboxed
License:        GPL-3.0-or-later
URL:            $HOMEPAGE
BuildArch:      x86_64
AutoReqProv:    no
Requires:       bubblewrap
Requires:       gtk3
Requires:       nss
Requires:       mesa-libgbm
Requires:       alsa-lib
Requires:       libXScrnSaver
Requires:       libXtst
Requires:       at-spi2-core
Requires:       libsecret
Requires:       xdg-utils

%description
Unofficial Linux x64 build of OpenCode Infinite 2.65.0 with a Russian
interface. The app runs inside a private bubblewrap sandbox and does not
touch the regular OpenCode configuration or the home directory.

%install
mkdir -p %{buildroot}/opt %{buildroot}/usr/bin
mkdir -p %{buildroot}/usr/share/applications
mkdir -p %{buildroot}/usr/share/icons/hicolor/256x256/apps
mkdir -p %{buildroot}/usr/share/doc/$PKGNAME
cp -a "$RPMSTAGE/." %{buildroot}/opt/$PKGNAME/
ln -sfn /opt/$PKGNAME/run.sh %{buildroot}/usr/bin/$LAUNCHER
install -m 644 "$RPMSTAGE/icons/$ICON.png" %{buildroot}/usr/share/icons/hicolor/256x256/apps/$ICON.png
install -m 644 "$BUILD/$ICON.desktop" %{buildroot}/usr/share/applications/$LAUNCHER.desktop
install -m 644 "$RPMSTAGE/README.md" "$RPMSTAGE/COPYING" "$RPMSTAGE/NOTICE.md" %{buildroot}/usr/share/doc/$PKGNAME/

%files
/opt/$PKGNAME
/usr/bin/$LAUNCHER
/usr/share/applications/$LAUNCHER.desktop
/usr/share/icons/hicolor/256x256/apps/$ICON.png
/usr/share/doc/$PKGNAME

%changelog
* Mon Dec 21 2026 $MAINT - $VERSION-1
- Russian localization and sandboxed Linux port.
EOF

rpmbuild --define "_topdir $RPMROOT" --define "_dbpath $RPMROOT/db" --define "debug_package %{nil}" \
  -bb "$RPMROOT/SPECS/$PKGNAME.spec" > "$BUILD/rpmbuild.log" 2>&1 || {
    echo "rpmbuild упал, последние строки лога:" >&2
    tail -25 "$BUILD/rpmbuild.log" >&2
    exit 1
  }
RPM_FILE="$(find "$RPMROOT/RPMS" -name '*.rpm' | head -1)"
[[ -n "$RPM_FILE" ]] || { echo "rpmbuild не создал пакет" >&2; exit 1; }
cp "$RPM_FILE" "$DIST/${PKGNAME}-${VERSION}-1.x86_64.rpm"

# ---------- 4. Arch pkg.tar.zst ----------
echo "→ pkg.tar.zst"
AR="$BUILD/arch"
mkdir -p "$AR/opt" "$AR/usr/bin" "$AR/usr/share/applications" \
  "$AR/usr/share/icons/hicolor/256x256/apps"
cp -a "$LAYOUT/." "$AR/opt/$PKGNAME/"
ln -sfn "/opt/$PKGNAME/run.sh" "$AR/usr/bin/$LAUNCHER"
install -m 644 "$LAYOUT/icons/$ICON.png" "$AR/usr/share/icons/hicolor/256x256/apps/$ICON.png"
install -m 644 "$BUILD/$ICON.desktop" "$AR/usr/share/applications/$LAUNCHER.desktop"

cat > "$AR/.PKGINFO" <<EOF
pkgname = $PKGNAME
pkgbase = $PKGNAME
pkgver = $VERSION-1
pkgdesc = $PKGDISPLAY sandboxed
url = $HOMEPAGE
builddate = $(date +%s)
packager = $MAINT
size = $(du -sb --exclude=.PKGINFO --exclude=.MTREE "$AR" | cut -f1)
arch = x86_64
license = GPL-3.0-or-later
depend = bubblewrap
depend = gtk3
depend = nss
depend = mesa
depend = alsa-lib
depend = libxss
depend = libxtst
depend = at-spi2-core
depend = libsecret
depend = xdg-utils
EOF

( cd "$AR" && find . -mindepth 1 -not -name '.PKGINFO' -not -name '.MTREE' \
    -print0 | LC_ALL=C sort -z | \
  bsdtar --null --format=mtree \
    --options='!all,use-set,type,uid,gid,mode,time,size,sha256,link' \
    -cf - -T - ) > "$AR/.MTREE"

ARCH_FILE="$DIST/${PKGNAME}-${VERSION}-1-x86_64.pkg.tar.zst"
tar -C "$AR" --owner=0 --group=0 --numeric-owner --zstd -cf "$ARCH_FILE" \
  .PKGINFO .MTREE opt usr

# ---------- 5. SHA256SUMS ----------
echo "→ SHA256SUMS"
( cd "$DIST" && sha256sum "$SLUG.tar.gz" \
    "${PKGNAME}_${VERSION}_amd64.deb" \
    "${PKGNAME}-${VERSION}-1.x86_64.rpm" \
    "${PKGNAME}-${VERSION}-1-x86_64.pkg.tar.zst" > SHA256SUMS )

echo
echo "Готово:"
ls -lh "$DIST" | grep -vE '^d|^total' | awk '{printf "  %-58s %s\n", $9, $5}'
