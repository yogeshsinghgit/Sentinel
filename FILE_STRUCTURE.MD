sentinel/
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── nginx.conf
├── src/
│   ├── app.py
│   ├── common/
│   │   ├── config/
│   │   ├── dependencies/
│   │   └── utils/
│   ├── database/
│   │   ├── db_client.py
│   │   ├── setup_indexes.py
│   │   ├── rbac/
│   │   ├── user/
│   │   ├── user_session/
│   │   └── token/
│   ├── domains/
│   │   ├── authentication/
│   │   ├── rbac/
│   │   ├── pdp/
│   │   ├── users/
│   │   └── health_check/
│   ├── integrations/
│   ├── jobs/
│   └── tools/
└── tests/
