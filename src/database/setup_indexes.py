


async def setup_auth_credential_indexes(db):
    await db.password_credentials.create_index(
        "user_id",
        unique=True,
        name="uniq_user_password_credential",
    )
