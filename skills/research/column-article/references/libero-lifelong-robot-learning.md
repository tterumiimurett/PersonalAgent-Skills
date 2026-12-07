# LIBERO lifelong robot learning article notes

Session artifact for converting `LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning` into desktop + WeChat HTML.

## Verified source identity

- Title: `LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning`
- arXiv: `2306.03310`, v1 submitted 2023-06-05, v2 revised 2023-10-14
- Authors: Bo Liu, Yifeng Zhu, Chongkai Gao, Yihao Feng, Qiang Liu, Yuke Zhu, Peter Stone
- Primary URLs:
  - arXiv: `https://arxiv.org/abs/2306.03310`
  - PDF: `https://arxiv.org/pdf/2306.03310`
  - TeX source: `https://arxiv.org/src/2306.03310`
  - Project page: `https://libero-project.github.io/main.html`
  - GitHub: `https://github.com/Lifelong-Robot-Learning/LIBERO`
  - Docs: `https://lifelong-robot-learning.github.io/LIBERO/`
  - Dataset: `https://huggingface.co/datasets/yifengzhu-hf/LIBERO-datasets`

## Useful source facts for future articles

- LIBERO is a benchmark for lifelong learning in decision-making (LLDM), focused on knowledge transfer in robot manipulation.
- It distinguishes declarative knowledge (objects, concepts, spatial relations) from procedural knowledge (actions and behaviors).
- It provides 130 language-conditioned manipulation tasks grouped into four suites:
  - `LIBERO-Spatial`: 10 tasks, controlled spatial relation shift.
  - `LIBERO-Object`: 10 tasks, controlled object type shift.
  - `LIBERO-Goal`: 10 tasks, controlled task-goal / procedural shift.
  - `LIBERO-100`: 100 tasks with entangled object interactions and motor skills; split as `LIBERO-90` for pretraining and `LIBERO-10` for downstream lifelong-learning evaluation.
- Demonstrations: 50 high-quality human teleoperation trajectories per task, collected with 3Dconnexion SpaceMouse.
- Metrics: FWT (forward transfer, higher better), NBT (negative backward transfer, lower better), AUC (overall success-rate curve summary, higher better).
- Compared methods/axes: BC-RNN, BC-Transformer, BC-ViLT; Experience Replay, EWC, PackNet; sequential finetuning and multitask baselines; language embeddings; task orderings; supervised pretraining.
- Notable reported findings:
  - Architecture design matters as much as the lifelong-learning algorithm.
  - Sequential finetuning can outperform evaluated lifelong-learning algorithms in forward transfer.
  - PackNet helps reduce forgetting but can suffer on forward transfer / capacity.
  - Task ordering changes performance; PackNet showed statistically significant sensitivity.
  - Rich pretrained language embeddings did not significantly beat Task-ID embeddings in the reported setup.
  - Basic supervised pretraining on LIBERO-90 can hurt downstream LLDM performance on LIBERO-10.

## Figure extraction notes

The arXiv TeX source contains ready-to-use figures under `figures/`. Good article figures:

- `figures/libero_fig1.pdf` -> render to PNG for benchmark overview.
- `figures/libero_fig2.png` -> procedural generation pipeline.
- `figures/metric.png` -> FWT / NBT / AUC explanation.
- `figures/taskorder.png` -> task ordering sensitivity.
- `figures/pretrain.png` -> pretraining effects.
- `figures/libero_100.png` -> task examples.

PyMuPDF (`fitz`) can render `libero_fig1.pdf` if `pdftoppm` is not available:

```python
import fitz
from pathlib import Path
p = Path('source/figures/libero_fig1.pdf')
doc = fitz.open(str(p))
pix = doc[0].get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
pix.save('figures/libero_fig1.png')
```

## Verification pattern used

- Write outputs:
  - `/home/clawdbot/public/libero-lifelong-robot-learning-desktop/index.html`
  - `/home/clawdbot/public/libero-lifelong-robot-learning-wechat/index.html`
  - assets under `/home/clawdbot/public/libero-lifelong-robot-learning-assets/`
- Verify local routes with curl:
  - `http://127.0.0.1:8090/libero-lifelong-robot-learning-desktop/`
  - `http://127.0.0.1:8090/libero-lifelong-robot-learning-wechat/`
- Verify public routes with curl separately.
- Browser verification can use localhost even when public raw-IP browsing through the browser proxy returns an upstream 502; do not treat that as page failure if terminal curl public returns 200. Report the exact split: public curl OK, browser local OK, public browser proxy blocked/failed if it happens.
- Check image load in browser via `document.images`: require `complete === true` and `naturalWidth > 0`; also check no horizontal overflow and no console JS errors.
