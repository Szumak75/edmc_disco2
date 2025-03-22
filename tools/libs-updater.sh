#!/bin/sh

SCRIPT_DIR=$(dirname "$0")
SUCCESS=0
LOCAL_LIBS='disco2'

cd "$SCRIPT_DIR" || exit 1
cd ".."
PLUG_DIR=$(pwd)

if [ -d /tmp ]; then
    cd "/tmp" || exit 1
    if [ -d JskToolBox ]; then
        rm -rf "JskToolBox"
    fi
    git clone https://github.com/Szumak75/JskToolBox.git
    cd "JskToolBox" || exit 1
    JSK_DIR=$(pwd)

    if [ ! -d "$PLUG_DIR/$LOCAL_LIBS" ]; then
        mkdir -p "$PLUG_DIR/$LOCAL_LIBS"
        touch "$PLUG_DIR/$LOCAL_LIBS/__init__.py"
    fi

    cd "$PLUG_DIR/$LOCAL_LIBS" || exit 1
    if [ -d jsktoolbox.old ]; then
        rm -rf "jsktoolbox.old"
    fi

    if [ -d "jsktoolbox" ]; then
        mv "jsktoolbox" "jsktoolbox.old"
    fi

    cp -r "$JSK_DIR/jsktoolbox" . && rm -rf "jsktoolbox.old" && SUCCESS=1

    if  [ $SUCCESS -eq 1 ]; then
        echo "JskToolBox updated to current main."
        rm -rf "$JSK_DIR"
    fi
fi