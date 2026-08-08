from app.models.document import Document
from app.models.enums import RoleName
from app.models.user import User

ELEVATED_DOCUMENT_ROLES = {
    RoleName.ADMINISTRATOR.value,
    RoleName.MANAGER.value,
    RoleName.REVIEWER.value,
}


def role_names(user: User) -> set[str]:
    return {role.name for role in user.roles}


def can_view_all_documents(user: User) -> bool:
    return bool(role_names(user).intersection(ELEVATED_DOCUMENT_ROLES))


def can_access_document(user: User, document: Document) -> bool:
    return can_view_all_documents(user) or document.owner_id == user.id
