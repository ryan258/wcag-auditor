from typing import Any, Dict, List, Optional, Set

from playwright.sync_api import Page

from . import AbstractRule, RuleMetadata
from .helpers import STABLE_SELECTOR_JS, build_finding, language_heuristic, locator_html


class KeyboardAccessibilityRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="keyboard-accessibility",
            description="All functionality must be available from a keyboard",
            wcag_criterion="2.1.1",
            level="A",
            impact="critical",
            applicability="interactive",
            coverage_type="needs-review-only",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        violations = []
        reported_elements = set()
        for loc in page.locator(r"[onclick], [ng-click], [v-on\:click]").all():
            tag = loc.evaluate("el => el.tagName.toLowerCase()")
            if tag in ["button", "a", "input", "select", "textarea"]:
                continue

            has_key_handler = loc.evaluate(
                "el => el.hasAttribute('onkeydown') || el.hasAttribute('onkeyup') || el.hasAttribute('onkeypress')"
            )
            tabindex = loc.get_attribute("tabindex")

            if not has_key_handler:
                element = locator_html(loc)
                msg = (
                    "Custom interactive element lacks keyboard event handlers"
                    if tabindex is not None
                    else "Custom interactive element lacks keyboard event handlers and tabindex"
                )
                violations.append(
                    build_finding(
                        element=element,
                        message=msg,
                        finding_type="needs_review",
                        suggestion="Add tabindex='0' and keyboard handlers that mirror the click behavior.",
                        remediation_code=(
                            "<div tabindex=\"0\" onkeydown=\"if (event.key === 'Enter' || event.key === ' ') activate()\">"
                            "\n  Interactive content\n</div>"
                        ),
                    )
                )
                reported_elements.add(element)

        heuristic_findings = page.evaluate("""() => {
                const nativeInteractive = el => el.matches(
                    'a[href], button, input, select, textarea, summary, iframe'
                );
                const focusable = el => el.tabIndex >= 0 || el.isContentEditable;
                return Array.from(document.querySelectorAll('*'))
                    .filter(el => {
                        const role = (el.getAttribute('role') || '').toLowerCase();
                        return ['button', 'link'].includes(role)
                            || window.getComputedStyle(el).cursor === 'pointer';
                    })
                    .filter(el => !nativeInteractive(el))
                    .filter(el => {
                        const isFocusable = focusable(el);
                        const hasKey = el.hasAttribute('onkeydown') || el.hasAttribute('onkeyup') || el.hasAttribute('onkeypress');
                        const hasClick = el.hasAttribute('onclick') || (el.getAttribute('role') || '').toLowerCase() === 'button';
                        if (!isFocusable) return true;
                        if (hasClick && !hasKey) return true;
                        return false;
                    })
                    .map(el => {
                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        const isFocusable = focusable(el);
                        return {
                            element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                            message: isFocusable
                                ? 'Custom interactive element lacks keyboard activation handlers'
                                : 'Potential custom interactive element is not keyboard focusable',
                            suggestion: 'Use a native interactive element or add tabindex="0" and keyboard listeners.',
                            remediation_code: '<button type="button">Accessible Action</button>',
                            finding_type: 'needs_review',
                        };
                    });
            }""")
        for finding in heuristic_findings:
            if finding["element"] not in reported_elements:
                violations.append(finding)
        return violations


class KeyboardTrapRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="keyboard-trap",
            description="Components should provide an obvious keyboard escape path",
            wcag_criterion="2.1.2",
            level="A",
            impact="critical",
            applicability="interactive",
            coverage_type="needs-review-only",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate("""() => {
                const selectors = 'dialog, [role="dialog"], [aria-modal="true"], [role="menu"], [role="listbox"]';
                const focusable = 'a[href], button, input:not([type="hidden"]), select, textarea, [tabindex]:not([tabindex="-1"])';

                return Array.from(document.querySelectorAll(selectors))
                    .flatMap(el => {
                        if (!el.querySelector(focusable)) return [];

                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        const snippet = html.length > 140 ? `${html.slice(0, 140)}...` : html;
                        const closeControl = el.querySelector(
                            '[aria-label*="close" i], [data-dismiss], [data-close], button.close, [data-testid*="close"]'
                        );
                        const escapeScript = [
                            el.getAttribute('onkeydown') || '',
                            document.body?.getAttribute('onkeydown') || '',
                            document.documentElement?.getAttribute('onkeydown') || '',
                        ].join(' ').toLowerCase();

                        if (closeControl || escapeScript.includes('escape') || escapeScript.includes('esc')) {
                            return [];
                        }

                        return [{
                            element: snippet,
                            message: 'Potential keyboard trap: dialog-like component has focusable content but no detectable close or escape mechanism',
                            suggestion: 'Provide a keyboard-operable close button and support closing the component with Escape.',
                            finding_type: 'needs_review',
                            remediation_code: '<button type="button" aria-label="Close dialog">Close</button>',
                        }];
                    });
            }""")


class EnoughTimeRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="enough-time-controls",
            description="Auto-updating content should provide pause, stop, or resume controls",
            wcag_criterion="2.2.2",
            level="A",
            impact="serious",
            applicability="page",
            coverage_type="partial-heuristic",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        language, pause_controls = language_heuristic(page, "pause_controls")
        return page.evaluate(
            """({ language, pauseControls }) => {
                const selectors = [
                    'marquee', '[role="timer"]', '[data-carousel]', '[data-auto-rotate]',
                    '.carousel', '.slider', '.ticker', '[autoplay]'
                ].join(',');
                const isSupportedLanguage = Boolean(pauseControls);

                return Array.from(document.querySelectorAll(selectors))
                    .flatMap(el => {
                        const container = el.closest('section, article, form, main, aside, div') || el.parentElement || el;
                        const controls = Array.from(container.querySelectorAll('button, a[href], input[type="button"], input[type="submit"]'));
                        const hasControl = controls.some(control => {
                            const label = (
                                control.textContent ||
                                control.getAttribute('aria-label') ||
                                control.getAttribute('title') ||
                                control.value ||
                                ''
                            ).trim();
                            return pauseControls?.some(term => label.toLocaleLowerCase().includes(term));
                        });

                        if (hasControl) return [];

                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        const snippet = html.length > 140 ? `${html.slice(0, 140)}...` : html;
                        return [{
                            element: snippet,
                            message: isSupportedLanguage
                                ? 'Auto-updating content appears without a pause, stop, or resume control'
                                : `Auto-updating content needs manual control review because page language "${language}" is not supported by this heuristic`,
                            suggestion: 'Expose controls that let users pause or stop moving, blinking, or auto-advancing content.',
                            remediation_code: '<button type="button" aria-controls="carousel">Pause rotation</button>',
                            ...(isSupportedLanguage ? {} : { finding_type: 'needs_review' }),
                        }];
                    });
            }""",
            {"language": language, "pauseControls": pause_controls},
        )


class NavigableRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="navigable-skip-links",
            description="A mechanism must be available to bypass blocks of content",
            wcag_criterion="2.4.1",
            level="A",
            impact="moderate",
            applicability="page",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        violations = []
        has_skip_link = page.evaluate("""() => Array.from(document.links).some(link => {
                const href = link.getAttribute('href') || '';
                if (!href.startsWith('#') || href === '#') return false;
                const text = (link.textContent || '').toLowerCase();
                const label = (link.getAttribute('aria-label') || '').toLowerCase();
                const targetId = href.slice(1);
                const target = document.getElementById(targetId);
                const targetsMain = target && (
                    target.tagName.toLowerCase() === 'main' ||
                    target.getAttribute('role') === 'main' ||
                    targetId.includes('main') ||
                    targetId.includes('content')
                );
                const bypassPhrases = [
                    'skip', 'saltar', 'aller', 'springe', 'passer', 'ir al', 'zum inhalt', 'pular', 'vai al'
                ];
                const hasBypassText = bypassPhrases.some(p => text.includes(p) || label.includes(p));
                return targetsMain || hasBypassText;
            })""")

        if not has_skip_link:
            violations.append(
                build_finding(
                    element="<body>",
                    message="Page is missing a 'Skip to Content' link",
                    suggestion="Add a skip link near the start of the document that targets the main content.",
                    remediation_code='<a class="skip-link" href="#main-content">Skip to content</a>',
                )
            )

        for iframe in page.locator("iframe").all():
            if not iframe.get_attribute("title"):
                violations.append(
                    build_finding(
                        element=locator_html(iframe),
                        message="Iframe missing title attribute",
                        suggestion="Add a descriptive title attribute to the iframe.",
                        remediation_code='<iframe src="report.html" title="Quarterly sales report"></iframe>',
                    )
                )

        return violations


class LinkPurposeRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="link-purpose",
            description="Link purpose should be clear from link text or programmatic context",
            wcag_criterion="2.4.4",
            level="A",
            impact="serious",
            applicability="link",
            coverage_type="partial-heuristic",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        language, generic_text = language_heuristic(page, "generic_link_text")

        links = page.evaluate(
            """() => Array.from(document.querySelectorAll('a[href]')).map(link => {
                const label = (
                    link.getAttribute('aria-label') ||
                    link.textContent ||
                    link.getAttribute('title') ||
                    ''
                ).trim().replace(/\\s+/g, ' ');
                const context = (
                    link.closest('article, section, li, p, div')?.textContent ||
                    ''
                ).trim().replace(/\\s+/g, ' ');
                const html = link.outerHTML || '<a>';
                return {
                    href: link.href,
                    label,
                    context,
                    hasProgrammaticContext: link.hasAttribute('aria-labelledby') || link.hasAttribute('aria-describedby'),
                    html: html.length > 140 ? `${html.slice(0, 140)}...` : html
                };
            })"""
        )

        if generic_text is None:
            return [
                build_finding(
                    element=link["html"],
                    message=(
                        f'Link purpose needs manual review because page language "{language}" '
                        "is not supported by this heuristic"
                    ),
                    suggestion="Verify that short link text communicates purpose through its text or programmatic context.",
                    finding_type="needs_review",
                )
                for link in links
                if link["label"]
                and not link["hasProgrammaticContext"]
                and len(link["label"]) <= 32
            ]

        labels_to_hrefs: Dict[str, Set[str]] = {}
        for link in links:
            label = link["label"].lower()
            labels_to_hrefs.setdefault(label, set()).add(link["href"])

        findings = []
        for link in links:
            label = link["label"].lower()
            if not label or label not in generic_text:
                continue
            if link["hasProgrammaticContext"]:
                continue

            repeated = len(labels_to_hrefs.get(label, set())) > 1
            weak_context = len(link["context"]) <= len(link["label"]) + 20
            if repeated or weak_context:
                findings.append(
                    build_finding(
                        element=link["html"],
                        message="Link text is generic and does not clearly communicate purpose",
                        suggestion="Use descriptive link text or connect the link to surrounding context with aria-labelledby.",
                        remediation_code='<a href="/pricing">View pricing plans</a>',
                    )
                )

        return findings


class FocusNotObscuredRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="focus-not-obscured",
            description="Focused interactive elements should not be hidden by sticky UI chrome",
            wcag_criterion="2.4.11",
            level="AA",
            impact="serious",
            applicability="interactive",
            coverage_type="needs-review-only",
        )

    def evaluate(self, page: Page, cap: Optional[int] = 10) -> List[Dict[str, Any]]:
        findings = page.evaluate("""() => {
                const isVisible = el => {
                    const style = window.getComputedStyle(el);
                    const rect = el.getBoundingClientRect();
                    return (
                        style.display !== 'none' &&
                        style.visibility !== 'hidden' &&
                        rect.width > 0 &&
                        rect.height > 0
                    );
                };
                const focusable = Array.from(document.querySelectorAll(
                    'a[href], button, input:not([type="hidden"]), select, textarea, [tabindex]:not([tabindex="-1"])'
                )).filter(el => !el.hasAttribute('disabled') && isVisible(el));
                const overlays = Array.from(document.querySelectorAll('body *')).filter(el => {
                    if (!isVisible(el)) return false;
                    const style = window.getComputedStyle(el);
                    const rect = el.getBoundingClientRect();
                    if (!['fixed', 'sticky'].includes(style.position)) return false;
                    return rect.top <= 8 || (window.innerHeight - rect.bottom) <= 8;
                });

                if (overlays.length === 0) return [];

                const results = [];

                const initialFocus = document.activeElement;
                const initialScroll = { x: window.scrollX, y: window.scrollY };
                try {
                    for (const el of focusable) {
                        el.focus({ preventScroll: false, focusVisible: true });
                        if (document.activeElement !== el) continue;

                        const targetRect = el.getBoundingClientRect();
                        const fullyObscured = overlays.some(overlay => {
                            if (overlay === el || overlay.contains(el) || el.contains(overlay)) return false;
                            const overlayRect = overlay.getBoundingClientRect();
                            return overlayRect.left <= targetRect.left
                                && overlayRect.right >= targetRect.right
                                && overlayRect.top <= targetRect.top
                                && overlayRect.bottom >= targetRect.bottom;
                        });

                        if (fullyObscured) {
                            const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                            results.push({
                                element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                                message: 'Focused element is fully obscured by persistent sticky UI',
                                suggestion: 'Add scroll-margin or adjust sticky UI so focused controls remain visible.',
                                remediation_code: ':focus-visible { scroll-margin-top: 6rem; scroll-margin-bottom: 4rem; }',
                                finding_type: 'needs_review'
                            });
                        }
                    }
                } finally {
                    if (initialFocus && initialFocus !== document.body && initialFocus.focus) {
                        initialFocus.focus({ preventScroll: true });
                    } else {
                        document.activeElement?.blur();
                    }
                    window.scrollTo(initialScroll.x, initialScroll.y);
                }

                return results;
            }""")
        if cap is None:
            return findings
        total_matched = len(findings)
        sliced = findings[:cap]
        for f in sliced:
            f["truncated"] = total_matched > cap
            f["total"] = total_matched
        return sliced


class PointerGesturesRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="pointer-gestures",
            description="Complex pointer gestures should have a single-pointer alternative",
            wcag_criterion="2.5.1",
            level="A",
            impact="serious",
            applicability="interactive",
            coverage_type="needs-review-only",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        _, alternatives = language_heuristic(page, "gesture_alternatives")
        return page.evaluate(
            """alternatives => {
                const selectors = [
                    '[data-gesture]', '[data-swipe]', '[data-pinch]', '[data-zoom]',
                    '[onswipe]', '[onpinch]', '[style*="touch-action"]'
                ].join(',');

                return Array.from(document.querySelectorAll(selectors))
                    .flatMap(el => {
                        const style = window.getComputedStyle(el);
                        const gestureValue = [
                            el.getAttribute('data-gesture') || '',
                            el.getAttribute('data-swipe') || '',
                            el.getAttribute('data-pinch') || '',
                            el.getAttribute('data-zoom') || '',
                            style.touchAction || '',
                        ].join(' ').toLowerCase();

                        if (!/(swipe|pinch|zoom|rotate|pan)/.test(gestureValue) && !gestureValue.includes('touch-action')) {
                            return [];
                        }

                        const container = el.closest('section, article, div, main') || el.parentElement || el;
                        const altControl = Array.from(container.querySelectorAll('button, a[href]')).some(control => {
                            const label = (
                                control.textContent ||
                                control.getAttribute('aria-label') ||
                                control.getAttribute('title') ||
                                ''
                            ).trim();
                            return alternatives?.some(term => label.toLocaleLowerCase().includes(term));
                        });

                        if (altControl) return [];

                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        return [{
                            element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                            message: 'Gesture-driven interaction may require a path-based or multipoint gesture without a simple alternative',
                            suggestion: 'Provide buttons or another single-pointer control for the same action.',
                            finding_type: 'needs_review',
                            remediation_code: '<button type="button">Next slide</button>',
                        }];
                    });
            }""",
            alternatives,
        )


class PointerCancellationRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="pointer-cancellation",
            description="Pointer actions should be cancellable before completion",
            wcag_criterion="2.5.2",
            level="A",
            impact="serious",
            applicability="interactive",
            coverage_type="partial-heuristic",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate("""() => {
                const downEventFindings = Array.from(document.querySelectorAll(
                    '[onmousedown], [onpointerdown], [ontouchstart]'
                )).flatMap(el => {
                    const hasReleaseHandler = (
                        el.hasAttribute('onmouseup') ||
                        el.hasAttribute('onpointerup') ||
                        el.hasAttribute('ontouchend') ||
                        el.hasAttribute('ontouchcancel')
                    );

                    if (hasReleaseHandler) return [];

                    const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                    return [{
                        element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                        message: 'Pointer interaction starts on a down event without an obvious cancel or up-event fallback',
                        suggestion: 'Trigger the committed action on click/pointerup instead of pointerdown, or expose an undo path.',
                        remediation_code: '<button onpointerup="activate()">Save</button>',
                    }];
                });
                const nativeInteractive = el => el.matches(
                    'a[href], button, input, select, textarea, summary, iframe'
                );
                const reviewFindings = Array.from(document.querySelectorAll('*'))
                    .filter(el => {
                        const role = (el.getAttribute('role') || '').toLowerCase();
                        return ['button', 'link'].includes(role)
                            || window.getComputedStyle(el).cursor === 'pointer';
                    })
                    .filter(el => !nativeInteractive(el))
                    .filter(el => !el.matches('[onmousedown], [onpointerdown], [ontouchstart]'))
                    .map(el => {
                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        return {
                            element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                            message: 'Potential custom pointer control needs manual cancellation review',
                            suggestion: 'Verify that activation occurs on release or that users can cancel or undo the action.',
                            finding_type: 'needs_review',
                        };
                    });
                return [...downEventFindings, ...reviewFindings];
            }""")


class DraggingMovementsRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="dragging-movements",
            description="Dragging interactions should expose a non-drag alternative",
            wcag_criterion="2.5.7",
            level="AA",
            impact="serious",
            applicability="interactive",
            coverage_type="needs-review-only",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        _, alternatives = language_heuristic(page, "drag_alternatives")
        return page.evaluate(
            """alternatives => {
                const selectors = '[draggable="true"], [ondragstart], [ondrop], [data-draggable], [aria-grabbed]';

                return Array.from(document.querySelectorAll(selectors))
                    .flatMap(el => {
                        const container = el.closest('section, article, li, div') || el.parentElement || el;
                        const hasAlternative = Array.from(container.querySelectorAll('button, a[href]')).some(control => {
                            const label = (
                                control.textContent ||
                                control.getAttribute('aria-label') ||
                                control.getAttribute('title') ||
                                ''
                            ).trim();
                            return alternatives?.some(term => label.toLocaleLowerCase().includes(term));
                        });

                        if (hasAlternative) return [];

                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        return [{
                            element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                            message: 'Drag-and-drop interaction is present without an obvious non-drag alternative',
                            suggestion: 'Provide move/reorder buttons or another keyboard-compatible control for the same result.',
                            finding_type: 'needs_review',
                            remediation_code: '<button type="button" aria-label="Move item up">Move up</button>',
                        }];
                    });
            }""",
            alternatives,
        )


class TargetSizeRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="target-size-minimum",
            description="Target size for pointer inputs must be at least 24x24 CSS pixels",
            wcag_criterion="2.5.8",
            level="AA",
            impact="serious",
            applicability="interactive",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        violations = []
        locators = page.locator(
            "button, a[href], input[type='button'], input[type='submit']"
        ).all()
        for loc in locators:
            is_inline_or_exempt = loc.evaluate("""el => {
                const style = window.getComputedStyle(el);
                const parent = el.parentElement;
                if (style.display !== 'inline' || !parent) return false;
                // Inline display alone does not make navigation or toolbar targets prose.
                if (el.closest('nav, [role="navigation"], [role="toolbar"], [role="menu"]')) return false;
                return Array.from(parent.childNodes).some(node =>
                    node.nodeType === Node.TEXT_NODE && /[\\p{L}\\p{N}]/u.test(node.textContent || '')
                );
            }""")
            if is_inline_or_exempt:
                continue

            box = loc.bounding_box()
            if not box:
                continue

            width = box["width"]
            height = box["height"]
            if width < 24 or height < 24:
                has_spacing = loc.evaluate("""el => {
                    const r = el.getBoundingClientRect();
                    const x = r.left + r.width / 2, y = r.top + r.height / 2;
                    const targets = document.querySelectorAll(
                        'a[href], button, input:not([type="hidden"]), select, textarea, [role="button"], [role="link"]'
                    );
                    return !Array.from(targets).some(other => {
                        if (other === el || el.contains(other) || other.contains(el)) return false;
                        const b = other.getBoundingClientRect();
                        const style = getComputedStyle(other);
                        if (!b.width || !b.height || style.visibility === 'hidden') return false;
                        if (b.width < 24 || b.height < 24) {
                            return Math.hypot(x - b.left - b.width / 2, y - b.top - b.height / 2) < 24;
                        }
                        const dx = Math.max(b.left - x, 0, x - b.right);
                        const dy = Math.max(b.top - y, 0, y - b.bottom);
                        return Math.hypot(dx, dy) < 12;
                    });
                }""")
                if has_spacing:
                    continue
                violations.append(
                    build_finding(
                        element=locator_html(loc),
                        message=f"Interactive element target size ({width}x{height}) is less than 24x24",
                        suggestion="Increase min-width and min-height, or add padding to expand the clickable area.",
                        remediation_code="button, a { min-width: 24px; min-height: 24px; padding: 4px; }",
                    )
                )
        return violations


class LabelInNameRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="label-in-name",
            description="Interactive controls with visible text must include that text in their accessible name",
            wcag_criterion="2.5.3",
            level="A",
            impact="serious",
            applicability="interactive",
            coverage_type="automated",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate(
            "() => {\n"
            + STABLE_SELECTOR_JS
            + """
                const normalize = (s) => (s || '').toLowerCase().replace(/[^\\p{L}\\p{N}\\s]/gu, ' ').replace(/\\s+/g, ' ').trim();
                const controls = document.querySelectorAll(
                    'button[aria-label], a[href][aria-label], [role="button"][aria-label], [role="link"][aria-label]'
                );
                const findings = [];
                for (const el of controls) {
                    const style = window.getComputedStyle(el);
                    if (style.display === 'none' || style.visibility === 'hidden') continue;
                    const visibleText = normalize(el.innerText || el.textContent || '');
                    const ariaLabel = normalize(el.getAttribute('aria-label') || '');
                    if (!visibleText || !ariaLabel) continue;
                    if (!ariaLabel.includes(visibleText)) {
                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        findings.push({
                            element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                            selector: getStableSelector(el),
                            message: `Accessible name "${el.getAttribute('aria-label')}" does not contain visible label "${(el.innerText || el.textContent || '').trim()}"`,
                            suggestion: 'Include the visible text verbatim inside aria-label, or remove redundant aria-label.',
                            remediation_code: '<button aria-label="Save changes">Save</button>',
                        });
                    }
                }
                return findings;
            }"""
        )
