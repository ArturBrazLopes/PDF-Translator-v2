import unittest
from unittest.mock import patch

from config.settings import PROVIDERS
from core.translator import translate_text


class GroqModelsTest(unittest.TestCase):
    def test_readonly_choices(self):
        # The first item is also selected on startup and on provider changes.
        models = PROVIDERS["Groq"]["models"]
        self.assertEqual(models[0], "openai/gpt-oss-20b")
        self.assertIn("openai/gpt-oss-120b", models)
        retired = {"llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"}
        self.assertTrue(retired.isdisjoint(models))

    @patch("services.groq_service._get_client")
    def test_send_selected_id_unchanged(self, get_client):
        create = get_client.return_value.chat.completions.create
        create.return_value.choices[0].message.content = "tradução"
        for model in PROVIDERS["Groq"]["models"]:
            with self.subTest(model=model):
                create.reset_mock()
                result = translate_text("texte", "Portuguese", "Groq", model)
                self.assertEqual(result, "tradução")
                create.assert_called_once()
                self.assertEqual(create.call_args.kwargs["model"], model)
