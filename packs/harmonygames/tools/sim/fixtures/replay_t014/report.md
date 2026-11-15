# Fixture replay report

839 calls replayed.

| Family | Calls | EXACT | EQUAL_NORM | COSMETIC | SPILL_OK | LEVER_DIFF | SPILL_DIFF | SIM_ERROR | PLATFORM_INFRA |
|---|---|---|---|---|---|---|---|---|---|
| Confluence | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| Docs | 20 | 13 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| Drive | 43 | 7 | 24 | 0 | 2 | 10 | 0 | 0 | 0 |
| Gmail fetch | 112 | 57 | 0 | 42 | 13 | 0 | 0 | 0 | 0 |
| Gmail other | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Gmail search | 50 | 43 | 0 | 0 | 1 | 6 | 0 | 0 | 0 |
| Gmail write | 109 | 0 | 0 | 105 | 0 | 4 | 0 | 0 | 0 |
| Linear read | 55 | 48 | 0 | 4 | 2 | 1 | 0 | 0 | 0 |
| Linear write | 229 | 0 | 227 | 2 | 0 | 0 | 0 | 0 | 0 |
| Other | 33 | 18 | 8 | 0 | 0 | 0 | 0 | 7 | 0 |
| Slack other | 16 | 14 | 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| Slack read | 86 | 81 | 0 | 0 | 3 | 0 | 2 | 0 | 0 |
| Slack search | 66 | 56 | 1 | 0 | 8 | 1 | 0 | 0 | 0 |
| Slack write | 14 | 0 | 14 | 0 | 0 | 0 | 0 | 0 | 0 |

| Tool | Calls | EXACT | EQUAL_NORM | COSMETIC | SPILL_OK | LEVER_DIFF | SPILL_DIFF | SIM_ERROR | PLATFORM_INFRA |
|---|---|---|---|---|---|---|---|---|---|
| linear_create_issue | 208 | 0 | 208 | 0 | 0 | 0 | 0 | 0 | 0 |
| gmail_send_message | 109 | 0 | 0 | 105 | 0 | 4 | 0 | 0 | 0 |
| slack_read_channel | 62 | 60 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| gmail_get_messages_batch | 60 | 14 | 0 | 33 | 13 | 0 | 0 | 0 | 0 |
| slack_search_public_and_private | 59 | 52 | 0 | 0 | 6 | 1 | 0 | 0 | 0 |
| gmail_search_messages | 44 | 38 | 0 | 0 | 0 | 6 | 0 | 0 | 0 |
| gmail_get_attachment | 37 | 37 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| linear_list_issues | 31 | 29 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| gdrive_search | 23 | 7 | 10 | 0 | 0 | 6 | 0 | 0 | 0 |
| slack_read_user_profile | 14 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gdrive_share_file | 14 | 0 | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| slack_send_message | 14 | 0 | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| linear_get_issue | 13 | 9 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |
| linear_create_comment | 13 | 0 | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| contacts_search_contacts | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| slack_conversations_history | 10 | 7 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| linear_update_issue | 8 | 0 | 6 | 2 | 0 | 0 | 0 | 0 | 0 |
| gmail_get_thread | 7 | 1 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| slack_channels_list | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gdocs_get_document_text | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| linear_list_teams | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| get_time | 7 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| gdocs_create_document | 7 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| gmail_get_message | 7 | 5 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| contacts_get_current_user_details | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gmail_list_messages | 6 | 5 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| gdrive_read_file | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| slack_conversations_search_messages | 4 | 1 | 1 | 0 | 2 | 0 | 0 | 0 | 0 |
| slack_get_conversation | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gsheets_search_spreadsheets | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| confluence_search | 3 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| gdocs_search_documents | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| linear_list_users | 3 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| slack_list_channel_members | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| slack_search_channels | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gdrive_list_recent_files | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| snowflake_list_tables | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| github_search_code | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| confluence_get_page | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| snowflake_execute_query | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| slack_get_message_metadata | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| github_search_repositories | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| snowflake_describe_table | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| gmail_get_profile | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| slack_list_files | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| gmail_list_users | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| linear_get_user | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Lever diffs by kind

- 6 × gdrive_search `files` length
- 6 × gdrive_search `files` records
- 6 × gdrive_search `totalCount` value
- 6 × gmail_search_messages `nextPageToken` value
- 4 × gmail_send_message `snippet` value
- 3 × gdrive_read_file `text` value
- 2 × snowflake_list_tables `<root>` sim_error
- 2 × github_search_code `<root>` sim_error
- 2 × slack_read_channel `<spill>` size
- 1 × slack_get_message_metadata `<root>` sim_error
- 1 × gdrive_read_file `source_mime` missing_in_sim
- 1 × github_search_repositories `<root>` sim_error
- 1 × slack_search_public_and_private `total_count` value
- 1 × confluence_search `total_count` value
- 1 × confluence_search `results` length
- 1 × confluence_search `results` records
- 1 × snowflake_describe_table `<root>` sim_error
- 1 × snowflake_execute_query `<root>` sim_error
- 1 × slack_list_files `<spill>` size
- 1 × linear_list_users `users` order

## Cosmetic diffs by kind

- 105 × gmail_send_message `sizeEstimate` value
- 79 × gmail_get_messages_batch `messages.*.sizeEstimate` value
- 7 × gdocs_create_document `revisionId` value
- 6 × gmail_get_thread `messages.*.sizeEstimate` value
- 4 × linear_get_issue `timeInStatusMinutes` value
- 2 × linear_update_issue `timeInStatusMinutes` value
- 2 × gmail_get_message `sizeEstimate` value
- 1 × gmail_get_profile `historyId` extra_in_sim
