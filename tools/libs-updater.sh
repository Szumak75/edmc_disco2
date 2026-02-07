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

# Pony is currently not updated due to the fact that it is not yet compatible with Python 3.12, 
# which is required for the plugin. Once Pony is updated to be compatible with Python 3.12, 
# this section can be uncommented and used to update Pony as well.
# if [ -d /tmp ]; then
#     cd "/tmp" || exit 1
#     if [ -d pony ]; then
#         rm -rf "pony"
#     fi
#     git clone https://github.com/ponyorm/pony.git
#     cd "pony" || exit 1
#     PONY_DIR=$(pwd)

#     if [ ! -d "$PLUG_DIR/$LOCAL_LIBS" ]; then
#         mkdir -p "$PLUG_DIR/$LOCAL_LIBS"
#         touch "$PLUG_DIR/$LOCAL_LIBS/__init__.py"
#     fi

#     cd "$PLUG_DIR/$LOCAL_LIBS" || exit 1
#     if [ -d pony.old ]; then
#         rm -rf "pony.old"
#     fi

#     if [ -d "pony" ]; then
#         mv "pony" "pony.old"
#     fi

#     cp -r "$PONY_DIR/pony" . && rm -rf "pony.old" && SUCCESS=1

#     if  [ $SUCCESS -eq 1 ]; then
#         echo "pony updated to current main."
#         rm -rf "$PONY_DIR"
#     fi
# fi