# Subject Status

Find the collars, phones, radios and trackers that have stopped reporting.

This Ecoscope workflow produces **one table**: every active subject in an EarthRanger subject group, how long it has been since each one last sent a location, and whether that makes it **Reporting**, **Late** or **Silent**. The longest silences are at the top, so the subjects that need attention are the first thing you see.

It works for any EarthRanger site and any kind of subject: wildlife, rangers, vehicles, fixed stations. A run takes seconds, because it reads each subject's latest location rather than downloading its observations.

<p align="center">
  <img src="docs/images/table.svg" alt="The Subject Status table: Kito, Lion, Silent, 25d 2h 11m; Collar 12, Elephant, Silent, 6d 21h 34m; Ranger 4, ER Mobile, Late, 1d 18h 27m; Naserian, Elephant, Reporting, 9h 12m; Truck 2, Vehicle, Reporting, 47m; each with its Last Reported date and Last Location" width="100%">
</p>

**Contents:** [The table](#the-table) · [Setting it up](#setting-it-up) · [Choosing the thresholds](#choosing-the-thresholds) · [Who appears in the table](#who-appears-in-the-table) · [Downloading the data](#downloading-the-data) · [Common questions](#common-questions)

---

## The table

The dashboard shows a single table, **Time Since Last Reported**, with one row per subject, like the one at the top of this page.

### The columns

**Subject:** the subject's name in EarthRanger.

**Type:** what kind of subject it is, using the site's own names, e.g. "Lion", "ER Mobile", "Vehicle".

**Status:** whether the subject is still reporting, judged against the two thresholds you set (see [Choosing the thresholds](#choosing-the-thresholds)). With the defaults, amber after `1d` and red after `3d`:

- **Reporting** (green tag): it sent a location within the last day. Its device is working as expected.
- **Late** (amber tag): it has been quiet for more than a day, but less than three. Often nothing is wrong: a missed fix, poor network coverage, a phone switched off overnight. Keep an eye on it.
- **Silent** (red tag, with a pulsing dot): it has been quiet for more than three days. This is the one to act on: check the collar's battery or the device, whether the collar has dropped off, or whether the ranger's phone is still logged in.

**Time Since Last Reported:** how long ago the subject last sent a location, in days, hours and minutes, e.g. `25d 2h 11m`, `1d 18h 27m` or `4h 58m`. It is counted **from the moment you run the workflow**, not from the end of the time range. The status above is worked out from this number.

**Last Reported:** the date and time of that last location, e.g. `8 Nov 2026, 18:35`, shown in the timezone chosen under Time Range. The column title names it, e.g. *Last Reported (UTC+03:00)*.

**Last Location:** where the subject was at that moment, as latitude and longitude in decimal degrees, e.g. `-2.37001°, 37.32910°`. You can paste it into a map or into EarthRanger's search.

### Using the table

- **Order:** it opens sorted by Time Since Last Reported, longest first, so Silent subjects are at the top and Reporting ones at the bottom.
- **Sort:** click any column header. Sorting by Time Since Last Reported or Last Reported uses the real time, not the text.
- **Filter:** open a column's menu, for example to show only *Silent* subjects, or one Type.
- **Rearrange:** drag a header to move a column, or drag its edge to resize it.
- **Download:** the button at the top right saves the table, as shown, to a CSV file.

---

## Setting it up

Open the workflow in Ecoscope and fill in the config page from top to bottom. You only need to choose the data source, the time range and the subject group; the rest have defaults that work on a first run.

1. **Workflow Details:** a name for this run, e.g. `Collared lions · Dec 2026`, and an optional description.
2. **Data Source:** the site's EarthRanger connection.
3. **Time Range:** **Since**, **Until** and the **Timezone**. This decides which subjects appear in the table (see [Who appears in the table](#who-appears-in-the-table)), and the timezone is used for the Last Reported column.
4. **Subjects → Subject Group:** the group to check, picked from the site's groups. Inactive subjects are always left out.
5. **Thresholds:** two fields that decide the Status column:
   - **Turn amber when no location for more than:** default `1d`;
   - **Turn red when no location for more than:** default `3d`.
6. **Download File Format:** CSV, Parquet or both (both by default), for the copy in the Files tab.
7. Press **Run**.

---

## Choosing the thresholds

### How to type them

<p align="center">
  <img src="docs/images/threshold.svg" alt="A threshold such as 1d 6h 30m is made of up to three parts: 1d is days, 6h is hours, 30m is minutes. Always in that order, each at most once, spaces optional. 3d, 36h, 90m and 2d 12h work; 3 days, 1.5d and 1h 1d don't." width="100%">
</p>

Write each threshold as a number followed by a unit:

- `d` for days, e.g. `1d` or `3d`;
- `h` for hours, e.g. `6h` or `36h`;
- `m` for minutes, e.g. `90m`.

You can combine units, in the order days, hours, minutes, using each at most once: `1d 6h 30m` is 1 day, 6 hours and 30 minutes, and `2d 12h` is 2 days and 12 hours. Spaces are optional, so `1d6h` works too.

The red threshold must be longer than the amber one. If it isn't, the run stops with a message saying so.

If a value is written another way, for example `3 days`, `1.5d` or `1h 1d`, the field turns red and the run won't start. The red text is the form's own technical message (*must match pattern …*); the hint under the field shows the format to use.

### What values to pick

Base them on how often the devices in the group normally send a location:

- **Amber** should be a little longer than the usual gap between two locations, so one missed fix doesn't make a subject Late. For collars that send a fix every hour, `6h` is plenty. For collars that report once a day, use at least `1d 12h`.
- **Red** is the point where you would send someone to check, often a few days, like the default `3d`.

If almost every row comes out Late or Silent, the thresholds are shorter than the devices' normal gap: raise them. A group that mixes very different devices, such as hourly collars and ranger phones used only on patrol, is easier to read as separate subject groups, each run with its own thresholds.

---

## Who appears in the table

A subject appears only if it sent at least one location **on or after Since**. A location after **Until** still counts, because that subject is reporting now.

For example, take a group with 9 active subjects and a time range of 3 Nov – 3 Dec. 5 of them sent a location in that period and appear in the table. The other 4 last reported before 3 Nov, or never, and are left out.

This keeps long-gone subjects, such as a collar that died last year or a phone that is no longer used, from filling the top of the table. But it also leaves out a collar that stopped just before **Since**, which may be the one that needs attention most. To catch those, choose a time range that is clearly longer than your red threshold, for example the last 90 days.

---

## Downloading the data

Besides the table's own download button, each run saves the same rows in the **Files** tab as `subject_status_<code>.csv` and/or `.parquet`, depending on **Download File Format**. The files have the same subjects in the same order, with these columns:

- `name` and `subject_type`: as in the table;
- `status`: `Reporting`, `Late` or `Silent`;
- `minutes_since`: time since the last location, in minutes;
- `last_reported`: time of the last location, in UTC;
- `lat` and `lon`: the last location.

The CSV also starts with an unnamed row-number column, as Ecoscope CSV files do.

---

## Common questions

**A subject I expected isn't in the table.**
It sent no location on or after Since, it is inactive in EarthRanger, or it isn't in the group. Widen the time range, or check the subject in EarthRanger.

**Almost everything is Late or Silent.**
The thresholds are shorter than how often the devices report. See [What values to pick](#what-values-to-pick).

**Time Since Last Reported doesn't match the end of the time range.**
It is counted from when the run started, not from Until. Run it again for an up-to-date table.

**Does the table show battery levels?**
No. EarthRanger only has battery readings where a site has set them up, so the workflow doesn't show them. A Silent collar is the signal to check.

**A Last Reported time is an hour off.**
Times use the timezone's fixed offset, e.g. UTC+03:00, as other Ecoscope tables do. Where clocks change for daylight saving, a time on the other side of the change shows an hour off.

---

<sub>For developers: how it works inside, compiling and releasing are in [DEVELOPMENT.md](DEVELOPMENT.md).</sub>
