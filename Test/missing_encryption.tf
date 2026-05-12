# VibeGuard Test File: Missing Encryption
# Resources without encryption at rest

resource "aws_db_instance" "unencrypted_db" {
  identifier           = "prod-database"
  engine               = "mysql"
  engine_version       = "8.0"
  instance_class       = "db.t3.medium"
  allocated_storage    = 100
  db_name              = "production_db"
  username             = "admin"
  password             = "supersecretpassword123"
  publicly_accessible  = false
  skip_final_snapshot  = true
}

resource "aws_ebs_volume" "unencrypted_vol" {
  availability_zone = "us-east-1a"
  size              = 500
  type              = "gp3"
  encrypted         = false

  tags = {
    Name = "prod-data-volume"
  }
}

resource "aws_s3_bucket" "no_encryption_bucket" {
  bucket = "company-internal-docs"
  acl    = "private"
}
