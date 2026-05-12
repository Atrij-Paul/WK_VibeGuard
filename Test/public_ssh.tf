# VibeGuard Test File: Public SSH Exposure
# Intentionally insecure - SSH open to the world

resource "aws_security_group" "ssh_open" {
  name        = "allow-ssh-public"
  description = "Security group with SSH open to the world"
  vpc_id      = "vpc-0abc123def456"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "SSH from anywhere - INSECURE"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name        = "ssh-public-sg"
    Environment = "production"
  }
}
