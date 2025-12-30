"""
Migration script to transition existing users from session-based to JWT authentication.
This script ensures backward compatibility and smooth transition for existing users.
"""
import sqlite3
import os
from datetime import datetime
from jwt_utils import generate_token
from database import get_all_users_raw


def migrate_users_to_jwt():
    """
    Migrate all existing users to JWT-compatible format.
    This ensures all users can use the new JWT authentication system.
    """
    DB_PATH = os.path.join(os.path.dirname(__file__), "fraud.db")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        print("Starting JWT migration for existing users...")
        
        # Get all users
        c.execute("SELECT id, email FROM users")
        users = c.fetchall()
        
        if not users:
            print("No users found to migrate.")
            conn.close()
            return True
        
        print(f"Found {len(users)} users to migrate.")
        
        # Create migration log table if it doesn't exist
        c.execute("""
            CREATE TABLE IF NOT EXISTS jwt_migration_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                email TEXT,
                migration_status TEXT,
                migrated_at TEXT,
                notes TEXT
            )
        """)
        
        # Migrate each user
        migrated_count = 0
        failed_count = 0
        
        for user_id, email in users:
            try:
                # Generate JWT token for the user
                token = generate_token(user_id, email, role="user")
                
                # Log the migration
                c.execute("""
                    INSERT INTO jwt_migration_log 
                    (user_id, email, migration_status, migrated_at, notes)
                    VALUES (?, ?, ?, ?, ?)
                """, (user_id, email, "success", datetime.utcnow().isoformat(), 
                      f"JWT token generated: {token[:20]}..."))
                
                migrated_count += 1
                print(f"✓ Migrated user: {email}")
                
            except Exception as e:
                failed_count += 1
                c.execute("""
                    INSERT INTO jwt_migration_log 
                    (user_id, email, migration_status, migrated_at, notes)
                    VALUES (?, ?, ?, ?, ?)
                """, (user_id, email, "failed", datetime.utcnow().isoformat(), str(e)))
                print(f"✗ Failed to migrate user {email}: {str(e)}")
        
        conn.commit()
        conn.close()
        
        print(f"\nMigration complete!")
        print(f"Successfully migrated: {migrated_count} users")
        print(f"Failed migrations: {failed_count} users")
        
        return failed_count == 0
        
    except Exception as e:
        print(f"Migration failed with error: {str(e)}")
        return False


def verify_migration():
    """
    Verify that migration was successful by checking migration log.
    """
    DB_PATH = os.path.join(os.path.dirname(__file__), "fraud.db")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Check migration log
        c.execute("SELECT COUNT(*) FROM jwt_migration_log WHERE migration_status = 'success'")
        success_count = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM jwt_migration_log WHERE migration_status = 'failed'")
        failed_count = c.fetchone()[0]
        
        conn.close()
        
        print(f"\nMigration Verification:")
        print(f"Successful migrations: {success_count}")
        print(f"Failed migrations: {failed_count}")
        
        return failed_count == 0
        
    except Exception as e:
        print(f"Verification failed: {str(e)}")
        return False


def rollback_migration():
    """
    Rollback migration if needed (removes migration log).
    """
    DB_PATH = os.path.join(os.path.dirname(__file__), "fraud.db")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Drop migration log table
        c.execute("DROP TABLE IF EXISTS jwt_migration_log")
        conn.commit()
        conn.close()
        
        print("Migration rollback complete.")
        return True
        
    except Exception as e:
        print(f"Rollback failed: {str(e)}")
        return False


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "migrate":
            success = migrate_users_to_jwt()
            sys.exit(0 if success else 1)
        elif command == "verify":
            success = verify_migration()
            sys.exit(0 if success else 1)
        elif command == "rollback":
            success = rollback_migration()
            sys.exit(0 if success else 1)
        else:
            print("Unknown command. Use: migrate, verify, or rollback")
            sys.exit(1)
    else:
        # Default: run migration
        success = migrate_users_to_jwt()
        if success:
            verify_migration()
        sys.exit(0 if success else 1)
