#!/bin/sh
export PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
exec /Applications/kitty.app/Contents/MacOS/kitty --single-instance --directory "$HOME" /opt/homebrew/bin/yazi
