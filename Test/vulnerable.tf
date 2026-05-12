# VibeGuard Test File: Vulnerable Infrastructure
# Multiple vulnerability types in one file

resource "aws_security_group" "vuln_sg" {
  name        = "vulnerable-sg"
  description = "Multiple vulnerabilities"
  vpc_id      = "vpc-0abc123def456"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 3389
    to_port     = 3389
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "RDP open to world"
  }

  ingress {
    from_port   = 3306
    to_port     = 3306
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "MySQL open to world"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_db_instance" "public_db" {
  identifier           = "public-prod-db"
  engine               = "postgresql"
  instance_class       = "db.t3.large"
  allocated_storage    = 200
  publicly_accessible  = true
  skip_final_snapshot  = true
}

resource "aws_s3_bucket" "vuln_bucket" {
  bucket = "vulnerable-public-assets"
  acl    = "public-read"
}
