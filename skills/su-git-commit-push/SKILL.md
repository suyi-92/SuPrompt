---
name: su-git-commit-push
description: Draft Chinese Git commit messages from local state and handle explicit commit or push requests. “本次提交总结” and “拟提交信息” are read-only. An explicit commit normally includes an ordinary push of the authorized change unless the user requests local-only delivery.
---

# SU Git Commit and Push

## Choose the operation

Honor the user's repository, path, hunk and staged-only limits and any narrower repository policy. Naming this skill grants no Git write permission.

| Request | Action |
| --- | --- |
| Draft only | “本次提交总结”, “拟提交信息” or a request for wording. Inspect locally, return the draft and stop. |
| Local-only commit | An explicit commit with “仅本地” or “不推送”. Commit the authorized change, run the Post-Commit Gate and stop. No remote refresh. |
| Commit & push | An explicit commit defaults to an ordinary push after both gates pass. |
| Push only | Verify the requested existing commit and run the Pre-Push Gate. Never stage or commit. |

## Local evidence

- For drafts, prefix **every** Git command with `git --no-optional-locks -c diff.autoRefreshIndex=false`, adding `--no-lazy-fetch` where supported. Never refresh the index or refs, fetch missing objects (even implicitly), stage, write a message file, commit or push. Skip commands that could trigger lazy fetching. Report missing evidence separately from an empty scope.
- Identify the root, branch (including detached or unborn HEAD), upstream, cached ahead/behind counts, conflicts and operation state. Inspect `diff --cached` (also on an unborn branch) and `diff` separately. Read relevant new files. Use NUL-delimited paths, e.g. `status --porcelain=v1 -z --untracked-files=all` and `diff --name-status -z -M`. Preserve both rename paths.
- For an existing commit, describe its actual patch. For a whole-repository request, include staged, unstaged, deleted and relevant non-ignored untracked files. Preserve partial staging unless all working changes were explicitly selected. Never infer authorization for a parent, sibling, submodule or release.

## Prepare the commit

1. Record the branch, baseline HEAD (or unborn state), expected parents, index and working changes. Stop before staging on unresolved conflicts or **any** merge (even conflict-free `MERGE_HEAD`), rebase, cherry-pick, revert, `am` or sequencer state lacking explicit authorization for this task. Check worktree-specific state via `git rev-parse --git-path`. Recheck before committing.
2. Inspect the exact candidate paths and patch, including deletions, modes and gitlinks. Flag credentials, private keys, `.env*` and conspicuous non-ignored temporary or build artifacts before inclusion. Stop on unresolved risks. For an empty scope, report it and stop without an empty commit or a fallback push of earlier commits.
3. Choose isolation **before** changing the index. Verify the resulting candidate against the selected content and record the expected remaining staged and unstaged changes.

| Selection | Isolation |
| --- | --- |
| Entire index authorized | Stage only authorized paths or hunks as needed. Use a normal commit. Never use unrestricted `git add -A`. |
| Whole tracked files alongside unrelated staging | `git --literal-pathspecs commit --only -- <path>` takes the entire working file. Require an existing HEAD and tracked paths. Exclude unborn branches, untracked new files and partial selections. For a rename supply both old and new paths from the NUL-delimited list. |
| Other isolated changes | Build a separate `GIT_INDEX_FILE` from the baseline (empty for unborn HEAD) with only the intended paths or hunks. Plan how to reconcile the regular index to **new HEAD + original remaining staged changes**. Restoring the stale index can stage the inverse of the commit. If separation or reconciliation cannot be verified, stop beforehand. Never use a global reset. |

## Commit message

```text
【苏忆】<本次提交主题概括>

1. <核心改动及目的或结果>
2. <另一项独立改动>
```

Write one specific Chinese subject based on the actual change. Avoid “本次提交”, “提交总结”, “代码调整” and “若干优化”. Use 1–5 numbered points after a blank line. Group supporting tests and configuration with the change they serve. Avoid file inventories and unsupported claims.

**Windows PowerShell 5.1** requires a unique temporary file outside the repository for multiline Chinese messages. Write real newlines with `[System.IO.File]::WriteAllText($path, $message, [System.Text.UTF8Encoding]::new($false))` (UTF-8 without BOM). Use `git commit -F <file>` with the chosen isolation options before `--`. In `finally`, delete only the file created for this attempt. Never use `-m` here. Native argument parsing can strip embedded double quotes and split arguments containing spaces. Other shells with verified argument handling may use two `-m` arguments or the same file method.

## Post-Commit Gate

After **every** commit attempt, including a nonzero exit, capture the exit code and reread the branch, HEAD, actual parents, index and working tree. Compare against the recorded baseline and candidate even if a hook failed.

1. Determine whether a new commit exists. If so, verify the exact parents (only the expected baseline for a normal commit, none for an initial commit), paths, modes, patch and final message. Use `git diff-tree --root -p -r <sha>` for a root commit. For an authorized merge verify every expected parent and the resulting tree.
2. For a matching new commit made with a temporary index, first verify both indexes against their expected states. Reconcile the regular index as planned, then verify all remaining staging and working changes. Preserve unrelated work.
3. Report **no commit created**, **created and verified**, or **created with discrepancies**, with the actual SHA when created. On nonzero exit, hook failure, drift or uncertain outcome, stop and explain. Never automatically re-stage, retry, amend, reset or push on failure.

## Pre-Push Gate

1. **Destination.** Resolve one authorized remote and branch from explicit instructions, upstream or a confirmed matching branch on `origin`. Detached HEAD needs an explicit target. Inspect `git remote get-url --push --all <remote>` without exposing credentials. Stop on multiple URLs, destination mismatch, mirror mode or ambiguity.
2. **Source.** Pin the full verified commit SHA. For a branch-tip push, recheck that the same branch still points to that SHA immediately before pushing. For a named non-tip commit, use that exact SHA throughout and exclude later commits. Never substitute HEAD.
3. **Remote baseline.** Query the exact `refs/heads/<branch>` at the effective push destination with `git ls-remote`. Cached refs are insufficient. A failed query never proves absence. Stop if a requested new branch already exists. If the destination already contains the commit, report its actual state and stop.
4. **Outgoing history.** For an existing branch require a fast-forward and review the count and every commit reachable in `<remote-sha>..<verified-sha>`, including merged history. For a verified absent branch require first-publication authorization and review **all** history reachable from the selected SHA (`git rev-list --count HEAD` and `git rev-list --oneline HEAD` for a verified HEAD, otherwise use the pinned SHA). Incomplete history or any unauthorized commit blocks publication.
5. **Push once.** Recheck the source, destination and baseline. Use exactly one explicit refspec without a leading `+`. Never force, inherit a configured push mapping, follow tags or recursively push submodules.

```text
git push --no-follow-tags --recurse-submodules=no <remote> <verified-sha>:refs/heads/<branch>
```

Requery the actual remote branch and require its SHA to match the verified SHA. Report failures or divergence without rewriting history. Only after verified first publication and separate tracking authorization, run `git branch --set-upstream-to=<remote>/<branch> <local-branch>` and verify the upstream.

## Final response

Answer in Chinese. Return the draft or empty-scope result for wording requests. Otherwise report the actual commit SHA, the new message if created, the verified destination if pushed, and any remaining blocker.
