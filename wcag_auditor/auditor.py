"""Core auditing functionality for WCAG compliance."""

import hashlib
import fnmatch
import logging
import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urljoin, urlparse

from playwright.sync_api import Page, sync_playwright

from wcag_auditor import DEFAULT_USER_AGENT
from wcag_auditor.remediation import get_default_remediation_code
from wcag_auditor.report_model import compute_fingerprint
from wcag_auditor.rules import AbstractRule
from wcag_auditor.rules.core_rules import get_core_rules
from wcag_auditor.rules.helpers import describe_element, selector_for_html_snippet
from wcag_auditor.rules.operable_rules import FocusNotObscuredRule
from wcag_auditor.rules.perceivable_rules import ContrastMinimumRule

logger = logging.getLogger(__name__)


@dataclass
class AuditResult:
    """Data class to store audit results."""

    url: str
    violations: List[Dict[str, Any]]
    warnings: List[Dict[str, Any]]
    passed: List[Dict[str, Any]]
    manual_reviews: List[Dict[str, Any]] = field(default_factory=list)
    page_title: Optional[str] = None
    timestamp: Optional[str] = None
    page_insights: Dict[str, Any] = field(default_factory=dict)
    rule_outcomes: List[Dict[str, Any]] = field(default_factory=list)


class Auditor:
    """Main auditor class for crawling and checking WCAG compliance using Playwright."""

    def __init__(
        self,
        base_url: str,
        max_depth: int = 2,
        max_pages: int = 50,
        timeout: int = 30,
        user_agent: str = DEFAULT_USER_AGENT,
        sample_strategy: str = "representative",
        storage_state: Optional[str] = None,
        includes: Optional[List[str]] = None,
        excludes: Optional[List[str]] = None,
        delay: int = 0,
        respect_robots: bool = True,
        max_findings_per_rule: int = 20,
    ):
        self.base_url = base_url
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.timeout = timeout
        self.user_agent = user_agent
        self.sample_strategy = sample_strategy
        self.storage_state = storage_state
        self.includes = includes or []
        self.excludes = excludes or []
        self.delay = delay
        self.respect_robots = respect_robots
        if max_findings_per_rule < 1:
            raise ValueError("max_findings_per_rule must be at least 1")
        self.max_findings_per_rule = max_findings_per_rule

        self.visited_urls: Set[str] = set()
        self.results: List[AuditResult] = []
        self.sampled_templates: Set[str] = set()

        parsed = urlparse(base_url)
        self.base_domain = parsed.netloc
        self.scheme = parsed.scheme
        self.wcag_rules: List[AbstractRule] = get_core_rules()

        # Compile include/exclude patterns (support globs and regexes)
        self.include_regexes = [self._compile_pattern(p) for p in self.includes]
        self.exclude_regexes = [self._compile_pattern(p) for p in self.excludes]

        # Initialize robot parser
        from urllib.robotparser import RobotFileParser
        self.robots_parser: Optional[RobotFileParser] = None
        self.robots_loaded = False
        if respect_robots:
            self.robots_parser = RobotFileParser()
            self.robots_url = f"{self.scheme}://{self.base_domain}/robots.txt"

    @staticmethod
    def _compile_pattern(pattern: str) -> re.Pattern:
        """Preserve regex syntax; glob patterns require an explicit glob: prefix."""
        if pattern.startswith("glob:"):
            return re.compile(fnmatch.translate(pattern[5:]))
        if pattern.startswith("regex:"):
            pattern = pattern[6:]
        return re.compile(pattern)

    def _normalize_template(self, url: str) -> str:
        """Normalize URL paths into coarse page templates for representative sampling."""
        path = urlparse(url).path or "/"
        if path != "/" and path.endswith("/"):
            path = path[:-1]

        parts = [part for part in path.split("/") if part]
        normalized_parts = []
        for part in parts:
            lower_part = part.lower()
            if re.fullmatch(r"\d{6,}", part):
                normalized_parts.append(":id")
            elif re.fullmatch(r"[0-9a-f]{24}", lower_part):
                normalized_parts.append(":id")
            elif re.fullmatch(
                r"[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}",
                lower_part,
            ):
                normalized_parts.append(":id")
            else:
                normalized_parts.append(lower_part)

        return "/" if not normalized_parts else f"/{'/'.join(normalized_parts)}"

    def _extract_links(self, page: Page, current_url: str) -> Set[str]:
        """Extract internal links and SPA route hints from the current page."""
        links = set()

        try:
            hrefs = page.evaluate(
                """() => {
                    const routeElements = new Set(document.querySelectorAll(
                        'a[href], [data-href], [data-route], [routerlink]'
                    ));

                    for (const el of document.querySelectorAll('*')) {
                        if (el.hasAttribute('xlink:href')) {
                            routeElements.add(el);
                        }
                    }

                    return Array.from(routeElements)
                        .map(el =>
                            el.getAttribute('href') ||
                            el.getAttribute('data-href') ||
                            el.getAttribute('data-route') ||
                            el.getAttribute('routerlink') ||
                            el.getAttribute('xlink:href') ||
                            ''
                        )
                        .filter(Boolean);
                }"""
            )
            for href in hrefs:
                if not href or href.startswith(("javascript:", "mailto:", "tel:")):
                    continue

                if href.startswith("#") and not href.startswith("#/"):
                    continue

                if href.startswith("#/"):
                    absolute = urljoin(current_url, href)
                else:
                    absolute = urljoin(current_url, href)

                parsed = urlparse(absolute)
                if parsed.netloc != self.base_domain or parsed.scheme not in {"http", "https"}:
                    continue

                path = parsed.path or "/"
                fragment_part = ""
                if parsed.fragment.startswith("/"):
                    fragment_part = f"#{parsed.fragment}"

                clean_url = f"{parsed.scheme}://{parsed.netloc}{path}"
                if parsed.query:
                    clean_url += f"?{parsed.query}"
                if fragment_part:
                    clean_url += fragment_part
                links.add(clean_url)
        except Exception as exc:
            logger.error("Error extracting links from %s: %s", current_url, exc)

        return links

    def _classify_page(self, url: str, insights: Dict[str, Any]) -> str:
        """Classify a page for reporting and representative sampling."""
        path = urlparse(url).path.lower()
        if insights.get("has_auth_form") or any(token in path for token in ("login", "sign-in", "signin", "auth")):
            return "authentication"
        if insights.get("video_count", 0) > 0 or "video" in path or "media" in path:
            return "media"
        if insights.get("form_count", 0) > 0 or any(
            token in path for token in ("checkout", "register", "contact", "subscribe", "form")
        ):
            return "form"
        if path in {"", "/"}:
            return "home"
        if any(token in path for token in ("pricing", "product", "plans")):
            return "product"
        if "search" in path:
            return "search"
        return "content"

    def _collect_page_insights(self, page: Page, url: str) -> Dict[str, Any]:
        """Capture per-page metadata needed for site-level findings and WCAG-EM reporting."""
        try:
            raw_insights = page.evaluate(
                """() => {
                const normalizeText = value => (value || '').replace(/\\s+/g, ' ').trim();
                const byIdText = id => {
                    if (!id) {
                        return '';
                    }
                    const target = document.getElementById(id);
                    return target ? normalizeText(target.textContent || target.innerText || '') : '';
                };

                const navLinks = Array.from(document.querySelectorAll('nav a[href]'))
                    .map(link => ({
                        text: normalizeText(link.textContent || link.getAttribute('aria-label') || ''),
                        href: link.getAttribute('href') || ''
                    }))
                    .filter(link => link.text.length > 0)
                    .slice(0, 10);

                const routeCandidates = Array.from(document.querySelectorAll('[data-route], [routerlink], a[href^="#/"]'))
                    .map(el =>
                        el.getAttribute('data-route') ||
                        el.getAttribute('routerlink') ||
                        el.getAttribute('href') ||
                        ''
                    )
                    .filter(Boolean)
                    .slice(0, 20);

                const headings = Array.from(document.querySelectorAll('h1, h2, h3, h4, h5, h6'))
                    .map(el => ({
                        level: el.tagName.toLowerCase(),
                        text: normalizeText(el.textContent || el.innerText || '')
                    }))
                    .filter(item => item.text.length > 0)
                    .slice(0, 20);

                const landmarks = Array.from(document.querySelectorAll('header, nav, main, footer, aside, form, [role]'))
                    .map(el => normalizeText(el.getAttribute('role') || el.tagName.toLowerCase()))
                    .filter(Boolean)
                    .filter((value, index, values) => values.indexOf(value) === index)
                    .slice(0, 20);

                const link_labels = Array.from(document.querySelectorAll('a[href]'))
                    .map(link => normalizeText(
                        link.textContent ||
                        link.getAttribute('aria-label') ||
                        link.getAttribute('title') ||
                        ''
                    ))
                    .filter(Boolean)
                    .slice(0, 20);

                const button_labels = Array.from(document.querySelectorAll('button, input[type="button"], input[type="submit"], input[type="reset"]'))
                    .map(button => normalizeText(
                        button.textContent ||
                        button.getAttribute('value') ||
                        button.getAttribute('aria-label') ||
                        button.getAttribute('title') ||
                        ''
                    ))
                    .filter(Boolean)
                    .slice(0, 20);

                const form_fields = Array.from(document.querySelectorAll('input, select, textarea'))
                    .map(field => {
                        const id = field.getAttribute('id') || '';
                        const describedby = (field.getAttribute('aria-describedby') || '')
                            .split(/\\s+/)
                            .map(token => byIdText(token))
                            .filter(Boolean)
                            .join(' ');
                        let explicitLabel = '';
                        if (field.labels && field.labels.length > 0) {
                            explicitLabel = Array.from(field.labels)
                                .map(label => normalizeText(label.textContent || label.innerText || ''))
                                .filter(Boolean)
                                .join(' ');
                        } else if (id && typeof CSS !== 'undefined' && CSS.escape) {
                            try {
                                explicitLabel = Array.from(document.querySelectorAll(`label[for="${CSS.escape(id)}"]`))
                                    .map(label => normalizeText(label.textContent || label.innerText || ''))
                                    .filter(Boolean)
                                    .join(' ');
                            } catch (e) {
                                explicitLabel = '';
                            }
                        }
                        const implicitLabel = field.closest('label')
                            ? normalizeText(field.closest('label').textContent || field.closest('label').innerText || '')
                            : '';

                        return {
                            type: (field.getAttribute('type') || field.tagName.toLowerCase()).toLowerCase(),
                            label: explicitLabel || implicitLabel || normalizeText(field.getAttribute('aria-label') || ''),
                            name: field.getAttribute('name') || '',
                            required: field.hasAttribute('required') || field.getAttribute('aria-required') === 'true',
                            placeholder: normalizeText(field.getAttribute('placeholder') || ''),
                            hint: normalizeText(describedby)
                        };
                    })
                    .slice(0, 20);

                const mainNode = document.querySelector('main') || document.body;
                const content_excerpt = normalizeText(mainNode ? (mainNode.innerText || mainNode.textContent || '') : '').slice(0, 1600);
                const metaDescription = document.querySelector('meta[name="description"]');

                return {
                    nav_labels: navLinks.map(link => link.text),
                    nav_links: navLinks,
                    route_candidates: routeCandidates,
                    form_count: document.querySelectorAll('form').length,
                    form_control_count: document.querySelectorAll('input:not([type="hidden"]), select, textarea').length,
                    video_count: document.querySelectorAll('video').length,
                    audio_count: document.querySelectorAll('audio').length,
                    headings: headings,
                    landmarks: landmarks,
                    link_labels: link_labels,
                    button_labels: button_labels,
                    form_fields: form_fields,
                    content_excerpt: content_excerpt,
                    has_auth_form: !!document.querySelector(
                        'input[type="password"], input[autocomplete="current-password"], input[autocomplete="one-time-code"]'
                    ),
                    title: document.title || '',
                    meta_description: metaDescription ? normalizeText(metaDescription.getAttribute('content') || '') : ''
                };
            }"""
            )
            insights = raw_insights if isinstance(raw_insights, dict) else {}
        except Exception as exc:
            logger.warning("Error collecting page insights from %s: %s", url, exc)
            insights = {}

        insights["url"] = url
        insights["template"] = self._normalize_template(url)
        insights["page_type"] = self._classify_page(url, insights)
        return insights

    def _site_level_findings(self, page_insights: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Generate site-level findings that require multiple sampled pages.

        This is an extension point. Today it only emits consistent-navigation review
        findings, but it returns grouped finding buckets so additional site-level checks
        can be added without changing the audit result contract again.
        """
        findings: Dict[str, List[Dict[str, Any]]] = {"violations": [], "manual_reviews": []}

        navigation_signatures: Dict[Tuple[str, ...], List[str]] = {}
        for insight in page_insights:
            signature = tuple(insight.get("nav_labels", []))
            if signature:
                navigation_signatures.setdefault(signature, []).append(insight["url"])

        if len(navigation_signatures) > 1:
            site_finding: Dict[str, Any] = {
                "rule": "consistent-navigation",
                "wcag": "3.2.3",
                "level": "AA",
                "impact": "moderate",
                "description": "Primary navigation should remain consistent across sampled pages",
                "finding_type": "needs_review",
                "page_url": self.base_url,
                "page_template": "/",
                "selector": "nav",
                "element": "<site navigation>",
                "message": "Primary navigation labels or order differ across sampled pages",
                "suggestion": "Review the representative sample to confirm navigation stays consistent for repeated UI.",
            }
            site_finding["fingerprint"] = compute_fingerprint(site_finding)
            site_finding["finding_id"] = (
                f"finding-{hashlib.sha256(f'{self.base_url}:consistent-navigation'.encode('utf-8')).hexdigest()[:12]}"
            )
            findings["manual_reviews"].append(site_finding)

        return findings

    def _build_sampling_summary(self, page_insights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build representative sample metadata for reporting."""
        representatives: Dict[str, Dict[str, Any]] = {}
        page_types: Dict[str, int] = {}
        spa_routes: Set[str] = set()

        for insight in page_insights:
            representatives.setdefault(insight["template"], insight)
            page_type = insight.get("page_type", "content")
            page_types[page_type] = page_types.get(page_type, 0) + 1
            for route in insight.get("route_candidates", []):
                spa_routes.add(route)

        representative_pages = [
            {
                "template": template,
                "url": insight["url"],
                "page_type": insight["page_type"],
                "title": insight.get("title") or "Untitled",
            }
            for template, insight in sorted(representatives.items())
        ]

        return {
            "strategy": self.sample_strategy,
            "sampled_pages": len(page_insights),
            "unique_templates": len(representatives),
            "representative_pages": representative_pages,
            "page_types": page_types,
            "spa_routes_detected": sorted(spa_routes),
        }

    def _check_page(self, page: Page, url: str) -> AuditResult:
        """Check a single page for WCAG compliance using the loaded rules."""
        violations: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        passed: List[Dict[str, Any]] = []
        manual_reviews: List[Dict[str, Any]] = []
        page_insights = self._collect_page_insights(page, url)
        page_title = page.title()
        rule_outcomes = []

        for rule in self.wcag_rules:
            try:
                meta = rule.metadata
                if isinstance(rule, (ContrastMinimumRule, FocusNotObscuredRule)):
                    rule_findings = rule.evaluate(page, cap=None)
                else:
                    rule_findings = rule.evaluate(page)

                if rule_findings:
                    v_findings = [f for f in rule_findings if f.get("finding_type", "violation") != "needs_review"]
                    r_findings = [f for f in rule_findings if f.get("finding_type", "violation") == "needs_review"]

                    total_v = len(v_findings)
                    total_r = len(r_findings)
                    rule_outcomes.append({
                        "rule": meta.id, "page_url": url, "status": "evaluated",
                        "impact": meta.impact, "violations": total_v, "manual_reviews": total_r,
                        "truncated": max(total_v, total_r) > self.max_findings_per_rule,
                    })

                    if total_v > self.max_findings_per_rule:
                        v_findings = v_findings[:self.max_findings_per_rule]
                        for f in v_findings:
                            f["truncated"] = True
                            f["total"] = total_v

                    if total_r > self.max_findings_per_rule:
                        r_findings = r_findings[:self.max_findings_per_rule]
                        for f in r_findings:
                            f["truncated"] = True
                            f["total"] = total_r

                    for finding in v_findings + r_findings:
                        finding_type = finding.get("finding_type", "violation")

                        locator = finding.pop("locator", None)
                        selector = finding.get("selector", None)

                        if locator is None and not selector:
                            selector = selector_for_html_snippet(page, finding.get("element"))
                            if selector:
                                finding["selector"] = selector

                        element_details = {}
                        if locator is not None:
                            element_details = describe_element(locator, page)
                        elif selector is not None:
                            try:
                                loc = page.locator(selector).first
                                if loc.count() > 0:
                                    element_details = describe_element(loc, page)
                            except Exception:
                                pass

                        for k, v in element_details.items():
                            if k not in finding or (k == "element" and finding[k] == "Unknown"):
                                finding[k] = v

                        template = page_insights.get("template", "/")
                        selector_str = finding.get("selector") or "unknown"
                        element_str = str(finding.get("element", ""))[:80]

                        fingerprint = compute_fingerprint(
                            {"rule": meta.id, "page_template": template, "selector": selector_str}
                        )

                        curr_count = len(violations) + len(manual_reviews) + 1
                        occ_key = f"{url}:{meta.id}:{selector_str}:{element_str}:{curr_count}"
                        finding_id = f"finding-{hashlib.sha256(occ_key.encode('utf-8')).hexdigest()[:12]}"

                        enriched = {
                            "finding_id": finding_id,
                            "fingerprint": fingerprint,
                            "rule": meta.id,
                            "wcag": meta.wcag_criterion,
                            "level": meta.level,
                            "impact": meta.impact,
                            "description": meta.description,
                            "page_url": url,
                            "page_title": page_title if page_title else "No title",
                            "page_template": template,
                            **finding,
                        }
                        if "remediation_code" not in enriched:
                            remediation_code = get_default_remediation_code(meta.id)
                            if remediation_code:
                                enriched["remediation_code"] = remediation_code

                        if finding_type == "needs_review":
                            manual_reviews.append(enriched)
                        else:
                            violations.append(enriched)
                else:
                    applicability = getattr(meta, "applicability", "page")
                    is_applicable = True
                    if applicability in {"video", "media"} and (
                        page_insights.get("video_count", 0) == 0 and page_insights.get("audio_count", 0) == 0
                    ):
                        is_applicable = False
                    elif applicability == "form" and (
                        page_insights.get("form_count", 0) == 0 and page_insights.get("form_control_count", 0) == 0
                    ):
                        is_applicable = False

                    rule_outcomes.append({
                        "rule": meta.id, "page_url": url,
                        "status": "passed" if is_applicable else "not_applicable",
                        "violations": 0, "manual_reviews": 0, "truncated": False,
                    })
                    passed.append(
                        {
                            "rule": meta.id,
                            "wcag": meta.wcag_criterion,
                            "level": meta.level,
                            "description": meta.description,
                            "status": "passed" if is_applicable else "not_applicable",
                            "applicable": is_applicable,
                            "page_url": url,
                            "page_title": page_title,
                        }
                    )
            except Exception as exc:
                logger.error("Rule %s failed on %s: %s", rule.metadata.id, url, exc)
                rule_outcomes.append({"rule": rule.metadata.id, "page_url": url, "status": "failed"})
                warnings.append(
                    {
                        "rule": rule.metadata.id,
                        "message": f"Rule evaluation crashed: {exc}",
                        "status": "failed",
                        "page_url": url,
                    }
                )

        return AuditResult(
            url=url,
            violations=violations,
            warnings=warnings,
            passed=passed,
            manual_reviews=manual_reviews,
            page_title=page_title if page_title else "No title",
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
            page_insights=page_insights,
            rule_outcomes=rule_outcomes,
        )

    def _should_visit(self, url: str) -> bool:
        """Check if a URL should be visited based on include/exclude patterns and robots.txt."""
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or parsed.netloc != self.base_domain:
            return False
        if self.include_regexes:
            if not any(rx.search(url) for rx in self.include_regexes):
                return False
        if self.exclude_regexes:
            if any(rx.search(url) for rx in self.exclude_regexes):
                return False
        if self.respect_robots and self.robots_parser:
            try:
                if not self.robots_loaded:
                    return True
                if not self.robots_parser.can_fetch(self.user_agent, url):
                    logger.info("Skipping URL %s due to robots.txt restriction", url)
                    return False
            except Exception:
                pass
        return True

    def audit(self) -> Dict[str, Any]:
        """Perform a full website audit using Playwright."""
        logger.info("Starting audit of %s", self.base_url)

        # Load robots.txt if requested
        if self.respect_robots and self.robots_parser:
            try:
                import urllib.request
                req = urllib.request.Request(self.robots_url, headers={"User-Agent": self.user_agent})
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    content = resp.read().decode("utf-8", errors="replace")
                    self.robots_parser.parse(content.splitlines())
                    self.robots_loaded = True
            except Exception as exc:
                self.robots_loaded = False
                logger.warning("Could not read robots.txt from %s: %s", self.robots_url, exc)

        self.visited_urls = set()
        self.results = []
        self.sampled_templates = set()

        if not self._should_visit(self.base_url):
            logger.warning("Base URL %s is excluded by crawl scope policy", self.base_url)
            urls_to_visit = []
            queued_urls = set()
        else:
            urls_to_visit = [(self.base_url, 0)]
            queued_urls = {self.base_url}

        pages_attempted = 0
        pages_completed = 0
        pages_failed = 0
        pages_audited = 0
        all_violations: List[Dict[str, Any]] = []
        all_warnings: List[Dict[str, Any]] = []
        all_passed: List[Dict[str, Any]] = []
        all_rule_outcomes: List[Dict[str, Any]] = []
        all_manual_reviews: List[Dict[str, Any]] = []
        violation_types: Dict[str, int] = {}
        manual_review_types: Dict[str, int] = {}
        pages: List[Dict[str, Any]] = []
        page_insights: List[Dict[str, Any]] = []

        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                if self.storage_state:
                    context = browser.new_context(
                        user_agent=self.user_agent,
                        storage_state=self.storage_state,
                    )
                else:
                    context = browser.new_context(user_agent=self.user_agent)
                page = context.new_page()

                try:
                    while urls_to_visit and pages_completed < self.max_pages:
                        current_url, depth = urls_to_visit.pop(0)
                        queued_urls.discard(current_url)

                        if current_url in self.visited_urls:
                            continue

                        if not self._should_visit(current_url):
                            continue

                        # Polite delay between page requests
                        if pages_completed > 0 and self.delay > 0:
                            logger.info("Sleeping for %s ms before fetching %s", self.delay, current_url)
                            time.sleep(self.delay / 1000.0)

                        self.visited_urls.add(current_url)
                        pages_attempted += 1
                        logger.info("Attempting page %s: %s", pages_attempted, current_url)

                        try:
                            response = page.goto(current_url, timeout=self.timeout * 1000, wait_until="load")
                            if response and response.status >= 400:
                                raise RuntimeError(f"HTTP {response.status} {response.status_text}")

                            final_url = getattr(page, "url", None) or current_url
                            if not self._should_visit(final_url):
                                raise RuntimeError(f"Redirect destination is outside crawl scope: {final_url}")
                            result = self._check_page(page, final_url)
                            self.visited_urls.add(final_url)
                            self.results.append(result)
                            page_insights.append(result.page_insights)
                            self.sampled_templates.add(result.page_insights["template"])

                            pages_completed += 1
                            pages_audited += 1

                            all_rule_outcomes.extend(result.rule_outcomes)
                            all_violations.extend(result.violations)
                            all_warnings.extend(result.warnings)
                            all_passed.extend(result.passed)
                            all_manual_reviews.extend(result.manual_reviews)

                            for finding in result.violations:
                                rule = finding.get("rule")
                                if rule:
                                    violation_types[rule] = violation_types.get(rule, 0) + 1

                            for finding in result.manual_reviews:
                                rule = finding.get("rule")
                                if rule:
                                    manual_review_types[rule] = manual_review_types.get(rule, 0) + 1

                            pages.append(
                                {
                                    "url": final_url,
                                    "requested_url": current_url,
                                    "title": result.page_title,
                                    "template": result.page_insights["template"],
                                    "page_type": result.page_insights["page_type"],
                                    "violations_count": len(result.violations),
                                    "manual_reviews_count": len(result.manual_reviews),
                                    "warnings_count": len(result.warnings),
                                    "passed_count": len(result.passed),
                                }
                            )

                            if depth < self.max_depth:
                                new_links = sorted(self._extract_links(page, final_url))
                                filtered_links = [
                                    link
                                    for link in new_links
                                    if link not in self.visited_urls and link not in queued_urls
                                    and self._should_visit(link)
                                ]
                                if self.sample_strategy == "representative":
                                    filtered_links.sort(
                                        key=lambda link: (self._normalize_template(link) in self.sampled_templates, link)
                                    )
                                for link in filtered_links:
                                    urls_to_visit.append((link, depth + 1))
                                    queued_urls.add(link)

                        except Exception as exc:
                            pages_failed += 1
                            logger.error("Error fetching %s: %s", current_url, exc)
                            all_warnings.append(
                                {
                                    "rule": "fetch-error",
                                    "message": f"Could not fetch {current_url}: {exc}",
                                }
                            )
                finally:
                    context.close()
                    browser.close()
        except Exception as exc:
            logger.critical(
                "Playwright execution failed. Ensure browsers are installed with `playwright install`. Error: %s",
                exc,
            )
            all_warnings.append(
                {
                    "rule": "execution-failure",
                    "message": f"Critical execution failure. Is Playwright installed? Error: {exc}",
                }
            )

        site_findings = self._site_level_findings(page_insights)
        all_violations.extend(site_findings["violations"])
        all_manual_reviews.extend(site_findings["manual_reviews"])
        for finding in site_findings["violations"]:
            rule = finding.get("rule")
            if rule:
                violation_types[rule] = violation_types.get(rule, 0) + 1
        for finding in site_findings["manual_reviews"]:
            rule = finding.get("rule")
            if rule:
                manual_review_types[rule] = manual_review_types.get(rule, 0) + 1

        sampling = self._build_sampling_summary(page_insights)
        wcag_em = {
            "scope": {
                "base_url": self.base_url,
                "sample_strategy": self.sample_strategy,
                "pages_audited": pages_audited,
                "unique_templates": sampling["unique_templates"],
            },
            "methodology": (
                "Representative crawl using a live Playwright browser session with automated rule checks and "
                "explicit needs-review findings for criteria that require human judgment."
            ),
            "sample": sampling["representative_pages"],
            "limitations": [
                "Automated checks do not replace manual accessibility validation.",
                "Needs-review findings should be resolved before claiming conformance.",
                "SPA routes are inferred from discovered client-side route hints and crawlable links.",
            ],
        }

        execution_status = "completed"
        if any(w.get("rule") == "execution-failure" for w in all_warnings) or (pages_attempted > 0 and pages_completed == 0):
            execution_status = "failed"
        elif pages_failed > 0 or any(w.get("status") == "failed" for w in all_warnings):
            execution_status = "partial"
        elif pages_attempted == 0:
            execution_status = "failed"

        return {
            "base_url": self.base_url,
            "execution_status": execution_status,
            "evidence_complete": not any(o.get("truncated") for o in all_rule_outcomes),
            "rule_outcomes": all_rule_outcomes,
            "total_detected_violations": sum(o.get("violations", 0) for o in all_rule_outcomes) + len(site_findings["violations"]),
            "total_detected_manual_reviews": sum(o.get("manual_reviews", 0) for o in all_rule_outcomes) + len(site_findings["manual_reviews"]),
            "pages_attempted": pages_attempted,
            "pages_completed": pages_completed,
            "pages_failed": pages_failed,
            "pages_audited": pages_audited,
            "total_violations": len(all_violations),
            "total_manual_reviews": len(all_manual_reviews),
            "total_warnings": len(all_warnings),
            "total_passed": len(all_passed),
            "violation_types": violation_types,
            "manual_review_types": manual_review_types,
            "violations": all_violations,
            "manual_reviews": all_manual_reviews,
            "warnings": all_warnings,
            "passed": all_passed,
            "pages": pages,
            "page_artifacts": page_insights,
            "sampling": sampling,
            "wcag_em": wcag_em,
        }
