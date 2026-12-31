# Platform Facts

How LinkedIn works, as far as it can be shown, and when each claim was last checked. LinkedIn changes
limits, settings and menus without notice. One stale instruction, such as a setting that is no longer
there, makes the user doubt everything else.

**This is the one place a platform claim gets its date.** Other files may state the claim. The date and
the source are here, one row per claim.

## Using a row

| Status | What to do |
|---|---|
| Verified, under 180 days old | State it plainly |
| Verified, older than that | Give it with its date, and ask the user to check it on LinkedIn before they act. For a setting, say what it does and that the label or path may have moved |
| Benchmark | Name whose figure it is. Never present it as LinkedIn's own |
| Unverified | Use it as a working rule only. Say "commonly reported, not confirmed by LinkedIn" when it matters to the choice. Never use it to explain a result |
| No row | Say you do not know how LinkedIn handles it. Do not fill the gap from memory |

When the user reports that LinkedIn behaves differently, believe what they see. Go by that for the rest
of the session, and say the row is out of date.

## Adding or changing a claim

1. Open LinkedIn's own help page, engineering post or developer documentation. A blog, a consultant's
   post, or a search summary is not a source.
2. Add or update the row here, with the date you opened the page. If no such page exists, mark it
   `unverified` and give that date.
3. Point the file that uses the claim to this one.

Re-check every row at least every 180 days and before a release that touches one. The date moves only
when the page was opened again.

## Profile

| ID | Claim | Status | Source |
|---|---|---|---|
| `headline-limit` | The headline holds 220 characters | unverified 2026-12-29 | Widely reported. No LinkedIn page found that states it |
| `about-limit` | About holds 2,600 characters | unverified 2026-12-29 | Widely reported. No LinkedIn page found that states it |
| `about-fold` | About shows about 265 to 275 characters before "see more" on a phone | unverified 2026-12-29 | No LinkedIn page found. It varies with the screen, so check the live profile |
| `photo-size` | Profile photo: 400 × 400 to 7680 × 4320 pixels, up to 8 MB, PNG or JPG | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a549049 |
| `banner-size` | Background photo: 1584 × 396 pixels recommended, up to 8 MB, PNG or JPG | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a549049 |
| `featured-thumbnail` | Featured thumbnails suit 1200 × 627 pixels, and items past the third are rarely seen | unverified 2026-12-29 | No LinkedIn page found |
| `skills-limit` | Up to 100 skills, and skills attached to a role do not count toward it. Some older LinkedIn pages still say 50 | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a565106 |
| `skills-order` | The order skills are shown in can be changed | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a565106 |
| `custom-url` | View your profile on a computer, then Edit next to "Public profile & URL". 3 to 100 characters. Five changes in six months | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a542685 |
| `name-pronunciation` | Recorded in the phone app only, up to 10 seconds | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a550527 |
| `share-updates` | Settings & Privacy → Visibility → Share profile updates. Controls notices about job changes, education changes and work anniversaries. Editing on a computer also has a "Share with network" switch. Either way, visitors see an edit at once | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a529062 |

## Being found

| ID | Claim | Status | Source |
|---|---|---|---|
| `search-order` | Search order is personal to the searcher. LinkedIn names their profile, their network, their past searches, similar searches by others, and which profiles match | verified 2026-12-29 | https://www.linkedin.com/help/recruiter/answer/a524188 |
| `search-advice` | LinkedIn advises standard job titles, listed skills, complete positions and education, and closer connections. It may act on search-engine tricks | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a521944 |
| `recruiter-filters` | In an on-site search, location finds people within about 100 miles or open to relocating there. A hybrid search also takes people open to relocating to the wider state or country. A remote search does not use location. Recruiters can also filter by industry, and a member with none listed is then left out | verified 2026-12-29 | https://www.linkedin.com/help/recruiter/answer/a417339 and https://www.linkedin.com/help/recruiter/answer/a1425422 |
| `endorsements` | LinkedIn says endorsements make it more likely you are found for that skill | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a565106 |
| `search-weights` | The headline and skills weigh most, the first 50 characters of a headline weigh more, a skill with no endorsement counts for little, and a quiet profile ranks lower | unverified 2026-12-29 | No LinkedIn page found that gives weights |
| `open-to-work` | Three audiences: all members, which adds the photo frame; recruiters only; or only you. LinkedIn tries to hide it from recruiters at your current company and says it cannot guarantee that | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a507508 |
| `services` | Add profile section → Add services. It shows a Services section on the profile. The Request services button, including in search results, needs a paid plan | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a569554 |
| `follow-primary` | Follow can be made the main button, for members in good standing outside mainland China | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a762822 |
| `follow-path` | That setting is under Settings & Privacy → Visibility → Followers. It replaced Creator mode's follow-first switch | unverified 2026-12-29 | Checked 2026-10-18 without a recorded source. LinkedIn's page confirms the setting and not the path |

## Posts and messages

