terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# --------------------------------------------------------------------------
# Red: se usa la VPC default para mantener el lab mínimo
# --------------------------------------------------------------------------
data "aws_vpc" "default" {
  default = true
}

data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

# --------------------------------------------------------------------------
# AMI: Amazon Linux 2023 (x86_64)
# --------------------------------------------------------------------------
data "aws_ami" "al2023" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }
}

# --------------------------------------------------------------------------
# Firewall: Security Group
# --------------------------------------------------------------------------
resource "aws_security_group" "lab" {
  name        = "cloudsec-lab"
  description = "Base del lab: SSH y app solo desde tu IP"
  vpc_id      = data.aws_vpc.default.id

  ingress {
    description = "SSH desde tu IP"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_cidr]
  }

  ingress {
    description = "Gateway nginx (8080) desde tu IP"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = [var.allowed_cidr]
  }

  egress {
    description = "salida sin restricciones (el egress filtering es parte del lab)"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# PALANCA DE LAB: regla insegura a propósito (open_app_ports=true)
resource "aws_security_group_rule" "open_app_ports" {
  count = var.open_app_ports ? 1 : 0

  type              = "ingress"
  description       = "INSEGURO - microservicios expuestos a Internet (lab de firewall)"
  security_group_id = aws_security_group.lab.id
  from_port         = 8001
  to_port           = 8005
  protocol          = "tcp"
  cidr_blocks       = ["0.0.0.0/0"]
}

# --------------------------------------------------------------------------
# Identidad: rol IAM de la instancia (objetivo del lab de SSRF)
# --------------------------------------------------------------------------
resource "aws_iam_role" "lab" {
  count = var.attach_iam_role ? 1 : 0
  name  = "cloudsec-lab-ec2"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "s3_readonly" {
  count      = var.attach_iam_role ? 1 : 0
  role       = aws_iam_role.lab[0].name
  policy_arn = "arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
}

resource "aws_iam_instance_profile" "lab" {
  count = var.attach_iam_role ? 1 : 0
  name  = "cloudsec-lab"
  role  = aws_iam_role.lab[0].name
}

# --------------------------------------------------------------------------
# Secretos de la app: si no se proporcionan, se generan aleatorios
# --------------------------------------------------------------------------
resource "random_password" "jwt" {
  length  = 48
  special = false
}

resource "random_password" "service" {
  length  = 32
  special = false
}

resource "random_password" "webhook" {
  length  = 32
  special = false
}

locals {
  jwt_secret     = var.jwt_secret != "" ? var.jwt_secret : random_password.jwt.result
  service_token  = var.service_token != "" ? var.service_token : random_password.service.result
  webhook_secret = var.webhook_secret != "" ? var.webhook_secret : random_password.webhook.result
}

# --------------------------------------------------------------------------
# Instancia
# --------------------------------------------------------------------------
resource "aws_instance" "lab" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = var.instance_type
  subnet_id              = tolist(data.aws_subnets.default.ids)[0]
  vpc_security_group_ids = [aws_security_group.lab.id]
  key_name               = var.ssh_key_name

  iam_instance_profile = var.attach_iam_role ? aws_iam_instance_profile.lab[0].name : null

  # PALANCA DE LAB: required = IMDSv2 (seguro), optional = IMDSv1 habilitado (vulnerable a SSRF)
  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = var.imdsv2_required ? "required" : "optional"
  }

  user_data = templatefile("${path.module}/user_data.sh", {
    repo_url       = var.repo_url
    repo_ref       = var.repo_ref
    security_mode  = var.security_mode
    jwt_secret     = local.jwt_secret
    service_token  = local.service_token
    webhook_secret = local.webhook_secret
  })

  tags = {
    Name = "cloudsec-lab"
    Lab  = "cloudsec"
  }
}
