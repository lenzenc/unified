from app.crud.base import CRUDBase, ScopeStrategy
from app.models.document import Document, DocumentCreate, DocumentUpdate


class CRUDDocument(CRUDBase[Document, DocumentCreate, DocumentUpdate]):
    # Advisor-only this pass (contains e-sig/compliance data); client visibility deferred.
    scope_strategy = ScopeStrategy.HOUSEHOLD_OR_CLIENT


document_crud = CRUDDocument(Document)
