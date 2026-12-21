from sqlalchemy.orm import Session

from app.db.session import get_admin_engine
from app.services.trade_service import seed_trade_package


def main():
    with Session(get_admin_engine()) as db:
        package = seed_trade_package(db)

        print("Trade:", package.trade_id)
        print("Version:", package.version)
        print("Package ID:", package.id)
        print("Certification enabled:", package.certification_enabled)


if __name__ == "__main__":
    main()
