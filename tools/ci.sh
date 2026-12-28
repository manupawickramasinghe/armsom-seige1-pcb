#!/bin/bash
# commit in a root-owned clone (signing works there), then mirror the history into the shared folder
S=/mnt/project-files/banana-pi-m1s-reconstruction; R=/root/w/repo; mkdir -p $R
rsync -rt --delete --exclude .git --exclude work $S/ $R/; cd $R; [ -d .git ] || git init -q -b main .
git add -A && git commit -q -m "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; rsync -rt --delete .git/ $S/.git/
git log --oneline | head -5; echo "remotes: [$(git remote -v)]"; du -sh .git; git status --short | wc -l