| ID | Claim | Status | Source |
|---|---|---|---|
| `post-limit` | A post holds 3,000 characters | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a528176 |
| `post-fold` | A post shows about 210 characters before "see more" on a phone | unverified 2026-12-29 | No LinkedIn page found. It varies with the screen |
| `links-in-posts` | A link in the post body lowers its reach, and one in the first comment does not | unverified 2026-12-29 | Outside studies disagree with each other. No LinkedIn statement found |
| `feed-dwell` | LinkedIn's feed ranking uses how long people stay on a post. It lowers a post it predicts people will skip | verified 2026-12-29 | https://www.linkedin.com/blog/engineering/feed/understanding-feed-dwell-time (May 2020) |
| `feed-dwell-now` | A 2026 paper on the current feed ranker still predicts long stays and skips, along with clicks, likes, comments and shares. The length that counts depends on the kind of post, and no number of seconds is given. It does not mention saves or sends | benchmark 2026-12-29 | A research paper by LinkedIn staff, not a LinkedIn help page. Hertel and others, 2026: https://arxiv.org/html/2602.12354v1 |
| `saves-sends-shown` | LinkedIn's post analytics count saves and sends | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a701208 |
| `signal-shift` | Impressions and likes have lost value as signals, while time spent, saves and shares have gained | benchmark 2026-12-29 | Richard van der Blom's yearly reports, as summarized by others. The report itself was not opened, and LinkedIn does not confirm it |
| `muted-video` | Most video is watched without sound | unverified 2026-12-29 | No LinkedIn page found |
| `invitation-note` | Without Premium, three invitations a month can carry a note, up to 200 characters each. With Premium, any number can | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a563153 |
| `auto-like` | Some publishing tools like the post as they publish it | unverified 2026-12-29 | Seen in one tool. Check the tool being used |

## AI assistants

| ID | Claim | Status | Source |
|---|---|---|---|
| `ai-citations` | LinkedIn was the second most-cited site across three AI search tools: 14.3% of ChatGPT Search answers, 13.5% of Google AI Mode answers, 5.3% of Perplexity answers. January and February 2026, 325,000 prompts | benchmark 2026-12-29 | Semrush, March 2026, made with LinkedIn's help: https://www.semrush.com/blog/linkedin-ai-visibility-study/ |

## Data and access

| ID | Claim | Status | Source |
|---|---|---|---|
| `data-export` | On a computer: Settings & Privacy → Data Privacy → Download your data. Chosen files such as Profile, Positions and Skills come first. Shares, Comments, Connections and Messages can take up to 48 hours. The link lasts 72 hours | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a1339364 |
| `connections-export` | From 20 December 2026 the connections file no longer has email address, current company or title. It keeps the name, public profile link and connection date | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a1339364 |
| `post-analytics-export` | Creator analytics can be exported from a computer: an Excel file for chosen dates, or a table of posts as CSV where the user has it | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a704175 |
| `api-posting` | Any developer can get permission to post, comment and like for a signed-in member. That is the only member permission open to all beyond name, headline, photo and email | verified 2026-12-29 | https://learn.microsoft.com/en-us/linkedin/shared/authentication/getting-access |
| `api-own-posts` | Reading a member's own post statistics needs a separate permission, `r_member_postAnalytics`, from a program LinkedIn vets | verified 2026-12-29 | https://learn.microsoft.com/en-us/linkedin/marketing/community-management/members/post-statistics |
| `api-post-text` | Reading back a member's own posts is closed to new applicants | verified 2026-12-29 | https://learn.microsoft.com/en-us/linkedin/marketing/community-management/community-management-overview |
| `api-limits` | People search, other members' profiles, job listings and messaging are not open to developers in general | verified 2026-12-29 | Not among the open permissions listed at https://learn.microsoft.com/en-us/linkedin/shared/authentication/getting-access |

## Ads

| ID | Claim | Status | Source |
|---|---|---|---|
| `ads-export` | Campaign Manager exports CSV files. Performance can be split by day or month, and Demographics cannot. Off-LinkedIn placements have their own reports | verified 2026-12-29 | https://www.linkedin.com/help/lms/answer/a441785 |
| `ads-demographics` | Demographics figures are approximate, usually within three of the real count. Small groups are hidden, and one member can be in several categories | verified 2026-12-29 | https://www.linkedin.com/help/lms/answer/a424171 |
| `ads-audience-size` | At least 300 members are needed. LinkedIn suggests at least 50,000, and at least 300,000 for Sponsored Content and Messaging | verified 2026-12-29 | https://www.linkedin.com/help/lms/answer/a423690 |
| `ads-window` | Conversion windows are 1, 7, 30 or 90 days, and longer for some server-sent types. The default is 90 days for clicks and 90 for views. Older pages say 30 and 7, so check the account | verified 2026-12-29 | https://www.linkedin.com/help/lms/answer/a426359 |
| `ads-credit` | Most conversion types credit the last ad touched. A setting decides whether every ad set touched gets credit, or only the last | verified 2026-12-29 | https://www.linkedin.com/help/lms/answer/a426349 |
| `ads-dedupe` | A conversion sent by both the browser tag and the server counts once only when both carry the same event ID. LinkedIn keeps the browser one | verified 2026-12-29 | https://www.linkedin.com/help/lms/answer/a5967630 |
| `ads-form-fields` | A lead form can have up to 12 fields. LinkedIn fills in most of them from the member's profile | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a425337 |
| `ads-daily-budget` | One day's spend can be up to twice the daily budget. With no end date, a week's spend stays within seven times the daily budget | verified 2026-12-29 | https://www.linkedin.com/help/linkedin/answer/a422101 |
| `ads-bidding` | Three bid types: maximum delivery, which is automatic and aims to spend the full budget, a cost cap, or manual. With the last two, how much is spent depends on the cap or the bid | verified 2026-12-29 | https://www.linkedin.com/help/lms/answer/a421112 |
