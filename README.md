# subject-status

Ecoscope workflow: for each subject in an EarthRanger subject group, how long since it last
reported a location, tagged **Reporting**, **Late** or **Silent**. At a glance, which collars or
devices have stopped reporting and need someone to act.

## Dashboard

One table, "Time Since Last Reported": Subject, Type (the site's subtype name), Status,
Time Since Last Reported, Last Reported (in the time range's timezone), Last Location
(latitude, longitude). Sorted longest silence first. Click a header to sort, use a column's
filter menu to filter, drag a header to move or resize a column, and use the download button
for a CSV. Subjects with no location in the time range are left out. Inactive subjects are
always left out.

## Files

The run's Files tab lists the subject status data as CSV and/or Parquet (`subject_status_<hash>`),
with the same subjects as the table. Columns: `name`, `subject_type`, `status`, `minutes_since`,
`last_reported` (UTC), `lat`, `lon`.

## Parameters

| Section | Field | Notes |
|---|---|---|
| Data Source | EarthRanger connection | |
| Time Range | Since, Until, Timezone | See "Time range" below. Dates in the table use this timezone. |
| Subjects | Subject Group | Dropdown of the site's subject groups. |
| Thresholds | Turn amber when no location for more than | d/h/m duration, default `1d`. |
| Thresholds | Turn red when no location for more than | d/h/m duration, default `3d`. Must be longer than amber. |
| Download File Format | CSV, Parquet | Both by default. The subject status data is saved in the chosen formats and listed in the run's Files tab. |

Durations are numbers followed by `d`, `h` or `m`, in that order, each at most once:
`1d`, `6h`, `90m`, `1d 6h 30m`.

## Status rule

Time since last reported is measured from when the workflow runs (UTC now), not from the end
of the time range.

- Reporting: time since ≤ amber threshold
- Late: amber < time since ≤ red threshold
- Silent: time since > red threshold

## Time range

The time range decides which subjects are listed: a subject is shown only if it sent at least
one location in that period (a location after the end still counts). The rest are left out of
the table and of the downloaded files.

For example, a group with 9 active subjects and a time range of 3 Nov – 3 Dec: 5 sent a
location in that period and are listed as Reporting, Late or Silent. The other 4 last reported
before 3 Nov, or never, and are left out.

Why: subject groups often hold old or retired subjects (a collar that died last year, a phone no
longer in use). Without the time range they would sit at the top of the table as "Silent 400d"
and bury the subjects that went quiet recently.

Watch out: a collar that stopped just before the start of the time range is left out too, even
though it may need action most. To catch these, use a longer time range than your thresholds,
for example the last 90 days.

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

The subject status tasks come from ecoscope-workflows-ext-wd 0.0.23 on
`https://repo.prefix.dev/ecoscope-workflows-custom/`. To try unreleased task changes, `make build`
builds ext-wd from `EXT_LIB_DIR` (default `../wd-partner-tasks`) into a local channel.
