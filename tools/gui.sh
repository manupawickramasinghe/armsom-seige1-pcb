#!/bin/bash
# gui.sh start  |  gui.sh run <cmd...>  |  gui.sh shot out.png | gui.sh stop
export DISPLAY=:77
case $1 in
start) (Xvfb :77 -screen 0 1920x1080x24 +extension GLX -ac >/tmp/xvfb.log 2>&1 &) ; sleep 1.5; (openbox >/tmp/ob.log 2>&1 &) ; sleep .5;;
run) shift; rm -f ${KD:-/root/w/k}/~*.lck ${KD:-/root/w/k}/schematic/~*.lck; docker rm -f kgui >/dev/null 2>&1; docker run -d --name kgui --hostname kicad --network none -u 0 -v ${KD:-/root/w/k}:/p -v /root/w:/w -v /root/w/khome:/khome -v /tmp/.X11-unix:/tmp/.X11-unix -e DISPLAY=:77 -e HOME=/khome -e LIBGL_ALWAYS_SOFTWARE=1 -w /p kicad/kicad:10.0-full "$@" >/dev/null;;
shot) import -window root $2;;
stop) docker rm -f kgui >/dev/null 2>&1;;
esac
