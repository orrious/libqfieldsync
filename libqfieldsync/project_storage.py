"""PostgreSQL project identity for cable packages. Never serialize the source URI."""

import hashlib
import json
import re
from pathlib import Path
from typing import Optional

from qgis.core import QgsProject
from qgis.PyQt.QtCore import QUrl, QUrlQuery


def postgres_id(project: QgsProject) -> str:
    url = QUrl(project.fileName())
    if url.scheme() != "postgresql" or not project.projectStorage():
        return ""
    query = QUrlQuery(url)
    if query.hasQueryItem("isVersion"):
        raise ValueError(
            "Open the current PostgreSQL project, not a historical version."
        )
    identity = [url.host(), url.port(5432)]
    identity.extend(
        query.queryItemValue(key) for key in ("service", "dbname", "schema", "project")
    )
    return hashlib.sha256(json.dumps(identity).encode()).hexdigest()


def resource_root(project: QgsProject) -> Optional[Path]:
    if not project.projectStorage():
        return Path(project.fileName()).parent
    home = Path(project.homePath())
    return home if home.is_absolute() and home.is_dir() else None


def package_name(project: QgsProject) -> str:
    if not project.projectStorage():
        return project.baseName()
    return re.sub(r"[^\w .-]", "_", project.baseName()).strip(" .") or "project"
