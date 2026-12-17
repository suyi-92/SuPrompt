#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILLS_SOURCE_ROOT="$REPO_ROOT/skills"

TARGET="codex"
FORCE=0
DRY_RUN=0
LIST_ONLY=0
REQUESTED_SKILLS=()

usage() {
  cat <<'EOF'
用法：./scripts/install-skills.sh [选项]

选项：
  --target <codex|antigravity|both>  目标目录，默认 codex (~/.agents/skills)
  --skill <name>                     指定安装的技能名（可多次传入或逗号分隔，默认全部）
  --force                            覆盖更新已存在的同名技能目录
  --dry-run                          仅预览将执行的操作，不写入文件
  --list                             列出仓库内所有可用 Skills
  -h, --help                         显示本帮助信息

环境变量覆盖（可选）：
  SUPROMPT_CODEX_SKILLS_DIR          覆盖 Codex 目标目录（默认 ~/.agents/skills）
  SUPROMPT_AGY_SKILLS_DIR            覆盖 Antigravity 目标目录（默认 ~/.gemini/config/skills）
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      [[ $# -ge 2 ]] || { echo "错误：--target 缺少参数" >&2; exit 1; }
      TARGET="$(printf '%s' "$2" | tr '[:upper:]' '[:lower:]')"
      shift 2
      ;;
    --skill)
      [[ $# -ge 2 ]] || { echo "错误：--skill 缺少参数" >&2; exit 1; }
      IFS=',' read -r -a parts <<< "$2"
      for part in "${parts[@]}"; do
        trimmed="$(printf '%s' "$part" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
        [[ -n "$trimmed" ]] && REQUESTED_SKILLS+=("$trimmed")
      done
      shift 2
      ;;
    --force)
      FORCE=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --list)
      LIST_ONLY=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "错误：未知参数 $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "$TARGET" in
  codex|antigravity|both) ;;
  *)
    echo "错误：--target 仅支持 codex、antigravity 或 both（当前：$TARGET）" >&2
    exit 1
    ;;
esac

if [[ ! -d "$SKILLS_SOURCE_ROOT" ]]; then
  echo "错误：未找到 skills 目录：$SKILLS_SOURCE_ROOT" >&2
  exit 1
fi

AVAILABLE_SKILLS=()
while IFS= read -r dir; do
  [[ -f "$dir/SKILL.md" ]] && AVAILABLE_SKILLS+=("$(basename "$dir")")
done < <(find "$SKILLS_SOURCE_ROOT" -mindepth 1 -maxdepth 1 -type d | sort)

