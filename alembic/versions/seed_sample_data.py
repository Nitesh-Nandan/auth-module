"""seed_sample_data

Revision ID: seed_sample_001
Revises: auth_schema_001
Create Date: 2025-01-27 11:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid
from datetime import datetime, timedelta

# revision identifiers, used by Alembic.
revision = 'seed_sample_001'
down_revision = 'auth_schema_001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Sample data
    permissions = [
        "user:read",
        "user:write", 
        "user:delete",
        "role:read",
        "role:write",
        "role:delete",
        "permission:read",
        "permission:write",
        "permission:delete",
        "auth:login",
        "auth:logout",
        "auth:refresh",
        "admin:all"
    ]
    
    roles = [
        {"name": "super_admin", "description": "Super Administrator with all permissions"},
        {"name": "admin", "description": "Administrator with most permissions"},
        {"name": "manager", "description": "Manager with limited administrative permissions"},
        {"name": "user", "description": "Regular user with basic permissions"},
        {"name": "guest", "description": "Guest user with minimal permissions"}
    ]
    
    users = [
        {
            "email": "superadmin@example.com",
            "mobile_number": "+1234567890",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/vHhH8eG",  # "superadmin123"
            "name": "Super Administrator",
            "role_name": "super_admin",
            "is_active": True
        },
        {
            "email": "admin@example.com",
            "mobile_number": "+1234567891",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/vHhH8eG",  # "admin123"
            "name": "System Administrator",
            "role_name": "admin",
            "is_active": True
        },
        {
            "email": "manager@example.com",
            "mobile_number": "+1234567892",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/vHhH8eG",  # "manager123"
            "name": "Department Manager",
            "role_name": "manager",
            "is_active": True
        },
        {
            "email": "user@example.com",
            "mobile_number": "+1234567893",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/vHhH8eG",  # "user123"
            "name": "Regular User",
            "role_name": "user",
            "is_active": True
        },
        {
            "email": "guest@example.com",
            "mobile_number": "+1234567894",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/vHhH8eG",  # "guest123"
            "name": "Guest User",
            "role_name": "guest",
            "is_active": False
        }
    ]
    
    # Seed permissions
    for permission_name in permissions:
        op.execute(f"""
            INSERT INTO permissions (permission_name, created_at, updated_at)
            VALUES ('{permission_name}', NOW(), NOW())
            ON CONFLICT (permission_name) DO NOTHING
        """)
    
    # Seed roles
    for role_data in roles:
        op.execute(f"""
            INSERT INTO roles (role_name, description, created_at, updated_at)
            VALUES ('{role_data['name']}', '{role_data['description']}', NOW(), NOW())
            ON CONFLICT (role_name) DO NOTHING
        """)
    
    # Seed users
    for user_data in users:
        # Get role ID
        role_result = op.get_bind().execute(
            sa.text("SELECT id FROM roles WHERE role_name = :name"),
            {"name": user_data["role_name"]}
        ).fetchone()
        
        if role_result:
            role_id = role_result[0]
            user_id = str(uuid.uuid4())
            
            op.execute(f"""
                INSERT INTO "user" (user_id, email, mobile_number, password_hash, name, role_id, is_active, created_at, updated_at)
                VALUES ('{user_id}', '{user_data['email']}', '{user_data['mobile_number']}', '{user_data['password_hash']}', 
                        '{user_data['name']}', {role_id}, {user_data['is_active']}, NOW(), NOW())
                ON CONFLICT (email) DO NOTHING
            """)
    
    # Seed JWT tokens
    active_users = op.get_bind().execute(
        sa.text('SELECT user_id FROM "user" WHERE is_active = true')
    ).fetchall()
    
    for user_row in active_users:
        # Create sample access token
        access_token_hash = f"access_token_{user_row[0]}_{uuid.uuid4().hex[:8]}"
        expires_at = datetime.now() + timedelta(hours=1)
        
        op.execute(f"""
            INSERT INTO jwt_tokens (token_hash, user_id, token_type, is_revoked, expires_at, created_at, updated_at)
            VALUES ('{access_token_hash}', '{user_row[0]}', 'access', false, '{expires_at}', NOW(), NOW())
            ON CONFLICT DO NOTHING
        """)
        
        # Create sample refresh token
        refresh_token_hash = f"refresh_token_{user_row[0]}_{uuid.uuid4().hex[:8]}"
        refresh_expires_at = datetime.now() + timedelta(days=7)
        
        op.execute(f"""
            INSERT INTO jwt_tokens (token_hash, user_id, token_type, is_revoked, expires_at, created_at, updated_at)
            VALUES ('{refresh_token_hash}', '{user_row[0]}', 'refresh', false, '{refresh_expires_at}', NOW(), NOW())
            ON CONFLICT DO NOTHING
        """)
    
    # Set up role-permission associations
    # Super admin gets all permissions
    super_admin_role = op.get_bind().execute(
        sa.text("SELECT id FROM roles WHERE role_name = 'super_admin'")
    ).fetchone()
    
    if super_admin_role:
        super_admin_id = super_admin_role[0]
        for permission_name in permissions:
            permission_result = op.get_bind().execute(
                sa.text("SELECT id FROM permissions WHERE permission_name = :name"),
                {"name": permission_name}
            ).fetchone()
            if permission_result:
                permission_id = permission_result[0]
                op.execute(f"""
                    INSERT INTO role_permissions (role_id, permission_id)
                    VALUES ({super_admin_id}, {permission_id})
                    ON CONFLICT DO NOTHING
                """)
    
    # Admin gets most permissions (excluding super admin specific ones)
    admin_role = op.get_bind().execute(
        sa.text("SELECT id FROM roles WHERE role_name = 'admin'")
    ).fetchone()
    
    if admin_role:
        admin_id = admin_role[0]
        admin_permissions = [p for p in permissions if p not in ["admin:all"]]
        for permission_name in admin_permissions:
            permission_result = op.get_bind().execute(
                sa.text("SELECT id FROM permissions WHERE permission_name = :name"),
                {"name": permission_name}
            ).fetchone()
            if permission_result:
                permission_id = permission_result[0]
                op.execute(f"""
                    INSERT INTO role_permissions (role_id, permission_id)
                    VALUES ({admin_id}, {permission_id})
                    ON CONFLICT DO NOTHING
                """)
    
    # Manager gets limited permissions
    manager_role = op.get_bind().execute(
        sa.text("SELECT id FROM roles WHERE role_name = 'manager'")
    ).fetchone()
    
    if manager_role:
        manager_id = manager_role[0]
        manager_permissions = ["user:read", "user:write", "role:read", "auth:login", "auth:logout", "auth:refresh"]
        for permission_name in manager_permissions:
            permission_result = op.get_bind().execute(
                sa.text("SELECT id FROM permissions WHERE permission_name = :name"),
                {"name": permission_name}
            ).fetchone()
            if permission_result:
                permission_id = permission_result[0]
                op.execute(f"""
                    INSERT INTO role_permissions (role_id, permission_id)
                    VALUES ({manager_id}, {permission_id})
                    ON CONFLICT DO NOTHING
                """)
    
    # Regular user gets basic permissions
    user_role = op.get_bind().execute(
        sa.text("SELECT id FROM roles WHERE role_name = 'user'")
    ).fetchone()
    
    if user_role:
        user_id = user_role[0]
        user_permissions = ["user:read", "auth:login", "auth:logout", "auth:refresh"]
        for permission_name in user_permissions:
            permission_result = op.get_bind().execute(
                sa.text("SELECT id FROM permissions WHERE permission_name = :name"),
                {"name": permission_name}
            ).fetchone()
            if permission_result:
                permission_id = permission_result[0]
                op.execute(f"""
                    INSERT INTO role_permissions (role_id, permission_id)
                    VALUES ({user_id}, {permission_id})
                    ON CONFLICT DO NOTHING
                """)
    
    # Guest gets minimal permissions
    guest_role = op.get_bind().execute(
        sa.text("SELECT id FROM roles WHERE role_name = 'guest'")
    ).fetchone()
    
    if guest_role:
        guest_id = guest_role[0]
        guest_permissions = ["auth:login"]
        for permission_name in guest_permissions:
            permission_result = op.get_bind().execute(
                sa.text("SELECT id FROM permissions WHERE permission_name = :name"),
                {"name": permission_name}
            ).fetchone()
            if permission_result:
                permission_id = permission_result[0]
                op.execute(f"""
                    INSERT INTO role_permissions (role_id, permission_id)
                    VALUES ({guest_id}, {permission_id})
                    ON CONFLICT DO NOTHING
                """)


def downgrade() -> None:
    # Remove role-permission associations
    op.execute("DELETE FROM role_permissions")
    
    # Remove sample data
    op.execute("DELETE FROM jwt_tokens WHERE token_hash LIKE 'access_token_%' OR token_hash LIKE 'refresh_token_%'")
    op.execute("DELETE FROM \"user\" WHERE email IN ('superadmin@example.com', 'admin@example.com', 'manager@example.com', 'user@example.com', 'guest@example.com')")
    op.execute("DELETE FROM roles WHERE role_name IN ('super_admin', 'admin', 'manager', 'user', 'guest')")
    op.execute("DELETE FROM permissions WHERE permission_name IN ('user:read', 'user:write', 'user:delete', 'role:read', 'role:write', 'role:delete', 'permission:read', 'permission:write', 'permission:delete', 'auth:login', 'auth:logout', 'auth:refresh', 'admin:all')")
