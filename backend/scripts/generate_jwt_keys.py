"""Gera o par Ed25519 para JWT_PRIVATE_KEY / JWT_PUBLIC_KEY (PEM em uma linha com \\n)."""

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def _one_line(pem: bytes) -> str:
    return pem.decode("ascii").strip().replace("\n", "\\n")


def main() -> None:
    private = Ed25519PrivateKey.generate()
    private_pem = private.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    public_pem = private.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    print(f"JWT_PRIVATE_KEY={_one_line(private_pem)}")
    print(f"JWT_PUBLIC_KEY={_one_line(public_pem)}")


if __name__ == "__main__":
    main()
