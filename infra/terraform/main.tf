# Каркас IaC (В3 — облако РФ). Провайдер и backend уточняются на Э2.
terraform {
  required_version = ">= 1.6"
  # backend "s3" {}   # объектное хранилище РФ, шифрование, версионирование
}

variable "region" { type = string  default = "ru-central1" }
variable "node_count" { type = number default = 3 }
variable "node_cpu" { type = number default = 16 }
variable "node_memory_gb" { type = number default = 64 }

# Модули: network, kubernetes, managed-postgresql, managed-clickhouse, object-storage, vault.
# Требования ТЗ 10: данные только в РФ, egress запрещён для контура В4.
output "planned_nodes" { value = var.node_count }
