# Subject Status

An EarthRanger workflow that answers one question at a glance: **which collars and devices have stopped reporting?** For every active subject in a subject group it shows how long it has been since the subject last sent a location, and tags it **Reporting**, **Late** or **Silent** by thresholds you set for each run.

It works on any site and any kind of subject: wildlife collars, ranger phones, radios, vehicle trackers. It produces one dashboard table and a CSV/Parquet copy of the same data in the run's Files tab.

## How it decides

### Status

![Status bands: Reporting up to the amber threshold, Late up to the red threshold, Silent beyond it](docs/status-rule.svg)

**Time since last reported** is measured from the moment the workflow runs to the subject's last location, e.g. `25d 2h 11m`. It does not depend on the end of the time range or on the timezone.

| Status | When |
|---|---|
| Reporting | time since ≤ amber threshold |
| Late | amber threshold < time since ≤ red threshold |
| Silent | time since > red threshold (the dot pulses) |

Both thresholds are set per run as days, hours and minutes, e.g. `1d`, `36h`, `90m` or `1d 6h 30m`. Red must be longer than amber.

### Who is listed: the time range

![Time range: subjects with a location on or after 'since' are listed; earlier or never-reported subjects are left out](docs/time-range.svg)

The time range decides which subjects appear. A subject is listed only if it sent at least one location on or after the start of the range. A location after the end still counts, because that subject is reporting now. Everyone else is left out of the table and of the downloaded files.

For example, take a group with 9 active subjects and a time range of 3 Nov – 3 Dec. 5 subjects sent a location in that period and are listed. The other 4 last reported before 3 Nov, or never, and are left out.

**Why:** subject groups often hold old or retired subjects, such as a collar that died last year or a phone that is no longer used. Without the time range they would sit at the top of the table as "Silent 400d" and bury the subjects that went quiet recently.

**Watch out:** a collar that stopped just before the start of the range is left out too, even though it may need action most. Use a range that is longer than your red threshold, for example the last 90 days.

Inactive subjects are always left out.

## Dashboard

One table, **Time Since Last Reported**, sorted longest silence first:

| Column | Shows |
|---|---|
| Subject | Subject name |
| Type | The site's display name for the subtype, e.g. "ER Mobile", "Lion" |
| Status | Reporting / Late / Silent tag |
| Time Since Last Reported | e.g. `5d 2h 58m`. It sorts by the real duration, not the text. |
| Last Reported (timezone) | e.g. `28 Nov 2026, 06:02`, in the time range's timezone, which the header names |
| Last Location | `-2.70310°, 37.33980°` (latitude, longitude) |

Click a header to sort, use a column's menu to filter, drag a header to move or resize a column, and use the download button for a CSV of the table. In dark mode the table follows Ecoscope's theme.

## Files tab

The same subjects as the table are saved as **CSV** and/or **Parquet** (`subject_status_<hash>`) and listed in the run's Files tab. Columns: `name`, `subject_type`, `status`, `minutes_since`, `last_reported` (UTC), `lat`, `lon`.

Files appear in Ecoscope desktop's Files tab only when they are declared in `result.json`. The workflow does this with `persist_df_wrapper` → `create_files_single_view` → `gather_dashboard(files=…)`.

## Parameters

In form order:

| Section | Parameter | Notes |
|---|---|---|
| Workflow Details | Name, Description | |
| Data Source | EarthRanger connection | |
| Time Range | Since, Until, Timezone | Decides who is listed (see above). Dates in the table use this timezone. |
| Subjects | Subject Group | Dropdown of the site's subject groups |
| Thresholds | Turn amber when no location for more than | Default `1d` |
| | Turn red when no location for more than | Default `3d`. Must be longer than amber. |
| Download File Format | CSV, Parquet | Both by default |

## How it works

![How it works: your choices and EarthRanger's subject data go into the workflow, which produces the dashboard table and the files](docs/how-it-works.svg)

1. `get_subject_status` makes **one call** to EarthRanger's subjects API for the group (active subjects only). Each subject comes back with the time and place of its latest fix (`last_position_date`, `last_position`), which EarthRanger keeps up to date from any of the subject's devices. No observations are downloaded, so a run takes seconds. Subtype display names come from `subjectsubtypes/`; if that call fails, the raw key is shown instead.
2. For each subject it works out the time since that fix, the status, and whether the fix is in the time range.
3. `draw_subject_status_table` draws the table. It reuses the platform's `draw_table` (ag-grid) and adds the status tags and formats on top.
4. `filter_df` keeps the listed subjects, and `persist_df_wrapper` saves them for the Files tab.

The two subject-status tasks and the d/h/m threshold type live in [`ecoscope-workflows-ext-wd`](https://github.com/wildlife-dynamics/wd-partner_tasks/tree/main/src/ecoscope-workflows-ext-wd) (`tasks/_subject_status.py`, `tasks/_duration.py`), released as 0.0.23.

An empty group, or a range with nobody in it, is a normal outcome: the table and files are empty, not an error.

## Checked on real data

Run on Lion Guardians (`lg`) for 3 Nov – 3 Dec 2026, against the published ext-wd 0.0.23. A staff group of 9 subjects gave 5 listed (3 Silent, 1 Late, 1 Reporting) and 4 left out. The table and the CSV/Parquet held the same 5 subjects. The workflow was also imported into Ecoscope desktop, where it ran and showed both files in the Files tab.

## Known limitations

- A threshold in the wrong format (e.g. `3 days`) is caught by the form, but the message is the form library's raw "must match pattern …". The field turns red and the format hint sits right under it. A readable message needs a change in Ecoscope web.
- Dates use the timezone's fixed UTC offset, as the platform's own tables do. In places with daylight saving, a date on the other side of a clock change shows 1 hour off.
- The CSV starts with an unnamed row-number column, written by the platform's save task.

## Local development

```bash
make compile      # compile spec.yaml in the dev env (fast: --from-env)
make recompile    # same, and bump the workflow version
make run          # run with param.yaml against the real connection (results in OUTPUT_DIR)
make open         # open the HTML outputs
```

`param.yaml` names an EarthRanger connection only. The credentials come from the `ECOSCOPE_WORKFLOWS__CONNECTIONS__EARTHRANGER__<name>__*` environment variables. Override `PARAM_FILE`, `OUTPUT_DIR` and other defaults in `Makefile.local`.

The pixi `dev` environment (`pixi.toml`) has the workflow's requirements installed, so `--from-env` reads the tasks in-process instead of solving a throwaway environment. Keep its dependencies in step with `spec.yaml`.

### Releasing

`spec.yaml` pins the published `ecoscope-workflows-ext-wd` (0.0.23, from `https://repo.prefix.dev/ecoscope-workflows-custom/`). To try unreleased task changes, run `make build` to build ext-wd from `EXT_LIB_DIR` (default `../wd-partner-tasks`) into a local channel, and point the requirement at that channel. When the changes are merged, tag a new `wd-v*`, pin the published version, and compile the release build. That build solves its own environment and writes the `pixi.lock` that the Dockerfile installs with `--locked`:

```bash
pixi run wt-compiler compile --spec spec.yaml --pkg-name-prefix=ecoscope-workflows \
    --results-env-var=ECOSCOPE_WORKFLOWS_RESULTS --clobber --update
```

### Diagrams

The pictures in this README are [Excalidraw](https://excalidraw.com) drawings. Each `docs/<name>.excalidraw` is the editable source and `docs/<name>.svg` is the export the README shows. To change one, open the `.excalidraw` file on excalidraw.com, edit it, and export it as SVG over the old file. `docs/make_diagrams.py` generated the first versions; running it again overwrites hand edits.
