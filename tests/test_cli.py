"""CLI 四个入口的可机检行为。"""

import pytest

from novaos.cli import main


def test_version_exits_zero() -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0


def test_check_outputs_distribution(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--check"]) == 0
    output = capsys.readouterr().out
    assert '"distribution": "nova-kiosk"' in output
    assert '"safety_gate_rejects_auto": true' in output


def test_simulate_runs_without_hardware(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--simulate", "--slots", "20", "--ticks", "3"]) == 0
    output = capsys.readouterr().out
    assert '"batches": 3' in output
    assert '"all_frozen": true' in output


def test_invalid_role_exits_two() -> None:
    assert main(["--role", "guest", "--check"]) == 2
