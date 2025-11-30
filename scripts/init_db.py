"""
Database initialization script.
Creates all tables in the database.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from db.database import init_db, drop_all_tables
from loguru import logger


def main():
    """Initialize the database."""
    logger.info("=" * 60)
    logger.info("Database Initialization Script")
    logger.info("=" * 60)

    try:
        # Ask for confirmation
        response = input("\n⚠️  This will create all database tables. Continue? (y/N): ")

        if response.lower() != 'y':
            logger.info("Aborted.")
            return

        # Initialize database
        logger.info("\n📦 Creating database tables...")
        init_db()

        logger.info("\n✅ Database initialized successfully!")
        logger.info("\nTables created:")
        logger.info("  - users")
        logger.info("  - user_profiles")
        logger.info("  - user_pantries")
        logger.info("  - meal_plans")

        logger.info("\n📌 Next steps:")
        logger.info("  1. Run: python scripts/create_demo_user.py")
        logger.info("  2. Start API: uvicorn api.main:app --reload")
        logger.info("  3. Start UI: streamlit run ui/streamlit_app.py")

    except Exception as e:
        logger.error(f"\n❌ Database initialization failed: {e}")
        sys.exit(1)


def reset_database():
    """Drop and recreate all tables (DESTRUCTIVE!)."""
    logger.warning("=" * 60)
    logger.warning("⚠️  DATABASE RESET - THIS WILL DELETE ALL DATA!")
    logger.warning("=" * 60)

    response = input("\nAre you ABSOLUTELY SURE? Type 'DELETE ALL DATA' to confirm: ")

    if response != "DELETE ALL DATA":
        logger.info("Aborted.")
        return

    try:
        logger.info("\n🗑️  Dropping all tables...")
        drop_all_tables()

        logger.info("📦 Creating fresh tables...")
        init_db()

        logger.info("\n✅ Database reset complete!")

    except Exception as e:
        logger.error(f"\n❌ Database reset failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Database management script")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset database (WARNING: deletes all data)"
    )

    args = parser.parse_args()

    if args.reset:
        reset_database()
    else:
        main()
