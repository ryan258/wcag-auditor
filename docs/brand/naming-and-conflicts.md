# Finding Relay naming decision

**Preliminary name screen · 12 November 2026**

Use **Finding Relay** as the product name. Introduce it as **Finding Relay, the web accessibility audit CLI**. “Finding” is the item a developer can act on. “Relay” describes carrying the evidence to the person who can review it. Both words are familiar and easy to say. This is an editorial judgment about the wording. Dictation performance is untested.

The former working name **WCAG Auditor** is already used by a separate accessibility extension. The product name in this kit is Finding Relay. The current command, package, and repository identifiers use `wcag-auditor`. Use the actual executable and repository URL in installation, usage, and source links. [Existing Chrome extension](https://chromewebstore.google.com/detail/wcag-auditor/pecofigcikdijlmjkkgcamlkpimbfmck) · [Package metadata](../../pyproject.toml)

## Shortlist and findings

| Rank | Name | Product fit and conflict evidence |
| --- | --- | --- |
| 1 | **Finding Relay** | Best fit for passing a finding and its evidence into human review. Indexed searches for the spaced, joined, hyphenated, and plural forms surfaced no exact product. Electrical troubleshooting creates some search noise. **Relay** on its own already names software in web development and coding QA. Use both words with the accessibility descriptor. [Electrical terminology](https://www.pickeringtest.com/de-de/kb/hardware-topics/relay-reliability/finding-relay-failures) · [Meta Relay](https://relay.dev/) · [Relay for coding QA](https://relayevals.com/) |
| 2 | **Review Spool** | The image of a queue fits saved review items. “Review school” is a plausible dictation substitution. No exact product surfaced in the indexed searches. The adjacent developer product Spooling uses a `spool` CLI and offers an audit log. [Spooling](https://spooling.ai/) |
| 3 | **Page Docket** | Suggests a record for each page, with stronger legal and case-management associations. No exact product surfaced in the indexed searches. **Docket** is already used by an end-to-end web QA product. [Docket QA](https://www.docketqa.com/) |
| 4 | **Scope Quill** | Ruled out for an exact joined-name conflict. **ScopeQuill** is quoting and invoicing software for freelancers, including developers. Its `scopequill.com` domain returned an active registry record. [ScopeQuill](https://scopequill.com/about) · [Verisign RDAP record](https://rdap.verisign.com/com/v1/domain/scopequill.com) |

## What was checked

| Check | Observation |
| --- | --- |
| **Public product use** | Searched spaced, joined, and hyphenated variants with software, auditing, and accessibility terms. Checked adjacent matches against their own product pages. Indexed Chrome Web Store searches surfaced no exact new name. The direct store search did not expose readable results in this check. |
| **U.S. federal trademark database** | USPTO combined-mark searches returned zero results for all four sets of candidate spellings. Queries included `FINDING RELAY`, `FINDINGS RELAY`, `FINDINGRELAY`, `FINDINGSRELAY`, the spaced and joined forms of each alternative, and `REVIEW SCHOOL`. A live-mark query combining the stems `finding` and `relay` returned zero. A positive-control query for live marks containing `RELAY` returned 259 records across goods and services. [USPTO Trademark Search](https://tmsearch.uspto.gov/) · [USPTO search methodology](https://www.uspto.gov/trademarks/search/federal-trademark-searching) |
| **Public GitHub repositories** | GitHub’s repository API returned zero results for `finding-relay` and `findingrelay` in the name field and reported complete results. The other shortlist searches surfaced no exact repository name among the results reviewed. [Hyphenated query](https://api.github.com/search/repositories?q=%22finding-relay%22%20in%3Aname) · [Joined query](https://api.github.com/search/repositories?q=%22findingrelay%22%20in%3Aname) |
| **Python and npm packages** | Official PyPI and npm endpoints returned HTTP 404 for the hyphenated and joined identifiers for all four candidates. That describes the records returned at the time of screening. [PyPI hyphenated](https://pypi.org/pypi/finding-relay/json) · [PyPI joined](https://pypi.org/pypi/findingrelay/json) · [npm hyphenated](https://registry.npmjs.org/finding-relay) · [npm joined](https://registry.npmjs.org/findingrelay) |
| **.com domains** | The Verisign registry returned HTTP 404 for `findingrelay.com` and `finding-relay.com`. No registration record was returned for either domain at the time of screening. [Joined RDAP lookup](https://rdap.verisign.com/com/v1/domain/findingrelay.com) · [Hyphenated RDAP lookup](https://rdap.verisign.com/com/v1/domain/finding-relay.com) |

Formal clearance remains open. The screen covers selected U.S. federal records and public sources. State and international registers, logo similarity, and a broader review of unregistered usage remain outside the screen. Registry responses can change. [USPTO guidance on comprehensive clearance](https://www.uspto.gov/trademarks/search/comprehensive-clearance-search-similar-trademarks)
