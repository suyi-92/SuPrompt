---
name: su-git-commit-push
description: Draft Chinese Git commit messages from local state and handle explicit commit or push requests. “本次提交总结” and “拟提交信息” are read-only. An explicit commit normally includes an ordinary push of the authorized change unless the user requests local-only delivery.
---

# SU Git Commit and Push

## Purpose

Identify the requested repository, operation and scope before acting. A request for wording, including “本次提交总结”, “拟提交信息” or “prepare a commit message”, ends with the draft. Naming this skill alone grants no Git write permission. A push-only request concerns existing commits. An explicit commit request covers the changes the user authorized. An explicit path, staged-only choice, local-only request or narrower repository policy always applies.

## Required Live Check

Use current Git data for the named repository. Resolve its root, branch (including detached HEAD or an unborn initial branch), upstream, local ahead/behind information, conflicts and any in-progress operation. Inspect staged (`git diff --cached`, which also works without `HEAD`) and unstaged diffs separately and identify relevant deleted or untracked paths within scope. Keep the distinction between locally cached refs and a verified remote tip.

For wording only, use local read-only commands such as `git --no-optional-locks status` and scoped diffs. Do not fetch, refresh refs or the index, stage, commit, push or create a message file. If local commits are ahead, that fact does not change the request.

## Execution Workflow

1. **Draft only.** Use local evidence to write the title and numbered body below. If the user asked about an existing commit, describe that commit. If the proposed scope is empty, report it. Finish here.
2. **Push only.** Resolve the requested existing commits and single target branch. Do not stage or create a commit. Apply the pre-push verification and ordinary-push rules in steps 6–7 without including another branch, tag, submodule or unrelated local commit. If the target is already current, report it.
3. **Commit pre-check.** Check scope, status and operation state before staging. Stop on unresolved conflicts or a merge, rebase, cherry-pick or revert requiring a decision. Check remote state only when needed for an authorized push; a local-only commit requires no remote refresh.
4. **Build and verify candidate.** Build the intended change set according to the inclusion rules and review the exact candidate diff, including deletions and gitlinks. With **no authorized change to commit**, report the empty scope and stop; do not make an empty commit or push existing ahead commits as a fallback. A separate explicit push of named existing commits follows step 2.
5. **Create commit and post-commit gate.** Generate the message for the verified candidate diff. Pass multiline Chinese messages safely: prefer a UTF-8 (no BOM) temporary message file outside the repository with `git commit -F` (delete it afterward), or two `-m` arguments for the title and body with real newlines; on Windows PowerShell 5.1 avoid default text piping (ASCII corrupts Chinese) and literal `\n` escapes. Immediately after committing—and before any push—verify the actual commit's paths, patch (using `git diff-tree --root -p -r <SHA>` or `git show --format= --patch <SHA>` on an initial commit, plus `--stat` when needed), final commit message, and that pre-existing staging boundaries and unrelated working changes were preserved. If hooks or anything else cause an unexpected diff, message mismatch or index/working-tree mutation, stop before pushing, report the created commit hash and discrepancy, and never auto-re-stage, retry, amend or reset.
6. **Push target and pre-push check.** After a verified new commit, ordinary push of the current branch is the default; honor “仅本地／不推送” and stop here. Refuse automatic branch push on a detached HEAD and ask for the target. Target the configured upstream or an identified matching branch on `origin`; if neither exists, distinguish a verified absent remote branch from a remote query failure (never treat query failure as absence) and create the remote branch with `git push -u origin <branch>` only when first-time publication of that branch is authorized. Check the actual remote tip, the entire outgoing commit range, fast-forwardability, and that the local branch tip still matches the verified commit SHA. An unrelated ahead commit blocks that push; report the local commit and mismatch. Never include unrelated branches, tags or submodules, and never broaden the destination, rewrite history or force-push to resolve a mismatch or failure.
7. **Push and verify remote.** Execute a single-target ordinary push, then verify the target branch's actual remote SHA matches the verified commit. If the remote already contains the commit, report its verified state.

## Inclusion Rules

- Respect the named repositories, files and change boundaries. For an explicit whole-repository commit, inspect all current staged, unstaged, deleted and non-ignored untracked changes within that repository; if partial staging already exists, preserve confirmed hunk selections unless the user explicitly selects all working-tree changes. Do not infer a parent repository, sibling project, gitlink or release from that scope.
- Match the commit command to the staging state: use plain `git commit` only when the entire current index is authorized; for path-limited whole tracked files while unrelated changes are staged, prefer `git --literal-pathspecs commit --only -- <path>` (only when the complete file change is selected, since `--only` overrides partial staging in `<path>`); do not use unrestricted `git add -A` or commit a shared index containing unrelated changes.
- Protect pre-existing staged content outside the delivery and retain remaining unstaged hunks on staged-only or partially staged files. When authorized partial hunks coexist with out-of-scope staged changes, use a verifiable index-preserving isolation method; if mixed changes cannot be separated reliably, stop before modifying the index and identify the unresolved scope.
- Verify both the file list and the patch to be committed. Include an untracked artifact only if it belongs to the requested change. Stop if credentials, private keys or other material require a decision.

## Commit Message Format

Use exactly this format for the generated commit message:

```text
【苏忆】<本次提交主题概括>

1. ...
2. ...
3. ...
```

The numbered list must contain 1 to 5 points.

## Title Rules

- The first line is not a fixed title. Generate it dynamically from the actual changes being committed.
- Write it like a real developer's commit title: concise, natural, and specific.
- Include the main action, core object, key purpose, or result when the changes support it.
- Keep it to one line.
- Do not use vague titles such as `本次提交`, `提交总结`, `代码调整`, `若干优化`, or similarly empty wording.

## Commit Body Point Rules

- Each point must describe one core change included in the new commit.
- Use the pattern "changed what + purpose/result" when the inspected changes support a purpose/result.
- Merge supporting tests, scripts, config, generated resources, or fixtures into the main change item when they serve the same goal.
- Do not split points just to reach a count.
- Keep each point concise and readable.
- Prefer Chinese phrasing that sounds like a developer summarizing their own commit.
- Do not mechanically restate diff hunks.
- Do not simply list file names, class names, or function names.
- Do not invent product intent, user impact, or business purpose that is not supported by the inspected changes.

## Final Response

Answer in Chinese. For a draft return the proposed message or the empty-scope result. For push-only give the existing commit and verified target. For a local-only commit give the message and hash. For a completed commit and push give the message, hash and verified target. If a step fails, distinguish what already succeeded from the remaining blocker. Include any additional verification details the user explicitly requested.
