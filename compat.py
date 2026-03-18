"""
Compatibility shim — resolves SQLAlchemy Base, get_db, get_current_user,
and string_column differently depending on whether the CRM plugin is running
embedded inside YourFinanceWORKS or as a standalone application.

Plugin mode  : imports succeed from core.*
Standalone   : falls back to crm.standalone.*
"""

try:
    from core.models.models_per_tenant import Base
    from core.models.database import get_db
    from core.routers.auth import get_current_user

    try:
        from core.utils.column_encryptor import EncryptedColumn
        from sqlalchemy import Column

        def string_column(length: int = 500, **kwargs) -> Column:
            """Encrypted string column (plugin mode)."""
            return Column(EncryptedColumn(), **kwargs)

    except ImportError:
        from sqlalchemy import Column, String

        def string_column(length: int = 500, **kwargs) -> Column:
            return Column(String(length), **kwargs)

    STANDALONE = False

except ImportError:
    from .standalone.database import Base, get_db       # type: ignore[assignment]
    from .standalone.auth import get_current_user       # type: ignore[assignment]
    from sqlalchemy import Column, String

    def string_column(length: int = 500, **kwargs) -> Column:  # type: ignore[misc]
        """Plain string column (standalone mode)."""
        return Column(String(length), **kwargs)

    STANDALONE = True

__all__ = ["Base", "get_db", "get_current_user", "string_column", "STANDALONE"]
