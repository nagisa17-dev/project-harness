# Project Harness

Project Harness is a Claude Code skill for keeping project plans, next actions, work logs, and lessons in a predictable place. Its templates are in Korean. The skill instructions and setup guide are in English.

## Install the skill

Copy `skill/` to `.claude/skills/project-harness/` in the workspace where Claude Code should discover it. For example, from this repository, set `WORKSPACE` to your workspace path and run:

```sh
: "${WORKSPACE:?Set WORKSPACE to an absolute workspace path}"
case "$WORKSPACE" in /*) ;; *) echo 'WORKSPACE must be absolute' >&2; exit 1 ;; esac
mkdir -p "$WORKSPACE/.claude/skills"
mkdir "$WORKSPACE/.claude/skills/project-harness" || exit 1
cp -R skill/. "$WORKSPACE/.claude/skills/project-harness/" || exit 1
cp LICENSE "$WORKSPACE/.claude/skills/project-harness/"
```

Ask Claude to use `project-harness` when creating or maintaining a project. The skill creates a plan, checklist, resumable state, and lessons file. Once the project runs, it adds an operational runbook and a work log. Review generated documents before committing them.

## Optional Claude Code hook

The hook tracks paths edited through the `Write` and `Edit` tools and asks the agent to scaffold a newly created project when it stops. It does not detect every way a file can be changed. It only considers project directories with a source file and checks their age. An existing harness, project instructions, or `.no-harness` marker skips a directory. On systems without directory birth time it uses the directory modification time, so detection is approximate.

Copy `hooks/harness_check.py` to `$WORKSPACE/.claude/hooks/harness_check.py` after checking that the destination does not exist. Merge the following into the workspace's `.claude/settings.json`, preserving any existing settings. Set `HARNESS_PROJECTS_ROOT` in the environment where Claude Code starts. It must be an absolute path. Project directories directly under the root are detected by default. Set `HARNESS_CATEGORIES` to comma-separated directory names if projects live one level under category directories, for example `apps,services`.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/harness_check.py\" collect"}]
      }
    ],
    "Stop": [
      {
        "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/harness_check.py\" check"}]
      }
    ]
  }
}
```

The commands use Claude Code's `CLAUDE_PROJECT_DIR` variable. `HARNESS_STATE_DIR` optionally selects a directory for per-session path lists. The default is `project-harness` under `$XDG_CACHE_HOME`, or `~/.cache/project-harness` when that variable is unset. `HARNESS_NEW_DIR_MAX_AGE_H` changes the default 24-hour detection window. The hook emits a block once per detected directory and session. Its state contains local file paths and can be deleted after those sessions finish.

Claude Code's [hook reference](https://code.claude.com/docs/en/hooks) describes events and configuration. The hook exits silently if its configuration or input is invalid so an optional helper cannot stop a session.

## Verify

Run `python3 -m unittest discover -s tests -v` from this repository. The tests use temporary directories and do not modify your projects.

## License

The skill, templates, and optional hook are available under the [MIT License](LICENSE).
Keep the copyright and license notice with copies or substantial portions you redistribute.
