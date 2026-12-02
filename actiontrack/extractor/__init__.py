"""actiontrack.extractor: find action-item lines and split them into raw text. See SPEC.md.

Raw text only: no date arithmetic (dates), no owner matching (people), no dedup.
"""

from actiontrack.extractor.core import ExtractResult, extract, extract_note
from actiontrack.extractor.split import Split, split_due, split_item

__all__ = ["ExtractResult", "Split", "extract", "extract_note", "split_due", "split_item"]
