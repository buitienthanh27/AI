import asyncio
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

from app.api import endpoints


class ReviewGapTests(unittest.TestCase):
    def test_approve_request_completes_review_without_reinvoking_extraction_graph(self):
        record = {
            "id": "case-1",
            "domain_id": "07-agriculture-eudr",
            "case_type": "eudr_case",
            "form_text": "Original intake",
            "input_data": {},
            "extracted_data": {"lotCode": "CF-2026-001"},
            "validation_results": {"is_valid": True},
            "risk_flags": [],
            "recommendations": [],
            "human_approval": "pending",
            "approval_status": "pending",
            "status": "pending_approval",
            "audit_logs": [{"timestamp": "10:00:00", "step": "validation", "message": "Validated"}],
        }
        saved = {}

        class ExplodingGraph:
            def invoke(self, state):
                raise AssertionError("approval must not re-run the extract/validate graph")

        with (
            patch.object(endpoints, "load_db", return_value={"case-1": record}),
            patch.object(endpoints, "save_db", side_effect=lambda data: saved.update(data)),
            patch.object(endpoints, "agent_graph", ExplodingGraph()),
        ):
            result = asyncio.run(
                endpoints.approve_request(
                    endpoints.ApprovalRequest(request_id="case-1", decision="approved")
                )
            )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["human_approval"], "approved")
        self.assertEqual(result["approval_status"], "approved")
        self.assertEqual(saved["case-1"]["status"], "completed")
        self.assertEqual(saved["case-1"]["audit_logs"][-1]["step"], "human_review")

    def test_approve_request_rejects_unknown_decision(self):
        with patch.object(endpoints, "load_db", return_value={"case-1": {"id": "case-1"}}):
            with self.assertRaises(HTTPException) as exc:
                asyncio.run(
                    endpoints.approve_request(
                        endpoints.ApprovalRequest(request_id="case-1", decision="maybe")
                    )
                )

        self.assertEqual(exc.exception.status_code, 400)

    def test_knowledge_upload_accepts_file_and_indexes_parsed_text(self):
        captured = {}
        test_case = self

        class FakeRagDb:
            def add_documents(self, texts, metadatas):
                captured["texts"] = texts
                captured["metadatas"] = metadatas
                return "doc-1"

        class FakeUpload:
            filename = "policy.pdf"
            content_type = "application/pdf"

            async def read(self):
                return b"%PDF-1.4 fake"

        class FakeDocumentParser:
            def parse(self, file_path, file_type):
                test_case.assertTrue(Path(file_path).exists())
                test_case.assertEqual(file_type, "application/pdf")
                return {
                    "type": "pdf",
                    "text": "First parsed paragraph.\n\nSecond parsed paragraph.",
                    "page_count": 2,
                }

        parser = FakeDocumentParser()

        with (
            patch.object(endpoints, "load_domain_config", return_value={"domain": {"domainId": "07-agriculture-eudr"}}),
            patch.object(endpoints, "rag_db", FakeRagDb()),
            patch.object(endpoints, "document_parser", parser, create=True),
        ):
            result = asyncio.run(
                endpoints.upload_document(
                    text="",
                    source_name="EUDR PDF",
                    domain_id="07-agriculture-eudr",
                    file=FakeUpload(),
                )
            )

        self.assertEqual(result["document_id"], "doc-1")
        self.assertEqual(result["chunks"], 2)
        self.assertEqual(result["parsed_file"]["file_name"], "policy.pdf")
        self.assertEqual(captured["texts"], ["First parsed paragraph.", "Second parsed paragraph."])
        self.assertEqual(captured["metadatas"][0]["file_name"], "policy.pdf")


if __name__ == "__main__":
    unittest.main()
