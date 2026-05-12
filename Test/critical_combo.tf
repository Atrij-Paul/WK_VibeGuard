# VibeGuard Test File: Critical Combination
# Contains multiple vulnerabilities that trigger attack chain correlation

resource "aws_security_group" "combo_sg" {
  name        = "critical-combo-sg"
  description = "Multiple critical vulnerabilities combined"
  vpc_id      = "vpc-0abc123def456"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "SSH open to world"
  }

  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "All ports open"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_s3_bucket" "combo_bucket" {
  bucket = "critical-combo-data"
  acl    = "public-read"

  tags = {
    Environment = "production"
  }
}

resource "aws_iam_role_policy" "combo_policy" {
  name = "combo-admin-policy"
  role = "admin-role"

  policy = <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "*",
      "Resource": "*"
    }
  ]
}
EOF
}
