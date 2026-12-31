"""Install the skills with the real APM, from a tagged copy of this repository.

The copy stands in for GitHub: Git is told to fetch it wherever APM asks for `REPOSITORY`, a
name that does not exist there. `nwb-convert` depends on a skill in dandi/dandi-skills, which
is fetched from GitHub.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ci"))
from tag_skills import REPO, find_skills, wanted_tags  # noqa: E402

# Git sets these for hooks and `git rebase --exec`. With them, the commands below would commit to
# and tag the repository that is being tested instead of the copy.
for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
    os.environ.pop(name, None)

REPOSITORY = "apm-fixtures/nwb-skills"
SKILLS = find_skills(REPO)
VERSIONS = {skill.name: yaml.safe_load((skill / "apm.yml").read_text())["version"] for skill in SKILLS}


def run(*args, cwd, env=None):
    subprocess.run(args, cwd=cwd, env=env, check=True)


def files(directory):
    """The content of every file, without the repository LICENSE that APM adds to each skill."""
    paths = [path for path in directory.rglob("*") if path.is_file() and "__pycache__" not in path.parts]
    return {str(path.relative_to(directory)): path.read_bytes() for path in paths if path.name != "LICENSE"}


def release(source, tags=()):
    """Commit everything in `source`, and tag the commit."""
    identity = ("-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false")
    run("git", "init", "--quiet", "--initial-branch", "main", cwd=source)
    run("git", "add", "--force", ".", cwd=source)  # also files that a cache folder ignores
    run("git", *identity, "commit", "--quiet", "--message", "Release", cwd=source)
    for tag in tags:
        run("git", "update-ref", f"refs/tags/{tag}", "HEAD", cwd=source)


def stand_in(env, repository, source):
    """`env`, with Git fetching `source` in place of a repository on GitHub."""
    env = dict(env)
    count = int(env.get("GIT_CONFIG_COUNT", 0))
    for offset, suffix in enumerate(("", ".git")):  # APM tries both spellings
        env[f"GIT_CONFIG_KEY_{count + offset}"] = f"url.{source.as_uri()}.insteadOf"
        env[f"GIT_CONFIG_VALUE_{count + offset}"] = f"https://github.com/{repository}{suffix}"
    env["GIT_CONFIG_COUNT"] = str(count + 2)
    return env


@pytest.fixture(scope="module")
def env(tmp_path_factory):
    """An environment where `REPOSITORY` is a copy of the skills here, with their version tags."""
    root = tmp_path_factory.mktemp("apm")
    source = root / "source"
    for skill in SKILLS:
        shutil.copytree(skill, source / skill.name, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(REPO / "LICENSE", source)
    release(source, wanted_tags(REPO))
    env = {**os.environ, "APM_HOME": str(root / "home"), "APM_CACHE_DIR": str(root / "cache")}
    env.pop("CLAUDECODE", None)  # APM also installs for the agent that it runs in
    return stand_in(env, REPOSITORY, source)


@pytest.fixture(scope="module")
def project(tmp_path_factory, env):
    """A project that has installed every skill by version, as the README describes."""
    project = tmp_path_factory.mktemp("project")
    run("git", "init", "--quiet", cwd=project)
    for name, version in VERSIONS.items():
        run("apm", "install", f"{REPOSITORY}/{name}#{version}", "--target", "claude", cwd=project, env=env)
    return project


def test_versions_are_locked(project):
    lock = yaml.safe_load((project / "apm.lock.yaml").read_text())
    locked = {entry["virtual_path"]: entry for entry in lock["dependencies"] if entry["repo_url"] == REPOSITORY}
    assert {name: entry["version"] for name, entry in locked.items()} == VERSIONS
    assert sorted(entry["resolved_tag"] for entry in locked.values()) == wanted_tags(REPO)


def test_skills_are_installed_whole(project):
    installed = project / ".claude/skills"
    for skill in SKILLS:
        assert files(installed / skill.name) == files(skill)
    assert {path.name for path in installed.iterdir()} == {*VERSIONS, "dandiset-metadata"}


def test_restore_from_lock(project, env, tmp_path):
    for name in ("apm.yml", "apm.lock.yaml"):
        shutil.copy(project / name, tmp_path)
    run("git", "init", "--quiet", cwd=tmp_path)
    run("apm", "install", "--frozen", cwd=tmp_path, env=env)
    run("apm", "audit", "--ci", cwd=tmp_path, env=env)
    assert files(tmp_path / ".claude/skills") == files(project / ".claude/skills")


def test_dependency_can_be_pinned(env, tmp_path):
    """A project can choose its own version of dandiset-metadata next to nwb-convert."""
    skill = tmp_path / "source/dandiset-metadata"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: dandiset-metadata\ndescription: Stand-in.\n---\n")
    (skill / "apm.yml").write_text('name: dandiset-metadata\nversion: "0.1.0"\n')
    release(skill.parent, ["dandiset-metadata--v0.1.0"])
    (skill / "new.md").write_text("Not released yet.\n")
    release(skill.parent)
    env = stand_in({**env, "APM_CACHE_DIR": str(tmp_path / "cache")}, "dandi/dandi-skills", skill.parent)

    project = tmp_path / "project"
    project.mkdir()
    run("git", "init", "--quiet", cwd=project)
    nwb_convert = f"{REPOSITORY}/nwb-convert#{VERSIONS['nwb-convert']}"
    for package in (nwb_convert, "dandi/dandi-skills/dandiset-metadata#0.1.0"):
        run("apm", "install", package, "--target", "claude", cwd=project, env=env)
    lock = yaml.safe_load((project / "apm.lock.yaml").read_text())
    (locked,) = [entry for entry in lock["dependencies"] if entry["name"] == "dandiset-metadata"]
    assert locked["resolved_tag"] == "dandiset-metadata--v0.1.0"
