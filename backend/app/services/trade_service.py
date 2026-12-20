import importlib.util
import json

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.core.config import settings
from app.models.domain import TradePackage


def load_trade_package():
    directory = settings.trade_packages_dir / "domestic-electrician"

    spec = importlib.util.spec_from_file_location(
        "yogya_trade_validator",
        directory / "validate.py"
    )

    if spec is None or spec.loader is None:
        raise RuntimeError("Trade validator unavailable")

    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)

    if validator.validate_package() is not True:
        raise RuntimeError("Trade package validation failed")

    documents = {}

    for name in [
        "trade",
        "qualification",
        "evidence",
        "rubrics",
        "safety-policy"
    ]:
        documents[name] = json.loads(
            (directory / "config" / f"{name}.json")
            .read_text(encoding="utf-8")
        )

    return documents


def seed_trade_package(db):
    configuration = load_trade_package()
    manifest = configuration["trade"]

    statement = insert(TradePackage).values(
        trade_id=manifest["trade_id"],
        version=manifest["package_version"],
        display_name=manifest["display_name"],
        status="draft_demo_only",
        configuration=configuration,
        approved_for_assessment=False,
        certification_enabled=False
    ).on_conflict_do_nothing(
        index_elements=["trade_id", "version"]
    )

    db.execute(statement)

    package = db.scalar(
        select(TradePackage).where(
            TradePackage.trade_id == manifest["trade_id"],
            TradePackage.version == manifest["package_version"]
        )
    )

    if package is None or package.configuration != configuration:
        raise RuntimeError(
            "Existing package differs. Create a new package version."
        )

    db.commit()
    return package
