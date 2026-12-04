from dataclasses import dataclass, field
from datetime import datetime, timezone

from app.core.exceptions import AppError
from app.services.authenticator_client import PersonName, RemotePerson


class FakeAuthenticator:
    def __init__(self) -> None:
        self.people: dict[int, RemotePerson] = {}
        self.by_cpf: dict[str, int] = {}
        self.passwords: dict[int, str] = {}
        self.upserts: list[dict] = []

    def add(self, person_id: int, cpf: str, name: str, password: str = "senha-forte-1", active: bool = True) -> None:
        self.people[person_id] = RemotePerson(
            person_id=person_id,
            cpf=cpf,
            email=f"{cpf}@example.com",
            full_name=name,
            email_verified=True,
            is_active=active,
            auth_version=1,
        )
        self.by_cpf[cpf] = person_id
        self.passwords[person_id] = password

    def verify(self, cpf: str, password: str) -> RemotePerson:
        person_id = self.by_cpf.get(cpf)
        if person_id is None or self.passwords[person_id] != password:
            raise AppError(401, "CPF ou senha inválidos")
        return self.people[person_id]

    def upsert_person(self, *, cpf, email, full_name, password, redirect_url):
        self.upserts.append({"cpf": cpf, "email": email, "full_name": full_name, "password": password})
        if cpf in self.by_cpf:
            return self.by_cpf[cpf], False
        person_id = max(self.people, default=0) + 1
        self.add(person_id, cpf, full_name)
        return person_id, True

    def lookup_names(self, person_ids):
        return [
            PersonName(person_id=pid, full_name=self.people[pid].full_name)
            for pid in person_ids
            if pid in self.people
        ]

    def person_state(self, person_id: int) -> RemotePerson:
        person = self.people.get(person_id)
        if person is None:
            raise AppError(404, "Pessoa não encontrada")
        return person


@dataclass
class FakeMembership:
    id: int
    person_id: int
    role: str
    active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class FakeMembershipRepo:
    def __init__(self) -> None:
        self.rows: list[FakeMembership] = []

    def get(self, membership_id):
        return next((r for r in self.rows if r.id == membership_id), None)

    def get_by_person(self, person_id):
        return next((r for r in self.rows if r.person_id == person_id), None)

    def list_page(self, *, role, active, person_id, page, limit):
        rows = [
            r
            for r in self.rows
            if (role is None or r.role == role)
            and (active is None or r.active is active)
            and (person_id is None or r.person_id == person_id)
        ]
        start = (page - 1) * limit
        return rows[start : start + limit], len(rows)

    def create(self, *, person_id, role, active=True):
        row = FakeMembership(id=len(self.rows) + 1, person_id=person_id, role=role, active=active)
        self.rows.append(row)
        return row

    def save(self, row):
        return row

    def delete(self, row):
        self.rows.remove(row)

    def count_active_admins(self):
        return sum(1 for r in self.rows if r.role == "admin" and r.active)


class FakeRevoker:
    def __init__(self) -> None:
        self.revoked_all: list[int] = []

    def revoke_all(self, person_id: int) -> None:
        self.revoked_all.append(person_id)
