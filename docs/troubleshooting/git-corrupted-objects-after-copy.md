---
tags:

- troubleshooting
- git
- linux
- backup

---

# Git Repositories Corrupted After Moving Folders Through Cloud Storage

Twenty repositories failed with corrupt objects and refs after the project folder was
uploaded to cloud storage and downloaded again. Almost everything came back from the
remotes.

## Environment

- git 2.53 (`--refetch` needs 2.36 or newer)
- Linux, ext4
- Repositories with GitHub remotes and several linked worktrees

## Problem

```text
fatal: bad config line 1 in file .git/config
error: refs/heads/main: badRefContent: <binary garbage>
error: non-monotonic index .git/objects/pack/<name>.idx
error: inflate: data stream error (incorrect header check)
fatal: bad object refs/remotes/origin/<branch>
```

Ordinary source files were damaged too: same size, same modification date, random bytes
inside.

## Root Cause

File contents had been replaced with random bytes. The damaged files all had the creation
time of the day the folders were downloaded back (`stat -c '%w'`), while their modification
times were older and preserved, so the copy round trip is the likely cause. Which step
broke them is unknown.

## Fix

First copy `.git` somewhere else. Every step below removes something.

```bash
cp -a .git ../repo.git.backup
git fsck --full
```

Move broken things out of the way, because git refuses to fetch while a ref is broken:

- refs under `.git/refs/` that are not a 40-character hash or `ref: ...`
- packs that fail `git verify-pack` (move the `.pack`, `.idx` and `.rev` together)
- loose objects named by `fsck`

Then download everything again, as if cloning, without losing local configuration:

```bash
git fetch --refetch --tags origin
```

Local branches can be rebuilt from the reflog. The second column of the last line is the
commit the branch pointed to:

```bash
tail -1 .git/logs/refs/heads/<branch>
git update-ref refs/heads/<branch> <hash>
```

Commits from branches deleted on GitHub are usually still reachable through their pull
requests:

```bash
git fetch --refetch origin '+refs/pull/*/head:refs/rescue/pr/*'
```

Finally check the working files. `git status` trusts cached file metadata before reading
contents, so hash every tracked file instead:

```bash
git ls-files -s | while read -r mode hash stage path; do
  [ -f "$path" ] || continue
  [ "$(git hash-object "$path")" = "$hash" ] || echo "$path"
done
```

The list includes your real uncommitted edits, so look before running
`git restore <path>`. Linked worktrees need the same check, and their pointer files
(`.git/worktrees/<name>/gitdir` and the worktree's `.git` file) can be damaged as well.

What cannot come back: commits never pushed whose objects were damaged, and files git
never tracked.

## Prevention

- Move repositories with `git clone`, `git bundle` or one archive file with a checksum,
  not by syncing thousands of small live files.
- Push before moving a machine or a folder.
- After any bulk copy, run `git fsck --full` on each repository while the original still
  exists.
