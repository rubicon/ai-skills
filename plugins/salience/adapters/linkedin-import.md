# LinkedIn Data Export

**Free, first-party, no third party involved, and the best onboarding input available.**

## Requesting

On a computer: Settings & Privacy → Data Privacy → **Download your data**. The menu wording changes, so
the date it was last checked is in `skills/salience/references/platform-facts.md`.

Select the specific files rather than the full archive. It arrives faster and avoids importing things
Salience should not hold.

Recommended selection: Profile · Positions · Education · Skills · Recommendations · Endorsements ·
Shares.

**Leave Messages unselected.** It contains other people's words and confidential exchanges, and
Salience will not import it by default. If a specific message is needed later, paste that one.

Profile, Positions, Education, Skills and Endorsements arrive within minutes. Shares can take up to 48
hours, so ask for it separately. The download link lasts 72 hours.

## Importing

Unzip and point Salience at the folder, or hand it individual CSVs.

```
Here's my LinkedIn export: <the unzipped export folder>
```

Salience reads what it needs, shows the parse back for confirmation, and writes to the identity
record only after you confirm.

## What each file gives

| File | Feeds |
|---|---|
| `Profile.csv` | Current headline and About — the baseline for the audit |
| `Positions.csv` | The role spine. Titles, companies, dates, descriptions |
| `Education.csv` | Credentials |
| `Skills.csv` | Current skills state for the search-visibility audit |
| `Endorsement_Received_Info.csv` | Which skills others vouch for |
| `Recommendations_Received.csv` | Proof points, and useful voice samples |
| `Shares.csv` | Content history and voice samples |
| `Connections.csv` | Relationship seeding — large, imported selectively. New exports carry names, profile links and dates, not employers |

## Limits

- A point-in-time snapshot. It does not update
- It contains nothing about anyone else's profile
- Descriptions are whatever you wrote, so they are `stated`, not `verified` — the export proves
  what your profile says, not that it is accurate

## Privacy

The export lands in `$SALIENCE_HOME/imports/`, outside the repository, in a directory the store
script marks git-ignored. It is included in `salience-store.sh export` and removed by deleting the
file. Nothing is uploaded anywhere.
