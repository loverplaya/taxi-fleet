from database import tariffs_repo
from database.connection import transaction


def list_tariffs() -> list[dict]:
    with transaction() as cur:
        return tariffs_repo.get_all(cur)
