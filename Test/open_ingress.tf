# VibeGuard Test File: Open Ingress
# Security group with all ports open to the internet

resource "aws_security_group" "wide_open" {
  name        = "wide-open-sg"
  description = "Completely open security group"
  vpc_id      = "vpc-0abc123def456"

  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "All TCP ports from anywhere"
  }

  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "udp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "All UDP ports from anywhere"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
