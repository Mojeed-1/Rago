import json
import unittest

from ansar_6.core import (
    build_prompt,
    estimate_lora_parameters,
    retrieve_documents,
    serialize_sft_examples,
    validate_citations,
)


class RetrievalTests(unittest.TestCase):
    def test_retrieval_returns_relevant_documents_in_rank_order(self):
        results = retrieve_documents("password reset link expires")

        self.assertTrue(results)
        self.assertEqual(results[0]["id"], "IT-RESET-01")
        self.assertGreaterEqual(results[0]["score"], results[-1]["score"])

    def test_retrieval_returns_no_results_for_unrelated_query(self):
        self.assertEqual(retrieve_documents("quantum satellites"), [])

    def test_retrieval_rejects_empty_query_and_invalid_limit(self):
        with self.assertRaises(ValueError):
            retrieve_documents("  ")
        with self.assertRaises(ValueError):
            retrieve_documents("password", limit=0)


class PromptTests(unittest.TestCase):
    def test_rag_prompt_marks_passages_as_untrusted_evidence(self):
        prompt = build_prompt(
            "How long is the link valid?",
            [{"id": "IT-RESET-01", "text": "The link expires in 15 minutes."}],
        )

        self.assertIn("<evidence>", prompt)
        self.assertIn("untrusted evidence", prompt)
        self.assertIn("[IT-RESET-01]", prompt)

    def test_prompt_rejects_empty_question(self):
        with self.assertRaises(ValueError):
            build_prompt("")


class LoRATests(unittest.TestCase):
    def test_estimate_scales_with_rank_and_target_module_count(self):
        result = estimate_lora_parameters(
            rank=8,
            hidden_size=2048,
            num_layers=16,
            target_modules=["q_proj", "v_proj"],
        )

        self.assertEqual(result["trainable_parameters"], 1_048_576)
        self.assertAlmostEqual(result["percentage_of_base"], 0.1049, places=4)

    def test_estimate_rejects_unsupported_target_modules(self):
        with self.assertRaises(ValueError):
            estimate_lora_parameters(
                rank=8,
                hidden_size=2048,
                num_layers=16,
                target_modules=["unknown"],
            )


class ExportAndCitationTests(unittest.TestCase):
    def test_jsonl_export_is_valid_and_normalizes_whitespace(self):
        result = serialize_sft_examples(
            [{"instruction": "  Reset password? ", "output": " Use reset link. "}]
        )
        self.assertEqual(
            json.loads(result),
            {"instruction": "Reset password?", "output": "Use reset link."},
        )

    def test_jsonl_export_rejects_empty_examples(self):
        with self.assertRaises(ValueError):
            serialize_sft_examples([])

    def test_citation_validation_flags_only_unknown_sources(self):
        self.assertEqual(
            validate_citations(
                ["IT-RESET-01", "MISSING"], {"IT-RESET-01", "IT-HELP-04"}
            ),
            ["MISSING"],
        )


if __name__ == "__main__":
    unittest.main()
