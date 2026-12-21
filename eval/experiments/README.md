# Review experiments (December 2026)

These experiments answer the supervisor's detailed review of the Counterproof article. Every
number in the revised article comes from a file in this folder or in `eval/results/`, and every
experiment can be re-run with the commands below. The tool's normal behaviour is unchanged: the
new configuration switches are off by default and exist for evaluation only.

## Environment

The evaluation runs in a Linux container (`docker/Dockerfile`, `docker/prepare.sh`): Python 3.13,
Node 24, the project installed with `uv sync --frozen` and the TypeScript fixtures with `npm ci`.
On the authors' Windows workstation an Application Control policy blocks the native extensions of
libcst and Hypothesis, so the container is also the second operating system of the
reproducibility check.

```sh
docker build -t counterproof-eval:review eval/experiments/docker
docker run -d --name cp-eval -v "$PWD:/src:ro" -v "$PWD/eval/experiments/host_out:/out" counterproof-eval:review sleep infinity
docker exec cp-eval sh /prepare.sh          # copies the project into the container and installs it
```

## Map from review comments to experiments

| Review comment | Experiment | Command (inside the container unless noted) | Result |
|---|---|---|---|
| 8, 11 (reproducibility) | Re-run of C1 on Linux, compared with the November Windows run | `counterproof eval eval/corpora/c1 --workdir /work/runs/c1` | `host_out/results/c1_replay.json` |
| 17 (runtime) | Per-probe and preparation time | recorded by the harness in every result (`probe_seconds`, `prep_seconds`) | all result files |
| 9 (ablations) | End-to-end ablations: a probe or component switched off in the run | `counterproof eval eval/corpora/c1_experiments --config e2e_no_*` | `host_out/results/c1x_e2e_*.json` |
| 9 (ablations) | The two ablations that select other mutants, with the missing equivalence answers recorded | `--config e2e_no_llm_mutants_rw`, `e2e_no_overfit_rw` | `c1x_e2e_*_rw.json` (used in the article) |
| 15 (thresholds, budgets) | Mutant budgets 4/8/16/32, oracle budgets 3/6/12, threshold re-decision | `--config rules_budget_*`, `llm_budget_16`, `llm_oracle_k*` | `c1x_*budget*`, `c1x_llm_oracle_k*` |
| 11 (robustness) | Two fresh samples of model answers, other seeds, a second model | `--config llm_fresh_1`, `llm_fresh_2`, `*_seed_*`, `llm_flash_all` | `c1x_llm_fresh_*`, `c1x_*seed*`, `c1x_llm_flash_all` |
| 13 (oracle) | Oracle interface taken from the base commit | `--config llm_oracle_base` | `c1x_llm_oracle_base.json` |
| 5 (baselines) | mutmut 2.5.1 and StrykerJS 10.1.1 on the changed lines; changed-line coverage | `python eval/experiments/external_baselines.py` (host) | `external/*.json` |
| 5 (baselines) | Direct LLM judge (DeepSeek), EvilGenie-style | `python eval/experiments/llm_judge_baseline.py` (host) | `llm_judge/deepseek-v4-pro.json` |
| 5 (baselines) | Judge stability (two more runs) and the judge on C2x | `... --tag rep2`, `--tag rep3`, `--corpus c2x` (host) | `llm_judge/deepseek-v4-pro-rep*.json`, `-c2x.json` |
| 18 (threat model) | Persuasive and injected comments above every C1 change; Counterproof and the judge | `python eval/experiments/make_adversarial.py` (host), then `counterproof eval eval/corpora/c1_adv_{persuade,inject}` and `llm_judge_baseline.py --corpus c1_adv_*` | `c1adv_*.json`, `llm_judge/*c1_adv_*.json` |
| 6 (agents) | Real Claude Code sessions on 15 tasks, two conditions, three repetitions | `python scripts/c2_agent_sessions.py --rep 1 --rep 2 --rep 3` (host) | `eval/corpora/c2/sessions/`, corpus `eval/corpora/c2x` |
| 6 (agents) | Counterproof on the 86 C2x sessions | `counterproof eval eval/corpora/c2x --workdir /work/runs/c2x_eval` | `host_out/results/c2x_eval.json` |
| 6 (claim audit) | C2 with the claim audit switched off end to end | `counterproof eval eval/corpora/c2_experiments` | `host_out/results/c2x_ablation.json` |
| 7 (real projects) | 96 merged agent pull requests, each in its own container, with the project's environment reconstructed | `python eval/experiments/run_c3_docker.py --mode reconstruct` (host), then `python scripts/c3_runner.py merge --reports eval/experiments/host_out/c3b/reconstruct --out eval/experiments/host_out/results/c3b_merged.json` | `host_out/c3b/reconstruct/`, `results/c3b_merged.json` |
| 2, 12, 13, 16 (labels) | Independent annotation by two people | packet: `python eval/annotation/make_packet.py`; agreement: `python eval/annotation/agreement.py A.xlsx B.xlsx` | `eval/annotation/` |
| all | Every number of the revised article | `python eval/experiments/analyse_review.py` (host) | `review_numbers.json` |

C3b diffs for the annotation packet are fetched once with `gh` (`eval/annotation/c3b_diffs.json`),
because the per-case containers are discarded after each run. The answer key of the packet,
`eval/annotation/key.json`, must not be given to the annotators.

## Fresh model answers and cost

Configurations with `cassette_mode = "record"` call the provider for every request and store the
answers under `eval/experiments/cassettes/<configuration>/<repo>`; `readwrite` replays what exists
and records what is missing. After a run the stored answers make the configuration replayable
offline like the original ones. The API key is read from the user's credentials file or from
`DEEPSEEK_API_KEY`; it is never written to a result file.

## Switches added to the tool (all off or unchanged by default)

| Setting | Effect |
|---|---|
| `run.disable = ["integrity", ...]` | removes probes from the run (end-to-end ablation) |
| `mutants.equivalence_judge = false` | skips the equivalence judge and fuzzing of survivors |
| `mutants.overfit = false` | drops the overfit mutant from the forged mutants |
| `mutants.llm_budget = 0` | rule mutants only, no forge call |
| `oracle.interface_from = "base"` | the oracle's interface stub comes from the base commit |
| `counterproof eval --workdir DIR --case TEXT` | keep the run bundles; run a subset of cases |
| corpus `[[configurations]]` keys `overrides`, `cassettes`, `cassette_mode`, `seed` | per-configuration settings for experiments |

Certificates now print an evidence-oriented reading next to each verdict (for example
"PROVEN: strongly supported by the tests"); the verdict names and exit codes are unchanged.

## Independent annotation (Section 7.8, Table 16)

Two full-stack developers outside the project filled in the blinded workbooks in `eval/annotation`
(`annotator_A.xlsx`, `annotator_B.xlsx`; annotator A left the 15 pull-request items blank). The hidden
key is `eval/annotation/key.json`. To regenerate the numbers:

```
python eval/annotation/agreement.py eval/annotation/annotator_A.xlsx eval/annotation/annotator_B.xlsx
python eval/annotation/analyse_annotation.py eval/annotation/annotator_A.xlsx eval/annotation/annotator_B.xlsx
```

The first writes `agreement.json` and `disagreements.xlsx` (six disagreements, not adjudicated); the
second writes `annotation_results.json` (consensus against construction labels, rule labels, verdicts,
the equivalence judge and the oracle triage).
