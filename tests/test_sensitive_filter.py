import unittest

from typeless.domain.sensitive_filter import SensitiveContentFilter


class SensitiveFilterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.filter = SensitiveContentFilter()

    def test_html_is_allowed(self) -> None:
        self.assertEqual((), self.filter.inspect('<h1 class="saludo">Hola</h1>'))

    def test_named_credentials_are_blocked_without_returning_matches(self) -> None:
        for text in ("password='ejemplo'", '"api_key": "ejemplo"', "contraseña = ejemplo"):
            with self.subTest(text=text):
                self.assertEqual(("credencial asignada",), self.filter.inspect(text))

    def test_private_keys_tokens_and_email_have_separate_categories(self) -> None:
        samples = (
            ("-----BEGIN PRIVATE KEY-----", "clave privada"),
            ("-----BEGIN RSA PRIVATE KEY-----", "clave privada"),
            ("ghp_" + "x" * 36, "token de acceso"),
            ("persona@example.test", "correo electrónico"),
        )
        for text, category in samples:
            with self.subTest(category=category):
                self.assertIn(category, self.filter.inspect(text))

    def test_unknown_secret_is_a_documented_false_negative(self) -> None:
        self.assertEqual((), self.filter.inspect("cadena confidencial sin etiqueta"))


if __name__ == "__main__":
    unittest.main()
