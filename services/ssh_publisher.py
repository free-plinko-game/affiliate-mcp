"""SSH publisher — pushes HTML files to cloud server via paramiko."""

import logging
import os

import paramiko

logger = logging.getLogger("affiliate-mcp.ssh_publisher")


def connect() -> paramiko.SSHClient:
    """Return an authenticated SSH client using credentials from .env."""
    host = os.getenv("SSH_HOST")
    user = os.getenv("SSH_USER", "root")
    key_path = os.getenv("SSH_KEY_PATH")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(hostname=host, username=user, key_filename=key_path)
    return client


def ensure_directory(client: paramiko.SSHClient, path: str) -> None:
    """Create the directory on the remote server if it doesn't exist."""
    client.exec_command(f"mkdir -p {path}")


def write_file(client: paramiko.SSHClient, path: str, content: str) -> None:
    """Write content to a file on the remote server via SFTP."""
    sftp = client.open_sftp()
    try:
        with sftp.file(path, "w") as f:
            f.write(content)
    finally:
        sftp.close()


async def publish(
    site_id: str,
    slug: str,
    url_prefix: str = "",
    title: str = "",
    content: str = "",
    meta_description: str = "",
) -> dict:
    """Orchestrate directory creation and file write, return url + path."""
    site_root = os.getenv("SITE_ROOT", "/var/www/affiliate")
    host = os.getenv("SSH_HOST")

    # Normalise url_prefix: strip leading/trailing slashes for path construction
    prefix = url_prefix.strip("/")

    if prefix:
        remote_dir = f"{site_root}/{site_id}/{prefix}/{slug}"
        public_url = f"http://{host}/{prefix}/{slug}/"
    else:
        remote_dir = f"{site_root}/{site_id}/{slug}"
        public_url = f"http://{host}/{slug}/"

    remote_path = f"{remote_dir}/index.html"

    logger.info("ssh_publisher.publish() site_id=%s slug=%s url_prefix=%r", site_id, slug, url_prefix)
    logger.info("ssh_publisher.publish() writing to: %s", remote_path)
    logger.info("ssh_publisher.publish() returning url: %s", public_url)

    client = connect()
    try:
        ensure_directory(client, remote_dir)
        write_file(client, remote_path, content)
    finally:
        client.close()

    return {
        "url": public_url,
        "path": remote_path,
        "status": "published",
    }
