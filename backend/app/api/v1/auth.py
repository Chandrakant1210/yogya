from fastapi import APIRouter, Depends

from app.core.auth import ALL_ROLES, Identity
from app.core.policy import require_action

router = APIRouter(prefix="/auth", tags=["Identity"])


@router.get("/me")
def me(identity: Identity = Depends(require_action("identity.read", *ALL_ROLES))):
    return {
        "subject": identity.subject,
        "roles": sorted(identity.roles),
        "client_id": identity.client_id,
    }
