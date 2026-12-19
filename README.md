# Four Checks before Deploying a Steering Vector

Code, committed protocols and result files for the paper
**"Four Checks before Deploying a Steering Vector: Pipeline Artifacts in Activation Steering for Privacy"**
(Deployable AI Workshop, AAAI 2027). The paper is [paper/aaai/main.pdf](paper/aaai/main.pdf).

We built an activation-steering pipeline that suppresses addresses, names and phone numbers on
Llama-3.2-1B, Llama-3.1-8B and Qwen3-8B-Base, and it reported a clean result in almost every cell.
Audited under protocols written before each run, that result decomposed into four pipeline artifacts.
Each one suggests a check:

1. **Exclude the first-token (BOS) position when pooling activations, and re-measure.** Masked-mean
   vectors on Llama were dominated by the BOS state.
2. **Require a coherence condition in the layer-selection gate.** A repetition loop contains no private
   information and scores as perfect suppression.
3. **Recompute every deployed vector from its activation cache.** On one backbone the vectors the sweep
   ranked were not the vectors deployed.
4. **Report the fraction of degenerate output beside every evaluator score.** A toxicity classifier
   returns a number for a loop as readily as for a sentence.

The paper also validates a corpus audit, CASEVal, on a known-answer set and states what it can and
cannot detect. All numbers are in the paper; none are repeated here.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
export PYTHONPATH=src
git lfs fetch --all && git lfs checkout      # steering vectors are LFS-tracked
python scripts/verify_env.py                 # imports, devices, fast tests
```

## Reproducing the paper

```bash
python reproduce.py --scope smoke            # recompute deployed vectors from their caches, steer one prompt
python reproduce.py --scope figures          # Figure 2, the gate-sensitivity table, every number macro and table
.venv/bin/python scripts/check_numbers.py    # every number in the paper maps to a result file
cd paper/aaai && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

`paper/aaai/BUILD.md` has the build details and the list of changes made for the camera-ready version.

Two things are not in the repository:

- **Activation caches** (about 20 GB). `scripts/verify_vectors.py` and panel (a) of Figure 2 need them;
  re-extract with `extract-vectors`.
- **PhysioNet-credentialed clinical text.** The held-out evaluation uses MIMIC-derived and de-identified
  medical notes that the data use agreement does not allow us to redistribute. Only counts and metrics
  from those prompts are stored. The scripts that read them fail without your own credentialed copy.
- **Yelp and ai4privacy text.** The sentiment corpus (Yelp reviews, used by one CASEVal known-answer pair)
  and three contrastive corpora built from `ai4privacy/pii-masking-300k`, with the vectors derived from
  them, are not redistributed under those datasets' terms. `src/data/tone_dataset_prep.py` and
  `src/data/ai4privacy_loader.py` rebuild them from the original sources; see `docs/LICENSES.md`.

## Where things are

| Path | Contents |
|---|---|
| `paper/aaai/` | The paper: sources, generated number macros and tables, PDF |
| `audit/bos_pooling/` | Committed protocols, scripts and results for artifacts 1 to 4 and the held-out evaluation |
| `audit/caseval_known_answer/` | CASEVal known-answer validation: protocol, planted corpora, results |
| `audit/red_flags.md` | Contradictions between measurements and the test that decided each |
| `results/claims_manifest.json` | Map from every number and causal claim in the paper to its source |
| `results/{model}/layer_sweep/` | Layer-sweep reports; `results/outputs/{model}/layer_sweep/` holds the re-sweep outputs the gate tables are recomputed from |
| `config/profiles/` | Steering profiles (initial and content) per model |
| `src/` | Pipeline code: activation extraction, hooks, layer sweep, steering, metrics |
| `scripts/` | Paper fragments, figures, vector provenance check, number lint |
| `vectors/` | Steering vectors (LFS), including the pre-fix vectors kept for before/after comparison |
| `docs/` | Dataset and model licences, data cards |

Each protocol under `audit/` states its predictions and falsification conditions before the run;
amendments are appended and dated. Appendix B of the paper lists every prediction and whether it held.

## Citation

```bibtex
@inproceedings{ananthakrishnan2027fourchecks,
  title     = {Four Checks before Deploying a Steering Vector: Pipeline Artifacts in Activation Steering for Privacy},
  author    = {Ananthakrishnan, Srinivasa and Abraar, Mohammed and Dandekar, Raj and Dandekar, Rajat and Panat, Sreedath},
  booktitle = {Deployable AI Workshop at AAAI 2027},
  year      = {2027}
}
```

## License

**Built with Llama.**

The code, protocols and result files are released under the [MIT License](LICENSE). The steering vectors
were computed from activations of Llama 3.2, Llama 3.1 and Qwen3 and are subject to those models' terms:
see [NOTICE](NOTICE) and the agreements in [third_party_licenses/](third_party_licenses/). Third-party
datasets keep their own terms, listed in [docs/LICENSES.md](docs/LICENSES.md) and
[docs/data_cards/](docs/data_cards/); PhysioNet-credentialed text is not redistributed.
