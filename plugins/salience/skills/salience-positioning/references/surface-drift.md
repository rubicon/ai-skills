# Drift Between the Company Page and the Profile

One person, two public surfaces, and a reader who opens both. Where they disagree, that is a contradiction
and is handled as one: show both, say where each came from, and ask. **Never pick the more flattering one.**

## What to compare

Three sources: the company page, the personal profile, and the approved position in `positioning.yaml`.
Pasted text is enough. If there is no approved position, compare the two surfaces and say that nothing says
which is right.

| Check | Drift looks like | Severity |
|---|---|---|
| **Services** | The page sells something the profile shows no experience of | `critical` if a buyer would ask about it |
| **Scope** | The page says "advisory", the profile says "I run the function". Or the page implies a team and the profile implies one person | `critical` |
| **Audience** | The page speaks to one kind of company and the profile to another | `important` |
| **Whose result** | One figure on both, as "we" on one and "I" on the other | `critical` |
| **Restricted facts** | A `shared` or `private` figure on either surface | `critical`. Remove it, do not reconcile it |
| **Dates and titles** | The founding date or role differs | `critical` |
| **Status** | The page is taking clients while the profile looks for a job, or the reverse | `important`. Often a real choice to make |
| **Words** | Two names for the same service | `polish` |

### Whose result it is

A fact marked `subject: organization` is correct on that company's page and an overclaim on the profile. A
fact marked `subject: self` from an earlier employer is correct on the profile and an overclaim on the page.
So one number can be right in one place and wrong in the other, and the fix is to move it, not to soften it.

## Differences that are not drift

Do not report these. A list padded with them hides the real ones.

- "We" on the page and "I" on the profile
- A longer career history on the profile
- A service the profile does not name, when the experience on it plainly supports the service. With no
  supporting experience, it is the Services row above
- A more personal tone on the profile

If nothing real disagrees, say the two agree and stop.

## Reporting

```
[VERIFY]
Company page and profile disagree on 2 things.

  Services     Page: "paid media management". Profile: no paid media role, and you listed it as
               something you do not want to be hired for.
               Which is right? If the profile is, take it off the page.

  34% CAC      Page: "we cut acquisition cost 34%". Ledger: your result at Hollis, as an employee.
               The firm did not do this. It can stay on your profile. On the page it can say
               "Our founder led the team that…", or come off.

[NEXT]
Settle the services line first. It decides who calls you.
```

Lead with the one a prospect would notice first. After the user decides, record the answer in
`positioning.yaml`, and give the exact line to change on each surface. Changing one and leaving the other is
half a fix.

**When to run it again:** after any change to the services, the target role, or the headline.
