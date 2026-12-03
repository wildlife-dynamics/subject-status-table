# Subject Status

This Ecoscope workflow shows, for every subject in an EarthRanger subject group, how long it has been since the subject last sent a location. Each one is tagged **Reporting**, **Late** or **Silent** by two thresholds you set, so you can see at a glance which collars, phones, radios or trackers have stopped reporting and need someone to act.

It works for any EarthRanger site and any kind of subject. The run takes seconds, because it reads each subject's latest location rather than downloading observations.

<p align="center">
  <img src="docs/images/how-it-works.svg" alt="How it works: subjects and their last location in EarthRanger, the group and thresholds chosen in Ecoscope, and the results: a table with Reporting, Late and Silent tags, and CSV or Parquet files" width="100%">
</p>

---

## How to run it

Open the workflow in Ecoscope and fill in the config page from top to bottom. The defaults work on a first run; you only need to pick the data source, the period and the group.

1. **Workflow Details:** a name for this run, for example `Collared lions · Dec 2026`, and an optional description.
2. **Data Source:** the site's EarthRanger connection.
3. **Time Range:** **Since** to **Until**, and the **Timezone**. Only subjects that sent a location in this period are listed; see [Who is listed](#who-is-listed). Dates in the table are shown in this timezone.
4. **Subjects → Subject Group:** pick the group from the list. Inactive subjects are always left out.
5. **Thresholds:** how long without a location turns a subject amber, then red. `1d` and `3d` by default. See [Setting the thresholds](#setting-the-thresholds).
6. **Download File Format:** **CSV** and/or **Parquet**, both by default. The listed subjects are saved in these formats in the Files tab.
7. Press **Run**.

### What it reads from EarthRanger

- **The active subjects in the group**, with their name and type.
- **Each subject's latest location:** its time and place. EarthRanger keeps this up to date from whichever device the subject reports through.
- **The site's names for subject types**, e.g. "ER Mobile" instead of `er_mobile`.

Nothing else is downloaded: no observations, tracks or events.

---

## The dashboard

<p align="center">
  <img src="docs/images/dashboard.svg" alt="The dashboard: one table with Subject, Type, Status, Time Since Last Reported, Last Reported and Last Location, sorted longest silence first, with notes on sorting, filtering, timezone and download" width="100%">
</p>

One table, **Time Since Last Reported**, with one row per listed subject:

| Column | Shows |
|---|---|
| Subject | The subject's name |
| Type | The site's name for the subject's type, e.g. "Lion", "ER Mobile" |
| Status | Reporting, Late or Silent. The dot on Silent pulses. |
| Time Since Last Reported | e.g. `5d 2h 58m`, from the moment the run started |
| Last Reported | e.g. `28 Nov 2026, 06:02`, in the time range's timezone |
| Last Location | Latitude, longitude, e.g. `-2.70310°, 37.33980°` |

It opens sorted longest silence first. Click a header to sort, use **≡** to filter a column, drag a header to move or resize it, and use the download button for a CSV of the table.

---

## How the status is decided

<p align="center">
  <img src="docs/images/status.svg" alt="Status bands along the time since the last location: Reporting up to the amber threshold, Late up to the red threshold, Silent beyond it" width="100%">
</p>

The clock starts at the subject's last location and runs to the moment the workflow runs. The end of the time range doesn't matter, and neither does the timezone.

| Status | Time since the last location |
|---|---|
| **Reporting** | up to the amber threshold |
| **Late** | more than amber, up to red |
| **Silent** | more than red |

---

## Setting the thresholds

<p align="center">
  <img src="docs/images/thresholds.svg" alt="The Thresholds section of the config page: two fields, amber and red, each with a hint; notes on the format, the defaults, red being longer than amber, and what a mistake looks like" width="100%">
</p>

Each threshold is a length of time typed as numbers followed by **d** (days), **h** (hours) or **m** (minutes):

| You type | Means |
|---|---|
| `1d` | 1 day |
| `36h` | 36 hours |
| `90m` | 90 minutes |
| `1d 6h 30m` | 1 day, 6 hours and 30 minutes |
| `2d 12h` | 2 days and 12 hours |

- Write the units in the order **d, h, m**, each at most once. Spaces don't matter: `1d6h` works too.
- **Red must be longer than amber.** If it isn't, the run stops and says so.
- The defaults are **amber after `1d`** and **red after `3d`**.

Pick them to match how often the devices report. A collar that sends a fix every hour can be Late after `6h`; a satellite collar that reports once a day needs at least `1d 12h` before it looks late.

If the format is wrong, for example `3 days`, `1.5d` or `1h 1d`, the field turns red and Run is blocked. The red message is the form's own technical "must match pattern" text; the hint under the field says what to type.

---

## Who is listed

<p align="center">
  <img src="docs/images/time-range.svg" alt="Four subjects against the time range: one located inside it and one after its end are listed; one last located before its start and one that never reported are left out" width="100%">
</p>

The time range decides who appears. A subject is listed only if it sent at least one location on or after **Since**. A location after **Until** still counts, because that subject is reporting now. Everyone else is left out of the table and of the files.

For example, take a group with 9 active subjects and a time range of 3 Nov – 3 Dec. 5 sent a location in that period and are listed. The other 4 last reported before 3 Nov, or never, and are left out.

This keeps old and retired subjects, such as a collar that died last year or a phone no longer in use, from sitting at the top of the table as "Silent 400d". The catch: a collar that stopped just before **Since** is left out too. Use a range longer than your red threshold, for example the last 90 days.

---

## The files

In the **Files** tab, as CSV and/or Parquet (`subject_status_<code>`): the same subjects as the table, in the same order. Columns:

| Column | Holds |
|---|---|
| `name`, `subject_type` | as in the table |
| `status` | Reporting, Late or Silent |
| `minutes_since` | time since the last location, in minutes |
| `last_reported` | time of the last location, in UTC |
| `lat`, `lon` | the last location |

The CSV starts with an unnamed row-number column, as every Ecoscope CSV does.

---

## Common questions

**A subject I expected is missing.**
It sent no location on or after Since, it's inactive in EarthRanger, or it isn't in the group. Widen the time range, or check the subject in EarthRanger.

**Everything is Silent.**
The thresholds are shorter than the devices' reporting interval. Raise them, e.g. to `1d` and `3d` or more for collars that report daily.

**The time since doesn't match the end of the time range.**
It's measured from when the run started, not from Until. Run it again for an up-to-date view.

**Is a dead battery shown?**
No. EarthRanger only has battery levels where a site has set them up, so the workflow doesn't show them. A silent collar is the signal to check.

**A date is one hour off.**
Dates use the timezone's fixed offset, e.g. UTC+03:00, as other Ecoscope tables do. In places with daylight saving, a date on the other side of a clock change is shown one hour off.

---

<sub>For developers: how it works inside, compiling, running and releasing are covered in [DEVELOPMENT.md](DEVELOPMENT.md).</sub>
