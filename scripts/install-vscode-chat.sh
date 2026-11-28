#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
target="${HOME}/.copilot"
dry_run=false
skill_profile=core
install_review_extension=false

usage() {
  printf 'Usage: %s [--target PATH] [--skills core|all] [--install-review-extension] [--dry-run]\n' "$0"
  printf 'Installs the core skill profile by default; use --skills all for the complete catalog.\n'
  printf 'Custom targets need VS Code discovery configuration.\n'
}

while (($#)); do
  case "$1" in
    --target)
      [[ $# -ge 2 ]] || { usage >&2; exit 2; }
      target="$2"
      shift 2
      ;;
    --dry-run)
      dry_run=true
      shift
      ;;
    --install-review-extension)
      install_review_extension=true
      shift
      ;;
    --skills)
      [[ $# -ge 2 ]] || { usage >&2; exit 2; }
      skill_profile="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      printf 'Unknown argument: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

case "$skill_profile" in
  core|all) ;;
  *)
    printf 'Unknown skill profile: %s\n' "$skill_profile" >&2
    usage >&2
    exit 2
    ;;
esac

for directory in skills agents instructions; do
  [[ -d "${repo_root}/${directory}" ]] || {
    printf 'Missing source directory: %s\n' "${repo_root}/${directory}" >&2
    exit 1
  }
done

all_skills=()
for skill_file in "$repo_root"/skills/*/SKILL.md; do
  all_skills+=("$(basename "$(dirname "$skill_file")")")
done

mapfile -t core_skills < <(
  awk -F'|' '
    /^\|/ {
      skill = $3
      tier = $4
      gsub(/^[[:space:]`]+|[[:space:]`]+$/, "", skill)
      gsub(/^[[:space:]]+|[[:space:]]+$/, "", tier)
      if (tier == "core") print skill
    }
  ' "$repo_root/skills/SKILLS_MANIFEST.md"
)

if [[ "$skill_profile" == core ]]; then
  selected_skills=("${core_skills[@]}")
else
  selected_skills=("${all_skills[@]}")
fi

for skill in "${selected_skills[@]}"; do
  [[ -f "$repo_root/skills/$skill/SKILL.md" ]] || {
    printf 'Manifest profile references a missing skill: %s\n' "$skill" >&2
    exit 1
  }
done

printf 'Install target: %s\n' "$target"
printf 'Skill profile: %s (%d of %d skills)\n' "$skill_profile" "${#selected_skills[@]}" "${#all_skills[@]}"
printf '%s -> %s\n' "${repo_root}/skills" "${target}/skills"
printf '%s -> %s\n' "${repo_root}/agents" "${target}/agents"
printf '%s -> %s\n' "${repo_root}/instructions" "${target}/instructions"
review_vsix="${repo_root}/extensions/frontend-review-dispatcher/frontend-review-dispatcher.vsix"
if [[ "$install_review_extension" == true ]]; then
  printf 'Review Extension: %s (code --install-extension)\n' "$review_vsix"
  [[ -f "$review_vsix" ]] || { printf 'Build the review VSIX first; see extensions/frontend-review-dispatcher/README.md\n' >&2; exit 1; }
  command -v code >/dev/null || { printf 'VS Code CLI is required to install the review Extension.\n' >&2; exit 1; }
fi

if [[ "$dry_run" == true ]]; then
  exit 0
fi

mkdir -p "$target/skills" "$target/agents" "$target/instructions"

# Retire only the catalog entries removed by this migration. Never follow a
# redirected runtime directory when pruning, and preserve unrelated customizations.
canonical_target=$(cd "$target" && pwd -P)
canonical_skills=$(cd "$target/skills" && pwd -P)
canonical_agents=$(cd "$target/agents" && pwd -P)
[[ "$canonical_skills" == "$canonical_target/skills" ]] || {
  printf 'Refusing to prune a redirected skills directory: %s\n' "$target/skills" >&2
  exit 1
}
[[ "$canonical_agents" == "$canonical_target/agents" ]] || {
  printf 'Refusing to prune a redirected agents directory: %s\n' "$target/agents" >&2
  exit 1
}
retired_skills=(webapp-testing playwright-cli playwright-best-practices browser-testing-with-devtools accessibility accessibility-compliance fixing-motion-performance animation-performance frontend-debug-workflow frontend-task-preflight antd writing-skills tailwind-design-system)
for skill in "${retired_skills[@]}"; do
  retired="$canonical_skills/$skill"
  [[ "${retired%/*}" == "$canonical_target/skills" ]] || exit 1
  if [[ -L "$retired" ]]; then
    rm -- "$retired"
  elif [[ -d "$retired" ]]; then
    rm -rf -- "$retired"
  fi
done

declare -A selected_skill_set=()
for skill in "${selected_skills[@]}"; do
  selected_skill_set["$skill"]=1
done
for skill in "${all_skills[@]}"; do
  if [[ -z "${selected_skill_set[$skill]+selected}" ]]; then
    unselected="$canonical_skills/$skill"
    [[ "${unselected%/*}" == "$canonical_target/skills" ]] || exit 1
    if [[ -L "$unselected" ]]; then
      rm -- "$unselected"
    elif [[ -d "$unselected" ]]; then
      rm -rf -- "$unselected"
    fi
  fi
done

retired_agents=(frontend-debug.agent.md frontend-task-preflight.agent.md frontend-researcher.agent.md frontend-plan-reviewer.agent.md)
for agent in "${retired_agents[@]}"; do
  retired="$canonical_agents/$agent"
  [[ "${retired%/*}" == "$canonical_target/agents" ]] || exit 1
  if [[ -L "$retired" || -f "$retired" ]]; then
    rm -- "$retired"
  fi
done

for skill in "${selected_skills[@]}"; do
  mkdir -p "$target/skills/$skill"
  cp -a "$repo_root/skills/$skill/." "$target/skills/$skill/"
done
for catalog_file in README.md SKILLS_MANIFEST.md VALIDATION_REPORT.md; do
  [[ -f "$repo_root/skills/$catalog_file" ]] && cp -a "$repo_root/skills/$catalog_file" "$target/skills/"
done
cp -a "$repo_root/agents/." "$target/agents/"
cp -a "$repo_root/instructions/." "$target/instructions/"
if [[ "$install_review_extension" == true ]]; then
  code --install-extension "$review_vsix"
fi

printf 'Installed %s skill profile (%d skills); VS Code profile settings and BYOK credentials were not changed.\n' "$skill_profile" "${#selected_skills[@]}"
printf 'Start a Local session, select your tool-capable BYOK model, then open Chat: Open Customizations and inspect Chat Diagnostics.\n'
printf 'Confirm agents/instructions are discovered from the installed target; register custom locations in the active profile if needed.\n'
printf 'Native Copilot requires adapted agent configuration and its task schema; enabling BYOK alone does not convert Local agents.\n'
printf 'Staged/branch review also requires Frontend Review Dispatcher; build/install its VSIX and configure the intended model.\n'
