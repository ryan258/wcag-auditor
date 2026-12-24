from typing import List, Dict, Any
from playwright.sync_api import Page
from . import AbstractRule, RuleMetadata
from .helpers import STABLE_SELECTOR_JS
from .perceivable_rules import (
    ComplexAltTextRule,
    TimeBasedMediaRule,
    AudioDescriptionRule,
    AdaptableLandmarksRule,
    AdaptableReadingSeqRule,
    ContrastMinimumRule,
    FocusAppearanceRule,
    InlineLanguageChangeRule,
    HeadingStructureRule,
    ViewportZoomRule,
    TableAndFieldsetRule,
)
from .operable_rules import (
    KeyboardAccessibilityRule,
    KeyboardTrapRule,
    EnoughTimeRule,
    NavigableRule,
    LinkPurposeRule,
    FocusNotObscuredRule,
    PointerGesturesRule,
    PointerCancellationRule,
    DraggingMovementsRule,
    TargetSizeRule,
    LabelInNameRule,
)
from .understandable_rules import (
    PredictableNavigationRule,
    InputAssistanceRule,
    LabelsInstructionsRule,
    ErrorSuggestionRule,
    RequiredFieldIndicatorsRule,
    RedundantEntryRule,
    AccessibleAuthenticationRule,
    IdentifyInputPurposeRule,
)
from .robust_rules import (
    ARIAValidationRule,
    StatusMessagesRule,
    AriaHiddenFocusRule,
    DuplicateReferencedIdsRule,
)

class MissingLabelsRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="missing-labels",
            description="Form elements must have labels",
            wcag_criterion="3.3.2", # updated reflecting reality and 2.2 roadmap
            level="A",
            impact="serious",
            applicability="form"
        )
    
    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate(
            "() => {\n"
            + STABLE_SELECTOR_JS
            + """
                const skipTypes = new Set(['hidden', 'submit', 'button', 'reset', 'image']);
                const violations = [];
                for (const el of document.querySelectorAll('input, select, textarea')) {
                    const typeAttr = (el.getAttribute('type') || '').toLowerCase();
                    if (skipTypes.has(typeAttr)) continue;

                    let hasLabel = false;
                    if (el.labels && Array.from(el.labels).some(l => (l.textContent || l.innerText || '').trim().length > 0)) {
                        hasLabel = true;
                    } else if ((el.getAttribute('aria-label') || '').trim().length > 0) {
                        hasLabel = true;
                    } else if (el.hasAttribute('aria-labelledby')) {
                        const ids = (el.getAttribute('aria-labelledby') || '').trim().split(/\\s+/);
                        hasLabel = ids.some(id => {
                            const target = document.getElementById(id);
                            return target && (target.textContent || target.innerText || '').trim().length > 0;
                        });
                    } else if ((el.getAttribute('title') || '').trim().length > 0) {
                        hasLabel = true;
                    }

                    if (!hasLabel) {
                        const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                        violations.push({
                            element: html.length > 100 ? `${html.slice(0, 100)}...` : html,
                            selector: getStableSelector(el),
                            message: 'Form input missing label',
                            suggestion: 'Add a <label> element, wrap the input in a <label>, or use aria-label',
                        });
                    }
                }
                return violations;
            }"""
        )

class MissingLangRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="missing-lang",
            description="Page must have a valid lang attribute",
            wcag_criterion="3.1.1",
            level="A",
            impact="serious",
            applicability="page"
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate("""() => {
                const htmlEl = document.documentElement;
                if (!htmlEl) return [];
                const lang = (htmlEl.getAttribute('lang') || '').trim();
                const raw = htmlEl.outerHTML || '<html>';
                const snippet = raw.length > 100 ? `${raw.slice(0, 100)}...` : raw;
                if (!lang) {
                    return [{
                        element: snippet,
                        selector: 'html',
                        message: 'HTML element missing lang attribute',
                        suggestion: 'Add lang attribute to <html> element (e.g., <html lang="en">)',
                    }];
                }
                const bcp47 = /^[a-zA-Z]{2,3}(-[a-zA-Z0-9]{2,8})*$/;
                if (!bcp47.test(lang)) {
                    return [{
                        element: snippet,
                        selector: 'html',
                        message: `HTML element has invalid BCP 47 lang attribute '${lang}'`,
                        suggestion: 'Use a valid BCP 47 language tag (e.g., <html lang="en"> or <html lang="en-US">)',
                    }];
                }
                return [];
            }""")

class EmptyLinksRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="empty-links",
            description="Links must have discernible text",
            wcag_criterion="2.4.4",
            level="A",
            impact="serious",
            applicability="link"
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate(
            "() => {\n"
            + STABLE_SELECTOR_JS
            + """
                const violations = [];
                for (const el of document.querySelectorAll('a')) {
                    let hasText = (el.textContent || '').trim().length > 0;
                    if (!hasText && (el.getAttribute('aria-label') || '').trim().length > 0) {
                        hasText = true;
                    }
                    if (!hasText && el.hasAttribute('aria-labelledby')) {
                        const ids = (el.getAttribute('aria-labelledby') || '').trim().split(/\\s+/);
                        hasText = ids.some(id => {
                            const target = document.getElementById(id);
                            return target && (target.textContent || target.innerText || '').trim().length > 0;
                        });
                    }
                    if (!hasText && (el.getAttribute('title') || '').trim().length > 0) {
                        hasText = true;
                    }
                    if (!hasText) {
                        for (const img of el.querySelectorAll('img')) {
                            if ((img.getAttribute('alt') || '').trim().length > 0) {
                                hasText = true;
                                break;
                            }
                        }
                    }
                    if (!hasText) {
                        const html = el.outerHTML || '<a>';
                        violations.push({
                            element: html.length > 100 ? `${html.slice(0, 100)}...` : html,
                            selector: getStableSelector(el),
                            message: 'Link has no discernible text',
                            suggestion: 'Add text content, aria-label, or an image with non-empty alt text',
                        });
                    }
                }
                return violations;
            }"""
        )

class EmptyButtonsRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="empty-buttons",
            description="Buttons must have discernible text",
            wcag_criterion="4.1.2",
            level="A",
            impact="critical",
            applicability="button"
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate(
            "() => {\n"
            + STABLE_SELECTOR_JS
            + """
                const violations = [];
                for (const el of document.querySelectorAll('button')) {
                    let hasText = (el.textContent || '').trim().length > 0;
                    if (!hasText && (el.getAttribute('aria-label') || '').trim().length > 0) {
                        hasText = true;
                    }
                    if (!hasText && el.hasAttribute('aria-labelledby')) {
                        const ids = (el.getAttribute('aria-labelledby') || '').trim().split(/\\s+/);
                        hasText = ids.some(id => {
                            const target = document.getElementById(id);
                            return target && (target.textContent || target.innerText || '').trim().length > 0;
                        });
                    }
                    if (!hasText && (el.getAttribute('title') || '').trim().length > 0) {
                        hasText = true;
                    }
                    if (!hasText) {
                        const img = el.querySelector('img[alt], svg[aria-label]');
                        if (img) {
                            if ((img.getAttribute('alt') || '').trim().length > 0 ||
                                (img.getAttribute('aria-label') || '').trim().length > 0) {
                                hasText = true;
                            }
                        }
                    }
                    if (!hasText) {
                        const html = el.outerHTML || '<button>';
                        violations.push({
                            element: html.length > 100 ? `${html.slice(0, 100)}...` : html,
                            selector: getStableSelector(el),
                            message: 'Button has no discernible text',
                            suggestion: 'Add text content, aria-label, or title attribute',
                        });
                    }
                }
                return violations;
            }"""
        )

class MissingTitleRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="missing-title",
            description="Page must have a title element",
            wcag_criterion="2.4.2",
            level="A",
            impact="serious",
            applicability="page"
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        title = page.title()
        if not title or not title.strip():
            return [{
                "element": "<head>",
                "message": "Page missing title element or title is empty",
                "suggestion": "Add a descriptive <title> element in the <head>"
            }]
        return []

class AutofocusInputsRule(AbstractRule):
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="autofocus-inputs",
            description="Inputs should not have autofocus",
            wcag_criterion="2.4.3",
            level="A",
            impact="minor",
            applicability="form"
        )

    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        return page.evaluate(
            "() => {\n"
            + STABLE_SELECTOR_JS
            + """
                return Array.from(document.querySelectorAll('[autofocus]')).map(el => {
                    const html = el.outerHTML || `<${el.tagName.toLowerCase()}>`;
                    return {
                        element: html.length > 100 ? `${html.slice(0, 100)}...` : html,
                        selector: getStableSelector(el),
                        message: 'Element has autofocus attribute',
                        suggestion: 'Remove autofocus to avoid disorienting users',
                    };
                });
            }"""
        )

class MissingAltTextRule(AbstractRule):
    """DEPRECATED: Use ComplexAltTextRule from perceivable_rules instead.
    Maintained for backward compatibility for external consumers."""
    @property
    def metadata(self) -> RuleMetadata:
        return RuleMetadata(
            id="missing-alt",
            description="Images must have alternate text",
            wcag_criterion="1.1.1",
            level="A",
            impact="critical",
            applicability="image"
        )
    
    def evaluate(self, page: Page) -> List[Dict[str, Any]]:
        # Proxy to the new rule
        from .perceivable_rules import ComplexAltTextRule
        return ComplexAltTextRule().evaluate(page)

def get_core_rules() -> List[AbstractRule]:
    return [
        MissingLabelsRule(),
        MissingLangRule(),
        InlineLanguageChangeRule(),
        EmptyLinksRule(),
        EmptyButtonsRule(),
        MissingTitleRule(),
        AutofocusInputsRule(),
        ComplexAltTextRule(),
        TimeBasedMediaRule(),
        AudioDescriptionRule(),
        AdaptableLandmarksRule(),
        AdaptableReadingSeqRule(),
        HeadingStructureRule(),
        ViewportZoomRule(),
        TableAndFieldsetRule(),
        ContrastMinimumRule(),
        FocusAppearanceRule(),
        KeyboardAccessibilityRule(),
        KeyboardTrapRule(),
        EnoughTimeRule(),
        NavigableRule(),
        LinkPurposeRule(),
        FocusNotObscuredRule(),
        PointerGesturesRule(),
        PointerCancellationRule(),
        DraggingMovementsRule(),
        TargetSizeRule(),
        LabelInNameRule(),
        PredictableNavigationRule(),
        InputAssistanceRule(),
        LabelsInstructionsRule(),
        ErrorSuggestionRule(),
        RequiredFieldIndicatorsRule(),
        RedundantEntryRule(),
        AccessibleAuthenticationRule(),
        IdentifyInputPurposeRule(),
        ARIAValidationRule(),
        StatusMessagesRule(),
        AriaHiddenFocusRule(),
        DuplicateReferencedIdsRule(),
    ]
