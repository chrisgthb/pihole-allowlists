# Pi-hole Allowlists

Automatically and manually maintained DNS allowlists for Pi-hole v6.

## Available lists

| List | Source | Subscription |
| --- | --- | --- |
| OpenAI / ChatGPT | [Official OpenAI network recommendations](https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps) | [openai.txt](https://raw.githubusercontent.com/chrisgthb/pihole-allowlists/main/openai.txt) |

| Apple services | Existing user-selected Pi-hole wildcard rules | [apple.txt](https://raw.githubusercontent.com/chrisgthb/pihole-allowlists/main/apple.txt) |

The Apple list is manually maintained and covers the nine existing wildcard domains, including their parent domains. It is not updated by the OpenAI workflow.

## Installation

Requires Pi-hole v6 with subscribed allowlist and Adblock Plus rule support.

1. Open the Pi-hole web interface and navigate to **Lists**.
2. Enter the following URL:

   ```text
   https://raw.githubusercontent.com/chrisgthb/pihole-allowlists/main/openai.txt
   ```

3. Set the comment to `OpenAI / ChatGPT`, or `Apple services` when importing the Apple subscription URL from the table.
4. Select **Add allowlist**, not Add blocklist.
5. Assign the appropriate client groups if needed.
6. Run **Tools → Update Gravity** and verify that the list was successfully imported.

Pi-hole retrieves subsequent changes during its regular Gravity updates.

## Automatic updates

The [GitHub Actions workflow](https://github.com/chrisgthb/pihole-allowlists/actions/workflows/update-openai.yml) runs daily at 05:23 UTC and can also be started manually using **Run workflow**.

The [Python updater](scripts/update_openai.py) retrieves domains exclusively from the official OpenAI Help Center article above. Exact domains are retained as plain domain entries; wildcard domains are converted to Adblock Plus exception rules (for example, `@@||example.com^`), which cover the parent domain and its subdomains.

Only validated changes are committed. If nothing changes, no new commit is created.

## Safety and maintenance

- HTTPS certificate verification and rejection of unexpected redirects.
- Strict domain syntax checks and identification of a single contiguous domain list.
- Required OpenAI domain anchors and a minimum list size.
- Changes exceeding the configured threshold (20% of the previous rule count, rounded down, or three rules, whichever is greater) require manual review.
- Failed downloads or validation leave the last committed allowlist intact.
- The updater uses Python's standard library; the workflow uses a pinned checkout action and GitHub's built-in token.

Check the Actions logs if an update fails. Changes to the source page structure may require adjustments to the parser. Review unexpected changes against the official article before modifying validation rules. Previous versions can be recovered through Git history.

Allowlisting bypasses DNS blocking for matching domains, including third-party services listed by OpenAI. Apply the list only to client groups where this is desired. DNS allowlisting alone does not configure firewall, proxy, TLS inspection or WebSocket policies.

## Disclaimer

This is an independently maintained repository, not an official OpenAI or Pi-hole project. The official OpenAI article is the sole source of entries in the OpenAI list. The Apple list is user-selected and is not an official Apple allowlist. Automatic updates are subject to source availability, validation and GitHub Actions scheduling.
