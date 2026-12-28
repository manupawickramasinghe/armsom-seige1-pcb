#!/bin/bash
# run kicad-cli (or python) on the work folder
docker run --rm --network none -u 0 -v ${KD:-/root/w/k}:/p -v /root/w:/w -w /p -e HOME=/tmp kicad/kicad:10.0-full "$@"
