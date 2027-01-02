"""Step definitions for static-site-build.feature (primary build flow)."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from pytest_bdd import given, parsers, scenario, then, when

FEATURE = "../../features/static-site-build.feature"


@scenario(FEATURE, "npm build produces PWA index and classic recipe box")
def test_npm_build_produces_dist():
    pass


@given(
    parsers.parse('"{script}" is the implementation of "{npm_target}"'),
    target_fixture="build_metadata",
)
def build_implementation(repo_root: Path, script: str, npm_target: str) -> dict:
    pkg = json.loads((repo_root / "package.json").read_text(encoding="utf-8"))
    assert npm_target == "npm run build"
    assert pkg["scripts"]["build"] == f"bash {script}"
    return {"script": script}


@given(
    parsers.parse(
        '"{file}" sets "buildCommand" to "{build_cmd}" and "outputDirectory" to "{out_dir}"'
    ),
)
def vercel_build_config(repo_root: Path, file: str, build_cmd: str, out_dir: str) -> None:
    cfg = json.loads((repo_root / file).read_text(encoding="utf-8"))
    assert cfg.get("buildCommand") == build_cmd
    assert cfg.get("outputDirectory") == out_dir


@given(
    parsers.parse(
        'committed static files exist under "{web_dir}" including "{html_name}"'
    ),
)
def committed_static_files(repo_root: Path, web_dir: str, html_name: str) -> None:
    assert (repo_root / web_dir / html_name).is_file()


@given(parsers.parse('the Svelte PWA lives under "{pwa_dir}/"'))
def pwa_directory(repo_root: Path, pwa_dir: str) -> None:
    assert (repo_root / pwa_dir / "package.json").is_file()


@when(
    parsers.parse('I run "{npm_cmd}" from the repository root'),
    target_fixture="build_result",
)
def run_npm_build(repo_root: Path, npm_cmd: str) -> subprocess.CompletedProcess[str]:
    assert npm_cmd == "npm run build"
    return subprocess.run(
        ["npm", "run", "build"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )


@then(parsers.parse('a "{dirname}" directory is created'))
def dist_directory_created(repo_root: Path, dirname: str, build_result) -> None:
    assert build_result.returncode == 0, build_result.stderr or build_result.stdout
    assert (repo_root / dirname).is_dir()


@then(parsers.parse('"{rel_path}" exists'))
def path_exists(repo_root: Path, rel_path: str, build_result) -> None:
    assert build_result.returncode == 0, build_result.stderr or build_result.stdout
    assert (repo_root / rel_path).is_file()


@then(parsers.parse('the build prints that the site is ready in "{dirname}"'))
def build_ready_message(dirname: str, build_result) -> None:
    assert build_result.returncode == 0, build_result.stderr or build_result.stdout
    combined = f"{build_result.stdout}\n{build_result.stderr}"
    assert re.search(rf"ready in .*{re.escape(dirname)}", combined, re.I)