
#!/usr/bin/env python3
import os
import json
import argparse
from pathlib import Path
from datetime import datetime

# Các thư mục thường chứa dữ liệu nhạy cảm
SENSITIVE_DIRS = {
    ".ssh", ".aws", ".kube", ".docker",
    ".config/gcloud", ".terraform",
    "jenkins", "credentials", "secrets",
    "certificates", "ssl", "private"
}

# Tên file đáng chú ý
SENSITIVE_NAMES = {
    ".env", ".env.local", ".env.production",
    ".netrc", ".npmrc", ".pypirc",
    "id_rsa", "id_ed25519", "id_ecdsa",
    "authorized_keys", "known_hosts",
    "credentials", "credentials.json",
    "config.json", "kubeconfig",
    "wp-config.php", "web.config",
    "appsettings.json", "database.yml",
    "terraform.tfstate", "terraform.tfvars",
    "ansible.cfg", "secrets.yml", "secrets.yaml",
    "docker-compose.yml", "compose.yaml",
    "jenkins.xml", "settings.xml",
    "vault.yml", "vault.yaml"
}

# Các phần mở rộng cần tìm
SENSITIVE_EXTENSIONS = {
    # Documents
    ".doc", ".docx", ".pdf",
    ".xls", ".xlsx", ".csv",
    ".ppt", ".pptx", ".rtf",

    # Config / DevOps
    ".env", ".ini", ".conf", ".config",
    ".yaml", ".yml", ".json", ".toml",
    ".properties", ".cfg", ".tf",
    ".tfvars", ".tfstate",

    # Key / Certificate
    ".pem", ".key", ".p12", ".pfx",
    ".jks", ".keystore", ".crt", ".cer",

    # Database / Backup
    ".sql", ".db", ".sqlite", ".sqlite3",
    ".bak", ".backup", ".dump", ".old",

    # Archive
    ".zip", ".rar", ".7z", ".tar",
    ".gz", ".tgz",

    # Other
    ".kdbx", ".ppk", ".log",
    ".txt", ".ps1", ".sh"
}

SKIP_DIRS = {
    "proc", "sys", "dev", "run",
    "node_modules", "__pycache__",
    ".git", ".venv", "venv"
}

def classify_file(path):
    name = path.name.lower()
    ext = path.suffix.lower()

    if name in SENSITIVE_NAMES:
        return "SENSITIVE_FILENAME"

    if ext in {".pem", ".key", ".p12", ".pfx",
               ".jks", ".keystore", ".ppk"}:
        return "PRIVATE_KEY_CERTIFICATE"

    if ext in {".doc", ".docx", ".pdf", ".xls",
               ".xlsx", ".ppt", ".pptx", ".rtf"}:
        return "DOCUMENT"

    if ext in {".env", ".yaml", ".yml", ".json",
               ".toml", ".ini", ".conf", ".tf",
               ".tfvars", ".tfstate"}:
        return "DEVOPS_CONFIGURATION"

    if ext in {".sql", ".db", ".sqlite",
               ".sqlite3", ".bak", ".dump"}:
        return "DATABASE_BACKUP"

    if ext in {".zip", ".rar", ".7z",
               ".tar", ".gz", ".tgz"}:
        return "ARCHIVE"

    return "OTHER_SENSITIVE_CANDIDATE"


def is_sensitive_directory(path):
    parts = [p.lower() for p in path.parts]

    for sensitive in SENSITIVE_DIRS:
        sensitive_parts = sensitive.lower().split("/")
        for i in range(len(parts)):
            if parts[i:i+len(sensitive_parts)] == sensitive_parts:
                return True

    return False


def scan_system(target):
    results = []

    for current, dirs, files in os.walk(target):

        dirs[:] = [
            d for d in dirs
            if d not in SKIP_DIRS
        ]

        for filename in files:
            path = Path(current) / filename

            try:
                ext = path.suffix.lower()
                name = filename.lower()

                by_name = name in SENSITIVE_NAMES
                by_extension = ext in SENSITIVE_EXTENSIONS
                by_location = is_sensitive_directory(path)

                if not (by_name or by_extension or by_location):
                    continue

                stat = path.stat()

                if by_name:
                    reason = "Sensitive filename"
                elif by_location:
                    reason = "Sensitive directory"
                else:
                    reason = "Sensitive extension"

                results.append({
                    "file": str(path),
                    "filename": filename,
                    "category": classify_file(path),
                    "reason": reason,
                    "size_bytes": stat.st_size,
                    "modified_time": datetime.fromtimestamp(
                        stat.st_mtime
                    ).isoformat()
                })

            except (OSError, PermissionError):
                continue

    return results


def main():
    parser = argparse.ArgumentParser(
        description="DevOps Sensitive File Finder"
    )

    parser.add_argument(
        "target",
        help="Directory or filesystem path to scan"
    )

    parser.add_argument(
        "-o", "--output",
        default="sensitive_files_report.json"
    )

    args = parser.parse_args()

    target = Path(args.target).resolve()

    if not target.exists():
        parser.error("Target path does not exist")

    print("[+] Scanning:", target)

    results = scan_system(target)

    report = {
        "scanner": "DevOps Sensitive File Finder",
        "scan_time": datetime.now().isoformat(),
        "target": str(target),
        "total_files_found": len(results),
        "results": results
    }

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4, ensure_ascii=False)

    print("\n========== SCAN RESULT ==========")
    print("Total files found:", len(results))
    print("Report:", args.output)

    for item in results:
        print(
            f"[{item['category']}] {item['file']}"
        )


if __name__ == "__main__":
    main()
