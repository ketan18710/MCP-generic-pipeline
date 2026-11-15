# Fixture replay report

132 calls replayed.

| Family | Calls | EXACT | EQUAL_NORM | COSMETIC | SPILL_OK | LEVER_DIFF | SPILL_DIFF | SIM_ERROR | PLATFORM_INFRA |
|---|---|---|---|---|---|---|---|---|---|
| Docs | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Drive | 10 | 2 | 4 | 0 | 0 | 4 | 0 | 0 | 0 |
| Linear read | 11 | 8 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| Linear write | 99 | 0 | 98 | 0 | 0 | 0 | 0 | 0 | 1 |

| Tool | Calls | EXACT | EQUAL_NORM | COSMETIC | SPILL_OK | LEVER_DIFF | SPILL_DIFF | SIM_ERROR | PLATFORM_INFRA |
|---|---|---|---|---|---|---|---|---|---|
| linear_create_issue | 99 | 0 | 98 | 0 | 0 | 0 | 0 | 0 | 1 |
| gdocs_get_document_text | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gdrive_search | 10 | 2 | 4 | 0 | 0 | 4 | 0 | 0 | 0 |
| linear_list_issues | 8 | 6 | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| linear_get_issue | 3 | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

## Lever diffs by kind

- 4 × gdrive_search `files` length
- 4 × gdrive_search `files` records
- 4 × gdrive_search `totalCount` value
- 1 × linear_list_issues `issues.*.assignee` extra_in_sim
- 1 × linear_list_issues `issues.*.assigneeId` extra_in_sim

## Cosmetic diffs by kind

- 1 × linear_get_issue `timeInStatusMinutes` value
