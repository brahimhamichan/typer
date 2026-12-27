#!/bin/zsh
# Builds Typer.app, which types the clipboard and shows Typer's own icon in any launcher.
# Usage: tinycast/build-app.sh [folder, default ~/Applications]. Set SIGN_ID to a signing identity
# so the Accessibility permission survives rebuilds; without it the app is signed ad hoc.
set -e
cd ${0:A:h:h}
app=${1:-$HOME/Applications}/Typer.app work=$(mktemp -d)
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources" $work/Typer.iconset
for size in 16 32 128 256 512; do
  sips -z $size $size assets/icon.png --out $work/Typer.iconset/icon_${size}x$size.png >/dev/null
  sips -z $((size * 2)) $((size * 2)) assets/icon.png --out $work/Typer.iconset/icon_${size}x$size@2x.png >/dev/null
done
iconutil -c icns $work/Typer.iconset -o "$app/Contents/Resources/Typer.icns"
cp assets/typer-helper "$app/Contents/MacOS/Typer"
plutil -create xml1 "$app/Contents/Info.plist"
for pair in CFBundleIdentifier=com.brahimhamichan.typer CFBundleName=Typer CFBundleExecutable=Typer \
  CFBundleIconFile=Typer CFBundlePackageType=APPL CFBundleShortVersionString=1.0.0 CFBundleVersion=1 LSMinimumSystemVersion=12.0; do
  plutil -insert ${pair%%=*} -string ${pair#*=} "$app/Contents/Info.plist"
done
plutil -insert LSBackgroundOnly -bool true "$app/Contents/Info.plist" # never takes focus from the target field
codesign --force --options runtime --sign ${SIGN_ID:--} "$app"
rm -r $work
print "Built $app"
