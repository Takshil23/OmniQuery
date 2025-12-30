#!/bin/bash
set -e

# Switch to the postgres user
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
  -- Configure PostgreSQL to trust all connections (for development only)
  -- Update pg_hba.conf to trust all connections
  ALTER SYSTEM SET password_encryption = 'md5';
  ALTER SYSTEM SET listen_addresses = '*';
  
  -- Create test users (already created in init_db.py but adding here as backup)
  CREATE USER IF NOT EXISTS test WITH PASSWORD '';
  GRANT ALL PRIVILEGES ON DATABASE "$POSTGRES_DB" TO test;
  
  -- Grant privileges to the postgres user on all tables
  GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
  GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
  GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO postgres;
EOSQL

# Replace the pg_hba.conf file to allow trust connections
cat > "$PGDATA/pg_hba.conf" << EOF
# TYPE  DATABASE        USER            ADDRESS                 METHOD
# Allow any user from any host with any password to connect
# DO NOT USE THIS IN PRODUCTION
host    all             all             0.0.0.0/0               trust
host    all             all             ::/0                    trust
local   all             all                                     trust
EOF

echo "PostgreSQL configured for passwordless authentication (DEVELOPMENT ONLY)" 