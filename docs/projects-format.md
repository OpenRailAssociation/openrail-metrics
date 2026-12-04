# Projects Configuration Specification

## File Format

YAML file defining OpenRail projects and their associated repositories.

## Schema

```yaml
projects:
  - id: <project-id>
    name: <display-name>
    stage: <lifecycle-stage>
    repos:
      - <git-url>
      - <git-url>
```

## Fields

### `projects` (required)
Array of project definitions.

### `id` (required)
- Unique project identifier
- Lowercase, alphanumeric with hyphens
- Used in org mapping file to scope attributions
- Example: `osrd`, `liblrs`, `rolling-stock-db`

### `name` (required)
- Human-readable project name
- Used in report output
- Example: `OSRD`, `libLRS`, `Rolling Stock Database`

### `stage` (required)
- Project lifecycle stage
- Used for grouping in reports
- Valid values: `qualified` (stage 2), `onboarded` (stage 1), `administrative`

### `joined` (optional)
- Exact date (`YYYY-MM-DD`) on which the project was accepted into OpenRail, as recorded in the official project list of the Technical Committee
- Commits are counted from the first full month after this date: joining on the 1st counts that month, joining on any other day counts from the 1st of the next month
- Example: `joined: 2026-06-10` counts commits from 2026-07-01
- Omit for projects that never went through incubation (administrative projects); all commits in the extraction window are counted

### `transitions` (optional)
- Ordered list of stage changes after joining, each with `stage` and an exact `date`
- Requires `joined`; dates must be strictly increasing and after `joined`
- The `stage` of the last entry must equal the project's current `stage`
- Documents history only; transitions do not affect which commits are counted

```yaml
    stage: qualified
    joined: 2024-02-02
    transitions:
      - stage: qualified
        date: 2025-02-25
```

### `repos` (required)
- Array of Git repository URLs
- Must be publicly accessible or credentials configured
- HTTPS or SSH URLs supported
- Example: `https://github.com/OpenRailAssociation/osrd.git`

## Example

```yaml
projects:
  - id: osrd
    name: OSRD
    stage: production
    repos:
      - https://github.com/OpenRailAssociation/osrd.git

  - id: liblrs
    name: libLRS
    stage: incubation
    repos:
      - https://github.com/OpenRailAssociation/liblrs.git
      - https://github.com/OpenRailAssociation/liblrs-python.git

  - id: rolling-stock-db
    name: Rolling Stock Database
    stage: incubation
    repos:
      - https://github.com/OpenRailAssociation/rolling-stock-database.git
```

## Validation Rules

- All `id` values must be unique
- At least one repository per project
- No duplicate repository URLs across projects
- Repository URLs must be valid Git URLs
