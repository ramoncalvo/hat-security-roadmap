terraform {
  required_version = ">= 1.5"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }
}

provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "lab" {
  name     = "cloudsec-lab-rg"
  location = var.location
}

# --------------------------------------------------------------------------
# Red
# --------------------------------------------------------------------------
resource "azurerm_virtual_network" "lab" {
  name                = "cloudsec-lab-vnet"
  address_space       = ["10.10.0.0/16"]
  location            = azurerm_resource_group.lab.location
  resource_group_name = azurerm_resource_group.lab.name
}

resource "azurerm_subnet" "lab" {
  name                 = "default"
  resource_group_name  = azurerm_resource_group.lab.name
  virtual_network_name = azurerm_virtual_network.lab.name
  address_prefixes     = ["10.10.1.0/24"]
}

resource "azurerm_public_ip" "lab" {
  name                = "cloudsec-lab-ip"
  location            = azurerm_resource_group.lab.location
  resource_group_name = azurerm_resource_group.lab.name
  allocation_method   = "Static"
  sku                 = "Standard"
}

# --------------------------------------------------------------------------
# Firewall: Network Security Group
# --------------------------------------------------------------------------
resource "azurerm_network_security_group" "lab" {
  name                = "cloudsec-lab-nsg"
  location            = azurerm_resource_group.lab.location
  resource_group_name = azurerm_resource_group.lab.name

  security_rule {
    name                       = "ssh"
    priority                   = 1001
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "22"
    source_address_prefix      = var.allowed_cidr
    destination_address_prefix = "*"
  }

  security_rule {
    name                       = "gateway-8080"
    priority                   = 1002
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "8080"
    source_address_prefix      = var.allowed_cidr
    destination_address_prefix = "*"
  }

  # PALANCA DE LAB: regla insegura a propósito (open_app_ports=true)
  dynamic "security_rule" {
    for_each = var.open_app_ports ? [1] : []
    content {
      name                       = "inseguro-app-ports"
      priority                   = 1003
      direction                  = "Inbound"
      access                     = "Allow"
      protocol                   = "Tcp"
      source_port_range          = "*"
      destination_port_ranges    = ["8001-8005"]
      source_address_prefix      = "*"
      destination_address_prefix = "*"
    }
  }
}

resource "azurerm_network_interface" "lab" {
  name                = "cloudsec-lab-nic"
  location            = azurerm_resource_group.lab.location
  resource_group_name = azurerm_resource_group.lab.name

  ip_configuration {
    name                          = "internal"
    subnet_id                     = azurerm_subnet.lab.id
    private_ip_address_allocation = "Dynamic"
    public_ip_address_id          = azurerm_public_ip.lab.id
  }
}

resource "azurerm_network_interface_security_group_association" "lab" {
  network_interface_id      = azurerm_network_interface.lab.id
  network_security_group_id = azurerm_network_security_group.lab.id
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
# VM con managed identity (objetivo del lab de SSRF a IMDS)
# --------------------------------------------------------------------------
resource "azurerm_linux_virtual_machine" "lab" {
  name                = "cloudsec-lab"
  location            = azurerm_resource_group.lab.location
  resource_group_name = azurerm_resource_group.lab.name
  size                = var.vm_size
  admin_username      = var.admin_username

  network_interface_ids = [azurerm_network_interface.lab.id]
  custom_data = base64encode(templatefile("${path.module}/cloud-init.yml", {
    repo_url       = var.repo_url
    repo_ref       = var.repo_ref
    security_mode  = var.security_mode
    jwt_secret     = local.jwt_secret
    service_token  = local.service_token
    webhook_secret = local.webhook_secret
    admin_username = var.admin_username
  }))

  admin_ssh_key {
    username   = var.admin_username
    public_key = file(pathexpand(var.ssh_public_key_path))
  }

  identity {
    type = "SystemAssigned"
  }

  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "Standard_LRS"
  }

  source_image_reference {
    publisher = "Canonical"
    offer     = "0001-com-ubuntu-server-jammy"
    sku       = "22_04-lts-gen2"
    version   = "latest"
  }
}

# Rol lector sobre el propio resource group: suficiente para el lab de token IMDS
resource "azurerm_role_assignment" "reader" {
  scope                = azurerm_resource_group.lab.id
  role_definition_name = "Reader"
  principal_id         = azurerm_linux_virtual_machine.lab.identity[0].principal_id
}
