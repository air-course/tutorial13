# Tutorial13
State Estimation for Unitree Go2 

In this tutorial, you will build a state estimator for a legged robot using an Extended Kalman Filter (EKF). The estimator fuses:

- IMU data (for motion prediction)
- Foot contact information (for drift correction)

## Editing the notebooks (maintainers)

You only need this if you change the notebooks and push to this repo. Students can skip it.

The notebooks are edited and run in Deepnote, which adds its own cells and metadata to every notebook. Git removes these automatically on `git add` (see `.gitattributes` and `tools/strip_deepnote.py`), so only real changes are committed. Your notebook files stay as Deepnote saved them, and outputs are kept.

This needs Python 3 with `nbformat` (`pip install nbformat`) and a one-time setup in each clone, run from the repo folder:

```bash
git config filter.nbformat.clean "python3 tools/strip_deepnote.py %f"
git config filter.nbformat.required true
git config diff.ipynb.textconv "python3 -c \"import sys, nbformat; [print('# ===== cell %d (%s) =====' % (i, c.cell_type), c.source, sep='\\\\n') for i, c in enumerate(nbformat.read(sys.argv[1], as_version=4).cells)]\""
```

The first line turns on the clean-up. The second makes `git add` stop with an error if the clean-up fails (for example when `nbformat` is missing) instead of quietly committing the notebook with the Deepnote metadata. The third makes `git diff` show only the code and text of each cell instead of the raw notebook JSON (use `git diff --no-textconv` to see the raw file).

Without this setup, notebooks are committed with the Deepnote metadata and every run shows up as a large diff. After a Deepnote run, `git status` may list a notebook as modified even if only metadata changed; that clears after `git add`.
