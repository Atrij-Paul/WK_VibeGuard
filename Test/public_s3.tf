# VibeGuard Test File: Public S3 Bucket
# Intentionally insecure - publicly readable S3 bucket

resource "aws_s3_bucket" "public_data" {
  bucket = "company-sensitive-data-public"
  acl    = "public-read"

  tags = {
    Name        = "public-data-bucket"
    Environment = "production"
  }
}

resource "aws_s3_bucket" "logs_public" {
  bucket = "company-audit-logs-public"
  acl    = "public-read-write"

  tags = {
    Name        = "public-logs-bucket"
    Environment = "production"
  }
}
