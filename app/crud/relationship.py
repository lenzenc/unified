from app.crud.base import CRUDBase, ScopeStrategy
from app.models.relationship import Relationship, RelationshipCreate, RelationshipUpdate


class CRUDRelationship(CRUDBase[Relationship, RelationshipCreate, RelationshipUpdate]):
    scope_strategy = ScopeStrategy.RELATIONSHIP


relationship_crud = CRUDRelationship(Relationship)
