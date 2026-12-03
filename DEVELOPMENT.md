# Development

How the Subject Status workflow works inside, and how to compile, run and release it. For what it does and how to use it, see the [README](README.md).

## How it works

```
set_er_connection, set_time_range → get_timezone_from_time_range
set_string_var (subject group)
get_subject_status                   one call to EarthRanger's subjects API (active subjects)
                                     + subjectsubtypes/ for type names;
                                     time since = now − last_position_date, status by thresholds,
                                     in_range = last location on or after time_range.since
  ├─ draw_subject_status_table → persist_text → create_table_widget_single_view ─┐
  └─ filter_df (in_range) → persist_df_wrapper (csv/parquet)                     │
       → create_files_single_view ──────────────────────────────────────────────┴→ gather_dashboard(files)
```

The tasks live in [`ecoscope-workflows-ext-wd`](https://github.com/wildlife-dynamics/wd-partner_tasks/tree/main/src/ecoscope-workflows-ext-wd):

- `tasks/_subject_status.py`: `get_subject_status` and `draw_subject_status_table`;
- `tasks/_duration.py`: the d/h/m threshold type (`AmberAfter`, `RedAfter`). Its `pattern` has no look-around, because pydantic's Rust regex engine rejects it.

`draw_subject_status_table` reuses the platform's `draw_table` template (ag-grid) and splices in the status tags, the time and date formats, and the column filters. It raises if the template's splice markers change. `include_inactive: false` and the table controls are fixed in `spec.yaml` and not shown on the form.

An empty group, or a range with nobody in it, gives an empty table and empty files, not an error.

## Local development

```bash
make compile      # compile spec.yaml in the dev env (fast: --from-env)
make recompile    # same, and bump the workflow version
make run          # run with param.yaml against the real connection (results in OUTPUT_DIR)
make open         # open the HTML outputs
```

`param.yaml` names an EarthRanger connection only. The credentials come from the `ECOSCOPE_WORKFLOWS__CONNECTIONS__EARTHRANGER__<name>__*` environment variables. Override `PARAM_FILE`, `OUTPUT_DIR` and other defaults in `Makefile.local`.

The pixi `dev` environment (`pixi.toml`) has the workflow's requirements installed, so `--from-env` reads the tasks in-process instead of solving a throwaway environment. Keep its dependencies in step with `spec.yaml`.

## Releasing

`spec.yaml` pins `ecoscope-workflows-ext-wd` `0.0.23` from `https://repo.prefix.dev/ecoscope-workflows-custom/`. To try unreleased task changes, `make build` builds ext-wd from `EXT_LIB_DIR` (default `../wd-partner-tasks`) into a local channel; point the requirement at that channel. When the changes are merged, tag a new `wd-v*`, pin the published version, and compile the release build. It solves its own environment and writes the `pixi.lock` the Dockerfile installs with `--locked`; `--update` keeps that lock and bumps `VERSION.yaml`:

```bash
pixi run wt-compiler compile --spec spec.yaml --pkg-name-prefix=ecoscope-workflows \
    --results-env-var=ECOSCOPE_WORKFLOWS_RESULTS --clobber --update
```

## Checked on real data

Lion Guardians (`lg`), 3 Nov – 3 Dec 2026, against the published ext-wd 0.0.23: a group of 9 active subjects gave 5 listed (3 Silent, 1 Late, 1 Reporting) and 4 left out, with the same 5 in the CSV and Parquet. Imported into Ecoscope desktop, where it ran and showed both files in the Files tab.

## README diagrams

`docs/images/*.svg` are exported from the matching `*.excalidraw` files, which `docs/make_diagrams.py` writes (the sample names in them are made up). To change one, edit the script and re-run it, or open the `.excalidraw` file at [excalidraw.com](https://excalidraw.com), edit it, and export it as SVG with "Embed scene" off. Re-running the script overwrites edits made in Excalidraw.
