import http.cookiejar
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

import main


class KnowledgeRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.knowledge_directory = Path(self.temporary_directory.name)
        (self.knowledge_directory / "science.md").write_text(
            "# Science\n\n## Photosynthesis\n"
            "Plants use chlorophyll to absorb sunlight and convert water and "
            "carbon dioxide into sugars, releasing oxygen.\n",
            encoding="utf-8",
        )
        (self.knowledge_directory / "computing.txt").write_text(
            "Unique passwords and multi-factor authentication help protect "
            "online accounts from unauthorized access.\n",
            encoding="utf-8",
        )
        self.directory_patch = patch.object(main, "KNOWLEDGE_DIR", self.knowledge_directory)
        self.directory_patch.start()

    def tearDown(self):
        self.directory_patch.stop()
        self.temporary_directory.cleanup()

    def test_science_question_retrieves_photosynthesis_passage(self):
        chunks = main.retrieve_knowledge("How do plants make food from sunlight?")
        self.assertTrue(chunks)
        self.assertEqual(chunks[0]["name"], "science.md")
        self.assertIn("chlorophyll", chunks[0]["text"])

    def test_generic_word_does_not_add_unrelated_passages(self):
        chunks = main.retrieve_knowledge("How does photosynthesis work?")
        self.assertTrue(chunks)
        self.assertTrue(all(chunk["name"] == "science.md" for chunk in chunks))

    def test_digital_safety_question_retrieves_computing_source(self):
        chunks = main.retrieve_knowledge("How do I protect online accounts?")
        self.assertTrue(chunks)
        self.assertEqual(chunks[0]["name"], "computing.txt")

    def test_plural_account_question_matches_singular_account_content(self):
        chunks = main.retrieve_knowledge("How do I protect my online accounts?")
        self.assertTrue(chunks)
        self.assertIn("authentication", chunks[0]["text"])
        answer = main.local_knowledge_reply("How do I protect my online accounts?", chunks)
        self.assertIn("password", answer.lower())
        references = main.knowledge_references(chunks)
        self.assertEqual(references[0]["name"], "computing.txt")
        self.assertEqual(references[0]["section"], "Overview")
        self.assertEqual(
            references[0]["excerpt"],
            "Unique passwords and multi-factor authentication help protect "
            "online accounts from unauthorized access.",
        )

    def test_unrelated_question_has_no_retrieval(self):
        self.assertEqual(main.retrieve_knowledge("zzyzxquux"), [])

    def test_local_answer_and_references_use_retrieved_source(self):
        chunks = main.retrieve_knowledge("What is photosynthesis?")
        answer = main.local_knowledge_reply("What is photosynthesis?", chunks)
        self.assertIn("chlorophyll", answer)
        self.assertLessEqual(len(answer.split()), 50)
        reference = main.knowledge_references(chunks)[0]
        self.assertEqual(reference["name"], "science.md")
        self.assertIn("Plants use chlorophyll", reference["excerpt"])

    def test_different_questions_get_different_short_answers(self):
        science_chunks = main.retrieve_knowledge("What is photosynthesis?")
        safety_chunks = main.retrieve_knowledge("How do I protect online accounts?")
        science_answer = main.local_knowledge_reply("What is photosynthesis?", science_chunks)
        safety_answer = main.local_knowledge_reply("How do I protect online accounts?", safety_chunks)
        self.assertNotEqual(science_answer, safety_answer)
        self.assertLessEqual(len(science_answer.split()), 50)
        self.assertLessEqual(len(safety_answer.split()), 50)

    def test_greeting_gets_a_conversational_reply(self):
        self.assertEqual(main.conversation_reply("Hello!"), "Hi! What would you like to chat about?")

    def test_human_request_does_not_pretend_to_connect_an_agent(self):
        reply = main.conversation_reply("Can I talk to a human?")
        self.assertIn("can't connect a live agent", reply)

    def test_human_request_uses_configured_support_email(self):
        with patch.object(main, "SUPPORT_EMAIL", "help@example.org"):
            reply = main.conversation_reply("Connect me to a human agent")
        self.assertIn("help@example.org", reply)

    def test_unmatched_question_gets_a_short_no_source_response(self):
        reply = main.local_knowledge_reply("Who won a fictional race?", [])
        self.assertLessEqual(len(reply.split()), 25)

    def test_stop_words_are_removed(self):
        self.assertEqual(main.tokenize("How do I protect my account?"), ["protect", "account"])
        self.assertIn("photosynthesis", main.tokenize("What is photosynthesis?"))


class AuthenticationRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = main.ThreadingHTTPServer(("127.0.0.1", 0), main.ChatHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.server_thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join(timeout=2)

    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.auth_file_patch = patch.object(
            main, "AUTH_FILE", Path(self.temporary_directory.name) / "auth.json"
        )
        self.auth_file_patch.start()
        with main.AUTH_LOCK:
            main.SESSIONS.clear()
        self.cookie_jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cookie_jar)
        )

    def tearDown(self):
        with main.AUTH_LOCK:
            main.SESSIONS.clear()
        self.auth_file_patch.stop()
        self.temporary_directory.cleanup()

    def request(self, path, data=None):
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(data).encode("utf-8") if data is not None else None,
            headers={"Content-Type": "application/json"},
            method="POST" if data is not None else "GET",
        )
        try:
            return self.opener.open(request)
        except urllib.error.HTTPError as error:
            return error

    def test_logged_out_user_is_redirected_and_api_is_denied(self):
        page = self.request("/")
        self.assertTrue(page.geturl().endswith("/login"))
        response = self.request("/api/sources")
        self.assertEqual(response.code, 401)

    def test_setup_login_and_logout_protect_knowledge_api(self):
        setup = self.request(
            "/api/auth/setup",
            {"username": "atlas-user", "password": "correct horse battery staple"},
        )
        self.assertEqual(setup.code, 201)
        self.assertEqual(self.request("/api/sources").code, 200)

        second_account = self.request(
            "/api/auth/setup",
            {"username": "second-user", "password": "another secure password"},
        )
        self.assertEqual(second_account.code, 201)
        duplicate_account = self.request(
            "/api/auth/setup",
            {"username": "SECOND-USER", "password": "different secure password"},
        )
        self.assertEqual(duplicate_account.code, 409)

        logout = self.request("/api/auth/logout", {})
        self.assertEqual(logout.code, 200)
        self.assertEqual(self.request("/api/sources").code, 401)

        login = self.request(
            "/api/auth/login",
            {"username": "atlas-user", "password": "correct horse battery staple"},
        )
        self.assertEqual(login.code, 200)
        self.assertEqual(self.request("/api/sources").code, 200)

        self.request("/api/auth/logout", {})
        second_login = self.request(
            "/api/auth/login",
            {"username": "second-user", "password": "another secure password"},
        )
        self.assertEqual(second_login.code, 200)

    def test_legacy_single_account_file_can_still_authenticate(self):
        salt = b"0123456789abcdef"
        password = "legacy secure password"
        legacy = {
            "username": "legacy-user",
            "salt": salt.hex(),
            "password_hash": main.password_digest(password, salt).hex(),
        }
        main.AUTH_FILE.write_text(json.dumps(legacy), encoding="utf-8")
        self.assertTrue(main.verify_account("legacy-user", password))
        created, _ = main.create_account("new-user", "new account secure password")
        self.assertTrue(created)
        self.assertTrue(main.verify_account("legacy-user", password))
        self.assertTrue(main.verify_account("new-user", "new account secure password"))

    def test_weak_password_is_rejected(self):
        response = self.request(
            "/api/auth/setup", {"username": "atlas-user", "password": "four"}
        )
        self.assertEqual(response.code, 400)
        self.assertFalse(main.account_exists())

    def test_five_character_password_is_accepted(self):
        response = self.request(
            "/api/auth/setup", {"username": "atlas-user", "password": "abcde"}
        )
        self.assertEqual(response.code, 201)
        self.assertTrue(main.verify_account("atlas-user", "abcde"))


if __name__ == "__main__":
    unittest.main()