"""What the package workflows run on a pull request, and what only the release does (#136)."""

import yaml

from tests.paths import REPO_ROOT

WORKFLOWS = REPO_ROOT / ".github" / "workflows"


def _load(name):
    return yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))


def _steps(name):
    return [s for job in _load(name)["jobs"].values() for s in job.get("steps", [])]


def test_the_mac_package_check_builds_the_dmg_only():
    package = [s for s in _steps("package-macos.yml") if str(s.get("run", "")).startswith("npm run package")]
    assert package and all(s["run"] == "npm run package -- --mac dmg" for s in package)


def test_the_release_still_builds_the_updater_zip():
    builds = [str(s.get("run", "")) for s in _steps("release.yml") if "electron-builder" in str(s.get("run", ""))]
    assert builds and not any("--mac" in run for run in builds)


def test_the_release_runs_the_unit_tests_off_linux():
    runs = [s for s in _steps("release.yml") if "vitest run" in str(s.get("run", ""))]
    assert runs


def test_windows_on_arm_builds_and_installs_its_own_installer():
    """The native ARM64 installer is built on an ARM runner, not taken from the x64 build (#18)."""
    arm = _load("package-windows.yml")["jobs"]["windows-arm64"]
    assert arm["runs-on"] == "windows-11-arm" and "needs" not in arm
    runs = " ".join(str(s.get("run", "")) for s in arm["steps"])
    assert "npm run package -- --arm64" in runs and "test:install" in runs and "test:package" in runs


def test_the_release_builds_the_arm_installer_and_merges_the_two_windows_manifests():
    jobs = _load("release.yml")["jobs"]
    rows = {row["name"]: row["os"] for row in jobs["build"]["strategy"]["matrix"]["include"]}
    assert rows["windows-arm64"] == "windows-11-arm"
    assert jobs["manifest"]["needs"] == "build"


def test_every_packaging_check_still_runs_on_each_platform():
    for name in ("package-linux.yml", "package-macos.yml", "package-windows.yml"):
        runs = " ".join(str(s.get("run", "")) for s in _steps(name))
        assert "test:install" in runs and "test:package" in runs, name
    jobs = _load("package-windows.yml")["jobs"]
    uploaded = {s["with"]["name"] for s in jobs["build"]["steps"] if "upload-artifact" in str(s.get("uses"))}
    downloaded = {s["with"]["name"] for s in jobs["windows"]["steps"] if "download-artifact" in str(s.get("uses"))}
    assert downloaded and downloaded <= uploaded


def test_every_windows_bundle_names_its_architecture():
    """A bundle step that guessed from the runner could put x64 Python into the ARM64 installer (#18)."""
    arm = {s["name"]: s for s in _load("package-windows.yml")["jobs"]["windows-arm64"]["steps"] if "name" in s}
    assert arm["Build the bundle"]["env"]["DOOR_BUNDLE_ARCH"] == "arm64"
    builds = [s for s in _steps("package-windows.yml") + _steps("release.yml") if "bundle-python.ps1" in str(s.get("run", ""))]
    assert builds and all("DOOR_BUNDLE_ARCH" in s.get("env", {}) for s in builds)