if [[ ${#AVAILABLE_SKILLS[@]} -eq 0 ]]; then
  echo "错误：skills 目录下未发现包含 SKILL.md 的有效技能：$SKILLS_SOURCE_ROOT" >&2
  exit 1
fi

get_description() {
  local skill_md="$1/SKILL.md"
  sed -n '1,20p' "$skill_md" | sed -n 's/^[[:space:]]*description:[[:space:]]*//p' | head -n 1 | sed "s/^[\"']//;s/[\"']$//"
}

if [[ $LIST_ONLY -eq 1 ]]; then
  echo "SuPrompt 可用 Skills（共 ${#AVAILABLE_SKILLS[@]} 项）："
  for name in "${AVAILABLE_SKILLS[@]}"; do
    desc="$(get_description "$SKILLS_SOURCE_ROOT/$name")"
    echo "  - $name: $desc"
  done
  exit 0
fi

SELECTED_SKILLS=()
if [[ ${#REQUESTED_SKILLS[@]} -eq 0 ]]; then
  SELECTED_SKILLS=("${AVAILABLE_SKILLS[@]}")
else
  for req in "${REQUESTED_SKILLS[@]}"; do
    found=0
    for avail in "${AVAILABLE_SKILLS[@]}"; do
      if [[ "$req" == "$avail" ]]; then
        found=1
        break
      fi
    done
    if [[ $found -eq 0 ]]; then
      echo "错误：未找到名为 '$req' 的技能。可用技能：${AVAILABLE_SKILLS[*]}" >&2
      exit 1
    fi
    dup=0
    if [[ ${#SELECTED_SKILLS[@]} -gt 0 ]]; then
      for existing in "${SELECTED_SKILLS[@]}"; do
        if [[ "$existing" == "$req" ]]; then
          dup=1
          break
        fi
      done
    fi
    [[ $dup -eq 0 ]] && SELECTED_SKILLS+=("$req")
  done
fi

CODEX_ROOT="${SUPROMPT_CODEX_SKILLS_DIR:-$HOME/.agents/skills}"
AGY_ROOT="${SUPROMPT_AGY_SKILLS_DIR:-$HOME/.gemini/config/skills}"

TARGET_LABELS=()
TARGET_PATHS=()
case "$TARGET" in
  codex)
    TARGET_LABELS+=("Codex (~/.agents/skills)")
    TARGET_PATHS+=("$CODEX_ROOT")
    ;;
  antigravity)
    TARGET_LABELS+=("Antigravity (~/.gemini/config/skills)")
    TARGET_PATHS+=("$AGY_ROOT")
    ;;
  both)
    TARGET_LABELS+=("Codex (~/.agents/skills)" "Antigravity (~/.gemini/config/skills)")
    TARGET_PATHS+=("$CODEX_ROOT" "$AGY_ROOT")
    ;;
esac

installed=0
updated=0
skipped=0

for i in "${!TARGET_PATHS[@]}"; do
  label="${TARGET_LABELS[$i]}"
  dest_root="${TARGET_PATHS[$i]}"
  echo "目标目录 [$label] -> $dest_root"

  if [[ $DRY_RUN -eq 0 ]]; then
    mkdir -p "$dest_root"
  fi

  for name in "${SELECTED_SKILLS[@]}"; do
    src_dir="$SKILLS_SOURCE_ROOT/$name"
    dest_dir="$dest_root/$name"

    if [[ -d "$dest_dir" ]] && [[ "$(cd "$src_dir" && pwd)" == "$(cd "$dest_dir" && pwd)" ]]; then
      echo "错误：源路径与目标路径相同，已中止操作：$dest_dir" >&2
      exit 1
    fi

    exists=0
    [[ -e "$dest_dir" ]] && exists=1

    if [[ $exists -eq 1 && $FORCE -eq 0 ]]; then
      echo "  [跳过] $name 已存在（如需覆盖更新请加 --force）：$dest_dir"
      skipped=$((skipped + 1))
      continue
    fi

    if [[ $DRY_RUN -eq 1 ]]; then
      if [[ $exists -eq 1 ]]; then
        echo "  [预览] 将覆盖更新 $name -> $dest_dir"
        updated=$((updated + 1))
      else
        echo "  [预览] 将全新安装 $name -> $dest_dir"
        installed=$((installed + 1))
      fi
      continue
    fi

    if [[ $exists -eq 1 ]]; then
      rm -rf "$dest_dir"
    fi
    mkdir -p "$dest_dir"
    cp -R "$src_dir/." "$dest_dir/"

    if [[ $exists -eq 1 ]]; then
      echo "  [已更新] $name -> $dest_dir"
      updated=$((updated + 1))
    else
      echo "  [已安装] $name -> $dest_dir"
      installed=$((installed + 1))
    fi
  done
done

prefix="[完成]"
[[ $DRY_RUN -eq 1 ]] && prefix="[预览汇总]"
echo "$prefix 新安装: $installed，覆盖更新: $updated，跳过: $skipped"
if [[ $skipped -gt 0 && $FORCE -eq 0 ]]; then
  echo "提示：已跳过已存在的技能目录。如需用本仓库最新版本覆盖，请追加 --force 参数。"
fi
if [[ $DRY_RUN -eq 0 && $((installed + updated)) -gt 0 ]]; then
  echo "如客户端技能列表未立即刷新，请重启 Codex 或 Antigravity。"
fi
