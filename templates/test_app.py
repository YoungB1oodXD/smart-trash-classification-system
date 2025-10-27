import unittest
from app import is_valid_email

class TestEmailValidation(unittest.TestCase):

    def test_valid_emails(self):
        self.assertTrue(is_valid_email("test@example.com"))
        self.assertTrue(is_valid_email("john.doe@sub.domain.co.uk"))
        self.assertTrue(is_valid_email("user123@mail.net"))
        self.assertTrue(is_valid_email("first.last@company.org"))
        self.assertFalse(is_valid_email("a@b.c")) # Shortest possible valid email (now invalid due to TLD length)

    def test_invalid_emails(self):
        self.assertFalse(is_valid_email("invalid-email")) # No @
        self.assertFalse(is_valid_email("invalid@")) # No domain
        self.assertFalse(is_valid_email("@example.com")) # No username
        self.assertFalse(is_valid_email("user@.com")) # Invalid domain start
        self.assertFalse(is_valid_email("user@com")) # No dot in domain
        self.assertFalse(is_valid_email("user@example..com")) # Double dot in domain
        self.assertFalse(is_valid_email("user@example,com")) # Invalid character in domain
        self.assertFalse(is_valid_email("user@example")) # No TLD
        self.assertFalse(is_valid_email("user@example.c")) # TLD too short (usually 2 chars min)
        self.assertFalse(is_valid_email("user@example.toolongtld")) # TLD too long (usually 6 chars max)
        self.assertFalse(is_valid_email("user..name@example.com")) # Double dot in username
        self.assertFalse(is_valid_email("user name@example.com")) # Space in username
        self.assertFalse(is_valid_email("user@example.com@other.com")) # Multiple @
        self.assertFalse(is_valid_email(" user@example.com")) # Leading space
        self.assertFalse(is_valid_email("user@example.com ")) # Trailing space

    def test_edge_cases(self):
        self.assertFalse(is_valid_email("")) # Empty string
        self.assertFalse(is_valid_email(" ")) # Space string
        # A very long but valid email (example, actual max length varies)
        long_valid_email = "a" * 60 + "@" + "b" * 60 + "." + "c" * 3
        self.assertTrue(is_valid_email(long_valid_email))
        # A very long invalid email
        long_invalid_email = "a" * 100 + "@" + "b" * 100
        self.assertFalse(is_valid_email(long_invalid_email))

if __name__ == '__main__':
    unittest.main()