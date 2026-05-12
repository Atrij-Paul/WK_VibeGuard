# VibeGuard Test File: Weak Password Policy
# Intentionally insecure - short passwords, no complexity

resource "aws_iam_account_password_policy" "weak" {
  minimum_password_length        = 6
  require_lowercase_characters   = false
  require_numbers                = false
  require_uppercase_characters   = false
  require_symbols                = false
  allow_users_to_change_password = true
  max_password_age               = 365
  password_reuse_prevention      = 1
}
