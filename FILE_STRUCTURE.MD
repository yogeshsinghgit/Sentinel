sentinel/
├── pyproject.toml
├── .env
├── src/
│   ├── app.py
│   ├── common/
│   │   ├── config/
│   │   │   ├── constants.py
│   │   │   └── settings.py
│   │   └── dependencies/
│   │       └── auth.py
│   ├── database/
│   │   ├── db_client.py
│   │   ├── setup_indexes.py
│   │   ├── auth_credential/
│   │   │   ├── lib.py
│   │   │   └── schema.py
│   │   ├── clients/
│   │   │   ├── lib.py
│   │   │   └── schema.py
│   │   ├── token/
│   │   │   ├── lib.py
│   │   │   └── schema.py
│   │   ├── user/
│   │   │   ├── lib.py
│   │   │   └── schema.py
│   │   └── user_session/
│   │       ├── lib.py
│   │       └── schema.py
│   ├── domains/
│   │   ├── authentication/
│   │   │   ├── routes.py
│   │   │   ├── service.py
│   │   │   └── utils/
│   │   │       ├── jwt_utils.py
│   │   │       └── password.py
│   │   ├── clients_management/
│   │   │   └── clients/
│   │   │       └── routes.py
│   │   ├── health_check/
│   │   │   └── routes.py
│   │   └── otp/
│   │       ├── models.py
│   │       ├── routes.py
│   │       └── templates/
│   │           └── email_verification.html
│   └── redis_service/
