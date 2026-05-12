# VibeGuard Test File: Wildcard IAM Permissions
# Intentionally insecure - full admin access via wildcard

resource "aws_iam_role" "admin_role" {
  name = "full-admin-role"

  assume_role_policy = <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": "sts:AssumeRole",
      "Principal": { "Service": "ec2.amazonaws.com" },
      "Effect": "Allow"
    }
  ]
}
EOF
}

resource "aws_iam_role_policy" "admin_policy" {
  name = "admin-wildcard-policy"
  role = aws_iam_role.admin_role.id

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
