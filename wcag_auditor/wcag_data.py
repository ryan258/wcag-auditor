"""Normative WCAG 2.2 Level A/AA criteria metadata and W3C Understanding URLs."""

from typing import Dict, Optional

WCAG_UNDERSTANDING_BASE = "https://www.w3.org/WAI/WCAG22/Understanding"

WCAG_22_AA_CRITERIA: Dict[str, Dict[str, str]] = {
    # 1. Perceivable
    "1.1.1": {"name": "Non-text Content", "level": "A", "slug": "non-text-content"},
    "1.2.1": {
        "name": "Audio-only and Video-only (Prerecorded)",
        "level": "A",
        "slug": "audio-only-and-video-only-prerecorded",
    },
    "1.2.2": {"name": "Captions (Prerecorded)", "level": "A", "slug": "captions-prerecorded"},
    "1.2.3": {
        "name": "Audio Description or Media Alternative (Prerecorded)",
        "level": "A",
        "slug": "audio-description-or-media-alternative-prerecorded",
    },
    "1.2.4": {"name": "Captions (Live)", "level": "AA", "slug": "captions-live"},
    "1.2.5": {
        "name": "Audio Description (Prerecorded)",
        "level": "AA",
        "slug": "audio-description-prerecorded",
    },
    "1.3.1": {"name": "Info and Relationships", "level": "A", "slug": "info-and-relationships"},
    "1.3.2": {"name": "Meaningful Sequence", "level": "A", "slug": "meaningful-sequence"},
    "1.3.3": {"name": "Sensory Characteristics", "level": "A", "slug": "sensory-characteristics"},
    "1.3.4": {"name": "Orientation", "level": "AA", "slug": "orientation"},
    "1.3.5": {"name": "Identify Input Purpose", "level": "AA", "slug": "identify-input-purpose"},
    "1.4.1": {"name": "Use of Color", "level": "A", "slug": "use-of-color"},
    "1.4.2": {"name": "Audio Control", "level": "A", "slug": "audio-control"},
    "1.4.3": {"name": "Contrast (Minimum)", "level": "AA", "slug": "contrast-minimum"},
    "1.4.4": {"name": "Resize Text", "level": "AA", "slug": "resize-text"},
    "1.4.5": {"name": "Images of Text", "level": "AA", "slug": "images-of-text"},
    "1.4.10": {"name": "Reflow", "level": "AA", "slug": "reflow"},
    "1.4.11": {"name": "Non-text Contrast", "level": "AA", "slug": "non-text-contrast"},
    "1.4.12": {"name": "Text Spacing", "level": "AA", "slug": "text-spacing"},
    "1.4.13": {"name": "Content on Hover or Focus", "level": "AA", "slug": "content-on-hover-or-focus"},
    # 2. Operable
    "2.1.1": {"name": "Keyboard", "level": "A", "slug": "keyboard"},
    "2.1.2": {"name": "No Keyboard Trap", "level": "A", "slug": "no-keyboard-trap"},
    "2.1.4": {"name": "Character Key Shortcuts", "level": "A", "slug": "character-key-shortcuts"},
    "2.2.1": {"name": "Timing Adjustable", "level": "A", "slug": "timing-adjustable"},
    "2.2.2": {"name": "Pause, Stop, Hide", "level": "A", "slug": "pause-stop-hide"},
    "2.3.1": {
        "name": "Three Flashes or Below Threshold",
        "level": "A",
        "slug": "three-flashes-or-below-threshold",
    },
    "2.4.1": {"name": "Bypass Blocks", "level": "A", "slug": "bypass-blocks"},
    "2.4.2": {"name": "Page Titled", "level": "A", "slug": "page-titled"},
    "2.4.3": {"name": "Focus Order", "level": "A", "slug": "focus-order"},
    "2.4.4": {"name": "Link Purpose (In Context)", "level": "A", "slug": "link-purpose-in-context"},
    "2.4.5": {"name": "Multiple Ways", "level": "AA", "slug": "multiple-ways"},
    "2.4.6": {"name": "Headings and Labels", "level": "AA", "slug": "headings-and-labels"},
    "2.4.7": {"name": "Focus Visible", "level": "AA", "slug": "focus-visible"},
    "2.4.11": {
        "name": "Focus Not Obscured (Minimum)",
        "level": "AA",
        "slug": "focus-not-obscured-minimum",
    },
    "2.5.1": {"name": "Pointer Gestures", "level": "A", "slug": "pointer-gestures"},
    "2.5.2": {"name": "Pointer Cancellation", "level": "A", "slug": "pointer-cancellation"},
    "2.5.3": {"name": "Label in Name", "level": "A", "slug": "label-in-name"},
    "2.5.4": {"name": "Motion Actuation", "level": "A", "slug": "motion-actuation"},
    "2.5.7": {"name": "Dragging Movements", "level": "AA", "slug": "dragging-movements"},
    "2.5.8": {"name": "Target Size (Minimum)", "level": "AA", "slug": "target-size-minimum"},
    # 3. Understandable
    "3.1.1": {"name": "Language of Page", "level": "A", "slug": "language-of-page"},
    "3.1.2": {"name": "Language of Parts", "level": "AA", "slug": "language-of-parts"},
    "3.2.1": {"name": "On Focus", "level": "A", "slug": "on-focus"},
    "3.2.2": {"name": "On Input", "level": "A", "slug": "on-input"},
    "3.2.3": {"name": "Consistent Navigation", "level": "AA", "slug": "consistent-navigation"},
    "3.2.4": {"name": "Consistent Identification", "level": "AA", "slug": "consistent-identification"},
    "3.2.6": {"name": "Consistent Help", "level": "A", "slug": "consistent-help"},
    "3.3.1": {"name": "Error Identification", "level": "A", "slug": "error-identification"},
    "3.3.2": {"name": "Labels or Instructions", "level": "A", "slug": "labels-or-instructions"},
    "3.3.3": {"name": "Error Suggestion", "level": "AA", "slug": "error-suggestion"},
    "3.3.4": {
        "name": "Error Prevention (Legal, Financial, Data)",
        "level": "AA",
        "slug": "error-prevention-legal-financial-data",
    },
    "3.3.7": {"name": "Redundant Entry", "level": "A", "slug": "redundant-entry"},
    "3.3.8": {
        "name": "Accessible Authentication (Minimum)",
        "level": "AA",
        "slug": "accessible-authentication-minimum",
    },
    # 4. Robust
    "4.1.2": {"name": "Name, Role, Value", "level": "A", "slug": "name-role-value"},
    "4.1.3": {"name": "Status Messages", "level": "AA", "slug": "status-messages"},
}


def understanding_url(wcag_criterion: Optional[str]) -> Optional[str]:
    """Return the official W3C WCAG 2.2 Understanding URL for a criterion, if known."""
    if not wcag_criterion:
        return None
    entry = WCAG_22_AA_CRITERIA.get(str(wcag_criterion).strip())
    if not entry:
        return None
    return f"{WCAG_UNDERSTANDING_BASE}/{entry['slug']}.html"
