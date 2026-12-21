from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import ALL_ROLES
from app.core.policy import require_action
from app.db.session import get_db
from app.models.domain import TradePackage
from app.schemas.domain import TradeDetail, TradeRead

router = APIRouter(
    prefix="/trades",
    tags=["Trades"],
    dependencies=[Depends(require_action("trade.read", *ALL_ROLES))],
)


@router.get("", response_model=list[TradeRead])
def list_trades(db: Session = Depends(get_db)):
    return list(
        db.scalars(
            select(TradePackage).order_by(
                TradePackage.trade_id,
                TradePackage.version
            )
        )
    )


@router.get("/{trade_id}", response_model=TradeDetail)
def get_trade(
    trade_id: str,
    version: str = "0.1.0",
    db: Session = Depends(get_db)
):
    package = db.scalar(
        select(TradePackage).where(
            TradePackage.trade_id == trade_id,
            TradePackage.version == version
        )
    )

    if package is None:
        raise HTTPException(404, "Trade package not found")

    return package
