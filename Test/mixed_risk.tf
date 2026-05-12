# VibeGuard Test File: Mixed Risk Levels
# Combination of critical, high, medium, and low severity issues

resource "aws_security_group" "mixed_sg" {
  name        = "mixed-risk-sg"
  description = "Mixed severity findings"
  vpc_id      = "vpc-0abc123def456"

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTPS from anywhere - acceptable"
  }

  ingress {
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "App port from anywhere - medium risk"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_iam_account_password_policy" "mixed_policy" {
  minimum_password_length        = 8
  require_lowercase_characters   = true
  require_numbers                = true
  require_uppercase_characters   = false
  require_symbols                = false
  max_password_age               = 180
}

resource "aws_s3_bucket" "internal_bucket" {
  bucket = "internal-reports"
  acl    = "private"
}
