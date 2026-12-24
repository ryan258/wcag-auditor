from typing import Any, Dict, List

from playwright.sync_api import Page

from . import AbstractRule, RuleMetadata
from .helpers import STABLE_SELECTOR_JS

VALID_ARIA_ROLES = {
    "alert",
    "alertdialog",
    "application",
    "article",
    "banner",
    "blockquote",
    "button",
    "caption",
    "cell",
    "checkbox",
    "code",
    "columnheader",
    "combobox",
    "complementary",
    "contentinfo",
    "definition",
    "deletion",
    "dialog",
    "directory",
    "document",
    "emphasis",
    "feed",
    "figure",
    "form",
    "generic",
    "grid",
    "gridcell",
    "group",
    "heading",
    "img",
    "insertion",
    "link",
    "list",
    "listbox",
    "listitem",
    "log",
    "main",
    "mark",
    "marquee",
    "math",
    "menu",
    "menubar",
    "menuitem",
    "menuitemcheckbox",
    "menuitemradio",
    "meter",
    "navigation",
    "none",
    "note",
    "option",
    "paragraph",
    "presentation",
    "progressbar",
    "radio",
    "radiogroup",
    "region",
    "row",
    "rowgroup",
    "rowheader",
    "scrollbar",
    "search",
    "searchbox",
    "separator",
    "slider",
    "spinbutton",
    "status",
    "strong",
    "subscript",
    "superscript",
    "switch",
    "tab",
    "table",
    "tablist",
    "tabpanel",
    "term",
    "textbox",
    "time",
    "timer",
    "toolbar",
    "tooltip",
    "tree",
    "treegrid",
    "treeitem",
}

ROLE_REQUIRED_ATTRIBUTES = {
    "checkbox": {"aria-checked"},
    "combobox": {"aria-expanded", "aria-controls"},
    "heading": {"aria-level"},
    "menuitemcheckbox": {"aria-checked"},
    "menuitemradio": {"aria-checked"},
    "option": {"aria-selected"},
    "radio": {"aria-checked"},
    "scrollbar": {"aria-controls", "aria-valuemin", "aria-valuemax", "aria-valuenow"},
    "slider": {"aria-valuemin", "aria-valuemax", "aria-valuenow"},
    "spinbutton": {"aria-valuemin", "aria-valuemax", "aria-valuenow"},
    "switch": {"aria-checked"},
    "tab": {"aria-selected"},
    "tabpanel": {"aria-labelledby"},
}

BOOLEAN_ATTRIBUTES = {
    "aria-atomic",
    "aria-busy",
    "aria-disabled",
    "aria-expanded",
    "aria-hidden",
    "aria-modal",
    "aria-multiline",
    "aria-multiselectable",
    "aria-readonly",
    "aria-required",
    "aria-selected",
}

TRISTATE_ATTRIBUTES = {"aria-checked", "aria-pressed"}
NUMERIC_ATTRIBUTES = {"aria-level", "aria-valuemin", "aria-valuemax", "aria-valuenow"}
IDREF_ATTRIBUTES = {
    "aria-activedescendant",
    "aria-controls",
    "aria-describedby",
    "aria-details",
    "aria-errormessage",
    "aria-flowto",
    "aria-labelledby",
    "aria-owns",
}
TOKEN_ATTRIBUTES = {
    "aria-current": {"page", "step", "location", "date", "time", "true", "false"},
    "aria-haspopup": {"false", "true", "menu", "listbox", "tree", "grid", "dialog"},
    "aria-invalid": {"false", "true", "grammar", "spelling"},
    "aria-live": {"off", "polite", "assertive"},
    "aria-orientation": {"horizontal", "vertical"},
    "aria-sort": {"none", "ascending", "descending", "other"},
}
ARIA_ATTRIBUTE_SELECTOR = ",".join(
    ["[role]"]
    + [
        f"[{attr}]"
        for attr in sorted(
            BOOLEAN_ATTRIBUTES
            | TRISTATE_ATTRIBUTES
            | NUMERIC_ATTRIBUTES
            | IDREF_ATTRIBUTES
            | set(TOKEN_ATTRIBUTES)
        )
    ]
)


class ARIAValidationRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="aria-validation",
            description="ARIA roles, states, and properties must be valid and internally consistent",
            wcag_criterion="4.1.2",
            level="A",
            impact="critical",
            applicability="aria",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        payload = {
            "selector": ARIA_ATTRIBUTE_SELECTOR,
            "validRoles": sorted(VALID_ARIA_ROLES),
            "requiredAttrs": {k: sorted(v) for k, v in ROLE_REQUIRED_ATTRIBUTES.items()},
            "booleanAttrs": sorted(BOOLEAN_ATTRIBUTES),
            "tristateAttrs": sorted(TRISTATE_ATTRIBUTES),
            "numericAttrs": sorted(NUMERIC_ATTRIBUTES),
            "idrefAttrs": sorted(IDREF_ATTRIBUTES),
            "tokenAttrs": {k: sorted(v) for k, v in TOKEN_ATTRIBUTES.items()},
        }
        return page.evaluate(
            "(cfg) => {\n"
            + STABLE_SELECTOR_JS
            + """
                const validRoles = new Set(cfg.validRoles);
                const tokenSets = Object.fromEntries(
                    Object.entries(cfg.tokenAttrs).map(([k, v]) => [k, new Set(v)])
                );
                const truncate = (s) => (s.length > 140 ? `${s.slice(0, 140)}...` : s);
                const violations = [];

                for (const el of document.querySelectorAll(cfg.selector)) {
                    const role = (el.getAttribute('role') || '').trim();
                    const html = truncate(el.outerHTML || `<${el.tagName.toLowerCase()}>`);
                    const selector = getStableSelector(el);

                    if (role && !validRoles.has(role)) {
                        violations.push({
                            element: html,
                            selector,
                            message: `Invalid ARIA role: ${role}`,
                            suggestion: 'Use a valid ARIA role that matches the widget or landmark behavior.',
                            remediation_code: '<div role="checkbox" aria-checked="false"></div>',
                        });
                        continue;
                    }

                    const required = cfg.requiredAttrs[role] || [];
                    const missing = required.filter(attr =>
                        el.getAttribute(attr) === null &&
                        !(role === 'tabpanel' && attr === 'aria-labelledby' && el.getAttribute('aria-label'))
                    );
                    if (missing.length > 0) {
                        violations.push({
                            element: html,
                            selector,
                            message: `Role '${role}' is missing required ARIA attributes: ${missing.join(', ')}`,
                            suggestion: 'Add the required ARIA states and relationships for the selected widget pattern.',
                        });
                    }

                    for (const attr of cfg.booleanAttrs) {
                        const val = el.getAttribute(attr);
                        if (val !== null && val !== 'true' && val !== 'false') {
                            violations.push({
                                element: html,
                                selector,
                                message: `${attr} must be 'true' or 'false', not '${val}'`,
                                suggestion: 'Use a valid boolean value for the ARIA attribute.',
                            });
                        }
                    }

                    for (const attr of cfg.tristateAttrs) {
                        const val = el.getAttribute(attr);
                        if (val !== null && val !== 'true' && val !== 'false' && val !== 'mixed') {
                            violations.push({
                                element: html,
                                selector,
                                message: `${attr} must be 'true', 'false', or 'mixed', not '${val}'`,
                                suggestion: 'Use a valid ARIA tristate value.',
                            });
                        }
                    }

                    for (const [attr, validTokens] of Object.entries(tokenSets)) {
                        const val = el.getAttribute(attr);
                        if (val !== null && !validTokens.has(val)) {
                            const allowed = Array.from(validTokens).sort().join(', ');
                            violations.push({
                                element: html,
                                selector,
                                message: `${attr} has invalid value '${val}'`,
                                suggestion: `Use one of: ${allowed}.`,
                            });
                        }
                    }

                    for (const attr of cfg.numericAttrs) {
                        const val = el.getAttribute(attr);
                        if (val === null) continue;
                        const num = Number(val);
                        if (!val.trim() || Number.isNaN(num)) {
                            violations.push({
                                element: html,
                                selector,
                                message: `${attr} must be numeric, not '${val}'`,
                                suggestion: 'Provide a numeric value for the ARIA attribute.',
                            });
                            continue;
                        }
                        if (attr === 'aria-level' && num <= 0) {
                            violations.push({
                                element: html,
                                selector,
                                message: 'aria-level must be greater than zero',
                                suggestion: 'Use a positive integer that matches the heading level.',
                            });
                        }
                    }

                    for (const attr of cfg.idrefAttrs) {
                        const raw = el.getAttribute(attr);
                        if (!raw) continue;
                        const ids = raw.split(/\\s+/).filter(Boolean);
                        const missingIds = ids.filter(id => !document.getElementById(id));
                        if (missingIds.length > 0) {
                            violations.push({
                                element: html,
                                selector,
                                message: `${attr} references missing element ids: ${missingIds.join(', ')}`,
                                suggestion: 'Ensure ARIA IDREF attributes point at existing elements in the DOM.',
                            });
                        }
                    }
                }
                return violations;
            }""",
            payload,
        )


class StatusMessagesRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="status-messages",
            description="Status messages must be programmatically determinable through role or properties",
            wcag_criterion="4.1.3",
            level="AA",
            impact="moderate",
            applicability="page",
            coverage_type="partial-heuristic",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate("""() => {
                const selectors = '.alert, .error, .success, .toast, .snackbar, .notification, [data-status-message]';
                return Array.from(document.querySelectorAll(selectors))
                    .flatMap(el => {
                        const role = (el.getAttribute('role') || '').trim();
                        const live = (el.getAttribute('aria-live') || '').trim();
                        if (['alert', 'status', 'log'].includes(role) || ['polite', 'assertive'].includes(live)) {
                            return [];
                        }

                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        return [{
                            element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                            message: 'Potential status message is not exposed to assistive technology',
                            suggestion: "Add role='status', role='alert', role='log', or an appropriate aria-live value.",
                            remediation_code: '<div class="toast" role="status" aria-live="polite">Saved</div>',
                        }];
                    });
            }""")


class AriaHiddenFocusRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="aria-hidden-focus",
            description="Elements hidden with aria-hidden='true' must not contain focusable descendants",
            wcag_criterion="4.1.2",
            level="A",
            impact="serious",
            applicability="aria",
            coverage_type="automated",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate(
            "() => {\n"
            + STABLE_SELECTOR_JS
            + """
                const focusableSel = [
                    'a[href]', 'button', 'input:not([type="hidden"])', 'select', 'textarea',
                    'summary', 'iframe', '[tabindex]:not([tabindex="-1"])'
                ].join(',');
                const findings = [];
                const seen = new Set();

                for (const container of document.querySelectorAll('[aria-hidden="true"]')) {
                    const candidates = [];
                    if (container.matches(focusableSel)) candidates.push(container);
                    candidates.push(...container.querySelectorAll(focusableSel));

                    for (const el of candidates) {
                        if (seen.has(el)) continue;
                        if (el.tabIndex < 0 || el.matches(':disabled') || el.closest('[inert]')) continue;
                        const style = window.getComputedStyle(el);
                        if (style.display === 'none' || style.visibility === 'hidden') continue;
                        seen.add(el);

                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        findings.push({
                            element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                            selector: getStableSelector(el),
                            message: 'Focusable element is hidden from assistive technology via aria-hidden="true"',
                            suggestion: 'Remove aria-hidden="true" from the ancestor, or set tabindex="-1" / inert on hidden controls.',
                            remediation_code: '<div aria-hidden="true" inert><button tabindex="-1">Hidden</button></div>',
                        });
                    }
                }
                return findings;
            }"""
        )


class DuplicateReferencedIdsRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="duplicate-referenced-ids",
            description="IDs referenced by labels or ARIA attributes must be unique in the document",
            wcag_criterion="1.3.1",
            level="A",
            impact="serious",
            applicability="page",
            coverage_type="automated",
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate(
            "() => {\n"
            + STABLE_SELECTOR_JS
            + """
                const idCounts = new Map();
                for (const el of document.querySelectorAll('[id]')) {
                    const id = (el.getAttribute('id') || '').trim();
                    if (!id) continue;
                    if (!idCounts.has(id)) idCounts.set(id, []);
                    idCounts.get(id).push(el);
                }

                const referencedIds = new Set();
                for (const label of document.querySelectorAll('label[for]')) {
                    const ref = (label.getAttribute('for') || '').trim();
                    if (ref) referencedIds.add(ref);
                }
                const idrefAttrs = [
                    'aria-activedescendant', 'aria-controls', 'aria-describedby',
                    'aria-details', 'aria-errormessage', 'aria-flowto',
                    'aria-labelledby', 'aria-owns'
                ];
                for (const attr of idrefAttrs) {
                    for (const el of document.querySelectorAll(`[${attr}]`)) {
                        for (const token of (el.getAttribute(attr) || '').split(/\\s+/).filter(Boolean)) {
                            referencedIds.add(token);
                        }
                    }
                }

                const findings = [];
                for (const id of referencedIds) {
                    const matches = idCounts.get(id) || [];
                    if (matches.length > 1) {
                        const first = matches[0];
                        const html = first.outerHTML || `<${first.tagName.toLowerCase()}>`;
                        findings.push({
                            element: html.length > 140 ? `${html.slice(0, 140)}...` : html,
                            selector: getStableSelector(first),
                            message: `Duplicate id="${id}" (${matches.length} elements) is referenced by a label or ARIA attribute`,
                            suggestion: 'Give each referenced element a unique id so labels and ARIA relationships resolve deterministically.',
                            remediation_code: '<label for="unique-field-id">Email</label>\\n<input id="unique-field-id" type="email">',
                        });
                    }
                }
                return findings;
            }"""
        )
