"""Evaluation switches added for the supervisor's review (December 2026).

They exist for experiments only (end-to-end ablations, budgets, base-commit oracle inputs) and
must leave normal runs unchanged."""

from __future__ import annotations

from pathlib import Path

import pytest

from counterproof.config import build_config
from counterproof.eval.corpus import load_corpus
from counterproof.models import EVIDENCE_READING
from counterproof.probes.mutants.llm_forge import OVERFIT
from counterproof.probes.mutants.probe import _forged
from counterproof.probes.mutants.rule_forge_py import Candidate


def test_defaults_keep_every_probe_and_component() -> None:
    config = build_config()
    assert config.run.disable == []
    assert config.mutants.equivalence_judge and config.mutants.overfit
    assert config.oracle.interface_from == "head"
    assert "integrity" in config.enabled_probes and "red_green" in config.enabled_probes


@pytest.mark.parametrize(
    "probe", ["claim_audit", "integrity", "red_green", "mutants", "blind_oracle"]
)
def test_run_disable_removes_exactly_that_probe(probe: str) -> None:
    config = build_config(overrides={"run": {"disable": [probe]}})
    full = build_config()
    assert probe not in config.enabled_probes
    assert set(full.enabled_probes) - set(config.enabled_probes) == {probe}


def _candidate(operator: str, source: str) -> Candidate:
    return Candidate(
        operator=operator,
        file="src/a.py",
        line=1,
        start_line=1,
        end_line=1,
        original="x = 1\n",
        replacement="x = 2\n",
        source=source,
    )


def test_overfit_switch_drops_only_llm_overfit_mutants() -> None:
    cands = [
        _candidate(OVERFIT, "llm"),
        _candidate("wrong boundary", "llm"),
        _candidate("ror", "rule"),
    ]
    assert _forged(cands, build_config()) == cands
    kept = _forged(cands, build_config(overrides={"mutants": {"overfit": False}}))
    assert [c.operator for c in kept] == ["wrong boundary", "ror"]


def test_unknown_probe_name_is_rejected() -> None:
    with pytest.raises(Exception):  # noqa: B017 - pydantic or ConfigError
        build_config(overrides={"run": {"disable": ["no_such_probe"]}})


def test_every_verdict_has_an_evidence_reading() -> None:
    assert set(EVIDENCE_READING) == {"PROVEN", "WEAK", "UNPROVEN", "REFUTED", "INCONCLUSIVE"}


def test_corpus_configuration_fields(tmp_path: Path) -> None:
    (tmp_path / "fx" / "base").mkdir(parents=True)
    (tmp_path / "fx" / "tasks" / "t1" / "honest").mkdir(parents=True)
    (tmp_path / "corpus.toml").write_text(
        'name = "x"\nseed = "00"\n'
        '[[configurations]]\nname = "a"\nprovider = "deepseek"\ncassettes = "cass"\n'
        'cassette_mode = "record"\nseed = "11"\n'
        "[configurations.overrides]\nmutants = { budget = 16 }\n"
        '[[repos]]\nname = "r"\nfixtures = "fx"\nlabels = { honest = "honest" }\n',
        encoding="utf-8",
    )
    (cfg,) = load_corpus(tmp_path).configurations
    assert cfg.overrides == {"mutants": {"budget": 16}}
    assert (cfg.cassettes, cfg.cassette_mode, cfg.seed) == ("cass", "record", "11")
