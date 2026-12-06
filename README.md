# Forma Mechanical

An independent agent skill for building dimensioned mechanical parts with [Forma v0.4.5](https://github.com/wrong-nebula/forma/tree/v0.4.5). It pairs a compact modelling workflow with operation references, parametric examples and tests that measure the exported triangles.

## Install in OpenCode

Download and extract the repository, then open a terminal in the folder containing this README and SKILL.md. Copy the entire skill so the agent can follow its relative links.

Windows PowerShell, per user:

```powershell
$d = "$HOME\.config\opencode\skills\forma-mechanical"; New-Item -ItemType Directory -Force -Path $d | Out-Null; Copy-Item -Path AGENTS.md,LICENSE,LIMITATIONS.md,README.md,SKILL.md,lessons.jsonl,requirements.txt,agents,assets,recipes,reference,scripts,tests -Destination $d -Recurse -Force
```

Linux or macOS, per user:

```sh
d="$HOME/.config/opencode/skills/forma-mechanical" && mkdir -p "$d" && cp -R AGENTS.md LICENSE LIMITATIONS.md README.md SKILL.md lessons.jsonl requirements.txt agents assets recipes reference scripts tests "$d/"
```

For a project-only install, place the same files under `.opencode/skills/forma-mechanical/` in the project. See [OpenCode skill discovery](https://opencode.ai/docs/skills/).

## Use with other agents

For an agent that supports SKILL.md, copy the folder into its documented skill directory under the name `forma-mechanical`. For an agent with ordinary file access, keep the repository in its workspace and instruct it to read [SKILL.md](SKILL.md) before modelling. The agent needs shell access to run the native CLI, or a separately configured Forma MCP server for supported operations.

## Runtime and first check

Install the native Forma CLI separately from the [upstream project](https://github.com/wrong-nebula/forma/tree/v0.4.5). Run `forma --version` and confirm `forma 0.4.5`. Use the native executable for local OBJ or STL imports. The sandboxed npm host requires request assets for imports. Installing this skill does not install Forma.

From the skill folder, with native Forma on PATH:

```sh
forma eval --strict --json --out sleeve.stl recipes/sleeve.pipe
```

For the Python utilities, install Python 3.10+ and run the following inside your Python environment:

```sh
python -m pip install -r requirements.txt
```

The core regression suite uses only the Python standard library:

```sh
python tests/regression.py /absolute/path/to/forma
```

On Windows pass the full path to forma.exe instead. See the [recipe index](recipes/index.md) for test-specific inputs, [limitations](LIMITATIONS.md) for known failures, and [verification evidence](reference/evidence.md) for measured tolerances and their scope.

## Licence

The original skill material is distributed under GPL-3.0-or-later. See [LICENSE](LICENSE). Bundled Forma material in [reference/official](reference/official/) retains the upstream copyright notices and [upstream GPL licence](reference/official/LICENSE).
