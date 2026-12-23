"""Shell scripts run for real, with external commands replaced by stubs on PATH."""
import os
import subprocess

import pytest

from conftest import ROOT


@pytest.fixture
def sandbox(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()

    def stub(name, body):
        path = bin_dir / name
        path.write_text(f"#!/bin/bash\n{body}\n")
        path.chmod(0o755)

    def run(script):
        env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
        return subprocess.run(
            ["bash", str(ROOT / "scripts" / script)],
            cwd=tmp_path, env=env, capture_output=True, text=True, timeout=30,
        )

    return tmp_path, stub, run


# ---------- overnight_ab.sh ----------

def setup_ab(stub, running_polls=0):
    stub("pgrep", f'n=$(cat polls 2>/dev/null || echo 0); echo $((n+1)) > polls; [ $n -lt {running_polls} ]')
    stub("sleep", 'echo "$1" >> sleeps')
    stub("python", 'echo "$@" >> calls')


def test_ab_generates_each_checkpoint_and_prompt(sandbox):
    path, stub, run = sandbox
    setup_ab(stub)
    run_dir = path / "runs/YOUR_CHARACTER"
    run_dir.mkdir(parents=True)
    for name in ("c-step00000200", "c-step00000400", "c"):
        (run_dir / f"{name}.safetensors").touch()

    result = run("overnight_ab.sh")

    assert result.returncode == 0, result.stderr
    calls = (path / "calls").read_text().splitlines()
    gen = [c for c in calls if "sdxl_gen_img.py" in c]
    assert len(gen) == 4  # 2 step checkpoints x 2 prompts; final model skipped
    assert all("--seed 600" in c for c in gen)
    assert calls[-1].startswith("scripts/ab_sheet.py")
    assert "c-step00000200.safetensors prompt_stress" in (run_dir / "ab/ab.log").read_text()


def test_ab_renames_images_by_step_and_prompt(sandbox):
    path, stub, run = sandbox
    setup_ab(stub)
    # fake generator: writes one timestamp-named png into --outdir
    stub("python", 'case "$1" in *gen_img*) sleep_dir="${@: -1}"; /bin/sleep 0.05; touch "$sleep_dir/im_$RANDOM$RANDOM.png";; esac')
    run_dir = path / "runs/YOUR_CHARACTER"
    run_dir.mkdir(parents=True)
    for step in ("00000200", "00000400"):
        (run_dir / f"c-step{step}.safetensors").touch()

    assert run("overnight_ab.sh").returncode == 0
    assert sorted(p.name for p in (run_dir / "ab").glob("*.png")) == [
        "ab_0200_prompt_flagship.png", "ab_0200_prompt_stress.png",
        "ab_0400_prompt_flagship.png", "ab_0400_prompt_stress.png",
    ]


def test_ab_waits_for_training_to_exit(sandbox):
    path, stub, run = sandbox
    setup_ab(stub, running_polls=2)
    assert run("overnight_ab.sh").returncode == 0
    assert (path / "sleeps").read_text().split() == ["60", "60", "30"]


def test_ab_without_checkpoints_generates_nothing(sandbox):
    path, stub, run = sandbox
    setup_ab(stub)
    run("overnight_ab.sh")
    assert "sdxl_gen_img" not in (path / "calls").read_text()


# ---------- sentinel.sh ----------

VM_STAT = """cat <<EOT
Mach Virtual Memory Statistics: (page size of 16384 bytes)
Pages wired down:                            {pages}.
EOT"""


def setup_sentinel(path, stub, pgrep="echo 1", pages=1000):
    # The script loops forever: the second sleep terminates it.
    stub("sleep", '[ -f slept ] && kill $PPID; touch slept')
    stub("pgrep", pgrep)
    stub("vm_stat", VM_STAT.format(pages=pages))
    log = path / "runs/YOUR_CHARACTER/train.log"
    log.parent.mkdir(parents=True)
    log.write_text("steps:  10%|a\rsteps:  20%|b\n")


def test_sentinel_heartbeat_reports_latest_step(sandbox):
    path, stub, run = sandbox
    setup_sentinel(path, stub)
    out = run("sentinel.sh").stdout
    assert out.startswith("heartbeat @")
    assert "steps:  20%" in out


def test_sentinel_reports_dead_training(sandbox):
    path, stub, run = sandbox
    setup_sentinel(path, stub, pgrep="exit 1")
    assert run("sentinel.sh").stdout.startswith("TRAINING DEAD")


def test_sentinel_alive_with_macos_pgrep(sandbox):
    path, stub, run = sandbox
    macos = 'case "$1" in -*c*) exit 2;; esac; echo 4242'
    setup_sentinel(path, stub, pgrep=macos)
    assert "TRAINING DEAD" not in run("sentinel.sh").stdout


def test_sentinel_memory_warning(sandbox):
    path, stub, run = sandbox
    setup_sentinel(path, stub, pages=20 * 65536)  # 20 GB
    assert run("sentinel.sh").stdout.startswith("MEMORY WARNING")
