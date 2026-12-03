from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from invoice_review.schema import HEADER
from tools.benchmark import validate_real_documents


class RealDocumentChecks(unittest.TestCase):
    def test_incomplete_annotations_and_duplicate_bytes_are_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            first = dict(id="a", path="a.pdf", header=dict.fromkeys(HEADER), line_items=[])
            second = dict(first, id="b", path="b.pdf")
            for item in (first, second):
                (root / item["path"]).write_bytes(b"same original")
            validate_real_documents(root, [first])
            with self.assertRaisesRegex(ValueError, "Incomplete header"):
                validate_real_documents(root, [dict(first, header={})])
            with self.assertRaisesRegex(ValueError, "Incomplete line-item"):
                validate_real_documents(root, [dict(first, line_items=[{}])])
            with self.assertRaisesRegex(ValueError, "Duplicate document bytes"):
                validate_real_documents(root, [first, second])
