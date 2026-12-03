# subject-status

Ecoscope workflow: for each subject in an EarthRanger subject group, how long since it last
reported a location, tagged **Reporting**, **Late** or **Silent**. At a glance, which collars or
devices have stopped reporting and need someone to act.

## Dashboard

One table, "Time Since Last Reported": Subject, Type (the site's subtype name), Status,
Time Since Last Reported, Last Reported (in the time range's timezone), Last Location
(latitude, longitude). Sorted longest silence first. Click a header to sort, use a column's
filter menu to filter, drag a header to move or resize a column, and use the download button
for a CSV. Subjects with no location in the time range are left out.

## Parameters

| Section | Field | Notes |
|---|---|---|
| Data Source | EarthRanger connection | |
| Time Range | Since, Until, Timezone | See "Time range" below. Dates in the table use this timezone. |
| Subjects | Subject Group | Dropdown of the site's subject groups. |
| Subjects | Include Inactive Subjects | Off by default: inactive subjects are left out. |
| Thresholds | Turn amber when no location for more than | d/h/m duration, default `1d`. |
| Thresholds | Turn red when no location for more than | d/h/m duration, default `3d`. Must be longer than amber. |

Durations are numbers followed by `d`, `h` or `m`, in that order, each at most once:
`1d`, `6h`, `90m`, `1d 6h 30m`.

## Status rule

Time since last reported is measured from when the workflow runs (UTC now), not from the end
of the time range.

- Reporting: time since ≤ amber threshold
- Late: amber < time since ≤ red threshold
- Silent: time since > red threshold

## Time range

Only subjects whose last location falls on or after the start of the time range are listed
(a location after the end still counts). The rest are left out of the table.

## Known limitation

A threshold in the wrong format (e.g. `3 days`) is caught by the form, but the message is
rjsf's raw "must match pattern …". The field turns red with the format hint right under it.
Readable error text needs a change in Ecoscope web.

## Development

```sh
make compile   # build ext-wd into the local channel, compile spec.yaml
make run       # run with param.yaml against the real EarthRanger connection
make open      # open the HTML outputs
```

`make compile` uses wt-compiler 0.11.2's `compile --from-env`. The pixi `dev` environment
(`pixi.toml`) has the workflow's requirements installed, so the compiler reads the tasks
in-process instead of building a throwaway environment. Keep the `dev` dependencies in step
with `spec.yaml`. `make run` runs the generated CLI in that same `dev` environment.

`param.yaml` names an EarthRanger connection only. The credentials come from the
`ECOSCOPE_WORKFLOWS__CONNECTIONS__EARTHRANGER__<name>__*` environment variables.

ext-wd is taken from the local channel `/tmp/ecoscope-workflows-custom/release/artifacts`
until the subject status tasks are released. `make build` (run by `make compile`) builds it
from `EXT_LIB_DIR`, which defaults to `../wd-partner-tasks-subject-status`. The local
channel must stay first in channel priority.
